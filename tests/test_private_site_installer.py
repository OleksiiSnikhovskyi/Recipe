from io import BytesIO
from pathlib import Path
import sys
import tarfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import install_private_site as deploy


@pytest.mark.parametrize('name,kind', [('../escape', 'file'), ('/absolute', 'file'), ('link', 'symlink'), ('hard', 'hardlink'), ('directory/../escape', 'file')])
def test_root_package_rejects_unsafe_members(name, kind):
    stream = BytesIO()
    with tarfile.open(fileobj=stream, mode='w') as archive:
        member = tarfile.TarInfo(name)
        member.type = tarfile.SYMTYPE if kind == 'symlink' else tarfile.LNKTYPE if kind == 'hardlink' else tarfile.REGTYPE
        member.linkname = '/etc/passwd' if kind != 'file' else ''
        archive.addfile(member, BytesIO())
    stream.seek(0)
    with tarfile.open(fileobj=stream) as archive, pytest.raises(deploy.InstallError):
        deploy.safe_members(archive)


def test_bounded_plain_package_is_accepted():
    stream = BytesIO()
    with tarfile.open(fileobj=stream, mode='w') as archive:
        member = tarfile.TarInfo('server/app.py')
        member.size = 2
        archive.addfile(member, BytesIO(b'ok'))
    stream.seek(0)
    with tarfile.open(fileobj=stream) as archive:
        assert len(deploy.safe_members(archive)) == 1


def test_probe_never_follows_redirects():
    class Redirect(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(302 if self.path == '/first' else 200)
            self.send_header('location', '/second')
            self.end_headers()
        def log_message(self, *args):
            pass
    server = HTTPServer(('127.0.0.1', 0), Redirect)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        code, headers, _ = deploy.http('http://127.0.0.1:' + str(server.server_port) + '/first')
        assert code == 302 and headers['location'] == '/second'
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def test_atomic_config_write_preserves_permissions(tmp_path):
    target = tmp_path / 'config'
    target.write_bytes(b'before')
    target.chmod(0o600)
    deploy.atomic_write(target, b'after')
    assert target.read_bytes() == b'after'
    assert target.stat().st_mode & 0o777 == 0o600


def test_manifest_binds_every_file_without_parent_paths(tmp_path):
    (tmp_path / 'app.py').write_bytes(b'ok')
    deploy.verify_manifest(tmp_path, {'files': {'app.py': deploy.digest(b'ok')}})
    for files in ({'../outside': 'a'}, {}, {'app.py': 'wrong'}):
        with pytest.raises(deploy.InstallError):
            deploy.verify_manifest(tmp_path, {'files': files})
