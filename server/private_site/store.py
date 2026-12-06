"""Open verified-email registration; one-time codes and opaque sessions only."""
from contextlib import contextmanager
import hashlib
import hmac
from pathlib import Path
import secrets
import sqlite3
import time
import uuid
from email_validator import validate_email
from .session_security import new_session_token, token_hash

IDLE_SECONDS = 1800
MAX_SECONDS = 8 * 3600
CODE_SECONDS = 600


def email_address(value):
    if not isinstance(value, str) or len(value) > 320:
        raise ValueError('Invalid email')
    return validate_email(value.strip(), check_deliverability=False, allow_smtputf8=False).ascii_email.casefold()


@contextmanager
def connect(filename):
    db = sqlite3.connect(filename, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def initialize(filename):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with connect(filename) as db:
        columns = {r[1] for r in db.execute('PRAGMA table_info(users)')}
        if columns and 'email' not in columns:
            raise RuntimeError('Old password store requires explicit migration')
        db.executescript('''
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT NOT NULL UNIQUE,active INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id),created_at REAL NOT NULL,last_seen REAL NOT NULL,expires REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS challenges(id TEXT PRIMARY KEY,email TEXT NOT NULL,code_hash TEXT NOT NULL,created_at REAL NOT NULL,expires REAL NOT NULL,remaining INTEGER NOT NULL,delivered INTEGER NOT NULL DEFAULT 0,consumed INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS attempts(client_hash TEXT NOT NULL,bucket INTEGER NOT NULL,kind TEXT NOT NULL,count INTEGER NOT NULL,PRIMARY KEY(client_hash,bucket,kind));
        ''')
    path.chmod(0o600)


def code_hash(key, challenge, email, code):
    return hmac.new(key, (challenge + '\0' + email + '\0' + code).encode(), hashlib.sha256).hexdigest()


def allowance(db, client, kind, maximum, now):
    bucket = int(now // 3600)
    client_hash = token_hash(client)
    db.execute('DELETE FROM attempts WHERE bucket<?', (bucket - 2,))
    db.execute('INSERT INTO attempts VALUES(?,?,?,1) ON CONFLICT(client_hash,bucket,kind) DO UPDATE SET count=count+1', (client_hash, bucket, kind))
    return db.execute('SELECT count FROM attempts WHERE client_hash=? AND bucket=? AND kind=?', (client_hash, bucket, kind)).fetchone()['count'] <= maximum


def issue(filename, email, client, key, now=None):
    now = time.time() if now is None else now
    email = email_address(email)
    challenge, code = secrets.token_urlsafe(32), str(secrets.randbelow(1000000)).zfill(6)
    with connect(filename) as db:
        db.execute('BEGIN IMMEDIATE')
        if not allowance(db, client, 'issue', 20, now) or not allowance(db, 'GLOBAL', 'issue', 500, now):
            return None
        recent = db.execute('SELECT COUNT(*) FROM challenges WHERE email=? AND created_at>?', (email, now - 3600)).fetchone()[0]
        last = db.execute('SELECT created_at FROM challenges WHERE email=? ORDER BY created_at DESC LIMIT 1', (email,)).fetchone()
        if recent >= 5 or last and now - last['created_at'] < 60:
            return None
        db.execute('UPDATE challenges SET consumed=1 WHERE email=?', (email,))
        db.execute('DELETE FROM challenges WHERE expires<?', (now - 86400,))
        db.execute('INSERT INTO challenges(id,email,code_hash,created_at,expires,remaining) VALUES(?,?,?,?,?,5)', (challenge, email, code_hash(key, challenge, email, code), now, now + CODE_SECONDS))
        return {'id': challenge, 'email': email, 'code': code}


def delivered(filename, challenge, success):
    with connect(filename) as db:
        db.execute('UPDATE challenges SET delivered=?,consumed=CASE WHEN ? THEN consumed ELSE 1 END WHERE id=?', (int(success), int(success), challenge))


def verify(filename, challenge, code, client, key, now=None):
    now = time.time() if now is None else now
    with connect(filename) as db:
        db.execute('BEGIN IMMEDIATE')
        if not allowance(db, client, 'verify', 60, now):
            return None
        row = db.execute('SELECT * FROM challenges WHERE id=?', (challenge,)).fetchone()
        if not row or row['consumed'] or not row['delivered'] or now >= row['expires'] or row['remaining'] <= 0:
            return None
        correct = hmac.compare_digest(row['code_hash'], code_hash(key, challenge, row['email'], code))
        db.execute('UPDATE challenges SET remaining=remaining-1,consumed=? WHERE id=?', (int(correct or row['remaining'] == 1), challenge))
        if not correct:
            return None
        user = db.execute('SELECT * FROM users WHERE email=?', (row['email'],)).fetchone()
        if user and not user['active']:
            return None
        user_id = user['id'] if user else str(uuid.uuid4())
        if not user:
            db.execute('INSERT INTO users(id,email) VALUES(?,?)', (user_id, row['email']))
        token = new_session_token()
        db.execute('INSERT INTO sessions VALUES(?,?,?,?,?)', (token_hash(token), user_id, now, now, now + MAX_SECONDS))
        return token


def resolve(filename, token, now=None):
    if not token or len(token) > 256:
        return None
    now = time.time() if now is None else now
    with connect(filename) as db:
        row = db.execute('SELECT s.*,u.email,u.active FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=?', (token_hash(token),)).fetchone()
        if not row or not row['active']:
            return None
        if now >= row['expires'] or now >= row['last_seen'] + IDLE_SECONDS:
            db.execute('DELETE FROM sessions WHERE token_hash=?', (token_hash(token),))
            return None
        if now - row['last_seen'] >= 60:
            db.execute('UPDATE sessions SET last_seen=? WHERE token_hash=?', (now, token_hash(token)))
        return {'id': row['user_id'], 'email': row['email']}


def logout(filename, token):
    with connect(filename) as db:
        db.execute('DELETE FROM sessions WHERE token_hash=?', (token_hash(token),))


def disable_user(filename, email):
    email = email_address(email)
    with connect(filename) as db:
        user = db.execute('SELECT id FROM users WHERE email=?', (email,)).fetchone()
        if not user:
            raise ValueError('Обліковий запис не знайдено')
        db.execute('UPDATE users SET active=0 WHERE id=?', (user['id'],))
        db.execute('DELETE FROM sessions WHERE user_id=?', (user['id'],))
