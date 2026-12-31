# Operator setup and recovery

Use a fresh isolated test database and a mock receiver first. The Odoo addons and relay are independent of the Rybbit server installation. The relay uses Python 3.11+, psycopg2, system CA trust and the code tree in this repository. Website users and Odoo administrators cannot enter JavaScript, transport URLs or credentials in the addon.

1. Add the `addons` directory to the Odoo addons path. Install the core and the bridges required by the site.
2. Configure the website’s exact public origin, including scheme. Set its cookie bar and describe the optional measurement in the visitor notice. Review opt-out and cache behaviour with the actual theme and proxy.
3. For the optional Web Analytics dashboard, install `website_rybbit_dashboard`. Apply the current claim function when upgrading an existing relay.
4. Establish a dedicated database login named `rybbit_dispatch`. Grant connection to the intended database. Apply `relay/claim.sql` as the Odoo database owner. The login needs execution of the scoped claim function. Keep ordinary business tables and configuration secrets inaccessible to this login.
5. Configure a local libpq service with a pinned database host, role, credentials and verified TLS for a network database. Use a Unix socket for a colocated database. Protect the relay configuration from Odoo and website writers.
6. Provide a private runtime directory at `/run/odoo-rybbit`, owned by the relay. Grant Odoo group traversal and socket write access. Mount the directory in the intended Odoo service only. Configure `ODOO_RYBBIT_DATABASE` on that service to its exact database name.
7. Bind the relay to the database OID and configured site mappings. The `sites` keys are internal Odoo website IDs. Values are the receiver’s configured site IDs. Read the OID with `SELECT oid FROM pg_database WHERE datname = current_database()`.
8. Run `python3 relay/worker.py /protected/path/relay.toml` as the relay user. Permit egress only to the approved self-hosted receiver on TCP 443. The relay posts to the fixed path `/api/track`. TLS uses certificate and hostname verification. Redirects, environment HTTP proxies and fallback destinations are unused.
9. Select the website in Odoo settings and enable measurement. Verify the consent states, data boundary and receiver-side counts for each site.

Example configuration uses fictional values.

```toml
pg_service = "measurement"
database = "example_website"
database_oid = 12345
receiver_host = "analytics.example.invalid"

[sites]
"1" = "example-site"
```

To pause, clear the website setting or stop the relay. Before any database restore, fence the relay, its socket mount, credentials and process binding. Restore copies without these deployment capabilities. Run Odoo neutralisation and inspect the website flags. An OID distinguishes logical database instances on one cluster. Physical copies can preserve OIDs. In-place restoration into the original database requires the same external fence. Never start the relay from restored database settings or a backup image. A crashed worker can leave a stale socket; remove it only after confirming the owning process has stopped. Old receipts expire and are never replayed.

To remove the integration, disable all websites and stop the relay. Revoke its login and drop its dedicated function and schema before removing the addons. Uninstall the dashboard and any installed bridges, then the core. Review retained receiver aggregates under the operator’s retention policy. Odoo business records have their normal lifecycle.

A 2xx response alone does not prove that the receiver retained an event. Upstream can return 200 for excluded or over-limit events. Before a real release, reconcile a synthetic event against the intended self-hosted site and inspect receiver-side filtering, storage, retention, access and proxy logging.
