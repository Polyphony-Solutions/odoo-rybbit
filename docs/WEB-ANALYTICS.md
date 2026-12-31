# Web Analytics

Open **Website → Reporting → Web Analytics** or **Dashboards → Web Analytics**. Website designers and settings administrators can read counts for the companies they have selected.

| Panel | Question it answers |
|---|---|
| Page views by day | How many consented public page views did the relay claim on each UTC day? |
| Content engagement | Which approved content keys recorded page views, engaged reads or CTA clicks? |
| Enquiries and confirmed bookings | How many native lead and booking events did the relay claim for each observed source? |
| Activity by source | Which sources recorded each event, including form starts and validation blocks? |

Open **Website → Reporting → Web Analytics Detail** to filter by website or date. Use the pivot controls to break down clicks by placement. Unknown source includes untagged visits. The totals measure events, so repeated legitimate actions can contribute multiple times.

## Enable reporting

Install **Polyphony | Web Analytics** (`website_rybbit_dashboard`). Apply the current `relay/claim.sql` as the database owner. Existing Beta 1 installations can apply it again with the existing relay role. This replaces the function within one database transaction and preserves the worker interface. Keep the configured Rybbit receiver and consent controls in place.

Reporting starts with the first eligible relay claim after both steps. Earlier receipts have no permanent history to import. An empty dashboard is expected before the first claim. Verify the selected company, website measurement setting, consent choice, relay and claim function if an expected count is missing.

A claim increments one daily bucket even if the subsequent HTTPS request fails. Duplicate claims and rolled-back transactions add nothing. Confirm downstream ingestion in Rybbit. The dashboard stores only a website key, UTC day, finite event dimensions and count. Odoo's scheduled maintenance removes days outside the most recent 90 UTC dates. Uninstalling the dashboard removes its local history. The relay can continue to operate without the dashboard.

## Beta 2 verification

The dashboard installed in an isolated Odoo 20 Community database. A signed-in Chromium session displayed the four panels with synthetic data. The conversions panel showed one enquiry and one confirmed booking and excluded page views and CTA clicks. Native checks covered duplicate claims, transaction rollback, company boundaries, reader permissions, expiry and dashboard removal. The Beta 1 claim function upgraded in place. The restricted relay role could still claim a receipt after the dashboard was uninstalled.
