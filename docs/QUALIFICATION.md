# Release candidate qualification

Odoo 20.0-20261203, PostgreSQL 16 and Chromium 156 were used with fictional data. The native Odoo image digest was `sha256:d6055b1c76fab523e9e441c8ce89d8392c634a18f28f604ad4b4d89c9dcff11b`. Runtime tests used isolated loopback networking, a Unix socket and an in-process mock HTTPS receiver.

| Scope | Evidence |
|---|---|
| Community | Fresh core and CRM installation, Enterprise absent, per-website flag off by default. Native public, staff and empty recordsets, origin mismatch and neutralisation gates passed. |
| Enterprise | Core, CRM and booking bridge installed against separately supplied licensed addons. The administrator’s composed settings view contains the field. The public user cannot read its model field. |
| Browser | The rendered native banner permitted same-document opt-in. No connector POST preceded consent. A trusted CTA followed one pageview. Withdrawal suppressed further CTA events. The stock theme attempted two external font stylesheet requests in the isolated run. |
| Native HTTP | Separate website and private paths excluded. DNT, GPC, bot and prefetch requests omitted the marker. Consent was rechecked on submission. Browser attempts to submit native conversion names produced no receipt. |
| Business transactions | A native public form created a CRM lead. A native booked appointment created a calendar event. Each dispatched once. Loading the success or booking receipt page generated no conversion. A CRM lead still succeeded with the relay socket removed. |
| Receiver and database | The dedicated role consumed a matching committed receipt once. A duplicate nonce, rolled-back row, expired receipt and disabled website could not dispatch. Receiver success, rejection, redirect and ambiguous timeout paths were checked with mocked HTTPS. |
| Lifecycle | Neutralising a synthetic database copy left no enabled websites or retained receipts. Both bridges and the core uninstalled. |
| Offline contract | Seven Python tests and five deterministic Node tests passed. They exercise the finite event schema, transport payloads, privacy signals, article timing, form and CTA behaviour, withdrawal and deliberate media playback. |

## Open gates

Actual storage and dashboard reporting on a self-hosted Rybbit v2.10.0 receiver remain unverified. The public API can accept an event that the site excludes. Commission the separate receiver before reporting coverage. Qualify deployment-specific routes, old consent choices, proxy caching, translations, data retention and the production restore fence. Record DNS and TLS policy and the actual downstream payloads at commissioning.

The settings check covers the native view definition and access. No full screen-reader or accessibility conformance assessment was performed. A marked synthetic CTA exercised browser instrumentation. The operator must check actual site markup and business journeys. Real conversations and commercial outcomes require Odoo evidence. Publication requires the owner’s provenance review and approval.
