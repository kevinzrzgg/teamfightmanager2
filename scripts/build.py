import os

LINK = '<section class="section"><p class="small">More on <a href="/mods/">teamfight manager 2 mods</a> and how to install them safely.</p></section>'

PAGES = ["dist/index.html", "dist/guide/index.html", "dist/workshop/index.html"]

def add_link(html: str) -> str:
    if 'href="/mods/">teamfight manager 2 mods</a>' in html:
        return html
    needle = '</section><footer class="footer">'
    if needle not in html:
        raise SystemExit("footer anchor not found")
    return html.replace(needle, '</section>' + LINK + '<footer class="footer">', 1)

for path in PAGES:
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()
    with open(path, "w", encoding="utf-8") as f:
        f.write(add_link(html))

print("Static site is generated in dist/")
print("Mods link ensured on home, guide and workshop pages")
