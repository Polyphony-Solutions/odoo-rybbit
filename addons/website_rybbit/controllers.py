import json
import logging

from odoo import http
from odoo.http import request
from . import policy

_logger = logging.getLogger(__name__)


def stage(name, detail, native_context=None):
    try:
        site = request.env.website
        req = request.httprequest
        origin = req.host_url.rstrip('/')
        if req.query_string or req.headers.get('Origin') != origin:
            return
        ctx = native_context or policy.referral(origin, req.referrer)
        site._rybbit_stage(name, ctx, detail)
    except Exception:
        # Optional measurement must not change a successful business response.
        _logger.debug('Optional public measurement skipped')


class Events(http.Controller):
    @http.route('/website/rybbit/event', type='http', auth='public', website=True,
                methods=['POST'], csrf=True, sitemap=False)
    def event(self, name='', detail='{}', **kw):
        if name in policy.EVENTS and name not in policy.NATIVE and len(detail) <= 128:
            try:
                stage(name, json.loads(detail))
            except ValueError:
                pass
        return request.make_response('', status=204, headers=[('Cache-Control', 'no-store')])
