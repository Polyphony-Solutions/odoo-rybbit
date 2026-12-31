"""Synthetic runner for a network-isolated Odoo container. See tests/native/README.md."""
import json
import os
import socket
import sys
import time
import psycopg2
import requests
from lxml import html
from unittest.mock import MagicMock

ROOT = os.environ.get('RYBBIT_TEST_ROOT', '/candidate')
sys.path.insert(0, ROOT + '/relay')
from worker import dispatch

base = 'http://127.0.0.1:8069'
db = psycopg2.connect(host='/run/pg', user='odoo', dbname='rb_synthetic')
relay_db = psycopg2.connect(host='/run/pg', user='rybbit_dispatch', dbname='rb_synthetic')
session = requests.Session()
session.trust_env = False
session.headers.update({'User-Agent': 'Mozilla/5.0 (SyntheticBrowser)', 'Origin': base})
sock = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
sock.bind('/run/odoo-rybbit/events.sock')
sock.settimeout(1)
for attempt in range(60):
    try:
        if session.get(base + '/web/health',timeout=2).ok:
            break
    except requests.RequestException:
        time.sleep(1)


def marker(path='/', headers=None):
    response = session.get(base + path, headers=headers or {}, timeout=20)
    assert response.status_code == 200, (path, response.status_code)
    if path=='/' and not headers:
        if 'id="rybbit-public"' in response.text:
            assert 'no-store' in response.headers.get('Cache-Control','')
    return html.fromstring(response.content).xpath('//*[@id="rybbit-public"]')


def take(name, mock_status=200):
    nonce = sock.recv(128)
    connect = MagicMock()
    connect.return_value.getresponse.return_value.status = mock_status
    assert dispatch(relay_db, cfg, nonce, connect) == (mock_status == 200)
    body = json.loads(connect.return_value.request.call_args.kwargs['body'])
    assert body.get('event_name',body['type']) == name
    assert all(word not in json.dumps(body) for word in ['example.invalid','Sensitive','access_token','utm_','127.0.0.1'])
    assert not dispatch(relay_db, cfg, nonce, connect)
    connect.return_value.request.assert_called_once()


def quiet():
    try:
        sock.recv(128)
    except TimeoutError:
        return
    raise AssertionError('Unexpected dispatch')


with db, db.cursor() as cur:
    cur.execute("SELECT oid FROM pg_database WHERE datname=current_database()")
    cfg = {'database_oid':cur.fetchone()[0], 'database':'rb_synthetic','receiver_host':'mock.invalid','sites':{'1':'fixture'}}
assert marker()  # inert until optional consent
session.cookies.set('website_cookies_bar','{"required":true,"optional":true}')
m = marker()
assert len(m)==1, 'consented public marker missing'
token=m[0].get('data-csrf')
assert not marker('/?debug=1')
assert not marker(headers={'DNT':'1'})
assert not marker(headers={'Sec-GPC':'1'})
assert not marker(headers={'User-Agent':'SitePreviewBot'})
assert not marker(headers={'Sec-Purpose':'prefetch'})
assert not marker(headers={'Host':'second.invalid'})
def send(name,detail='{}',referer='/contactus'):
    r=session.post(base+'/website/rybbit/event',data={'name':name,'detail':detail,'csrf_token':token},
                   headers={'Referer':base+referer},timeout=10)
    assert r.status_code==204,r.status_code

send('pageview',referer='/?utm_source=linkedin_company')
take('pageview')
send('cta_clicked','{"action":"book","placement":"hero"}')
take('cta_clicked',503)
for n,detail,path in [('generate_lead','{}','/contactus'),('pageview','{}','/my'),('pageview','{}','/?access_token=Sensitive'),
                      ('cta_clicked','{"email":"Sensitive@example.invalid"}','/contactus')]:
    send(n,detail,path)
quiet()
session.cookies.set('website_cookies_bar','{"required":true,"optional":false}')
send('pageview')
quiet()
assert marker()  # inert until optional consent
session.cookies.set('website_cookies_bar','{"required":true,"optional":true}')
form=base+'/website/form/crm.lead'
result=session.post(form,data={'name':'Synthetic lead','email_from':'Sensitive@example.invalid'},
                    headers={'Referer':base+'/contactus'},timeout=10)
assert result.ok and json.loads(result.text).get('id'), result.text[:120]
take('generate_lead')
assert not marker('/contactus-thank-you')
quiet()
with db, db.cursor() as cur:
    cur.execute("SELECT id FROM appointment_type WHERE name->>'en_US'='Synthetic slot' ORDER BY id DESC LIMIT 1")
    aid=cur.fetchone()[0]
    cur.execute("SELECT res_id FROM ir_model_data WHERE module='base' AND name='user_admin'")
    staff=cur.fetchone()[0]
from datetime import datetime, timedelta, timezone
slot=(datetime.now(timezone.utc)+timedelta(days=7)).replace(hour=10,minute=0,second=0,microsecond=0)
while slot.weekday()>=5:
    slot+=timedelta(days=1)
booking=session.post(base+f'/appointment/{aid}/submit',
    data={'datetime_str':slot.strftime('%Y-%m-%d %H:%M:%S'), 'duration_str':'1','name':'Synthetic buyer',
          'email':'Sensitive@example.invalid','staff_user_id':staff},
    headers={'Referer':base+f'/appointment/synthetic-{aid}/info'},allow_redirects=False,timeout=15)
assert booking.is_redirect and '/calendar/view/' in booking.headers.get('Location',''), (booking.status_code,booking.headers.get('Location','')[:25])
take('booking_confirmed')
assert not marker(booking.headers['Location'].removeprefix(base))
quiet()
# A rolled-back or expired staged nonce does not produce a receiver request.
with db.cursor() as cur:
    cur.execute("INSERT INTO website_rybbit_receipt (nonce,website_id,body,create_date) VALUES (%s,1,'[]',now())", ('e'*32,))
    db.rollback()
connect=MagicMock()
assert not dispatch(relay_db,cfg,b'e'*32,connect)
with db, db.cursor() as cur:
    cur.execute("INSERT INTO website_rybbit_receipt (nonce,website_id,body,create_date) VALUES (%s,1,'[]',now()-interval '1 minute')", ('f'*32,))
assert not dispatch(relay_db,cfg,b'f'*32,connect)
with db, db.cursor() as cur:
    cur.execute("UPDATE website SET rybbit_enabled=false WHERE id=1")
    cur.execute("INSERT INTO website_rybbit_receipt (nonce,website_id,body,create_date) VALUES (%s,1,'[]',now())", ('d'*32,))
assert not dispatch(relay_db,cfg,b'd'*32,connect)
connect.assert_not_called()
sock.close()
os.unlink('/run/odoo-rybbit/events.sock')
assert not marker()
result=session.post(form,data={'name':'Relay unavailable'},headers={'Referer':base+'/contactus'},timeout=10)
assert result.ok and json.loads(result.text).get('id')
print('PASS public marker, multi-website, DNT/GPC, bot/prefetch, protected routes, withdrawal, native lead, dedup, outage and mock receiver')
