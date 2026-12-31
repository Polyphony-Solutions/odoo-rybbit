"""Run through Odoo shell on the disposable rb_synthetic database after claim.sql."""
import json

from odoo.exceptions import AccessError

assert env.cr.dbname == 'rb_synthetic'
site = env['website'].browse(1)
site.write({'rybbit_enabled': True, 'cookies_bar': True})
model = env['website.rybbit.day']
cr = env.cr


def claim(website, event, source, serial):
    nonce = f'{serial:032x}'
    body = json.dumps([event, {'source': source, 'content_key': 'buyer_guide'}, {'placement': 'hero'}])
    env['website.rybbit.receipt'].create({'nonce': nonce, 'body': body, 'website_id': website.id})
    env.flush_all()
    cr.execute('SELECT * FROM rybbit_dispatch_private.take_receipt(%s, %s)', (nonce, [website.id]))
    assert cr.fetchone() == (website.id, body)
    cr.execute('SELECT * FROM rybbit_dispatch_private.take_receipt(%s, %s)', (nonce, [website.id]))
    assert not cr.fetchone()


claim(site, 'pageview', 'partner', 1)
claim(site, 'pageview', 'partner', 2)
claim(site, 'generate_lead', 'partner', 3)
claim(site, 'booking_confirmed', 'unknown', 4)
claim(site, 'cta_clicked', 'private-free-text', 5)
with cr.savepoint() as savepoint:
    claim(site, 'pageview', 'partner', 7)
    savepoint.rollback()
assert model.search_count([]) == 4
assert model.search([('event', '=', 'pageview')]).events == 2
assert model.search([('event', '=', 'cta_clicked')]).source == 'unknown'
assert model.search([('event', '=', 'cta_clicked')]).placement == 'hero'
assert model.search([('event', '=', 'pageview')]).placement == 'none'
assert set(model.search([]).mapped('content')) == {'buyer_guide'}
other_company = env['res.company'].create({'name': 'Synthetic second company'})
other = env['website'].create({'name': 'Synthetic second site', 'company_id': other_company.id,
                               'rybbit_enabled': True, 'cookies_bar': True})
claim(other, 'pageview', 'partner', 6)
admin = env.ref('base.user_admin')
accessible = model.with_user(admin).with_context(allowed_company_ids=[site.company_id.id])
assert accessible.search_count([]) == 4
employee = env['res.users'].create({
    'name': 'Synthetic analytics employee', 'login': 'dashboard-fixture',
    'group_ids': [(6, 0, [env.ref('base.group_user').id])],
})
for user in (env.ref('base.public_user'), employee):
    try:
        model.with_user(user).search_count([])
    except AccessError:
        pass
    else:
        raise AssertionError('Unexpected reporting access')
employee.group_ids = [(4, env.ref('website.group_website_designer').id)]
designer_model = model.with_user(employee).with_context(allowed_company_ids=[site.company_id.id])
assert designer_model.search_count([]) == 4
assert not designer_model.has_access('write')
assert env.ref('website_rybbit_dashboard.dashboard').view_id.model == 'board.board'
cr.execute("UPDATE website_rybbit_day SET day = CURRENT_DATE - 100 WHERE website_id = %s", [other.id])
model._expire_daily_counts()
assert model.search_count([]) == 4
env.cr.commit()
print('PASS native dashboard claim, deduplication, conversion totals, source bounds, company scope, reader permissions and expiry')
