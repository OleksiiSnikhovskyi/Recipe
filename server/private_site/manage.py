"""Local access revocation; no website passwords or account creation."""
import argparse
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
    parser.add_argument('operation', choices=['disable-user'])
    parser.add_argument('email')
    parser.add_argument('--database', type=Path, default=Path(os.environ.get('RECIPE_AUTH_DATABASE', '/var/lib/recipe-site/auth.sqlite3')))
    args = parser.parse_args()
    os.umask(0o077)
    if os.geteuid() == 0:
        account = pwd.getpwnam('recipe-site')
        os.setgroups([])
        os.setgid(account.pw_gid)
        os.setuid(account.pw_uid)
    # Consistent SQLite backup before changing a production account or sessions.
    backup_database(args.database)
    if args.operation == 'disable-user':
        store.disable_user(args.database, args.email)
        print('Доступ облікового запису й усі його сесії вимкнено.')
        return


if __name__ == '__main__':
    main()
