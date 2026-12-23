"""Build the static site output in dist/.

The dist/ pages are the checked-in source of the site. This build
post-processes every dist page so the production deployment loads the
measurement vendors the live page was missing (Plausible, Google Analytics 4
through gtm.js, Microsoft Clarity) exactly once and only on the production
host. The injection is idempotent: a build-time marker keeps the block from
being written twice, and each vendor loader inside the block checks at run
time that the vendor is not already initialized, so an existing loader is
never duplicated. The analyticsTags values are kept directly in this
production code; no settings lookup is involved.
"""

import pathlib
import re

DIST = pathlib.Path(__file__).resolve().parent.parent / "dist"

# analyticsTags for this site (production ids, no settings lookup).
GA4_TAG = "G-NEXR9WCH7D"
CLARITY_ID = "zxgc59pocn"
PLAUSIBLE_SRC = "https://plausible.shipsolo.io/js/script.js"
PLAUSIBLE_DOMAIN = "teamfightmanager2.org"
PRODUCTION_HOST = "teamfightmanager2.org"

CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://www.googletagmanager.com "
    "https://www.clarity.ms https://plausible.shipsolo.io; "
    "connect-src 'self' https://plausible.shipsolo.io "
    "https://*.google-analytics.com https://*.analytics.google.com "
    "https://www.googletagmanager.com https://*.clarity.ms; "
    "img-src 'self' data: https://*.google-analytics.com "
    "https://*.analytics.google.com https://www.googletagmanager.com "
    "https://*.clarity.ms; "
    "style-src 'self' 'unsafe-inline'; "
    "object-src 'none'; base-uri 'self'; form-action 'self'"
)
CSP_META = '<meta http-equiv="Content-Security-Policy" content="' + CSP + '">'

ANALYTICS_TEMPLATE = """<!-- shipsite:analytics:production (injected by scripts/build.py) -->
<script type="text/javascript">
    (function () {
        var h = window.location.hostname;
        if (h !== "@@PROD_HOST@@" && h !== "www.@@PROD_HOST@@") return;
        var d = document;
        if (!d.querySelector('script[src*="@@PLAUSIBLE_SRC@@"]')) {
            var p = d.createElement("script");
            p.async = 1;
            p.src = "@@PLAUSIBLE_SRC@@";
            p.setAttribute("data-domain", "@@PLAUSIBLE_DOMAIN@@");
            d.head.appendChild(p);
        }
        if (!d.querySelector('script[src*="googletagmanager.com/gtm.js"]') && !window.__tfm2GtmLoaded) {
            window.__tfm2GtmLoaded = true;
            window.dataLayer = window.dataLayer || [];
            window.dataLayer.push({ "gtm.start": new Date().getTime(), event: "gtm.js" });
            var g = d.createElement("script");
            g.async = 1;
            g.src = "https://www.googletagmanager.com/gtm.js?id=@@GA4_TAG@@";
            d.head.appendChild(g);
        }
        if (!window.clarity) {
            (function (c, l, a, r, i, t, y) {
                c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments) };
                t = l.createElement(r); t.async = 1; t.src = "https://www.clarity.ms/tag/" + i;
                y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
            })(window, document, "clarity", "script", "@@CLARITY_ID@@");
        }
    })();
</script>"""

ANALYTICS_BLOCK = (
    ANALYTICS_TEMPLATE
    .replace("@@PROD_HOST@@", PRODUCTION_HOST)
    .replace("@@PLAUSIBLE_SRC@@", PLAUSIBLE_SRC)
    .replace("@@PLAUSIBLE_DOMAIN@@", PLAUSIBLE_DOMAIN)
    .replace("@@GA4_TAG@@", GA4_TAG)
    .replace("@@CLARITY_ID@@", CLARITY_ID)
)

# The pages shipped a legacy ungated Clarity snippet with a placeholder
# project id ("x08x2tlgk8"), which is why Clarity never loaded on the live
# site. It is removed (never duplicated): the unified block above installs
# Clarity once with the supplied analyticsTags id.
LEGACY_CLARITY_RE = re.compile(
    r'<script type="text/javascript">\s*\(function ?\(c,l,a,r,i,t,y\)\{'
    r'[^<]*?clarity\.ms/tag/\+i;\s*'
    r'y=l\.getElementsByTagName\(r\)\[0\];y\.parentNode\.insertBefore\(t,y\);\s*'
    r'\}\)\(window, document, "clarity", "script", "[^"]*"\);\s*</script>\s*',
    re.DOTALL,
)
# Fallback for a page whose snippet does not match the shape above: at least
# correct the placeholder id so the wrong Clarity project never initializes.
PLACEHOLDER_CLARITY_IDS = ('"x08x2tlgk8"', '"\\x08x2tlgk8"')


def add_csp(html):
    if "Content-Security-Policy" in html:
        return html
    return html.replace("</head>", "    " + CSP_META + "</head>", 1)


def add_analytics(html):
    if "shipsite:analytics:production" in html:
        return html
    return html.replace("</head>", ANALYTICS_BLOCK + "</head>", 1)


def build():
    if not DIST.is_dir():
        print("dist/ not found; nothing to process")
        return
    for page in sorted(DIST.rglob("*.html")):
        original = page.read_text(encoding="utf-8")
        html = original
        for placeholder in PLACEHOLDER_CLARITY_IDS:
            html = html.replace(placeholder, '"' + CLARITY_ID + '"')
        html = LEGACY_CLARITY_RE.sub("", html)
        html = add_csp(html)
        html = add_analytics(html)
        if html != original:
            page.write_text(html, encoding="utf-8")
            print("updated dist/" + page.relative_to(DIST).as_posix())
    print("Static site is generated in dist/")


if __name__ == "__main__":
    build()
