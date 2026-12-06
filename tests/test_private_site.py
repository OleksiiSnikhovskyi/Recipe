import hashlib
from pathlib import Path
import secrets
import sys
import pytest
pytest.importorskip('flask')
pytest.importorskip('email_validator')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'server'))
from private_site import store
from private_site.app import COOKIE,ORIGIN,create_app
from private_site.session_security import token_hash


@pytest.fixture
def setup(tmp_path):
    catalog=tmp_path/'dist';(catalog/'data').mkdir(parents=True);(catalog/'assets/photos').mkdir(parents=True)
    (catalog/'index.html').write_text('<html><body>PRIVATE-RECIPE-CATALOG</body></html>')
    (catalog/'data/recipes.json').write_text('{"private":"recipe-data"}')
    (catalog/'assets/photos/food.webp').write_bytes(b'private-photo')
    database=tmp_path/'private/auth.sqlite3';store.initialize(database)
    key=secrets.token_bytes(32);messages=[]
    app=create_app({'DATABASE':database,'CATALOG':catalog,'TESTING':True,'OTP_KEY':key,'MAILER':lambda email,code:messages.append({'email':email,'code':code})})
    return app,database,catalog,messages,key


def request_code(client,email='reader@example.com',origin=ORIGIN):
    return client.post('/recipe/_auth/request-code',json={'email':email},headers={'Origin':origin},base_url=ORIGIN)


def confirm(client,challenge,code):
    return client.post('/recipe/_auth/verify-code',json={'challenge_id':challenge,'code':code},headers={'Origin':ORIGIN},base_url=ORIGIN)


def login(client,messages,email='reader@example.com'):
    response=request_code(client,email);assert response.status_code==202
    return confirm(client,response.json['challenge_id'],messages[-1]['code'])


def test_anonymous_has_email_form_not_password_and_no_private_bytes(setup):
    app,*_=setup
    with app.test_client()as client:
        page=client.get('/recipe/',base_url=ORIGIN)
        assert page.status_code==200 and 'Безкоштовний доступ'in page.text
        assert 'type="email"'in page.text and 'type="password"'not in page.text
        assert 'PRIVATE-RECIPE'not in page.text
        for path in ('data/recipes.json','assets/photos/food.webp','index.html','app.js','styles.css'):
            response=client.get('/recipe/'+path,base_url=ORIGIN);assert response.status_code==401
            assert response.headers['Cache-Control']=='no-store, private'
        assert client.post('/recipe/_auth/login',json={'username':'old','password':'old'},headers={'Origin':ORIGIN},base_url=ORIGIN).status_code==405


def test_public_registration_creates_account_only_after_correct_code(setup):
    app,database,_,messages,_=setup
    with app.test_client()as client:
        response=request_code(client,'New.Reader@example.com');assert response.status_code==202
        assert 'code'not in response.json and 'email'not in response.json
        assert messages[-1]['email']=='new.reader@example.com'
        with store.connect(database)as db:assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0]==0
        assert confirm(client,response.json['challenge_id'],messages[-1]['code']).status_code==200
        assert client.get('/recipe/data/recipes.json',base_url=ORIGIN).status_code==200
        with store.connect(database)as db:
            row=db.execute('SELECT id,email FROM users').fetchone();assert row['id']!=row['email']


def test_cookie_and_logout_replay(setup):
    app,database,_,messages,_=setup
    with app.test_client()as client:
        response=login(client,messages);assert response.status_code==200
        cookie=response.headers['Set-Cookie'];assert all(v in cookie for v in ('Secure;','HttpOnly;','SameSite=Strict','Path=/recipe/'))and'Domain='not in cookie
        raw=client.get_cookie(COOKIE,domain='www.csc.ua',path='/recipe/').value
        with store.connect(database)as db:assert db.execute('SELECT token_hash FROM sessions').fetchone()[0]==token_hash(raw)
        assert client.post('/recipe/_auth/logout',json={},headers={'Origin':ORIGIN},base_url=ORIGIN).status_code==200
        client.set_cookie(COOKIE,raw,domain='www.csc.ua',path='/recipe/')
        assert client.get('/recipe/data/recipes.json',base_url=ORIGIN).status_code==401


def test_same_origin_json_required_for_code_and_confirmation(setup):
    app,*_=setup
    with app.test_client()as client:
        for path in ('request-code','verify-code','logout'):
            for origin in ('https://evil.example','null'):
                assert client.post('/recipe/_auth/'+path,json={},headers={'Origin':origin},base_url=ORIGIN).status_code==403
            assert client.post('/recipe/_auth/'+path,data={'email':'reader@example.com'},headers={'Origin':ORIGIN},base_url=ORIGIN).status_code==403


def test_invalid_addresses_and_mail_header_injection_are_rejected(setup):
    app,_,_,messages,_=setup
    with app.test_client()as client:
        for email in ('not-email','reader@localhost','reader@example.com\r\nBcc:other@example.org','Display <reader@example.com>',None,123):
            assert request_code(client,email).status_code==422
        assert messages==[]


def issue(database,key,email='reader@example.com',now=1000,client='a'):
    row=store.issue(database,email,client,key,now=now);assert row
    store.delivered(database,row['id'],True);return row


def test_code_is_hmac_bound_to_challenge_and_not_stored_in_plaintext(setup):
    _,database,_,_,key=setup;row=issue(database,key)
    with store.connect(database)as db:
        stored=db.execute('SELECT * FROM challenges').fetchone()
        assert stored['code_hash']==store.code_hash(key,row['id'],row['email'],row['code'])
        assert stored['code_hash']!=row['code']
        assert 'code'not in stored.keys()
    assert store.verify(database,row['id'],row['code'],'a',secrets.token_bytes(32),now=1001)is None


def test_wrong_attempt_limit_expiry_one_time_and_delivery_gate(setup):
    _,database,_,_,key=setup;row=issue(database,key)
    wrong='000000'if row['code']!='000000'else'111111'
    for _ in range(5):assert store.verify(database,row['id'],wrong,'a',key,now=1001)is None
    assert store.verify(database,row['id'],row['code'],'a',key,now=1002)is None
    expired=issue(database,key,'expiry@example.com')
    assert store.verify(database,expired['id'],expired['code'],'a',key,now=1600)is None
    fresh=issue(database,key,'once@example.com');assert store.verify(database,fresh['id'],fresh['code'],'a',key,now=1001)
    assert store.verify(database,fresh['id'],fresh['code'],'a',key,now=1001)is None
    not_sent=store.issue(database,'unsent@example.com','a',key,now=1000)
    assert store.verify(database,not_sent['id'],not_sent['code'],'a',key,now=1001)is None


def test_resend_revokes_old_code_and_late_delivery_never_revives_it(setup):
    _,database,_,_,key=setup;old=issue(database,key)
    assert store.issue(database,old['email'],'a',key,now=1059)is None
    new=issue(database,key,now=1061)
    store.delivered(database,old['id'],True)
    assert store.verify(database,old['id'],old['code'],'a',key,now=1062)is None
    assert store.verify(database,new['id'],new['code'],'a',key,now=1062)


def test_delivery_failure_returns_503_and_cannot_issue_session(setup):
    app,database,catalog,messages,key=setup
    def broken(email,code):messages.append({'email':email,'code':code});raise OSError('fixture transport failure')
    app=create_app({'DATABASE':database,'CATALOG':catalog,'OTP_KEY':key,'MAILER':broken,'TESTING':True})
    with app.test_client()as client:
        response=request_code(client);assert response.status_code==503
        with store.connect(database)as db:
            row=db.execute('SELECT id,consumed FROM challenges').fetchone();assert row['consumed']==1
        assert confirm(client,row['id'],messages[-1]['code']).status_code==401


def test_request_limits_by_ip_and_email_and_unknown_id_verification(setup):
    _,database,_,_,key=setup
    for i in range(20):assert store.issue(database,f'user{i}@example.com','one-ip',key,now=1000)
    assert store.issue(database,'last@example.com','one-ip',key,now=1000)is None
    for i in range(5):assert store.issue(database,'limited@example.com','other-ip',key,now=1000+i*61)
    assert store.issue(database,'limited@example.com','other-ip',key,now=1400)is None
    for _ in range(60):assert store.verify(database,'missing','000000','verify-ip',key,now=1000)is None
    real=issue(database,key,'real@example.com');assert store.verify(database,real['id'],real['code'],'verify-ip',key,now=1001)is None


def test_idle_absolute_expiry_blocked_account_and_backup(setup):
    from private_site.manage import backup_database
    _,database,_,_,key=setup
    row=issue(database,key);token=store.verify(database,row['id'],row['code'],'a',key,now=1001)
    assert store.resolve(database,token,now=1002)
    assert store.resolve(database,token,now=1001+store.IDLE_SECONDS)is None
    row=issue(database,key,'max@example.com');token=store.verify(database,row['id'],row['code'],'a',key,now=1001)
    for t in range(1100,1001+store.MAX_SECONDS,1000):assert store.resolve(database,token,now=t)
    assert store.resolve(database,token,now=1001+store.MAX_SECONDS)is None
    row=issue(database,key,'blocked@example.com',now=50000);token=store.verify(database,row['id'],row['code'],'a',key,now=50001)
    backup=backup_database(database);store.disable_user(database,row['email'])
    assert store.resolve(database,token,now=50002)is None
    assert store.resolve(backup,token,now=50002)
    again=issue(database,key,'blocked@example.com',now=50100)
    assert store.verify(database,again['id'],again['code'],'a',key,now=50101)is None


def test_private_path_escape_headers_and_spoofed_identity(setup):
    app,_,catalog,messages,_=setup;(catalog.parent/'outside.txt').write_text('outside')
    with app.test_client()as client:
        assert client.get('/recipe/data/recipes.json',headers={'X-Authenticated-User':'owner','Authorization':'Bearer fake'},base_url=ORIGIN).status_code==401
        assert login(client,messages).status_code==200
        for path in ('../outside.txt','%2e%2e/outside.txt','.env','_auth/not-public'):
            assert client.get('/recipe/'+path,base_url=ORIGIN).status_code==404
        assert client.get('/recipe/',base_url='https://evil.example').status_code==400
        response=client.get('/recipe/data/recipes.json',base_url=ORIGIN)
        assert response.headers['X-Frame-Options']=='DENY'
        assert "frame-ancestors 'none'"in response.headers['Content-Security-Policy']
