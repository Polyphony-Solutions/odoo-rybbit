import json

from odoo.addons.website_crm.controllers.website_form import WebsiteForm
from odoo.addons.website_rybbit.controllers import stage


class MeasuredWebsiteForm(WebsiteForm):
    def _handle_website_form(self, model_name, **kwargs):
        result = super()._handle_website_form(model_name, **kwargs)
        if model_name == 'crm.lead':
            try:
                record_id = json.loads(result)['id']
            except (ValueError, TypeError, KeyError):
                return result
            if type(record_id) is int and record_id > 0:
                stage('generate_lead', {})
        return result
