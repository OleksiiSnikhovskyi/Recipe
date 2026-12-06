#!/usr/bin/env python3
"""Build a checksum-bound offline installer input from the reviewed Site export."""
import argparse
from email.parser import BytesParser
import hashlib
import json
from pathlib import Path
import shutil
import tarfile
import zipfile


def build(root, catalog, wheels, output):
    output.mkdir(parents=True, exist_ok=True, mode=0o700)
    staging = output / 'package-source'
    if staging.exists():
        raise ValueError('Use a new output directory; preserve prior package')
    staging.mkdir(mode=0o700)
    shutil.copytree(root / 'server', staging / 'server', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    shutil.copytree(root / 'deployment/private-site', staging / 'deployment')
    shutil.copytree(catalog, staging / 'dist')
    shutil.copytree(wheels, staging / 'wheels')
    locked = []
    names = set()
    for wheel in sorted((staging / 'wheels').glob('*.whl')):
        with zipfile.ZipFile(wheel) as archive:
            metadata = [n for n in archive.namelist() if n.endswith('.dist-info/METADATA')]
            if len(metadata) != 1:
                raise ValueError('Ambiguous wheel metadata')
            values = BytesParser().parsebytes(archive.read(metadata[0]))
        name, version = values['Name'], values['Version']
        if name.casefold() in names:
            raise ValueError('Duplicate package wheel')
        names.add(name.casefold())
        locked.append(f'{name}=={version} --hash=sha256:' + hashlib.sha256(wheel.read_bytes()).hexdigest())
    if not {'flask', 'email-validator', 'gunicorn'}.issubset(names):
        raise ValueError('Required offline dependencies missing')
    (staging / 'requirements.lock').write_text('\n'.join(sorted(locked, key=str.casefold)) + '\n')
    records = {}
    for path in staging.rglob('*'):
        if path.is_symlink():
            raise ValueError('Links are forbidden in a root installer package')
        if path.is_file():
            records[str(path.relative_to(staging))] = hashlib.sha256(path.read_bytes()).hexdigest()
    recipes = json.loads((staging / 'dist/data/recipes.json').read_text())['recipes']
    manifest = {'recipes': len(recipes), 'public_origin': 'https://www.csc.ua', 'prefix': '/recipe/',
                'listener': '127.0.0.1:8138', 'files': records}
    (staging / 'package-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    target = output / 'recipe-private-site.tar.gz'
    with tarfile.open(target, 'w:gz') as archive:
        for path in sorted(staging.rglob('*')):
            if path.is_file():
                archive.add(path, arcname=str(path.relative_to(staging)), recursive=False)
    receipt = {'archive': str(target.resolve()), 'sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
               'recipes': len(recipes), 'wheels': len(locked), 'files': len(records) + 1,
               'contains_accounts_or_session_data': False}
    (output / 'package-receipt.json').write_text(json.dumps(receipt, indent=2))
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('catalog', 'wheels', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(Path(__file__).resolve().parents[1], args.catalog, args.wheels, args.output)))
