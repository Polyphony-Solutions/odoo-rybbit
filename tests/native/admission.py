"""Odoo shell check using native recordsets and a synthetic HTTP request facade."""
import os
from types import SimpleNamespace
from unittest.mock import patch

from odoo.addons.website_rybbit import models as integration

assert env.cr.dbname == 'rb_synthetic'
site = env['website'].browse(1)
assert not site.rybbit_enabled
site.write({'domain': 'https://one.invalid', 'cookies_bar': True, 'rybbit_enabled': True})
req = SimpleNamespace(
    env=SimpleNamespace(user=env.ref('base.public_user')),
    httprequest=SimpleNamespace(host_url='https://one.invalid/', headers={'User-Agent': 'SyntheticBrowser'}),
)
with patch.object(integration, 'request', req), patch.dict(os.environ, ODOO_RYBBIT_DATABASE='rb_synthetic'), \
     patch.object(integration.Path, 'is_socket', return_value=True):
    assert site._rybbit_eligible()
    req.env.user = env['res.users'].browse()
    assert not site._rybbit_eligible()
    req.env.user = env.ref('base.user_admin')
    assert not site._rybbit_eligible()
    req.env.user = env.ref('base.public_user')
    req.httprequest.host_url = 'https://second.invalid/'
    assert not site._rybbit_eligible()
    req.httprequest.host_url = 'https://one.invalid/'
    env['ir.config_parameter'].set_bool('database.is_neutralized', True)
    assert not site._rybbit_eligible()
    env['ir.config_parameter'].set_bool('database.is_neutralized', False)
    site.rybbit_enabled = False
    assert not site._rybbit_eligible()
env.cr.rollback()
print('PASS real empty, staff and public recordsets, different origin, neutralised database and scoped disable')
