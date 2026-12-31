/** @odoo-module ignore **/
(() => {
    function start() {
        const marker = document.querySelector("#rybbit-public");
        if (!marker || marker.dataset.started || window.top !== window.self) return;
        if (performance.getEntriesByType?.("navigation")[0]?.responseStatus >= 400) return;
        const original = location.href;
        let denied = false;
        function allowed() {
            if (denied || location.href !== original || location.hash || navigator.globalPrivacyControl ||
                navigator.doNotTrack === "1" || document.prerendering) return false;
            try {
                const cookie = document.cookie.split(/;\s*/).find(v => v.startsWith("website_cookies_bar="));
                return JSON.parse(decodeURIComponent(cookie.split("=").slice(1).join("="))).optional === true;
            } catch { return false; }
        }
        const referrer = new URL(location.pathname, location.origin);
        const dimensions = {
            utm_source: ["linkedin_personal", "linkedin_company", "odoo_directory", "roadshow", "partner"],
            utm_medium: ["social", "directory", "event", "referral"],
            utm_campaign: ["awareness", "buyer_guide", "events"],
        };
        for (const [key, value] of new URL(original).searchParams) {
            if (!Object.hasOwn(dimensions, key)) return;
            if (dimensions[key].includes(value)) referrer.searchParams.set(key, value);
        }
        function send(name, detail = {}) {
            if (!allowed()) return;
            const body = new URLSearchParams({name, detail: JSON.stringify(detail), csrf_token: marker.dataset.csrf});
            fetch("/website/rybbit/event", {method: "POST", body, mode: "same-origin", credentials: "same-origin",
                referrer: referrer.href, referrerPolicy: "same-origin", cache: "no-store", redirect: "error", keepalive: true}).catch(() => {});
        }
        document.addEventListener("optionalCookiesDenied", () => { denied = true; });
        if (!allowed()) {
            document.addEventListener("optionalCookiesAccepted", () => {
                // The native banner persists the choice as its modal finishes closing.
                for (const ms of [100, 500, 1200]) setTimeout(start, ms);
            }, {once: true});
            return;
        }
        marker.dataset.started = "1";
        send("pageview");
        const started = new WeakSet();
        document.addEventListener("click", ev => {
            const el = ev.target.closest?.("[data-rb-action][data-rb-placement]");
            if (ev.isTrusted && el && ["contact", "book", "read"].includes(el.dataset.rbAction) &&
                ["header", "article", "footer", "hero"].includes(el.dataset.rbPlacement)) send("cta_clicked", {action: el.dataset.rbAction, placement: el.dataset.rbPlacement});
        });
        const armed = new WeakMap(), playing = new WeakSet(), completed = new WeakSet();
        document.addEventListener("click", ev => {
            if (!ev.isTrusted || !allowed()) return;
            const topic = ev.target.closest?.("[data-rb-topic]")?.dataset.rbTopic;
            if (["implementation", "integration", "support"].includes(topic)) send("topic_selected", {topic});
            const control = ev.target.closest?.("[data-rb-play][aria-controls]");
            if (!control) return;
            const media = document.getElementById(control.getAttribute("aria-controls"));
            if (media && ["VIDEO", "AUDIO"].includes(media.tagName) && !media.autoplay && !media.loop &&
                ["overview", "walkthrough"].includes(media.dataset.rbMedia)) armed.set(media, performance.now());
        });
        document.addEventListener("playing", ev => {
            const media = ev.target;
            if (!ev.isTrusted || !armed.has(media) || performance.now() - armed.get(media) > 3000 ||
                media.autoplay || media.loop || playing.has(media)) return;
            armed.delete(media);
            playing.add(media);
            send("media_started", {media: media.dataset.rbMedia});
        }, true);
        document.addEventListener("ended", ev => {
            const media = ev.target;
            if (ev.isTrusted && playing.has(media) && !completed.has(media) && !media.loop && !media.autoplay) {
                completed.add(media);
                send("media_completed", {media: media.dataset.rbMedia});
            }
        }, true);
        function formStart(ev) {
            const form = ev.target.closest?.("form[data-rb-form]");
            if (ev.isTrusted && form && !started.has(form)) {
                started.add(form);
                send("form_started");
            }
        }
        document.addEventListener("pointerdown", formStart);
        document.addEventListener("keydown", formStart);
        document.addEventListener("input", formStart);
        const blocked = new WeakSet();
        document.addEventListener("invalid", ev => {
            const form = ev.target.closest?.("form[data-rb-form]");
            if (!ev.isTrusted || !form || blocked.has(form)) return;
            blocked.add(form);
            setTimeout(() => blocked.delete(form), 0);
            const state = ev.target.validity;
            send("validation_blocked", {category: state.valueMissing ? "required" :
                state.typeMismatch || state.patternMismatch ? "format" : "other"});
        }, true);
        const article = document.querySelector("[data-rb-article-body]");
        if (marker.dataset.page !== "article" || !article) return;
        let elapsed = 0, halfway = false, last = performance.now(), active = false;
        function tick() {
            const now = performance.now();
            if (active && allowed()) elapsed += Math.min(now - last, 1000);
            last = now;
            active = !document.hidden && document.hasFocus() && allowed();
            const rect = article.getBoundingClientRect();
            if (active && rect.height > 0 && rect.top < innerHeight && rect.bottom > 0 &&
                rect.top + rect.height / 2 <= innerHeight) halfway = true;
            if (elapsed >= 30000 && halfway) {
                clearInterval(timer);
                if (!finished) { finished = true; send("article_engaged"); }
            }
        }
        let finished = false;
        const timer = setInterval(tick, 500);
        for (const name of ["focus", "blur", "visibilitychange"]) window.addEventListener(name, tick, true);
        tick();
    }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start, {once: true});
    else start();
})();
