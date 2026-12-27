from pathlib import Path

# The static pages in dist/ are the source of truth for content. This guard
# keeps the contextual internal link on the patch-notes page across rebuilds.

page = Path("dist/patch-notes/index.html")
link = '<a href="/mods/">teamfight manager 2 mods</a>'

if page.exists():
    html = page.read_text(encoding="utf-8")
    if link not in html:
        marker = '<p class="lead">Track Early Access patch changes and flag which meta pages need review.</p>'
        if marker in html:
            html = html.replace(
                marker,
                marker
                + '<p>Tuning the current patch? The '
                + link
                + ' guide covers install steps and load-order fixes.</p>',
            )
            page.write_text(html, encoding="utf-8")

print("Static site is generated in dist/")
