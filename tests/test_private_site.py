import hashlib
import json
from pathlib import Path
import sys

import pytest
pytest.importorskip('flask')
pytest.importorskip('argon2')
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
from private_site import store
from private_site.app import COOKIE, ORIGIN, create_app
from private_site.security import token_hash

PASSWORD = 'Fixture-only-Password-2026'


@pytest.fixture
def setup(tmp_path):
    catalog = tmp_path / 'dist'
    (catalog / 'data').mkdir(parents=True)
    (catalog / 'assets/photos').mkdir(parents=True)
    (catalog / 'index.html').write_text('<html><body>PRIVATE-RECIPE-CATALOG</body></html>')
    (catalog / 'data/recipes.json').write_text('{"private":"recipe-data"}')
    (catalog / 'assets/photos/food.webp').write_bytes(b'private-photo')
    database = tmp_path / 'private/auth.sqlite3'
    store.initialize(database)
    store.set_user(database, 'owner', PASSWORD)
    app = create_app({'DATABASE': database, 'CATALOG': catalog, 'TESTING': True})
    return app, database, catalog


def login(client, password=PASSWORD, **kwargs):
    return client.post('/recipe/_auth/login', json={'username': 'owner', 'password': password}, headers={'Origin': ORIGIN}, base_url=ORIGIN, **kwargs)


def test_anonymous_gets_login_and_no_catalog_or_image(setup):
    app, _, _ = setup
    with app.test_client() as client:
        page = client.get('/recipe/', base_url=ORIGIN)
        assert page.status_code == 200 and 'Приватна колекція' in page.text
        assert 'PRIVATE-RECIPE' not in page.text
        for path in ('data/recipes.json', 'assets/photos/food.webp', 'index.html', 'app.js', 'styles.css'):
            response = client.get('/recipe/' + path, base_url=ORIGIN)
            assert response.status_code == 401
            assert response.headers['Cache-Control'] == 'no-store, private'
            assert b'private-photo' not in response.data and b'recipe-data' not in response.data


def test_login_cookie_access_logout_and_revocation(setup):
    app, database, _ = setup
    with app.test_client() as client:
        response = login(client)
        assert response.status_code == 200
        cookie = response.headers['Set-Cookie']
        assert 'Secure;' in cookie and 'HttpOnly;' in cookie and 'SameSite=Strict' in cookie
        assert 'Path=/recipe/' in cookie and 'Domain=' not in cookie
        raw = client.get_cookie(COOKIE, domain='www.csc.ua', path='/recipe/').value
        with store.connect(database) as db:
            assert db.execute('SELECT token_hash FROM sessions').fetchone()[0] == token_hash(raw)
            assert raw not in database.read_bytes().decode('latin1')
        assert client.get('/recipe/data/recipes.json', base_url=ORIGIN).json['private'] == 'recipe-data'
        assert b'private-photo' == client.get('/recipe/assets/photos/food.webp', base_url=ORIGIN).data
        assert 'account.js' in client.get('/recipe/', base_url=ORIGIN).text
        assert client.post('/recipe/_auth/logout', json={}, headers={'Origin': ORIGIN}, base_url=ORIGIN).status_code == 200
        client.set_cookie(COOKIE, raw, domain='www.csc.ua', path='/recipe/')
        assert client.get('/recipe/data/recipes.json', base_url=ORIGIN).status_code == 401


def test_login_and_logout_reject_cross_origin_and_form_posts(setup):
    app, _, _ = setup
    with app.test_client() as client:
        for origin in (None, 'https://evil.example', 'null'):
            headers = {'Origin': origin} if origin else {}
            assert client.post('/recipe/_auth/login', json={'username': 'owner', 'password': PASSWORD}, headers=headers, base_url=ORIGIN).status_code == 403
        assert client.post('/recipe/_auth/login', data={'username': 'owner', 'password': PASSWORD}, headers={'Origin': ORIGIN}, base_url=ORIGIN).status_code == 403
        assert login(client).status_code == 200
        assert client.post('/recipe/_auth/logout', json={}, headers={'Origin': 'https://evil.example'}, base_url=ORIGIN).status_code == 403
        assert client.get('/recipe/_auth/me', base_url=ORIGIN).status_code == 200


def test_attempt_limit_locks_account_and_unknown_user_does_not_authenticate(setup):
    app, database, _ = setup
    for _ in range(5):
        assert store.login(database, 'owner', 'wrong', 'test-client', now=1000) is None
    assert store.login(database, 'owner', PASSWORD, 'other-client', now=1001) is None
    assert store.login(database, 'missing', PASSWORD, 'other-client', now=1001) is None
    assert store.login(database, 'owner', PASSWORD, 'test-client', now=1000 + store.LOCK_SECONDS + 1)


def test_ip_rate_is_bounded_even_for_random_usernames(setup):
    _, database, _ = setup
    for i in range(21):
        assert store.login(database, 'missing' + str(i), PASSWORD, 'shared-client', now=1000) is None
    assert store.login(database, 'owner', PASSWORD, 'shared-client', now=1000) is None
    assert store.login(database, 'owner', PASSWORD, 'shared-client', now=1061)


def test_idle_and_absolute_expiry_and_disabled_users(setup):
    _, database, _ = setup
    idle = store.login(database, 'owner', PASSWORD, 'a', now=1000)
    assert store.resolve(database, idle, now=1001)
    assert store.resolve(database, idle, now=1000 + store.IDLE_SECONDS) is None
    absolute = store.login(database, 'owner', PASSWORD, 'a', now=1000)
    for t in range(1100, 1000 + store.MAX_SECONDS, 1000):
        assert store.resolve(database, absolute, now=t)
    assert store.resolve(database, absolute, now=1000 + store.MAX_SECONDS) is None
    disabled = store.login(database, 'owner', PASSWORD, 'a', now=50000)
    store.disable_user(database, 'owner')
    assert store.resolve(database, disabled, now=50001) is None
    assert store.login(database, 'owner', PASSWORD, 'a', now=50002) is None


def test_password_reset_revokes_sessions_and_short_password_is_rejected(setup):
    _, database, _ = setup
    token = store.login(database, 'owner', PASSWORD, 'a')
    with pytest.raises(ValueError):
        store.set_user(database, 'owner', 'short')
    store.set_user(database, 'owner', 'Replacement-fixture-Password-2026')
    assert store.resolve(database, token) is None


def test_traversal_untrusted_host_headers_and_unknown_routes(setup):
    app, _, catalog = setup
    (catalog.parent / 'outside.txt').write_text('private-outside')
    with app.test_client() as client:
        assert login(client).status_code == 200
        for path in ('../outside.txt', '%2e%2e/outside.txt', '.env', '_auth/not-public'):
            response = client.get('/recipe/' + path, base_url=ORIGIN)
            assert response.status_code == 404
            assert b'private-outside' not in response.data
        assert client.get('/recipes', base_url=ORIGIN).status_code == 404
        assert client.get('/recipe/', base_url='https://evil.example').status_code == 400
        response = client.get('/recipe/data/recipes.json', base_url=ORIGIN)
        assert response.headers['X-Frame-Options'] == 'DENY'
        assert "frame-ancestors 'none'" in response.headers['Content-Security-Policy']


def test_account_ids_are_independent_and_cannot_be_selected_by_client(setup):
    app, database, _ = setup
    store.set_user(database, 'friend', 'Friend-fixture-Password-2026')
    with app.test_client() as client:
        assert client.get('/recipe/data/recipes.json', headers={'X-Authenticated-User': 'owner', 'Authorization': 'Bearer fake'}, base_url=ORIGIN).status_code == 401
    with store.connect(database) as db:
        accounts = db.execute('SELECT id,username FROM users').fetchall()
        assert len({a['id'] for a in accounts}) == 2
        assert all(a['id'] != a['username'] for a in accounts)


def test_account_backup_preserves_pre_change_auth_state(setup):
    from private_site.manage import backup_database
    _, database, _ = setup
    token = store.login(database, 'owner', PASSWORD, 'a')
    backup = backup_database(database)
    store.disable_user(database, 'owner')
    assert store.resolve(database, token) is None
    assert store.resolve(backup, token)
    assert backup.stat().st_mode & 0o777 == 0o600
