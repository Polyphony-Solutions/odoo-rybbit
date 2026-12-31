-- Apply as the database owner in a separately commissioned installation.
-- Pre-create a dedicated login named rybbit_dispatch without other database grants.
BEGIN;
CREATE SCHEMA rybbit_dispatch_private;
REVOKE ALL ON SCHEMA rybbit_dispatch_private FROM PUBLIC;
CREATE FUNCTION rybbit_dispatch_private.take_receipt(receipt_nonce text, allowed_websites integer[])
RETURNS TABLE(website_id integer, body text)
LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog
AS $claim$
    DELETE FROM public.website_rybbit_receipt r USING public.website w
    WHERE r.nonce = receipt_nonce AND r.website_id = w.id AND w.rybbit_enabled AND w.cookies_bar
      AND r.create_date >= (now() AT TIME ZONE 'UTC') - interval '5 seconds'
      AND w.id = ANY(allowed_websites)
      AND NOT EXISTS (SELECT 1 FROM public.ir_config_parameter
                      WHERE key='database.is_neutralized' AND lower(value) NOT IN ('false','0',''))
    RETURNING r.website_id, r.body
$claim$;
REVOKE ALL ON FUNCTION rybbit_dispatch_private.take_receipt(text, integer[]) FROM PUBLIC;
GRANT USAGE ON SCHEMA rybbit_dispatch_private TO rybbit_dispatch;
GRANT EXECUTE ON FUNCTION rybbit_dispatch_private.take_receipt(text, integer[]) TO rybbit_dispatch;
COMMIT;
