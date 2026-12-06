"""Authenticated CSC SMTP with separate TCP and verified TLS peer names."""
from email.message import EmailMessage
import smtplib
import socket
import ssl


class CSCMail(smtplib.SMTP_SSL):
    def __init__(self, connect_host, tls_hostname, port, context=None):
        self.connect_host = connect_host
        super().__init__(tls_hostname, port, timeout=15, context=context or ssl.create_default_context())

    def _get_socket(self, host, port, timeout):
        raw = socket.create_connection((self.connect_host, port), timeout, self.source_address)
        try:
            return self.context.wrap_socket(raw, server_hostname=host)
        except BaseException:
            raw.close()
            raise


def smtp_login(config, context=None):
    client = CSCMail(config['connect_host'], config['tls_hostname'], int(config['port']), context=context)
    try:
        client.login(config['username'], config['password'])
    except BaseException:
        client.close()
        raise
    return client


def send_code(config, recipient, code, context=None):
    message = EmailMessage()
    message['Subject'] = 'Код входу до Recipe'
    message['From'] = 'Recipe <' + config['sender'] + '>'
    message['To'] = recipient
    message.set_content('Ваш код для входу до Recipe: ' + code + '\n\nКод діє 10 хвилин і використовується один раз.\nЯкщо ви не запитували код, просто ігноруйте цей лист.\n')
    with smtp_login(config, context=context) as client:
        client.send_message(message)
