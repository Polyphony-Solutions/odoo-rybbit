-- Apply as the database owner in a separately commissioned installation.
-- Pre-create a dedicated login named rybbit_dispatch without other database grants.
BEGIN;
CREATE SCHEMA IF NOT EXISTS rybbit_dispatch_private;
REVOKE ALL ON SCHEMA rybbit_dispatch_private FROM PUBLIC;
CREATE OR REPLACE FUNCTION rybbit_dispatch_private.take_receipt(receipt_nonce text, allowed_websites integer[])
RETURNS TABLE(website_id integer, body text)
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog
AS $claim$
DECLARE
    claimed record;
    payload jsonb;
    event_key text;
    source_key text;
    content_key text;
    placement_key text;
BEGIN
    DELETE FROM public.website_rybbit_receipt r USING public.website w
    WHERE r.nonce = receipt_nonce AND r.website_id = w.id AND w.rybbit_enabled AND w.cookies_bar
      AND r.create_date >= (now() AT TIME ZONE 'UTC') - interval '5 seconds'
      AND w.id = ANY(allowed_websites)
      AND NOT EXISTS (SELECT 1 FROM public.ir_config_parameter
                      WHERE key='database.is_neutralized' AND lower(value) NOT IN ('false','0',''))
    RETURNING r.website_id, r.body, r.create_date INTO claimed;
    IF NOT FOUND THEN
        RETURN;
    END IF;

    IF to_regclass('public.website_rybbit_day') IS NOT NULL THEN
        payload := claimed.body::jsonb;
        event_key := payload ->> 0;
        source_key := payload -> 1 ->> 'source';
        IF event_key IN ('pageview', 'article_engaged', 'cta_clicked', 'topic_selected',
                         'media_started', 'media_completed', 'form_started', 'validation_blocked',
                         'generate_lead', 'booking_confirmed') THEN
            IF source_key IS NULL OR source_key NOT IN ('linkedin_personal', 'linkedin_company',
                    'odoo_directory', 'roadshow', 'partner') THEN
                source_key := 'unknown';
            END IF;
            content_key := payload -> 1 ->> 'content_key';
            IF content_key IS NULL OR content_key NOT IN ('home', 'contact', 'booking', 'services', 'buyer_guide') THEN
                content_key := 'unknown';
            END IF;
            placement_key := payload -> 2 ->> 'placement';
            IF event_key <> 'cta_clicked' OR placement_key IS NULL
                    OR placement_key NOT IN ('header', 'article', 'footer', 'hero') THEN
                placement_key := 'none';
            END IF;
            INSERT INTO public.website_rybbit_day AS tally (day, website_id, event, source, content, placement, events)
                VALUES (claimed.create_date::date, claimed.website_id, event_key, source_key, content_key, placement_key, 1)
                ON CONFLICT ON CONSTRAINT website_rybbit_day_bucket
                DO UPDATE SET events = tally.events + 1;
        END IF;
    END IF;
    RETURN QUERY SELECT claimed.website_id, claimed.body::text;
END;

$claim$;
REVOKE ALL ON FUNCTION rybbit_dispatch_private.take_receipt(text, integer[]) FROM PUBLIC;
GRANT USAGE ON SCHEMA rybbit_dispatch_private TO rybbit_dispatch;
GRANT EXECUTE ON FUNCTION rybbit_dispatch_private.take_receipt(text, integer[]) TO rybbit_dispatch;
COMMIT;
