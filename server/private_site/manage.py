"""Local account administration. Passwords are read only from the terminal."""
import argparse
import getpass
import os
import pwd
import sqlite3
from datetime import datetime, timezone
import uuid
from pathlib import Path

from . import store


def backup_database(database):
    backups = database.parent / 'backups'
    backups.mkdir(exist_ok=True, mode=0o700)
    backup = backups / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-') + uuid.uuid4().hex[:8] + '.sqlite3')
    target = sqlite3.connect(backup)
    try:
        with store.connect(database) as source:
            source.backup(target)
    finally:
        target.close()
    backup.chmod(0o600)
    return backup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['set-user', 'disable-user'])
    parser.add_argument('username')
    parser.add_argument('--database', type=Path, default=Path(os.environ.get('RECIPE_AUTH_DATABASE', '/var/lib/recipe-site/auth.sqlite3')))
    args = parser.parse_args()
    os.umask(0o077)
    password = None
    if args.operation == 'set-user':
        password = getpass.getpass('Новий пароль (щонайменше 12 символів): ')
        if password != getpass.getpass('Повторіть пароль: '):
            raise SystemExit('Паролі не збігаються; змін не зроблено.')
    if os.geteuid() == 0:
        account = pwd.getpwnam('recipe-site')
        os.setgroups([])
        os.setgid(account.pw_gid)
        os.setuid(account.pw_uid)
    # Consistent SQLite backup before changing a production account or sessions.
    backup_database(args.database)
    if args.operation == 'disable-user':
        store.disable_user(args.database, args.username)
        print('Доступ облікового запису й усі його сесії вимкнено.')
        return
    store.set_user(args.database, args.username, password)
    print('Обліковий запис готовий; старі сесії відкликано.')


if __name__ == '__main__':
    main()
