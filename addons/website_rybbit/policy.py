"""Finite wire contract. Request data is never copied into a receiver payload."""
import json
import re
from urllib.parse import parse_qsl, urlsplit

PAGES = {
    '/': ('home', 'home'),
    '/contactus': ('contact', 'contact'),
    '/appointment': ('booking', 'booking'),
    '/services': ('service', 'services'),
    '/articles/buyer-guide': ('article', 'buyer_guide'),
}
# Extend by source review only. Never use a database slug as a content key.
SOURCES = {'linkedin_personal', 'linkedin_company', 'odoo_directory', 'roadshow', 'partner'}
MEDIUMS = {'social', 'directory', 'event', 'referral'}
CAMPAIGNS = {'awareness', 'buyer_guide', 'events'}
DIMENSIONS = {'utm_source': SOURCES, 'utm_medium': MEDIUMS, 'utm_campaign': CAMPAIGNS}
EVENTS = {
    'pageview': {},
    'article_engaged': {},
    'cta_clicked': {'action': {'contact', 'book', 'read'}, 'placement': {'header', 'article', 'footer', 'hero'}},
    'topic_selected': {'topic': {'implementation', 'integration', 'support'}},
    'media_started': {'media': {'overview', 'walkthrough'}},
    'media_completed': {'media': {'overview', 'walkthrough'}},
    'form_started': {},
    'validation_blocked': {'category': {'required', 'format', 'other'}},
    'generate_lead': {},
    'booking_confirmed': {},
}
NATIVE = {'generate_lead', 'booking_confirmed'}
BOT = re.compile(r'bot|spider|crawler|preview|headless|lighthouse|facebookexternalhit|unfurl|monitor|curl|wget|python-requests|slurp', re.I)


def consent(raw):
    try:
        return json.loads(raw).get('optional') is True
    except (AttributeError, TypeError, ValueError):
        return False


def context(path, query):
    if path not in PAGES or len(query) > 500:
        return None
    params = parse_qsl(query, keep_blank_values=True)
    if len(params) != len(dict(params)) or any(k not in DIMENSIONS for k, v in params):
        return None
    page, key = PAGES[path]
    result = {'page_class': page, 'content_key': key}
    for name, values in DIMENSIONS.items():
        value = dict(params).get(name)
        result[name[4:]] = value if value in values else 'unknown'
    return result


def referral(origin, referer):
    try:
        parsed = urlsplit(referer)
        if not referer or parsed.scheme + '://' + parsed.netloc != origin or parsed.fragment:
            return None
        return context(parsed.path, parsed.query)
    except (ValueError, TypeError):
        return None


def payload(site, name, ctx, detail):
    if type(name) is not str or name not in EVENTS or type(ctx) is not dict or type(detail) is not dict:
        return None
    if set(ctx) != {'page_class', 'content_key', 'source', 'medium', 'campaign'}:
        return None
    if (ctx['page_class'], ctx['content_key']) not in PAGES.values():
        return None
    for key, choices in DIMENSIONS.items():
        v = ctx[key[4:]]
        if type(v) is not str or v not in choices | {'unknown'}:
            return None
    fields = EVENTS[name]
    if detail.keys() != fields.keys() or any(type(v) is not str or v not in fields[k] for k, v in detail.items()):
        return None
    if name == 'article_engaged' and ctx['page_class'] != 'article':
        return None
    value = {'site_id': site, 'type': 'pageview' if name == 'pageview' else 'custom_event',
             'pathname': '/public/' + ctx['page_class'] + '/' + ctx['content_key'],
             'properties': json.dumps(ctx | detail, separators=(',', ':'))}
    if name != 'pageview':
        value['event_name'] = name
    return value
