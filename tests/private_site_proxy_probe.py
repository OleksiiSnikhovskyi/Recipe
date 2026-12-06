"""Real Gunicorn+Caddy acceptance on disposable loopback ports, no prod reload."""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from http.cookies import SimpleCookie

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'server'))
sys.path.insert(0, str(ROOT / 'scripts'))
from private_site import store
from install_private_site import http


def port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('catalog', type=Path)
    parser.add_argument('cases', type=Path)
    parser.add_argument('evidence', type=Path)
    args = parser.parse_args()
    backend_port, proxy_port = port(), port()
    with tempfile.TemporaryDirectory(prefix='recipe-proxy-qa-') as temp:
        temporary = Path(temp)
        database = temporary / 'auth.sqlite3'
        store.initialize(database)
        factory = temporary / 'qa_factory.py'
        factory.write_text("import json,secrets\nfrom pathlib import Path\nfrom private_site.app import create_app as app_factory\ndef fake_mailer(email,code):\n    Path(__file__).with_name('outbox.json').write_text(json.dumps({'code':code}))\ndef create_app():\n    return app_factory({'OTP_KEY':b'k'*32,'MAILER':fake_mailer})\n")
        env = {'PATH': os.defpath, 'PYTHONPATH': str(temporary) + os.pathsep + str(ROOT / 'server'), 'PYTHONDONTWRITEBYTECODE': '1',
               'RECIPE_AUTH_DATABASE': str(database), 'RECIPE_CATALOG': str(args.catalog.resolve())}
        commands = [[str(Path(sys.executable).parent / 'gunicorn'), '--config', '/dev/null', '--no-control-socket', '--bind', '127.0.0.1:' + str(backend_port), '--workers', '2', '--threads', '2', '--log-level', 'warning', 'qa_factory:create_app()']]
        caddy = (ROOT / 'deployment/private-site/www-recipe.caddy').read_text().replace('www.csc.ua {', f'http://www.csc.ua:{proxy_port} {{\n    bind 127.0.0.1').replace('127.0.0.1:8138', '127.0.0.1:' + str(backend_port))
        config = temporary / 'Caddyfile'
        config.write_text('{\n    admin off\n    auto_https off\n}\n' + caddy)
        commands.append(['caddy', 'run', '--config', str(config), '--adapter', 'caddyfile'])
        processes = []
        try:
            for index, command in enumerate(commands):
                child_env = dict(env)
                child_env.update({'XDG_CONFIG_HOME': str(temporary / 'config'), 'XDG_DATA_HOME': str(temporary / 'data')})
                with (temporary / f'process-{index}.log').open('wb') as log:
                    processes.append(subprocess.Popen(command, env=child_env, stdout=log, stderr=log))
            base = 'http://127.0.0.1:' + str(proxy_port)
            headers = {'Host': 'www.csc.ua'}
            for attempt in range(100):
                try:
                    if http(base + '/recipe/', headers=headers)[0] == 200:
                        break
                except OSError:
                    pass
                time.sleep(.1)
            else:
                raise AssertionError('Disposable proxy did not start')
            cases = json.loads(args.cases.read_text())['testCases']
            for case in cases:
                code, response_headers, body = http(base + case['path'], headers=headers)
                if not case['matches']:
                    assert code == 308 and response_headers.get('location') == 'https://csc-ua.tech' + case['path'], (case['path'],code,response_headers.get('location'))
                elif case['path'] == '/recipe':
                    assert code == 308 and response_headers['location'] == '/recipe/'
                elif case['path'] == '/recipe/':
                    assert code == 200 and 'Безкоштовний доступ'.encode() in body
                else:
                    assert code == 401
            for asset in ('data/recipes.json', 'assets/DejaVuSans.ttf', 'index.html', 'app.js'):
                assert http(base + '/recipe/' + asset, headers=headers)[0] == 401
            spoofed = {**headers, 'X-Authenticated-User': 'owner', 'Authorization': 'Basic fixture', 'Cookie': '__Secure-recipe_session=fixture'}
            assert http(base + '/recipe/data/recipes.json', headers=spoofed)[0] == 401
            login_headers = {**headers, 'Origin': 'https://www.csc.ua', 'Content-Type': 'application/json', 'X-Recipe-Client-IP': 'spoofed-client'}
            body = json.dumps({'email': 'reader@example.com'}).encode()
            code, _, response = http(base + '/recipe/_auth/request-code', body, login_headers)
            assert code == 202
            challenge = json.loads(response)['challenge_id']
            delivered = json.loads((temporary / 'outbox.json').read_text())['code']
            body = json.dumps({'challenge_id': challenge, 'code': delivered}).encode()
            code, response_headers, _ = http(base + '/recipe/_auth/verify-code', body, login_headers)
            assert code == 200
            with store.connect(database) as db:
                ip = db.execute('SELECT client_hash FROM attempts').fetchone()[0]
                assert ip == store.token_hash('127.0.0.1'), 'Caddy must overwrite client-supplied IP header'
            cookie = SimpleCookie()
            cookie.load(response_headers['set-cookie'])
            raw = cookie['__Secure-recipe_session'].value
            authenticated = {**headers, 'Cookie': '__Secure-recipe_session=' + raw}
            code, _, body = http(base + '/recipe/data/recipes.json', headers=authenticated)
            assert code == 200
            catalog = json.loads(body)
            assert len(catalog['recipes']) == 940
            photo = next(r['image'] for r in catalog['recipes'] if r['image']).removeprefix('./')
            assert http(base + '/recipe/' + photo, headers=headers)[0] == 401
            assert http(base + '/recipe/' + photo, headers=authenticated)[0] == 200
            assert http(base + '/_internal/health', headers=headers)[0] == 308
            logout_headers = {**authenticated, 'Origin': 'https://www.csc.ua', 'Content-Type': 'application/json'}
            assert http(base + '/recipe/_auth/logout', b'{}', logout_headers)[0] == 200
            assert http(base + '/recipe/data/recipes.json', headers=authenticated)[0] == 401
            result = {'passed': True, 'real_caddy_and_gunicorn': True, 'path_boundary_cases': len(cases),
                      'anonymous_json_images_assets_denied': True, 'spoofed_identity_denied': True,
                      'client_ip_header_overwritten': True, 'authenticated_recipes': 940, 'logout_revokes_cookie': True,
                      'production_caddy_not_changed': True}
            args.evidence.write_text(json.dumps(result, indent=2))
            print(json.dumps(result))
        finally:
            for process in processes:
                process.terminate()
            for process in processes:
                try:
                    process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


if __name__ == '__main__':
    main()
