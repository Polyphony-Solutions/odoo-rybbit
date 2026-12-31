# Event and privacy contract

The browser contacts Odoo on the same origin. The page contains an inert marker only on eligible public routes. The JavaScript checks explicit optional-cookie consent before each request. The server checks it again. Withdrawing consent stops new collection. A datagram already admitted for an earlier action may complete. The integration creates no browser identifier or attribution cookie.

Odoo checks the public user, exact website domain, enabled flag, cookie bar, database binding, relay socket and neutralisation flag. GPC, DNT, known bots and previews suppress measurement. An exact public path allowlist excludes portal, account, checkout, payment, Sign, authentication, editor, backend, error destinations and receipt paths. Newly added paths require review. A user agent can conceal automation. Browser-supplied events remain observations and are unsuitable as proof of a business transaction.

The browser submits finite labels and a first-party CSRF token. For measurement requests it builds a same-origin referrer from the approved path and accepted campaign labels. Odoo uses it locally. Business forms keep their native authentication, validation and submission flow. Neither form fields nor browser headers pass to Rybbit.

Within the successful transaction, Odoo stores an ephemeral receipt with a random nonce, internal website key and finite event fields. After commit it sends only the nonce to a local non-blocking Unix datagram socket. The separate relay consumes a matching committed receipt once, checks its age (five seconds), database name and OID, website flag, cookie bar and neutralisation. It commits the claim before attempting HTTPS. The standard Odoo transient cleanup removes unclaimed rows on its own maintenance schedule. No component scans or drains saved receipts. Missing delivery, receiver outages and uncertain responses can undercount. There is no automatic retry. The business request performs local database work and does not wait for a receiver response.

The optional Web Analytics addon keeps daily counts by website, event, approved source, content key and placement. A successful receipt claim increments one bucket in the same transaction. Odoo maintenance expires buckets older than the 90-day reporting window. [Dashboard guide](WEB-ANALYTICS.md)

| Signal | Counting rule |
|---|---|
| `pageview` | One initial event per eligible document, after consent. A new navigation or reload is another pageview. |
| `article_engaged` | Once after 30 seconds of visible, focused page time and the article midpoint has entered or passed the viewport while the body is visible. Focus is a proxy for reading. |
| `cta_clicked` | A trusted click on an approved action and placement. |
| `form_started` | First trusted pointer, keyboard or input interaction on each marked form. |
| `validation_blocked` | Native HTML constraint validation failure, grouped per form in one event-loop turn. Categories are required, format or other. Server rejection is separate. |
| `generate_lead` | The native website CRM handler returned a new record ID and its transaction committed. The ID stays in Odoo. |
| `booking_confirmed` | A calendar event was created in the booked state by the public appointment submit route. Reschedules, pending requests, later staff confirmations and receipt loads are outside this definition. |
| `topic_selected` | A trusted click on an approved topic. |
| `media_started`, `media_completed` | A marked control was deliberately activated and its media started within three seconds. Completion requires the native ended event. Each fires at most once per player. Autoplay and loops are excluded. |

## Mark up reviewed public content

The finite vocabulary and exact path map live in `addons/website_rybbit/policy.py`. The reference paths include home, contact, services, booking index and a buyer-guide article. Bind the actual published URLs in a source-reviewed site adaptation. Include translated paths explicitly. Avoid generic slug, record-ID and path-prefix rules. Keep deployment-specific content maps private where appropriate.

```html
<article data-rb-article-body="">…</article>
<a href="/contactus" data-rb-action="contact" data-rb-placement="article">Contact us</a>
<form data-rb-form="">…</form>
<button data-rb-topic="integration">Integration</button>
<button data-rb-play="" aria-controls="overview-player">Play overview</button>
<video id="overview-player" data-rb-media="overview" controls></video>
```

The media control belongs to the site and must actually play the referenced media. The integration observes playback and never initiates it. Automatic links, form labels, validation messages, field values, media titles and URLs are outside the wire contract.

## Interpret the numbers

Approved tags distinguish LinkedIn personal and company posts, the Odoo directory, roadshows and partner referrals. Medium and campaign each use a separate finite vocabulary. Untagged and unrecognised values become `unknown`. An untagged visit cannot establish a direct visit. A tagged landing and a later untagged conversion have separate counts. The appointment bridge records the confirmed booking under the booking class with unknown acquisition dimensions.

Rybbit receives a configured site ID, event type, synthetic pathname, JSON-encoded finite properties and a custom event name where applicable. Its network peer is the relay. It sees the relay IP and constant service user agent. Visitor IP, real page URL, query, referrer, language, screen size, cookies, form data, business IDs, replay and identify calls are absent. Rybbit may construct service-level visitors or sessions from its own ingest metadata. Use event totals and dimensions. Unique people, linked buyer journeys and causal attribution cannot be inferred from this relay.

Held conversations, qualification, proposals, wins and reported first source or influence remain CRM measures. Compare those aggregates by a documented period and basis. This connector supplies no join key to an individual.

The Odoo theme and other addons have their own network behaviour. A synthetic stock Odoo 20 theme attempted a Google Fonts stylesheet request in the network-isolated browser fixture. Native Odoo also requested its own first-party website tracking route. Inventory these independently when reviewing the whole site. The connector adds neither request.
