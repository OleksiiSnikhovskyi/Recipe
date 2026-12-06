"""Authenticated static serving: HTML, recipe JSON and photos share one gate."""
import os
from pathlib import Path

from flask import Flask, Response, abort, jsonify, redirect, request, send_file

from . import store

PREFIX = '/recipe'
ORIGIN = 'https://www.csc.ua'
COOKIE = '__Secure-recipe_session'
PUBLIC = Path(__file__).parent / 'public'


def create_app(config=None):
    app = Flask(__name__, static_folder=None)
    app.config.update(
        DATABASE=os.environ.get('RECIPE_AUTH_DATABASE', '/var/lib/recipe-site/auth.sqlite3'),
        CATALOG=os.environ.get('RECIPE_CATALOG', '/opt/recipe-site/current/dist'),
        MAX_CONTENT_LENGTH=4096,
        TRUSTED_HOSTS=['www.csc.ua', '127.0.0.1'],
        PUBLIC_ORIGIN=ORIGIN,
    )
    if config:
        app.config.update(config)
    database = Path(app.config['DATABASE'])
    catalog = Path(app.config['CATALOG']).resolve()
    # Account creation is an explicit local CLI operation, never a web endpoint.
    if not database.is_file() or not (catalog / 'index.html').is_file():
        raise RuntimeError('Private site runtime has not been initialized')

    @app.after_request
    def protect(response):
        response.headers.update({
            'Cache-Control': 'no-store, private',
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'Referrer-Policy': 'no-referrer',
            'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'none'; object-src 'none'; frame-ancestors 'none'; form-action 'self'",
        })
        return response

    @app.before_request
    def boundary():
        if request.path != PREFIX and not request.path.startswith(PREFIX + '/') and request.path != '/_internal/health':
            abort(404)
        if request.method in {'POST', 'PUT', 'PATCH', 'DELETE'}:
            if request.headers.get('Origin') != app.config['PUBLIC_ORIGIN'] or not request.is_json:
                abort(403)

    def user():
        return store.resolve(database, request.cookies.get(COOKIE))

    @app.get('/_internal/health')
    def health():
        return jsonify(ok=True)

    @app.get(PREFIX)
    def slash():
        return redirect(PREFIX + '/', code=308)

    @app.get(PREFIX + '/_auth/<name>')
    def public_asset(name):
        if name not in {'login.js', 'login.css', 'favicon.svg', 'account.js'}:
            abort(404)
        if name == 'account.js' and not user():
            abort(401)
        return send_file(PUBLIC / name, conditional=False)

    @app.post(PREFIX + '/_auth/login')
    def login():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            abort(400)
        username, password = payload.get('username'), payload.get('password')
        if not isinstance(username, str) or not isinstance(password, str) or not 3 <= len(username) <= 64 or not 1 <= len(password) <= 256:
            return jsonify(error='Невірний логін або пароль. Спробуйте пізніше.'), 401
        token = store.login(database, username, password, request.headers.get('X-Recipe-Client-IP', request.remote_addr or 'local'))
        if not token:
            return jsonify(error='Невірний логін або пароль. Спробуйте пізніше.'), 401
        response = jsonify(ok=True)
        response.set_cookie(COOKIE, token, max_age=store.MAX_SECONDS, secure=True, httponly=True, samesite='Strict', path=PREFIX + '/')
        return response

    @app.post(PREFIX + '/_auth/logout')
    def logout():
        token = request.cookies.get(COOKIE)
        if token:
            store.logout(database, token)
        response = jsonify(ok=True)
        response.delete_cookie(COOKIE, secure=True, httponly=True, samesite='Strict', path=PREFIX + '/')
        return response

    @app.get(PREFIX + '/_auth/me')
    def me():
        current = user()
        return (jsonify(current), 200) if current else (jsonify(error='Потрібен вхід'), 401)

    @app.get(PREFIX + '/')
    def index():
        if not user():
            return send_file(PUBLIC / 'login.html', conditional=False)
        body = (catalog / 'index.html').read_text()
        body = body.replace('</body>', '<script src="/recipe/_auth/account.js" defer></script></body>')
        return Response(body, content_type='text/html; charset=utf-8')

    @app.get(PREFIX + '/<path:filename>')
    def asset(filename):
        if not user():
            return jsonify(error='Потрібен вхід'), 401
        target = (catalog / filename).resolve()
        if not target.is_relative_to(catalog) or not target.is_file() or any(p.startswith('.') for p in Path(filename).parts):
            abort(404)
        return send_file(target, conditional=False)

    return app
