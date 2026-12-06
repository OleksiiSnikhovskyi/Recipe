"""Installer-only pipe: account password never enters argv, files or logs."""
import json
import os
import sys

from . import store

os.umask(0o077)
payload = json.load(sys.stdin)
store.initialize(payload['database'])
store.set_user(payload['database'], payload['username'], payload['password'])
