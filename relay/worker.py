"""Run separately with a dedicated database role and a service-owned socket directory."""
import argparse
import http.client
import importlib.util
import json
import os
import re
import socket
import tomllib
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    'rybbit_policy', Path(__file__).resolve().parents[1] / 'addons/website_rybbit/policy.py')
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)

SOCKET = '/run/odoo-rybbit/events.sock'

# A claim is consumed before network I/O. Never poll saved receipts or retry a nonce.
CLAIM = "SELECT * FROM rybbit_dispatch_private.take_receipt(%s, %s::integer[])"


def dispatch(db, config, nonce, connect=http.client.HTTPSConnection):
    if not re.fullmatch(b'[0-9a-f]{32}', nonce):
        return False
    sites = config['sites']
    with db:
        with db.cursor() as cur:
            cur.execute("SELECT oid FROM pg_database WHERE datname=current_database() AND datname=%s",
                        (config['database'],))
            if cur.fetchone() != (config['database_oid'],):
                return False
            cur.execute(CLAIM, (nonce.decode('ascii'), [int(k) for k in sites]))
            row = cur.fetchone()
    if row is None:
        return False
    name, ctx, detail = json.loads(row[1])
    wire = policy.payload(sites[str(row[0])], name, ctx, detail)
    if not wire:
        return False
    conn = connect(config['receiver_host'], timeout=1)
    try:
        conn.request('POST', '/api/track', body=json.dumps(wire).encode(),
                     headers={'Content-Type': 'application/json', 'User-Agent': 'OdooPublicMeasurement/1'})
        return 200 <= conn.getresponse().status < 300
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('config', type=Path)
    args = parser.parse_args()
    import psycopg2
    with args.config.open('rb') as f:
        config = tomllib.load(f)
    if not re.fullmatch(r'(?=.{1,253}$)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+', config['receiver_host']):
        raise SystemExit('Expected an operator-pinned DNS host')
    if not all(re.fullmatch(r'[a-zA-Z0-9_-]{1,64}', s) for s in config['sites'].values()):
        raise SystemExit('Invalid site configuration')
    # libpq service pins database host, TLS, role and credentials outside Odoo.
    db = psycopg2.connect(service=config['pg_service'], dbname=config['database'], connect_timeout=3)
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as channel:
            channel.bind(SOCKET)
            try:
                os.chmod(SOCKET, 0o660)
                while True:
                    data = channel.recv(128)
                    try:
                        dispatch(db, config, data)
                    except (OSError, ValueError, TypeError, http.client.HTTPException):
                        continue
            finally:
                os.unlink(SOCKET)
    finally:
        db.close()


if __name__ == '__main__':
    main()
