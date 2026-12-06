"""Isolated account/session store using the reviewed IMS security primitives."""
import os
from pathlib import Path
import re
import sqlite3
import time
import uuid
from contextlib import contextmanager

from .security import DUMMY_HASH, hash_password, new_session_token, token_hash, verify_password

IDLE_SECONDS = 1800
MAX_SECONDS = 8 * 3600
LOCK_SECONDS = 900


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
        db.executescript('''
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS users(
          id TEXT PRIMARY KEY, username TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL,
          active INTEGER NOT NULL DEFAULT 1, failures INTEGER NOT NULL DEFAULT 0,
          locked_until REAL NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS sessions(
          token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id),
          created_at REAL NOT NULL, last_seen REAL NOT NULL, expires REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS attempts(
          client_hash TEXT NOT NULL, bucket INTEGER NOT NULL, count INTEGER NOT NULL,
          PRIMARY KEY(client_hash,bucket));
        ''')
    os.chmod(filename, 0o600)


def set_user(filename, username, password):
    username = username.strip().casefold()
    if not re.fullmatch(r'[a-z0-9][a-z0-9_.-]{2,63}', username):
        raise ValueError('Логін: 3–64 латинські літери, цифри, крапка, дефіс або _')
    encoded = hash_password(password)
    with connect(filename) as db:
        db.execute('BEGIN IMMEDIATE')
        existing = db.execute('SELECT id FROM users WHERE username=?', (username,)).fetchone()
        if existing:
            db.execute('UPDATE users SET password_hash=?,active=1,failures=0,locked_until=0 WHERE id=?', (encoded, existing['id']))
            db.execute('DELETE FROM sessions WHERE user_id=?', (existing['id'],))
        else:
            db.execute('INSERT INTO users(id,username,password_hash) VALUES(?,?,?)', (str(uuid.uuid4()), username, encoded))


def disable_user(filename, username):
    with connect(filename) as db:
        row = db.execute('SELECT id FROM users WHERE username=?', (username.casefold(),)).fetchone()
        if not row:
            raise ValueError('Обліковий запис не знайдено')
        db.execute('UPDATE users SET active=0 WHERE id=?', (row['id'],))
        db.execute('DELETE FROM sessions WHERE user_id=?', (row['id'],))


def login(filename, username, password, client, now=None):
    now = time.time() if now is None else now
    client_hash, bucket = token_hash(client), int(now // 60)
    with connect(filename) as db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('DELETE FROM attempts WHERE bucket<?', (bucket - 20,))
        db.execute('INSERT INTO attempts VALUES(?,?,1) ON CONFLICT(client_hash,bucket) DO UPDATE SET count=count+1', (client_hash, bucket))
        count = db.execute('SELECT count FROM attempts WHERE client_hash=? AND bucket=?', (client_hash, bucket)).fetchone()['count']
        if count > 20:
            return None
        user = db.execute('SELECT * FROM users WHERE username=?', (username.casefold(),)).fetchone()
        valid = verify_password(user['password_hash'] if user else DUMMY_HASH, password)
        if not user or not user['active'] or now < user['locked_until'] or not valid:
            if user and user['active'] and now >= user['locked_until']:
                failures = user['failures'] + 1
                db.execute('UPDATE users SET failures=?,locked_until=? WHERE id=?', (failures, now + LOCK_SECONDS if failures >= 5 else 0, user['id']))
            return None
        token = new_session_token()
        db.execute('UPDATE users SET failures=0,locked_until=0 WHERE id=?', (user['id'],))
        db.execute('INSERT INTO sessions VALUES(?,?,?,?,?)', (token_hash(token), user['id'], now, now, now + MAX_SECONDS))
        return token


def resolve(filename, token, now=None):
    if not token or len(token) > 256:
        return None
    now = time.time() if now is None else now
    with connect(filename) as db:
        row = db.execute('''SELECT s.*,u.username,u.active FROM sessions s JOIN users u ON u.id=s.user_id
                           WHERE s.token_hash=?''', (token_hash(token),)).fetchone()
        if not row or not row['active']:
            return None
        if now >= row['expires'] or now >= row['last_seen'] + IDLE_SECONDS:
            db.execute('DELETE FROM sessions WHERE token_hash=?', (token_hash(token),))
            return None
        if now - row['last_seen'] >= 60:
            db.execute('UPDATE sessions SET last_seen=? WHERE token_hash=?', (now, token_hash(token)))
        return {'id': row['user_id'], 'username': row['username']}


def logout(filename, token):
    with connect(filename) as db:
        db.execute('DELETE FROM sessions WHERE token_hash=?', (token_hash(token),))
