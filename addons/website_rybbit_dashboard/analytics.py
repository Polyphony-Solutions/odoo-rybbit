from datetime import datetime, timedelta, timezone

from odoo import api, fields, models


class WebsiteAnalyticsDay(models.Model):
    _name = 'website.rybbit.day'
    _description = 'Daily consented events claimed by the relay'
    _order = 'day desc, website_id, event, source'
    _rec_name = 'day'
    _log_access = False

    day = fields.Date(string='UTC day', required=True, index=True)
    website_id = fields.Many2one('website', required=True, ondelete='cascade')
    event = fields.Selection([
        ('pageview', 'Page views'), ('article_engaged', 'Engaged reads'),
        ('cta_clicked', 'CTA clicks'), ('topic_selected', 'Topic selections'),
        ('media_started', 'Media starts'), ('media_completed', 'Media completions'),
        ('form_started', 'Form starts'), ('validation_blocked', 'Validation blocks'),
        ('generate_lead', 'Enquiries'), ('booking_confirmed', 'Confirmed bookings'),
    ], required=True)
    source = fields.Selection([
        ('linkedin_personal', 'LinkedIn personal'), ('linkedin_company', 'LinkedIn company'),
        ('odoo_directory', 'Odoo directory'), ('roadshow', 'Roadshow'),
        ('partner', 'Partner referral'), ('unknown', 'Unknown'),
    ], required=True)
    content = fields.Selection([
        ('home', 'Home'), ('contact', 'Contact'), ('booking', 'Booking'),
        ('services', 'Services'), ('buyer_guide', 'Buyer guide'), ('unknown', 'Unknown'),
    ], required=True)
    placement = fields.Selection([
        ('header', 'Header'), ('article', 'Article'), ('footer', 'Footer'),
        ('hero', 'Hero'), ('none', 'Unspecified'),
    ], required=True)
    events = fields.Integer(string='Events', required=True, aggregator='sum')

    _bucket = models.Constraint('UNIQUE(day, website_id, event, source, content, placement)', 'Daily buckets must be unique.')

    @api.autovacuum
    def _expire_daily_counts(self):
        cutoff = datetime.now(timezone.utc).date() - timedelta(days=89)
        self.env.cr.execute('DELETE FROM website_rybbit_day WHERE day < %s', [cutoff])
