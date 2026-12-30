from pathlib import Path

# The static pages in dist/ are the source of truth for content. This guard
# keeps the contextual internal links on content pages across rebuilds.

link = '<a href="/mods/">teamfight manager 2 mods</a>'

patch_notes = Path("dist/patch-notes/index.html")
if patch_notes.exists():
    html = patch_notes.read_text(encoding="utf-8")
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
            patch_notes.write_text(html, encoding="utf-8")

guide = Path("dist/guide/index.html")
if guide.exists():
    html = guide.read_text(encoding="utf-8")
    if link not in html:
        marker = '<p>Use losses to update your personal tier list and comp notes.</p>'
        if marker in html:
            html = html.replace(
                marker,
                marker
                + '<p>Want to extend the game with workshop content? The '
                + link
                + ' hub covers installation steps and fixes for mods not showing up.</p>',
            )
            guide.write_text(html, encoding="utf-8")

print("Static site is generated in dist/")
