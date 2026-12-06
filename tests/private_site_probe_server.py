"""Disposable TLS fixture for real-browser login QA, never a production launcher."""
import argparse
import json
from pathlib import Path
import secrets
import ssl
import sys
from wsgiref.simple_server import make_server, WSGIRequestHandler

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
from private_site import store
from private_site.app import create_app

parser = argparse.ArgumentParser()
parser.add_argument('catalog', type=Path)
parser.add_argument('temporary', type=Path)
args = parser.parse_args()
database = args.temporary / 'auth.sqlite3'
store.initialize(database)

def fake_mailer(email, code):
    outbox = args.temporary / 'outbox.json'
    outbox.write_text(json.dumps({'email': email, 'code': code}))
    outbox.chmod(0o600)



class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


server = make_server('127.0.0.1', 0, lambda env, start: [], handler_class=QuietHandler)
origin = 'https://127.0.0.1:' + str(server.server_port)
server.set_app(create_app({'DATABASE': database, 'CATALOG': args.catalog, 'PUBLIC_ORIGIN': origin, 'OTP_KEY': secrets.token_bytes(32), 'MAILER': fake_mailer}))
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain(args.temporary / 'cert.pem', args.temporary / 'key.pem')
server.socket = context.wrap_socket(server.socket, server_side=True)
print(json.dumps({'origin': origin}), flush=True)
server.serve_forever()
