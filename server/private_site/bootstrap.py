"""Installer-only private pipe; no login passwords or pre-created user accounts."""
import json
import os
from pathlib import Path
import secrets
import sys
from . import store
from .mailer import smtp_login

os.umask(0o077)
payload = json.load(sys.stdin)
database = Path(payload['database'])
config = payload['smtp']
# Prove authenticated TLS SMTP before persisting a new runtime or enabling a host.
with smtp_login(config) as client:
    client.noop()
store.initialize(database)
(database.parent / 'otp-secret.bin').write_bytes(secrets.token_bytes(32))
(database.parent / 'smtp.json').write_text(json.dumps(config))
(database.parent / 'otp-secret.bin').chmod(0o600)
(database.parent / 'smtp.json').chmod(0o600)
