"""Execute only in a fresh synthetic Odoo shell before the HTTP journey."""
assert env.cr.dbname == 'rb_synthetic'
website = env['website'].browse(1)
assert not website.rybbit_enabled
website.write({'rybbit_enabled': True, 'cookies_bar': True, 'domain': 'http://127.0.0.1:8069'})
env['website'].create({'name': 'Second synthetic site', 'domain': 'http://second.invalid'})
appointment = env['appointment.type'].create({
    'name': 'Synthetic slot', 'appointment_tz': 'UTC', 'website_id': website.id,
    'staff_user_ids': [(6, 0, [env.ref('base.user_admin').id])], 'is_published': True,
})
appointment.question_ids.write({'question_required': False})
if not appointment.slot_ids:
    appointment.slot_ids = appointment._get_default_slots('recurring')
# Probe the real staff/public model-field boundary in the installed settings view.
from lxml import etree
view = env['res.config.settings'].get_view(view_id=env.ref('base.res_config_settings_view_form').id)
assert etree.fromstring(view['arch']).xpath("//field[@name='rybbit_enabled']")
assert 'rybbit_enabled' not in website.with_user(env.ref('base.public_user')).fields_get()
env.cr.commit()
