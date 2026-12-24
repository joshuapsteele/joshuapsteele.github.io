"""Optional Healthchecks.io delivery. Never log the check URL or response."""
import argparse
import base64
from getpass import getpass
import os
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, build_opener

from app import NoRedirect, load_env

ROOT = Path(__file__).resolve().parent
SEALED = ROOT / 'state' / 'healthchecks.enc'


def cipher():
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

    load_env(ROOT / '.env')
    key = os.environ['RECYCLER_ADMIN_TOKEN'].encode()
    if len(key) < 24:
        raise ValueError('Missing dashboard key')
    derived = HKDF(algorithm=hashes.SHA256(), length=32, salt=None,
                   info=b'evergreen-recycler/healthchecks/v1').derive(key)
    return Fernet(base64.urlsafe_b64encode(derived))


def validate(url):
    if not re.fullmatch(r'https://hc-ping\.com/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', url):
        raise ValueError('Expected a Healthchecks.io UUID ping URL')
    return url


def configure():
    if not sys.stdin.isatty():
        raise ValueError('Use an interactive terminal')
    url = validate(getpass('Healthchecks.io ping URL (hidden): ').strip())
    box = cipher()
    sealed = box.encrypt(url.encode())
    if box.decrypt(sealed).decode() != url:
        raise ValueError('Could not seal URL')
    os.umask(0o077)
    tmp = SEALED.with_suffix('.tmp')
    tmp.write_bytes(sealed)
    tmp.replace(SEALED)


def ping(healthy):
    url = validate(cipher().decrypt(SEALED.read_bytes()).decode())
    req = Request(url if healthy else url + '/fail', data=b'')
    opener = build_opener(NoRedirect)
    for attempt in range(3):
        try:
            with opener.open(req, timeout=5) as response:
                if response.status == 200 and response.read(16).strip() == b'OK':
                    return True
        except OSError:
            pass
        if attempt < 2:
            time.sleep(2)
    return False


def deliver(healthy):
    try:
        return ping(healthy)
    except Exception:
        return False


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--configure', action='store_true')
    mode.add_argument('--test-failure', action='store_true')
    args = parser.parse_args()
    if args.configure:
        try:
            configure()
        except Exception:
            sys.exit('Setup failed. Check terminal, URL format, dashboard key and python3-cryptography.')
        print('Encrypted configuration installed. Run the monitor to start reporting.')
    elif not deliver(False):
        sys.exit('Failure signal could not be confirmed.')
    else:
        print('Failure signal accepted. Run the real monitor to verify recovery.')
