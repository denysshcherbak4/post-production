#!/usr/bin/env python3
"""Build or check the distributable skill archive."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / 'post-production'
ARCHIVE = ROOT / 'post-production.zip'

def files():
    return sorted(p for p in SKILL.rglob('*') if p.is_file())

def check():
    expected = {p.relative_to(ROOT).as_posix(): p for p in files()}
    with ZipFile(ARCHIVE) as archive:
        names = archive.namelist()
        if archive.testzip() or len(names) != len(set(names)) or set(names) != set(expected):
            raise ValueError('Archive contents differ from the skill directory')
        if 'post-production/SKILL.md' not in expected:
            raise ValueError('Missing SKILL.md')
        for name, path in expected.items():
            if archive.read(name) != path.read_bytes():
                raise ValueError(f'Archive file differs: {name}')
    print(f'{ARCHIVE.name} matches all {len(expected)} skill files')

def build():
    with ZipFile(ARCHIVE, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files():
            info = ZipInfo(path.relative_to(ROOT).as_posix(), (2020, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    check()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    if parser.parse_args().check:
        check()
    else:
        build()
