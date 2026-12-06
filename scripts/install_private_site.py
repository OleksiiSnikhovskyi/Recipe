#!/usr/bin/env python3
"""Root-only, checksum-bound first deployment of the private /recipe catalogue.

No downloads, Sites bypass tokens, website passwords or public catalogue copies.
Run locally with sudo; SMTP credentials never enter argv, logs or source.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import getpass
import glob
import grp
import hashlib
from http.cookies import SimpleCookie
import json
import os
from pathlib import Path, PurePosixPath
import pwd
import re
import runpy
import shutil
import socket
import stat
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request

ACTIVE = Path('/etc/caddy/Caddyfile')
SNIPPET = Path('/etc/caddy/recipe-site.caddy')
UNIT = Path('/etc/systemd/system/recipe-site.service')
INSTALL = Path('/opt/recipe-site')
STATE = Path('/var/lib/recipe-site')
MANAGER = Path('/usr/local/sbin/recipe-site-user')
SITE = 'https://www.csc.ua'


class InstallError(RuntimeError):
    pass


def digest(value):
    return hashlib.sha256(value).hexdigest()


def safe_members(archive):
    members = archive.getmembers()
    if len(members) > 5000 or sum(m.size for m in members) > 512 * 1024**2:
        raise InstallError('PACKAGE_SIZE_REJECTED')
    for member in members:
        parts = PurePosixPath(member.name).parts
        if not parts or member.name.startswith('/') or '..' in parts or '\\' in member.name or not (member.isfile() or member.isdir()):
            raise InstallError('UNSAFE_ARCHIVE_MEMBER')
    return members


def verify_manifest(directory, manifest):
    files = manifest['files']
    actual = {str(p.relative_to(directory)) for p in directory.rglob('*') if p.is_file() and p != directory / 'package-manifest.json'}
    if set(files) != actual:
        raise InstallError('PACKAGE_FILE_SET_MISMATCH')
    for name, expected in files.items():
        path = directory / name
        if not path.resolve().is_relative_to(directory.resolve()) or digest(path.read_bytes()) != expected:
            raise InstallError('PACKAGE_MEMBER_HASH_MISMATCH')


def config_files(active=ACTIVE):
    """Only resolve literal /etc/caddy file imports; unknown shapes fail closed."""
    found = {}
    def visit(path):
        path = Path(path)
        if path.is_symlink() or not path.resolve().is_relative_to(Path('/etc/caddy')):
            raise InstallError('UNEXPECTED_CADDY_IMPORT')
        if path in found:
            return
        data = path.read_bytes()
        found[path] = data
        for match in re.finditer(r'^\s*import\s+(\S+)', data.decode(), re.M):
            value = match[1].strip('"')
            if not value.startswith('/etc/caddy/'):
                raise InstallError('UNSUPPORTED_CADDY_IMPORT')
            matches = glob.glob(value)
            if not matches:
                raise InstallError('CADDY_IMPORT_MISSING')
            for child in sorted(matches):
                visit(child)
    visit(active)
    return found


def atomic_write(path, data, mode=None):
    previous = path.stat() if path.exists() else None
    mode = mode if mode is not None else stat.S_IMODE(previous.st_mode) if previous else 0o644
    temporary = path.with_name(path.name + '.recipe-new')
    with temporary.open('xb') as output:
        os.fchmod(output.fileno(), mode)
        if previous:
            os.fchown(output.fileno(), previous.st_uid, previous.st_gid)
        output.write(data)
        output.flush()
        os.fsync(output.fileno())
    os.replace(temporary, path)


def http(url, data=None, headers=None):
    request = urllib.request.Request(url, data=data, headers=headers or {})
    # Do not follow redirects: exact codes/targets and authenticated origin matter.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    try:
        with opener.open(request, timeout=20) as response:
            return response.status, {k.lower(): v for k, v in response.headers.items()}, response.read()
    except urllib.error.HTTPError as error:
        return error.code, {k.lower(): v for k, v in error.headers.items()}, error.read()


def public_probes():
    result = {}
    for key, url in [('company', 'https://csc-ua.tech/'), ('apex', 'https://csc.ua/'), ('nextcloud', 'https://nextcloud.csc-ua.tech/status.php')]:
        code, headers, body = http(url)
        if code not in {200, 301, 302, 308}:
            raise InstallError('EXISTING_SERVICE_UNHEALTHY_' + key)
        result[key] = {'status': code, 'location': headers.get('location'), 'sha256': digest(body) if key != 'nextcloud' else None}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--package-sha256', required=True)
    parser.add_argument('--expected-config-sha256', required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if not args.apply or os.geteuid() != 0:
        raise InstallError('ROOT_AND_EXPLICIT_APPLY_REQUIRED')
    os.umask(0o077)
    with Path('/run/lock/recipe-site-install.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        deploy(args)


def deploy(args):
    if digest(args.package.read_bytes()) != args.package_sha256:
        raise InstallError('PACKAGE_HASH_MISMATCH')
    if ACTIVE.is_symlink() or digest(ACTIVE.read_bytes()) != args.expected_config_sha256:
        raise InstallError('CADDY_CONFIG_CHANGED_REVIEW_REQUIRED')
    if any(path.exists() or path.is_symlink() for path in (INSTALL, STATE, SNIPPET, UNIT, MANAGER)):
        raise InstallError('TARGET_EXISTS_RECONCILE_BEFORE_RETRY')
    try:
        pwd.getpwnam('recipe-site')
    except KeyError:
        pass
    else:
        raise InstallError('SERVICE_USER_ALREADY_EXISTS')
    try:
        grp.getgrnam('recipe-site')
    except KeyError:
        pass
    else:
        raise InstallError('SERVICE_GROUP_ALREADY_EXISTS')
    with socket.socket() as probe:
        try:
            probe.bind(('127.0.0.1', 8138))
        except OSError as error:
            raise InstallError('PORT_8138_OCCUPIED') from error
    baseline = config_files()
    if any(re.search(rb'(?m)^\s*www\.csc\.ua\b', value) for value in baseline.values()):
        raise InstallError('WWW_HOST_ALREADY_CONFIGURED')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    backup = Path('/var/backups') / ('recipe-site-' + stamp)
    backup.mkdir(mode=0o700)
    for source, data in baseline.items():
        target = backup / 'caddy' / source.relative_to('/etc/caddy')
        target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        target.write_bytes(data)
        target.chmod(0o600)
    events = []
    def run(argv, env=None, input_data=None):
        process = subprocess.run(argv, env=env, input=input_data, capture_output=True)
        index = len(events)
        (backup / f'command-{index}.log').write_bytes(process.stdout + b'\n' + process.stderr)
        events.append({'program': Path(argv[0]).name, 'returncode': process.returncode})
        if process.returncode:
            raise InstallError('COMMAND_FAILED_' + str(index))
        return process.stdout
    if run(['systemctl', 'is-active', 'caddy']).strip() != b'active':
        raise InstallError('CADDY_NOT_ACTIVE')
    pid = int(run(['systemctl', 'show', 'caddy', '-p', 'MainPID', '--value']).strip())
    # Read only in memory; never print, persist or pass secret values in argv.
    service_env = dict(entry.decode().split('=', 1) for entry in Path(f'/proc/{pid}/environ').read_bytes().split(b'\0') if b'=' in entry)
    names = set(re.findall(rb'\{\$([A-Z_][A-Z0-9_]*)\}', b'\n'.join(baseline.values())))
    if any(name.decode() not in service_env for name in names):
        raise InstallError('RUNNING_CADDY_ENVIRONMENT_INCOMPLETE')
    def adapt(path):
        return json.loads(run(['caddy', 'adapt', '--config', str(path), '--adapter', 'caddyfile'], env=service_env))
    code, _, active_body = http('http://127.0.0.1:2019/config/')
    if code != 200:
        raise InstallError('CADDY_ADMIN_SNAPSHOT_UNAVAILABLE')
    active_config = json.loads(active_body)
    if active_config != adapt(ACTIVE):
        raise InstallError('LIVE_FILE_CONFIG_DRIFT_REVIEW_REQUIRED')
    (backup / 'active-before.json').write_bytes(active_body)
    (backup / 'active-before.json').chmod(0o600)
    before_services = public_probes()

    # Decode an integrity-bound, link-free archive in a fresh root-owned directory.
    staging = backup / 'package'
    staging.mkdir(mode=0o700)
    with tarfile.open(args.package) as archive:
        for member in safe_members(archive):
            target = staging.joinpath(*PurePosixPath(member.name).parts)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True, mode=0o700)
            else:
                target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                with archive.extractfile(member) as source, target.open('xb') as output:
                    shutil.copyfileobj(source, output)
                target.chmod(0o600)
    manifest = json.loads((staging / 'package-manifest.json').read_text())
    verify_manifest(staging, manifest)
    snippet = (staging / 'deployment/www-recipe.caddy').read_bytes()
    candidate = backup / 'Caddyfile.candidate'
    candidate.write_bytes(baseline[ACTIVE] + b'\n' + snippet)
    run(['caddy', 'validate', '--config', str(candidate), '--adapter', 'caddyfile'], env=service_env)
    candidate_config = adapt(candidate)
    smtp_user = input('E-mail наявної скриньки CSC для надсилання кодів: ').strip().casefold()
    smtp_password = getpass.getpass('SMTP-пароль цієї скриньки (тільки локально): ')
    verification_email = input('Ваш e-mail для перевірки доставки та входу: ').strip()
    if not re.fullmatch(r'[A-Za-z0-9_.+-]+@csc\.ua', smtp_user) or not smtp_password or len(smtp_password) > 1024 or not re.fullmatch(r'[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+', verification_email):
        raise InstallError('SMTP_ACCOUNT_INPUT_INVALID_NOT_APPLIED')
    smtp_config = {'connect_host': '127.0.0.1', 'tls_hostname': 'mail.csc.ua', 'port': 465,
                   'username': smtp_user, 'password': smtp_password, 'sender': smtp_user}
    # Verify TLS/AUTH before creating any application account, service or webroot.
    mailer = runpy.run_path(str(staging / 'server/private_site/mailer.py'))
    with mailer['smtp_login'](smtp_config) as smtp_client:
        smtp_client.noop()
    new_main = baseline[ACTIVE] + b'\n# Private Recipe catalogue\nimport /etc/caddy/recipe-site.caddy\n'
    wrote_main = False
    started = False
    try:
        run(['useradd', '--system', '--user-group', '--home-dir', str(STATE), '--shell', '/usr/sbin/nologin', 'recipe-site'])
        account = pwd.getpwnam('recipe-site')
        release = INSTALL / 'releases' / args.package_sha256[:16]
        release.mkdir(parents=True, mode=0o750)
        shutil.copytree(staging, release, dirs_exist_ok=True)
        for folder, dirs, files in os.walk(INSTALL):
            os.chown(folder, 0, account.pw_gid)
            os.chmod(folder, 0o750)
            for name in files:
                target = Path(folder) / name
                os.chown(target, 0, account.pw_gid)
                os.chmod(target, 0o640)
        run(['/usr/bin/python3', '-m', 'venv', str(release / 'venv')])
        python = str(release / 'venv/bin/python')
        run([python, '-m', 'pip', '--isolated', 'install', '--no-index', '--require-hashes', '--find-links', str(release / 'wheels'), '-r', str(release / 'requirements.lock')])
        STATE.mkdir(mode=0o700)
        env = {'PATH': os.defpath, 'PYTHONPATH': str(release / 'server'), 'PYTHONDONTWRITEBYTECODE': '1'}
        payload = json.dumps({'database': str(STATE / 'auth.sqlite3'), 'smtp': smtp_config}).encode()
        run([python, '-m', 'private_site.bootstrap'], env=env, input_data=payload)
        del payload
        for path in [STATE, *STATE.iterdir()]:
            os.chown(path, account.pw_uid, account.pw_gid)
        (INSTALL / 'current').symlink_to(release)
        atomic_write(UNIT, (release / 'deployment/recipe-site.service').read_bytes())
        manager = b'#!/bin/sh\nset -eu\ncd /opt/recipe-site/current/server\nexec /opt/recipe-site/current/venv/bin/python -m private_site.manage "$@"\n'
        atomic_write(MANAGER, manager, 0o755)
        run(['systemd-analyze', 'verify', str(UNIT)])
        run(['systemctl', 'daemon-reload'])
        started = True
        run(['systemctl', 'enable', '--now', 'recipe-site'])
        for attempt in range(20):
            try:
                if http('http://127.0.0.1:8138/_internal/health')[0] == 200:
                    break
            except OSError:
                pass
            time.sleep(1)
        else:
            raise InstallError('PRIVATE_APPLICATION_NOT_READY')
        for endpoint in ('data/recipes.json', 'assets/DejaVuSans.ttf', 'index.html'):
            if http('http://127.0.0.1:8138/recipe/' + endpoint, headers={'Host': 'www.csc.ua'})[0] != 401:
                raise InstallError('LOOPBACK_ANONYMOUS_GATE_FAILED')
        for source, value in baseline.items():
            if source.read_bytes() != value:
                raise InstallError('CONCURRENT_CADDY_EDIT')
        atomic_write(SNIPPET, snippet)
        atomic_write(ACTIVE, new_main)
        wrote_main = True
        run(['caddy', 'validate', '--config', str(ACTIVE), '--adapter', 'caddyfile'], env=service_env)
        if adapt(ACTIVE) != candidate_config:
            raise InstallError('INSTALLED_CONFIG_DIFFERS_FROM_REVIEWED_CANDIDATE')
        run(['caddy', 'reload', '--config', str(ACTIVE), '--adapter', 'caddyfile'], env=service_env)
        # The first trusted TLS certificate can require ACME validation time.
        for attempt in range(60):
            try:
                code, _, body = http(SITE + '/recipe/')
                if code == 200 and 'Безкоштовний доступ'.encode() in body:
                    break
            except OSError:
                pass
            time.sleep(2)
        else:
            raise InstallError('WWW_TLS_LOGIN_NOT_READY')
        for endpoint in ('data/recipes.json', 'assets/DejaVuSans.ttf', 'index.html'):
            if http(SITE + '/recipe/' + endpoint)[0] != 401:
                raise InstallError('ANONYMOUS_CATALOG_GATE_FAILED')
        request_body = json.dumps({'email': verification_email}).encode()
        code, _, request_response = http(SITE + '/recipe/_auth/request-code', request_body, {'Origin': SITE, 'Content-Type': 'application/json'})
        if code != 202:
            raise InstallError('CODE_EMAIL_DELIVERY_REQUEST_FAILED')
        challenge = json.loads(request_response)['challenge_id']
        for attempt in range(3):
            email_code = getpass.getpass('Код із листа для перевірки входу: ').strip()
            request_body = json.dumps({'challenge_id': challenge, 'code': email_code}).encode()
            code, headers, _ = http(SITE + '/recipe/_auth/verify-code', request_body, {'Origin': SITE, 'Content-Type': 'application/json'})
            if code == 200:
                break
            print('Код не прийнято. Перевірте останній лист.', flush=True)
        else:
            raise InstallError('EMAIL_CODE_LOGIN_PROBE_FAILED')
        cookie = SimpleCookie()
        cookie.load(headers['set-cookie'])
        token = cookie['__Secure-recipe_session'].value
        private_headers = {'Cookie': '__Secure-recipe_session=' + token}
        code, _, body = http(SITE + '/recipe/data/recipes.json', headers=private_headers)
        if code != 200 or len(json.loads(body)['recipes']) != manifest['recipes']:
            raise InstallError('AUTHENTICATED_CATALOG_PROBE_FAILED')
        private_headers.update({'Origin': SITE, 'Content-Type': 'application/json'})
        if http(SITE + '/recipe/_auth/logout', b'{}', private_headers)[0] != 200 or http(SITE + '/recipe/data/recipes.json', headers=private_headers)[0] != 401:
            raise InstallError('LOGOUT_REVOCATION_PROBE_FAILED')
        if before_services != public_probes():
            raise InstallError('EXISTING_SERVICE_REGRESSION')
        for source, value in baseline.items():
            if source != ACTIVE and source.read_bytes() != value:
                raise InstallError('UNRELATED_IMPORT_CHANGED')
        result = {'status': 'DEPLOYED', 'url': SITE + '/recipe/', 'recipes': manifest['recipes'], 'smtp_password_or_email_code_logged': False,
                  'package_sha256': args.package_sha256, 'caddy_before_sha256': args.expected_config_sha256,
                  'caddy_after_sha256': digest(new_main), 'trusted_tls': True, 'anonymous_denied': True,
                  'email_code_delivery_login_logout_verified': True, 'existing_services_unchanged': True, 'commands': events}
        (backup / 'result.json').write_text(json.dumps(result, indent=2))
        print('Готово: https://www.csc.ua/recipe/ — вхід за e-mail-кодом перевірено.')
        print('Резервна копія та журнал: ' + str(backup))
    except BaseException:
        # Never overwrite a concurrent operator's file, imports or active API config.
        safe_rollback = not wrote_main
        rollback_failed = False
        if wrote_main:
            try:
                current_code, _, current_body = http('http://127.0.0.1:2019/config/')
                safe_rollback = ACTIVE.read_bytes() == new_main and all(
                    source.read_bytes() == data for source, data in baseline.items() if source != ACTIVE
                ) and current_code == 200 and json.loads(current_body) in (candidate_config, active_config)
            except (OSError, ValueError):
                safe_rollback = False
        if safe_rollback:
            try:
                if wrote_main:
                    atomic_write(ACTIVE, baseline[ACTIVE])
                    run(['caddy', 'reload', '--config', str(backup / 'active-before.json')], env=service_env)
                if SNIPPET.exists() and SNIPPET.read_bytes() == snippet:
                    SNIPPET.unlink()
                if started:
                    run(['systemctl', 'disable', '--now', 'recipe-site'])
            except (InstallError, OSError):
                rollback_failed = True
        result = {'status': 'FAILED_OR_ROLLED_BACK' if safe_rollback and not rollback_failed else 'MANUAL_RECONCILIATION_REQUIRED',
                  'automatic_rollback_safe': safe_rollback, 'rollback_failed': rollback_failed, 'commands': events}
        (backup / 'result.json').write_text(json.dumps(result, indent=2))
        print('Встановлення не завершено. Перевірте журнал: ' + str(backup), file=sys.stderr)
        raise


if __name__ == '__main__':
    try:
        main()
    except (InstallError, OSError, ValueError) as error:
        print('Не застосовано: ' + (str(error) if isinstance(error, InstallError) else type(error).__name__), file=sys.stderr)
        raise SystemExit(1)
