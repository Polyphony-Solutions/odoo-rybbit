import re
from urllib.parse import parse_qsl, urlsplit

from odoo import api, models
from odoo.http import request
from odoo.addons.website_rybbit import policy
from odoo.addons.website_rybbit.controllers import stage

SLOT_PARAMETERS = {'date_time', 'duration', 'duration_str', 'staff_user_id', 'resource_selected_id',
                   'available_resource_ids', 'asked_capacity', 'timezone', 'allday'}


class CalendarEvent(models.Model):
    _inherit = 'calendar.event'

    @api.model_create_multi
    def create(self, vals_list):
        events = super().create(vals_list)
        if not request or request.httprequest.method != 'POST':
            return events
        req = request.httprequest
        submit = re.fullmatch(r'/appointment/([1-9][0-9]*)/submit', req.path)
        if not submit or req.query_string or any(k in req.form for k in ('invite_token', 'access_token', 'reschedule_token')):
            return events
        try:
            source = urlsplit(req.referrer or '')
            if (source.scheme + '://' + source.netloc != req.host_url.rstrip('/')
                    or not re.fullmatch(r'/appointment/[\w-]+/info', source.path)
                    or source.fragment or any(k not in SLOT_PARAMETERS for k, _ in parse_qsl(source.query))):
                return events
            for event in events:
                if event.appointment_type_id.id == int(submit[1]) and event.appointment_status == 'booked':
                    stage('booking_confirmed', {}, policy.context('/appointment', ''))
        except Exception:
            # Measurement is optional even when a website/user is unavailable.
            pass
        return events
