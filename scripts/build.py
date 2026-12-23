#!/usr/bin/env python3
"""Static build for teamfightmanager2.org (output: dist/).

Patches every dist/**/*.html page, without changing page content or URLs:
  * injects the Shipsite analytics loaders (Plausible, GA4 gtag, Microsoft
    Clarity) via document.createElement('script'), using the ids stored in
    Shipsite's site settings (analyticsTags) for this site;
  * injects a Content-Security-Policy meta tag allowing those tags and their
    script/reporting hosts;
  * makes sure each page loads the shared measurement helper /app.js.

Also emits dist/app.js: one shared helper that reports page_view and the
plan's key events only when each actually happens and posts every event to
POST /api/_site/events.

The build is idempotent: previously injected shipsite blocks and any stale
vendor loader (for example an older Clarity id committed in a built page) are
removed before the current loaders are written, so rebuilds never double-load
a tag. POST /api/_site/events and the site's D1 shipsite_events table are
served by the Shipsite Worker outside this repository; this script adds only
the browser side that reports to that route.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

# Shipsite site settings (analyticsTags) for this site, stored here by the
# build; never scraped from an older patch or a settings API.
PLAUSIBLE_SRC = "https://plausible.shipsolo.io/js/script.js"
PLAUSIBLE_DOMAIN = "teamfightmanager2.org"
GA4_ID = "G-NEXR9WCH7D"
CLARITY_ID = "zxgc59pocn"
EVENTS_ENDPOINT = "/api/_site/events"

CSP = "; ".join([
    "script-src 'self' 'unsafe-inline' https://plausible.io "
    "https://plausible.shipsolo.io https://www.googletagmanager.com "
    "https://www.google-analytics.com https://*.google-analytics.com "
    "https://www.clarity.ms https://*.clarity.ms",
    "connect-src 'self' https://plausible.io "
    "https://plausible.shipsolo.io https://www.googletagmanager.com "
    "https://www.google-analytics.com https://*.google-analytics.com "
    "https://www.clarity.ms https://*.clarity.ms",
    "img-src 'self' data: https://www.google-analytics.com "
    "https://*.google-analytics.com https://www.clarity.ms "
    "https://*.clarity.ms https://plausible.io https://plausible.shipsolo.io",
])
CSP_META = '<meta id="shipsite-csp" http-equiv="Content-Security-Policy" content="' + CSP + '">'

STALE_VENDOR_HINTS = (
    "clarity.ms/tag/",
    "googletagmanager.com/gtag/js",
    "plausible.io/js/script",
    "plausible.shipsolo.io/js/script",
)

ANALYTICS_LOADER = """<script data-shipsite-analytics="1">
(function () {
  function load(src, attrs) {
    var s = document.createElement('script');
    s.async = true;
    s.src = src;
    for (var k in (attrs || {})) s.setAttribute(k, attrs[k]);
    (document.head || document.documentElement).appendChild(s);
  }
  // Plausible: the data-domain attribute scopes this beacon to the site.
  window.plausible = window.plausible || function () {
    (window.plausible.q = window.plausible.q || []).push(arguments);
  };
  load('@PLAUSIBLE_SRC@', { 'data-domain': '@PLAUSIBLE_DOMAIN@' });

  // GA4 gtag: initialize exactly once per page load. The guard is an
  // in-memory flag set before any network work, so a failed gtag.js load or
  // settings request can never re-run gtag('config', ...).
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  window.__tfm2Ga4 = window.__tfm2Ga4 || {};
  if (!window.__tfm2Ga4['@GA4_ID@']) {
    window.__tfm2Ga4['@GA4_ID@'] = true;
    window.gtag('js', new Date());
    window.gtag('config', '@GA4_ID@', { send_page_view: false });
    load('https://www.googletagmanager.com/gtag/js?id=@GA4_ID@');
  }

  // Microsoft Clarity session replay.
  window.clarity = window.clarity || function () {
    (window.clarity.q = window.clarity.q || []).push(arguments);
  };
  load('https://www.clarity.ms/tag/@CLARITY_ID@');
})();
</script>"""

APP_JS = """/* Shipsite measurement helper - emitted by scripts/build.py (one shared file).
   Reports page_view and the plan's key events only when each actually happens,
   forwards them to Plausible / GA4 / Clarity, and posts every event to
   POST /api/_site/events as {name, path, props, sid}.

   Privacy: aggregate mode is the default - anonymous counts, no sid, nothing
   kept in the browser. In "session" mode (window.SHIPSITE_ANALYTICS_MODE ===
   'session') nothing is sent until the consent control dispatches
   CustomEvent('shipsite:analytics-consent', {detail: true}); sid is then 16
   hex characters in sessionStorage, renewed per tab, dropped after 30 idle
   minutes, and withdrawable via shipsitedata.allowMeasurement(false).
*/
(function () {
  'use strict';
  if (window.__tfm2SiteEvents) return;
  window.__tfm2SiteEvents = true;

  var ENDPOINT = '/api/_site/events';
  var MODE = (window.SHIPSITE_ANALYTICS_MODE || 'aggregate').toLowerCase();
  var MOMENTS = { wait: 1, limit: 1, result: 1, export: 1, return: 1, page: 1 };
  var NEXT = { play: 1, download: 1, adjust: 1, retry: 1, another: 1, leave: 1 };
  var JOB_KEYS = ['lane', 'dur_s', 'fmt', 'kbps', 'use'];
  var NAME_RE = /^[a-z][a-z0-9_]{1,39}$/;
  // Server-only steps: a browser never reports checkouts or payments.
  var SERVER_ONLY = {
    checkout_started: 1, checkout_completed: 1, checkout_error: 1,
    checkout_expired: 1, payment_failed: 1, purchase: 1, refund: 1, paid_task: 1
  };
  var sent = Object.create(null);
  var pending = [];
  var consented = MODE !== 'session';
  var sid = '';
  var attempt = 0;
  var job = null; // this page load's one task, described without its content
  var paywallsShown = null;

  function hex16() {
    var buf = new Uint8Array(8);
    crypto.getRandomValues(buf);
    var out = '';
    for (var i = 0; i < buf.length; i++) out += ('0' + buf[i].toString(16)).slice(-2);
    return out;
  }
  function isHex16(v) { return typeof v === 'string' && /^[0-9a-f]{16}$/.test(v); }

  function takeSid() {
    try {
      var raw = sessionStorage.getItem('shipsite_sid');
      if (raw) {
        var kept = JSON.parse(raw);
        if (kept && isHex16(kept.sid) && Date.now() - kept.at < 30 * 60 * 1000) {
          kept.at = Date.now();
          sessionStorage.setItem('shipsite_sid', JSON.stringify(kept));
          return kept.sid;
        }
      }
      var fresh = hex16();
      sessionStorage.setItem('shipsite_sid', JSON.stringify({ sid: fresh, at: Date.now() }));
      return fresh;
    } catch (e) {
      return '';
    }
  }

  if (MODE === 'session') {
    window.addEventListener('shipsite:analytics-consent', function (e) {
      consented = !!(e && e.detail);
      if (consented) {
        sid = takeSid();
        var item;
        while ((item = pending.shift())) post(item[0], item[1]);
      } else {
        sid = '';
        pending = [];
        try { sessionStorage.removeItem('shipsite_sid'); } catch (err) {}
      }
    });
  }

  function cleanProps(props) {
    var out = {};
    for (var k in (props || {})) {
      var v = props[k];
      var t = typeof v;
      if (v === null || v === undefined) continue;
      if (t === 'number' && isFinite(v)) out[k] = v;
      else if (t === 'boolean') out[k] = v;
      else if (t === 'string' && v) out[k] = v.slice(0, 80);
    }
    return out;
  }

  function forward(name, props) {
    try {
      if (typeof window.gtag === 'function') {
        if (name === 'page_view') {
          window.gtag('event', 'page_view', { page_path: location.pathname, page_title: document.title });
        } else {
          window.gtag('event', name, props);
        }
      }
      // The Plausible beacon records page_view by itself; forward the rest as named events.
      if (name !== 'page_view' && typeof window.plausible === 'function') {
        window.plausible(name, { props: props });
      }
      if (typeof window.clarity === 'function') {
        window.clarity('event', name);
        window.clarity('set', 'funnel_step', name);
      }
    } catch (e) {}
  }

  function post(name, props) {
    if (MODE === 'session' && !consented) {
      pending.push([name, props]);
      return;
    }
    var body = JSON.stringify({ name: name, path: location.pathname, props: props, sid: sid || '' });
    try {
      if (navigator.sendBeacon && navigator.sendBeacon(ENDPOINT, new Blob([body], { type: 'application/json' }))) return;
    } catch (e) {}
    try {
      fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: body, keepalive: true });
    } catch (e) {}
  }

  function track(name, props) {
    if (!NAME_RE.test(name) || SERVER_ONLY[name]) return;
    props = cleanProps(props);
    try {
      (window.__shipsiteEvents = window.__shipsiteEvents || []).push({
        name: name, path: location.pathname, at: new Date().toISOString(), props: props
      });
    } catch (e) {}
    forward(name, props);
    post(name, props);
  }

  // page_view: once per actual page view; entrance props only when it opens a visit.
  function pageView() {
    if (sent.page_view) return;
    sent.page_view = true;
    var nav = null;
    try { nav = performance.getEntriesByType('navigation')[0]; } catch (e) {}
    var reload = !!(nav && nav.type === 'reload');
    var ref = '';
    try {
      if (document.referrer) {
        var host = new URL(document.referrer).hostname;
        if (host && host !== location.hostname) ref = host;
      }
    } catch (e) {}
    var props = {};
    if (!reload && (!document.referrer || ref)) {
      props.entrance = true;
      if (ref) props.referrer = ref;
      try {
        var q = new URLSearchParams(location.search);
        ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content'].forEach(function (k) {
          var v = q.get(k);
          if (v && /^[A-Za-z0-9_.:-]{1,60}$/.test(v)) props[k] = v.toLowerCase();
        });
      } catch (e) {}
    }
    track('page_view', props);
  }

  // task_start / task_complete / task_error come from the data-capability +
  // data-operation root's data-state, or from shipsitedata.track(name, props)
  // for instant actions; never from a render or a restored result.
  function reasonOf(el) {
    var r = el.getAttribute('data-task-reason') || el.getAttribute('data-error') || '';
    return String(r).slice(0, 40);
  }
  function applyState(el) {
    var st = el.getAttribute('data-state') || '';
    if (!st) return;
    if (st === 'working') {
      if (job && job.open) return;
      var retried = !!(job && job.outcome);
      attempt += 1;
      job = { open: true, startedAt: Date.now(), outcome: '', reason: '', jobSent: false };
      var p = retried ? { retry: true } : {};
      if (MODE === 'session' && consented) p.attempt_id = 'at' + attempt; // in-memory only
      track('task_start', p);
    } else if (st === 'success' || st === 'result') {
      if (job && job.open) {
        job.open = false;
        job.outcome = 'ok';
        job.ms = Date.now() - job.startedAt;
        track('task_complete', {});
      }
    } else if (st === 'error') {
      if (job && job.open) {
        job.open = false;
        job.outcome = 'error';
        job.ms = Date.now() - job.startedAt;
        job.reason = reasonOf(el);
        track('task_error', job.reason ? { reason: job.reason } : {});
      }
    }
  }
  function scanStates() {
    try {
      var els = document.querySelectorAll('[data-capability][data-operation][data-state]');
      for (var i = 0; i < els.length; i++) applyState(els[i]);
    } catch (e) {}
  }

  // tool_job: once per job, only at the visitor's first action after the
  // result or the failure; short scalar props only, never file names or input.
  function toolJob(next, extra) {
    if (!job || job.open || job.jobSent || !NEXT[next]) return;
    var k;
    if (extra) for (k in extra) if (JOB_KEYS.indexOf(k) !== -1) job[k] = extra[k];
    var p = { next: next, outcome: job.outcome === '' ? 'stopped' : job.outcome };
    if (job.reason) p.reason = job.reason;
    if (typeof job.ms === 'number') p.ms = job.ms;
    for (var i = 0; i < JOB_KEYS.length; i++) {
      k = JOB_KEYS[i];
      if (job[k] !== undefined && job[k] !== null && job[k] !== '') p[k] = job[k];
    }
    track('tool_job', p);
    job.jobSent = true;
  }
  window.addEventListener('pagehide', function () {
    try { toolJob('leave'); } catch (e) {}
  });

  // export / cta_click / paywall_shown: only on the actual press or a marked
  // card actually being seen; unmarked or invalid moments are not counted.
  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    try {
      if (t.closest('a[download], [data-shipsite-export]')) {
        if (job && !job.open && !job.jobSent) toolJob('download');
        track('export', {});
        return;
      }
      var cta = t.closest('[data-shipsite-cta]');
      if (cta) {
        var card = cta.closest('[data-shipsite-paywall]') || cta;
        var moment = card.getAttribute('data-shipsite-moment') || '';
        if (!MOMENTS[moment]) return;
        var p = { moment: moment, offer_id: card.getAttribute('data-shipsite-offer') || '' };
        var variant = cta.getAttribute('data-shipsite-variant') || card.getAttribute('data-shipsite-variant') || '';
        if (variant) p.variant = variant;
        track('cta_click', p);
      }
    } catch (err) {}
  }, true);

  function paywallShown(el) {
    if (!paywallsShown) paywallsShown = new Set();
    if (paywallsShown.has(el)) return;
    paywallsShown.add(el);
    var moment = el.getAttribute('data-shipsite-moment') || '';
    if (!MOMENTS[moment]) return; // QA reads a paywall without a valid moment as unmarked
    var p = { moment: moment, offer_id: el.getAttribute('data-shipsite-offer') || '' };
    var variant = el.getAttribute('data-shipsite-variant') || '';
    if (variant) p.variant = variant;
    track('paywall_shown', p);
  }
  function watchPaywalls() {
    try {
      var els = document.querySelectorAll('[data-shipsite-paywall]');
      if (!els.length) return;
      if (typeof IntersectionObserver !== 'function') {
        for (var i = 0; i < els.length; i++) paywallShown(els[i]);
        return;
      }
      var io = new IntersectionObserver(function (entries) {
        for (var i = 0; i < entries.length; i++) {
          if (entries[i].isIntersecting) {
            paywallShown(entries[i].target);
            io.unobserve(entries[i].target);
          }
        }
      }, { threshold: 0.4 });
      for (var j = 0; j < els.length; j++) io.observe(els[j]);
    } catch (e) {}
  }

  function allowMeasurement(on) {
    try {
      window.dispatchEvent(new CustomEvent('shipsite:analytics-consent', { detail: !!on }));
    } catch (e) {}
  }

  window.shipsitedata = { track: track, toolJob: toolJob, allowMeasurement: allowMeasurement };

  function start() {
    pageView();
    scanStates();
    watchPaywalls();
    try {
      new MutationObserver(scanStates).observe(document.documentElement, {
        subtree: true, attributes: true, attributeFilter: ['data-state']
      });
    } catch (e) {}
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
"""


def render_loader() -> str:
    return (
        ANALYTICS_LOADER
        .replace("@PLAUSIBLE_SRC@", PLAUSIBLE_SRC)
        .replace("@PLAUSIBLE_DOMAIN@", PLAUSIBLE_DOMAIN)
        .replace("@GA4_ID@", GA4_ID)
        .replace("@CLARITY_ID@", CLARITY_ID)
    )


def inject_in_head(html: str, snippet: str) -> str:
    if "</head>" in html:
        return html.replace("</head>", snippet + "\n</head>", 1)
    match = re.search(r"<body\b[^>]*>", html)
    if match:
        return html[: match.end()] + "\n" + snippet + html[match.end():]
    return html


def patch_html(html: str) -> str:
    # Drop our previous injections first, then any remaining stale vendor
    # loader (for example an older Clarity id committed in a built page).
    # The JSON-LD block and the /app.js reference are untouched.
    html = re.sub(r'<script data-shipsite-analytics="1">[\s\S]*?</script>', "", html)
    html = re.sub(r'<meta id="shipsite-csp"[^>]*>', "", html)

    def drop_stale_vendor(match):
        block = match.group(0)
        for hint in STALE_VENDOR_HINTS:
            if hint in block:
                return ""
        return block

    html = re.sub(r"<script\b[^>]*>[\s\S]*?</script>", drop_stale_vendor, html)
    html = inject_in_head(html, CSP_META + "\n" + render_loader())
    if "/app.js" not in html:
        html = inject_in_head(html, '<script src="/app.js" defer></script>')
    return html


def main() -> None:
    DIST.mkdir(parents=True, exist_ok=True)
    pages = sorted(p for p in DIST.rglob("*.html") if p.is_file())
    changed = 0
    for page in pages:
        original = page.read_text(encoding="utf-8")
        patched = patch_html(original)
        if 'data-shipsite-analytics="1"' not in patched:
            print("warning: no head/body anchor found in " + str(page))
        if patched != original:
            page.write_text(patched, encoding="utf-8")
            changed += 1
    (DIST / "app.js").write_text(APP_JS, encoding="utf-8")
    print(
        "patched %d/%d dist page(s) with Plausible/GA4/Clarity loaders + CSP; "
        "event helper written to dist/app.js (POST %s)"
        % (changed, len(pages), EVENTS_ENDPOINT)
    )


if __name__ == "__main__":
    main()
