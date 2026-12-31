import json
from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'relay'))
from worker import dispatch, policy


class Contract(unittest.TestCase):
    def setUp(self):
        self.ctx = policy.context('/contactus', 'utm_source=partner&utm_medium=referral')
        self.config = dict(receiver_host='measure.example.test', database='synthetic',
                           database_oid=42, sites={'1': 'synthetic-one', '2': 'synthetic-two'})
        self.db = MagicMock()
        self.cur = self.db.cursor.return_value.__enter__.return_value
        self.connect = MagicMock()
        self.conn = self.connect.return_value

    def test_consent(self):
        for cookie in (None, '', 'true', '{}', 'null', '[]', '{"optional":"true"}', '{"optional":false}'):
            self.assertFalse(policy.consent(cookie))
        self.assertTrue(policy.consent('{"optional":true}'))

    def test_routes(self):
        for route in ('/web/login', '/my', '/payment', '/sign', '/odoo', '/calendar/view/token', '/shop/payment', '/contactus/extra'):
            self.assertIsNone(policy.context(route, ''))
        for query in ('access_token=x', 'enable_editor=1', 'debug=', 'utm_source=a&utm_source=b'):
            self.assertIsNone(policy.context('/', query))
        self.assertIsNone(policy.referral('https://one.test', 'https://two.test/contactus'))
        self.assertIsNone(policy.referral('https://one.test', 'https://one.test/contactus#secret'))

    def test_unknown_and_untagged(self):
        self.assertEqual(policy.context('/', 'utm_source=private@example.test')['source'], 'unknown')
        self.assertEqual(policy.context('/', '')['source'], 'unknown')

    def test_event_shapes(self):
        for event, fields in policy.EVENTS.items():
            data = {key: sorted(values)[0] for key, values in fields.items()}
            ctx = policy.context('/articles/buyer-guide', '')
            self.assertIsNotNone(policy.payload('test', event, ctx, data))
            self.assertIsNone(policy.payload('test', event, ctx, data | {'email': 'x'}))
        self.assertIsNone(policy.payload('test', 'article_engaged', self.ctx, {}))
        for value in ('secret', [], {}):
            self.assertIsNone(policy.payload('test', 'validation_blocked', self.ctx, {'category': value}))
        self.assertIsNone(policy.payload('test', 'identify', self.ctx, {}))

    def test_wire_success_and_failure(self):
        for status in (200, 302, 400, 503):
            self.cur.fetchone.side_effect = [(42,), (2, json.dumps(['generate_lead', self.ctx, {}]))]
            self.conn.getresponse.return_value.status = status
            self.assertEqual(dispatch(self.db, self.config, b'a'*32, self.connect), status == 200)
            args, kwargs = self.conn.request.call_args
            self.assertEqual(args, ('POST', '/api/track'))
            self.assertEqual(kwargs['headers'], {'User-Agent':'OdooPublicMeasurement/1', 'Content-Type':'application/json'})
            payload = json.loads(kwargs['body'])
            self.assertEqual(payload, {'site_id':'synthetic-two','type':'custom_event','event_name':'generate_lead',
                             'pathname':'/public/contact/contact', 'properties':json.dumps(self.ctx,separators=(',',':'))})
        self.assertEqual(self.conn.request.call_count, 4)

    def test_ambiguous_failure(self):
        self.cur.fetchone.side_effect = [(42,), (1,json.dumps(['pageview', self.ctx, {}]))]
        self.conn.getresponse.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            dispatch(self.db, self.config, b'b'*32, self.connect)
        self.conn.request.assert_called_once()
        self.conn.close.assert_called_once()

    def test_clone_missing_claim_and_invalid_datagram(self):
        self.cur.fetchone.side_effect = [(99,), (42,), None]
        for nonce in (b'bad', b'a'*32, b'b'*32):
            self.assertFalse(dispatch(self.db, self.config, nonce, self.connect))
        self.connect.assert_not_called()


if __name__ == '__main__':
    unittest.main()
