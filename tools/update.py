"""Download CMSIS-Core headers of pack listed in svd_cortexm/sources.json

Headers with core peripherals of M-profile cores (core_cm*.h, core_sc*.h,
core_starmc*.h) and license are taken from ARM.CMSIS pack on Keil pack
server and stored in cmsis/ without changes, existing headers are replaced
(headers removed from pack are deleted).

SVD files are built from headers and patches by tools/build_svd.py.

Usage:
    python3 tools/update.py
        download version from sources.json
    python3 tools/update.py --latest
        only print latest version on pack server (edit sources.json and
        run again to update)
"""

import argparse
import fnmatch
import io
import json
import os
import subprocess
import xml.etree.ElementTree as ET
import zipfile

PACK_SERVER = 'https://www.keil.com/pack/'
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKAGE_DIR = os.path.join(ROOT_DIR, 'svd_cortexm')
CMSIS_DIR = os.path.join(ROOT_DIR, 'cmsis')
SOURCES_FILE = os.path.join(PACKAGE_DIR, 'sources.json')
INCLUDE_DIR = 'CMSIS/Core/Include/'
HEADERS = ('core_cm*.h', 'core_sc*.h', 'core_starmc*.h')


def get(url):
    """Download URL (curl uses system certificates)"""
    return subprocess.run(
        ['curl', '-fsSL', '--max-time', '600', url],
        capture_output=True, check=True).stdout


def latest_version(pdsc):
    """Latest release in pack description"""
    return pdsc.find('releases/release').get('version')


def headers(names):
    """Paths of core headers in pack"""
    return sorted(
        name for name in names
        if os.path.dirname(name) + '/' == INCLUDE_DIR
        and any(
            fnmatch.fnmatch(os.path.basename(name), pattern)
            for pattern in HEADERS))


def update(source):
    """Download pack and extract core headers and license"""
    pack = source['pack']
    version = source['version']
    data = get(f"{PACK_SERVER}{pack}.{version}.pack")
    with zipfile.ZipFile(io.BytesIO(data)) as pack_zip:
        pdsc = ET.fromstring(pack_zip.read(f"{pack}.pdsc"))
        if latest_version(pdsc) != version:
            raise ValueError(
                f"pack version {latest_version(pdsc)} is not {version}")
        paths = headers(pack_zip.namelist())
        if not paths:
            raise ValueError(f"no core headers in {pack} {version}")
        license_path = pdsc.findtext('license')
        os.makedirs(CMSIS_DIR, exist_ok=True)
        for name in os.listdir(CMSIS_DIR):
            if name.endswith('.h') or name.startswith('LICENSE'):
                os.remove(os.path.join(CMSIS_DIR, name))
        total = 0
        for path in paths + ([license_path] if license_path else []):
            content = pack_zip.read(path)
            with open(
                    os.path.join(CMSIS_DIR, os.path.basename(path)),
                    'wb') as out_file:
                out_file.write(content)
            total += len(content)
    print(
        f"{pack} {version}: {len(paths)} headers, {total / 1e6:.1f} MB"
        f" (pack {len(data) / 1e6:.1f} MB)")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='\n'.join(__doc__.splitlines()[9:]))
    parser.add_argument(
        '--latest', action='store_true',
        help='print latest version on pack server')
    args = parser.parse_args()
    with open(SOURCES_FILE, encoding='utf-8') as sources_file:
        source = json.load(sources_file)
    if args.latest:
        pdsc = ET.fromstring(get(f"{PACK_SERVER}{source['pack']}.pdsc"))
        latest = latest_version(pdsc)
        mark = '' if latest == source['version'] else '  <- update available'
        print(f"{source['pack']} {source['version']} latest {latest}{mark}")
        return
    update(source)
    print("Build SVD files: python3 tools/build_svd.py")


if __name__ == '__main__':
    main()
