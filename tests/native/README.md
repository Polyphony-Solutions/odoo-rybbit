# Synthetic Odoo 20 journey

Use a disposable database named `rb_synthetic`, a fresh filestore and a network-isolated Odoo 20 process. Keep its HTTP listener on container loopback. Mount PostgreSQL's socket at `/run/pg`. Mount this source tree read-only at `/candidate`. Give Odoo a private writable `/run/odoo-rybbit` for the test socket. No real receiver is needed.

Install all three addons with separately licensed Enterprise dependencies for the booking journey. For the Community installation check, install the core and CRM bridge without an Enterprise addons path. Disable scheduled jobs and use synthetic data only.

Create the fixture-only `rybbit_dispatch` role and apply `relay/claim.sql` in the test database as its owner. Run `tests/native/setup.py` through Odoo shell. Start Odoo with the same filestore and `ODOO_RYBBIT_DATABASE=rb_synthetic`. Run `python3 /candidate/tests/native/journey.py` inside its isolated network namespace. The fixture expects local test logins and a published synthetic appointment. It stages transactions, claims them using the relay role and replaces HTTPS with an in-process capture. It changes the fixture's site flag and creates real synthetic lead and booking records. Discard the entire fixture after testing.

The native HTTP journey exercises transport and business hooks. The Node suite uses a deterministic DOM and clock for browser event semantics. Its results are separate from rendered browser and accessibility checks.

For the rendered front-end check, start a synthetic local datagram listener before opening the page. Run Chromium and Odoo in the same isolated loopback network. Open DevTools Protocol on port 9222 inside that namespace and run `node tests/native/browser.mjs`. The test uses a normal browser user agent for the consent journey. The default headless agent is deliberately excluded. It also adds a synthetic tagged CTA to the page so that a trusted browser click can exercise the installed asset.

On a separate fresh Community database, install the core and CRM addon and run `tests/native/admission.py` through Odoo shell. This check compares real public, empty and staff recordsets using a synthetic request facade. It rolls the fixture transaction back.

For Web Analytics, install `website_rybbit_dashboard` in a fresh Community fixture and apply the current `relay/claim.sql`. Run `tests/native/dashboard.py` through Odoo shell. It seeds synthetic receipts, checks event totals and expiry, and exercises the access boundary with multiple companies.
