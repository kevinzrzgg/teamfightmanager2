import os

SITE = "https://teamfightmanager2.org"

NAV = [
    ("/", "Teamfight Manager 2 Database & Meta Tools"),
    ("/database/", "Teamfight Manager 2 Database"),
    ("/champions/", "Teamfight Manager 2 Champions"),
    ("/tier-list/", "Teamfight Manager 2 Tier List"),
    ("/best-comps/", "Teamfight Manager 2 Best Comps"),
    ("/mods/", "Teamfight Manager 2 Mods"),
    ("/guide/", "Teamfight Manager 2 Guide"),
    ("/draft-tool/", "Teamfight Manager 2 Draft Tool"),
    ("/patch-notes/", "Teamfight Manager 2 Patch Notes"),
    ("/workshop/", "Teamfight Manager 2 Workshop"),
    ("/guides/teamfight-manager-2/", "What Is Teamfight Manager 2"),
]

NAV_HTML = "".join('<a href="%s">%s</a>' % (href, label) for href, label in NAV)

CLARITY = """<script type="text/javascript">
    (function(c,l,a,r,i,t,y){
        c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    })(window, document, "clarity", "script", "x08x2tlgk8");
</script>"""

FOOTER = (
    '<footer class="footer"><b>Unofficial fan site.</b> Teamfight Manager 2 Database '
    '& Meta Tools is not affiliated with Team Samoyed or Steam. Data and recommendations '
    'are version-stamped and should be verified in-game.<br>'
    '<a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · '
    '<a href="/sitemap.xml">Sitemap</a></footer>'
)


def render(title, description, canonical, body):
    ld_json = (
        '{"@context": "https://schema.org", "@type": "WebSite", '
        '"name": "Teamfight Manager 2 Database & Meta Tools", '
        '"url": "https://teamfightmanager2.org", '
        '"about": {"@type": "VideoGame", "name": "Teamfight Manager 2"}, '
        '"isAccessibleForFree": true}'
    )
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>' + title + '</title>'
        '<meta name="description" content="' + description + '">'
        '<link rel="canonical" href="' + canonical + '">'
        '<meta property="og:title" content="' + title + '">'
        '<meta property="og:description" content="' + description + '">'
        '<meta property="og:type" content="website">'
        '<meta property="og:url" content="' + canonical + '">'
        '<meta name="twitter:card" content="summary_large_image">'
        '<link rel="stylesheet" href="/styles.css">'
        '<script type="application/ld+json">' + ld_json + '</script>'
        + CLARITY +
        '</head><body><header><div class="bar">'
        '<a class="logo" href="/">TFM2<span>Tools</span></a>'
        '<nav>' + NAV_HTML + '</nav></div></header>'
        + body + FOOTER +
        '<script src="/app.js"></script></body></html>\n'
    )


GUIDE_PATH = "guides/teamfight-manager-2"
GUIDE_TITLE = "What Is Teamfight Manager 2? Game Overview &amp; First Season Walkthrough"
GUIDE_DESCRIPTION = (
    "What is Teamfight Manager 2? Learn what the game is, its Early Access status on Steam, "
    "and how to plan your first season, with links to the database, tier list, draft tool and guides."
)

GUIDE_BODY = (
    '<section class="section">'
    '<h1>Teamfight Manager 2: Game Overview &amp; First Season Walkthrough</h1>'
    '<p class="lead">Teamfight Manager 2 is a team-management strategy game: instead of controlling '
    'champions directly, you run the organisation around them. You scout champions, plan drafts, '
    'set training focus, manage stamina and morale, and steer a season from opening match to playoffs. '
    'This page explains what the game is, where its Early Access status leaves the meta, and how to get '
    'through your first season.</p>'
    '<div class="grid">'
    '<div class="card"><h3>What kind of game is it?</h3><p>Matches play out from your decisions, not your '
    'reflexes. Before each match you choose which champions enter the draft, pick tactics, and manage '
    'training between rounds. Winning is about preparation and reads on the opponent.</p></div>'
    '<div class="card"><h3>Early Access status</h3><p>Teamfight Manager 2 is in Early Access on Steam. '
    'Balance, systems and UI can move between patches, so any tier list or comp advice is a snapshot '
    'rather than a permanent answer. Re-check meta pages after notable patches instead of memorising them.</p></div>'
    '<div class="card"><h3>Is it a sequel?</h3><p>Yes. It continues the ideas of the original Teamfight '
    'Manager from Team Samoyed with a new roster and deeper systems. Veterans of the first game will '
    'recognise the season loop, with more depth in champion roles and draft planning.</p></div>'
    '</div>'
    '<h2>How to get through your first season</h2>'
    '<div class="grid">'
    '<div class="card"><h3>1. Learn the roles first</h3><p>Before spending money, read what each role '
    'actually does in this game. The <a href="/database/">database</a> and '
    '<a href="/champions/">champions page</a> group champions by role so your options are visible at a glance.</p></div>'
    '<div class="card"><h3>2. Pick one simple comp</h3><p>Your first season is not the time for exotic '
    'strategies. Commit to one straightforward composition and let training catch up. The '
    '<a href="/best-comps/">best comps page</a> lists beginner-friendly starting points.</p></div>'
    '<div class="card"><h3>3. Enter drafts with a plan</h3><p>Know your core picks and your bans before '
    'the draft starts. The <a href="/draft-tool/">draft tool</a> is built for this: checking counters '
    'and synergy before you commit to a pick.</p></div>'
    '<div class="card"><h3>4. Fix the weakest role</h3><p>Each loss points at a role that underperformed. '
    'Reinforce that role in the next window instead of upgrading an already strong position.</p></div>'
    '<div class="card"><h3>5. Re-check after patches</h3><p>Because the game is in Early Access, look at '
    'the <a href="/tier-list/">tier list</a> again after meaningful patches and adjust your comp '
    'incrementally rather than rebuilding it from zero.</p></div>'
    '<div class="card"><h3>6. Try mods later</h3><p>Once the base loop feels comfortable, the '
    '<a href="/mods/">mods page</a> covers workshop installs and troubleshooting if you want extra '
    'content or quality-of-life changes.</p></div>'
    '</div>'
    '<p class="small">This page is the high-level overview of Teamfight Manager 2 and how a first season '
    'fits together. For role-by-role beginner tips, training priorities and economy details, continue '
    'with the <a href="/guide/">beginner guide</a>.</p>'
    '</section>'
)

SITEMAP_PATHS = [
    "/",
    "/database/",
    "/champions/",
    "/tier-list/",
    "/best-comps/",
    "/mods/",
    "/guide/",
    "/draft-tool/",
    "/patch-notes/",
    "/workshop/",
    "/guides/teamfight-manager-2/",
    "/privacy/",
    "/terms/",
]


def write_guide_page():
    html = render(
        GUIDE_TITLE,
        GUIDE_DESCRIPTION,
        SITE + "/" + GUIDE_PATH + "/",
        GUIDE_BODY,
    )
    out_dir = os.path.join("dist", *GUIDE_PATH.split("/"))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def write_sitemap():
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for path in SITEMAP_PATHS:
        priority = "1.0" if path == "/" else "0.8"
        lines.append(
            '  <url><loc>%s%s</loc><changefreq>weekly</changefreq><priority>%s</priority></url>'
            % (SITE, path, priority)
        )
    lines.append('</urlset>')
    with open(os.path.join("dist", "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    write_guide_page()
    write_sitemap()
    print("Static site is generated in dist/")


if __name__ == "__main__":
    main()
