<img src="brand/polyphony-navy.gif" alt="Polyphony Solutions" width="180" height="180">

# Website measurement for Odoo 20 and Rybbit

**[Beta 2](https://github.com/Polyphony-Solutions/odoo-rybbit/releases/tag/v20.0.1.0.0-beta.2)** is available for evaluation on Odoo 20.

Count the public content and actions that precede enquiries and bookings. Each website starts with measurement switched off. The integration uses Odoo’s native cookie choice and sends a small event contract to a separately operated Rybbit server.

| Addon | Purpose | Dependencies |
|---|---|---|
| `website_rybbit` | Public pageviews, reading, calls to action, forms and optional topics or media | Odoo Website, Community or Enterprise |
| `website_rybbit_crm` | Count a successfully created lead from a public website form | Core and Website CRM |
| `website_rybbit_booking` | Count a booked appointment created by a public appointment submission | Core and licensed Website Appointments |
| `website_rybbit_dashboard` | **Web Analytics** dashboard for traffic, content, sources, enquiries and bookings | Core and Odoo Dashboards (Community or Enterprise) |

Open **Website → Reporting → Web Analytics** after installing the optional dashboard. Existing relay installations must apply the updated claim function to start counting. [Dashboard guide](docs/WEB-ANALYTICS.md)

In **Website → Configuration → Settings**, select the website and find **Rybbit public website measurement** under **Tracking & SEO**. An administrator can save the setting independently for each site. The cookie bar, exact website domain and operator-managed relay must also be present.

- [Configure an isolated installation](docs/OPERATOR.md)
- [Event definitions and privacy boundaries](docs/DATA-FLOW.md)
- [Source and licence inventory](docs/PROVENANCE.md)
- [Beta 1 qualification](docs/QUALIFICATION.md)
- [Run the native synthetic journey](tests/native/README.md)

Run the offline contracts from the repository root with Python 3.11+ and Node 18+.

```sh
python3 -m unittest discover -s tests -v
node --test tests/browser.test.cjs
```

Maintained by Polyphony Solutions Ltd. The source uses LGPL-3.0-only, represented by `LGPL-3` in Odoo. See [the licence](LICENSE).
