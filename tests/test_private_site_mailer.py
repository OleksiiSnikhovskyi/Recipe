"""Actual SMTP/TLS exchange against a disposable local server; no external mail."""
import base64
from email import policy
from email.parser import BytesParser
from pathlib import Path
import socket
import ssl
import subprocess
import sys
import threading

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
from private_site.mailer import send_code


def test_authenticated_tls_mail_and_peer_validation(tmp_path):
    cert, key = tmp_path / 'cert.pem', tmp_path / 'key.pem'
    subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                    '-subj', '/CN=localhost', '-addext', 'subjectAltName=DNS:localhost',
                    '-keyout', str(key), '-out', str(cert)], check=True, capture_output=True)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert, key)
    peers, captured, failures = [], [], []
    context.set_servername_callback(lambda sock, name, ctx: peers.append(name))
    listener = socket.socket()
    listener.bind(('127.0.0.1', 0))
    listener.listen()
    listener.settimeout(10)
    config = dict(connect_host='127.0.0.1', tls_hostname='localhost', port=listener.getsockname()[1],
                  username='fixture@example.com', password='fixture-only', sender='fixture@example.com')

    def serve():
        try:
            for _ in range(3):
                raw, _ = listener.accept()
                try:
                    with context.wrap_socket(raw, server_side=True) as connection:
                        stream = connection.makefile('rwb', buffering=0)
                        stream.write(b'220 localhost fixture\r\n')
                        while True:
                            line = stream.readline()
                            command = line.split(b' ', 1)[0].strip().upper()
                            if command == b'EHLO':
                                stream.write(b'250-localhost\r\n250 AUTH PLAIN\r\n')
                            elif command == b'AUTH':
                                auth = base64.b64decode(line.split()[2])
                                assert auth == b'\0fixture@example.com\0fixture-only'
                                stream.write(b'235 authenticated\r\n')
                            elif command in (b'MAIL', b'RCPT'):
                                captured.append(line)
                                stream.write(b'250 ok\r\n')
                            elif command == b'DATA':
                                stream.write(b'354 send\r\n')
                                data = []
                                while (line := stream.readline()) != b'.\r\n':
                                    assert line
                                    data.append(line)
                                captured.append(b''.join(data))
                                stream.write(b'250 queued\r\n')
                            elif command == b'QUIT':
                                stream.write(b'221 bye\r\n')
                                break
                            else:
                                raise AssertionError(command)
                except ssl.SSLError:
                    raw.close()  # Untrusted and wrong-name tests must fail TLS.
        except BaseException as error:
            failures.append(error)
        finally:
            listener.close()

    worker = threading.Thread(target=serve, daemon=True)
    worker.start()
    trusted = ssl.create_default_context(cafile=str(cert))
    try:
        send_code(config, 'reader@example.com', '001234', context=trusted)
        with pytest.raises(ssl.SSLCertVerificationError):
            send_code(config, 'reader@example.com', '001234')
        with pytest.raises(ssl.SSLCertVerificationError):
            send_code({**config, 'tls_hostname': 'wrong.example.com'}, 'reader@example.com', '001234', context=trusted)
    finally:
        worker.join(12)
    assert not worker.is_alive() and not failures
    assert peers == ['localhost', 'localhost', 'wrong.example.com']
    assert len(captured) == 3
    assert b'rcpt to:<reader@example.com>' in captured[1].lower()
    message = BytesParser(policy=policy.default).parsebytes(captured[2])
    assert str(message['Subject']) == 'Код входу до Recipe'
    assert message['To'] == 'reader@example.com'
    assert message['Bcc'] is None
    assert '001234' in message.get_content()
    assert '10 хвилин' in message.get_content()
