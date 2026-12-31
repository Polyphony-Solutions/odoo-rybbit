import json
import os
import socket
import uuid
from pathlib import Path

from odoo import fields, models
from odoo.http import request

from . import policy

SOCKET = '/run/odoo-rybbit/events.sock'


def signal(receipt):
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as channel:
            channel.setblocking(False)
            channel.sendto(receipt.encode('ascii'), SOCKET)
    except OSError:
        pass


class Website(models.Model):
    _inherit = 'website'

    rybbit_enabled = fields.Boolean(string='Measure consented public activity', groups='base.group_system')

    def _rybbit_eligible(self):
        if not request or not self or not request.env.user or not request.env.user._is_public():
            return False
        http = request.httprequest
        h = http.headers
        return bool(self.sudo().rybbit_enabled and self.cookies_bar
                    and os.environ.get('ODOO_RYBBIT_DATABASE') == self.env.cr.dbname
                    and self.domain and self.domain.rstrip('/') == http.host_url.rstrip('/')
                    and not self.env['ir.config_parameter'].sudo().get_bool('database.is_neutralized')
                    and Path(SOCKET).is_socket()
                    and h.get('User-Agent') and not policy.BOT.search(h['User-Agent'])
                    and h.get('Sec-GPC') != '1' and h.get('DNT') != '1'
                    and not any('prefetch' in h.get(k, '').lower() or 'preview' in h.get(k, '').lower()
                                for k in ('Purpose', 'Sec-Purpose', 'X-Purpose')))

    def _rybbit_admitted(self):
        return (self._rybbit_eligible()
                    and policy.consent(request.cookies.get('website_cookies_bar'))
                    and self.env['ir.http']._is_allowed_cookie('optional'))

    def _rybbit_context(self):
        try:
            http = request.httprequest
            if http.method != 'GET':
                return None
            ctx = policy.context(http.path, http.query_string.decode('latin1'))
            if ctx and self._rybbit_eligible():
                request.future_response.headers['Cache-Control'] = 'private, no-store'
                return ctx
        except Exception:
            # An optional footer marker must never prevent the page from rendering.
            return None
        return None

    def _rybbit_stage(self, name, ctx, detail):
        # The request never contacts the analytics server. A rolled-back row cannot
        # be claimed, even if Odoo retained a callback from a nested savepoint.
        if not self._rybbit_admitted() or not policy.payload('check', name, ctx, detail):
            return
        ident = uuid.uuid4().hex
        with self.env.cr.savepoint(flush=False):
            self.env['website.rybbit.receipt'].sudo().create({
                'nonce': ident, 'website_id': self.id, 'body': json.dumps([name, ctx, detail]),
            })
        self.env.cr.postcommit.add(lambda: signal(ident))


class Settings(models.TransientModel):
    _inherit = 'res.config.settings'

    rybbit_enabled = fields.Boolean(related='website_id.rybbit_enabled', readonly=False,
                                  groups='base.group_system')


class Receipt(models.TransientModel):
    _name = 'website.rybbit.receipt'
    _description = 'Short-lived analytics dispatch receipt'
    _transient_max_hours = 0.1

    nonce = fields.Char(required=True, index=True)
    website_id = fields.Many2one('website', required=True, ondelete='cascade')
    body = fields.Text(required=True)
