# Source and licence inventory

Polyphony Solutions Ltd commissioned this independently authored Odoo integration. Its addon code, browser observer, relay and synthetic tests were written for this project. The source licence is **LGPL-3.0-only**. Each addon declares Odoo’s `LGPL-3` value. The standard licence text is included. The included GPL text supplies the base terms referenced by LGPLv3. [LGPL text](../LICENSE) · [GPL text](../LICENSES/GPL-3.0.txt) · [SPDX LGPL-3.0-only](https://spdx.org/licenses/LGPL-3.0-only.html)

| Input | Use and distribution boundary |
|---|---|
| Rybbit v2.10.0, commit `333fd111385d265c6cc7784b97a0aa3aa3e39f45` | Reviewed tracking endpoint, payload schema and response behaviour. Its repository carries AGPLv3. This package contains no Rybbit script, SDK, source, image or server. |
| Odoo Community 20.0, API reference `98e979869aeda0269bb6837f868ce9965bdc3d19` | Referenced website layout, settings, cookie consent and the public form interface. Runtime dependency is obtained separately. |
| Odoo Enterprise 20.0 appointment interface | Used model fields and public submission interface for the optional bridge. Licensed runtime required separately. No Enterprise implementation, fixtures or assets are distributed. |
| Python standard library and psycopg2 | External relay runtime dependencies. No vendored libraries. |
| Polyphony name and colours | Original typesetting and PS monogram created for this package, using navy, teal and paper. The branding identifies the maintainer. The README uses the original animated Polyphony Solutions logo supplied by the maintainer for public repository branding. |
| Synthetic tests | Fictional hosts, inputs, site IDs and contacts. No customer mappings, private source excerpts, production records or credentials. |

The stock script’s configuration fallback can enable pageview, SPA, query and outbound capture. This integration builds its own finite payload. The pinned endpoint accepts `pageview` and `custom_event`, with a stringified JSON `properties` field. The integration uses only `POST /api/track`. [Tracking script](https://rybbit.com/docs/script) · [Pinned receiver schema](https://github.com/rybbit-io/rybbit/blob/333fd111385d265c6cc7784b97a0aa3aa3e39f45/server/src/services/tracker/trackingPayload.ts) · [Pinned route registration](https://github.com/rybbit-io/rybbit/blob/333fd111385d265c6cc7784b97a0aa3aa3e39f45/server/src/index.ts) · [Receiver licence](https://github.com/rybbit-io/rybbit/blob/333fd111385d265c6cc7784b97a0aa3aa3e39f45/LICENSE.md)

Beta 1 is the first public release. This inventory records its implementation inputs and distribution scope. It does not establish clearance for any third-party deployment, trademark licence or future bundled distribution.

## Push identity

The maintainer checkout uses an opt-in pre-push hook in `.githooks`. It checks the exact organisation repository URL, configured SSH transport and the live GitHub SSH greeting for `PS-LAustin`. A new clone must configure its own hooks path and trusted SSH alias. Local hooks are client controls. Review authenticated GitHub push/audit evidence separately from the author and committer on any future release.
