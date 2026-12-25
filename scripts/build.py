import os

print("Static site is generated in dist/")

GUIDE_HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Teamfight Manager 2 Guide - Beginner Tips, Roles &amp; Strategy</title><meta name="description" content="A beginner-friendly Teamfight Manager 2 guide for first season planning, roster building, roles, draft and economy."><link rel="canonical" href="https://teamfightmanager2.org/guide/"><meta property="og:title" content="Teamfight Manager 2 Guide - Beginner Tips, Roles &amp; Strategy"><meta property="og:description" content="A beginner-friendly Teamfight Manager 2 guide for first season planning, roster building, roles, draft and economy."><meta property="og:type" content="website"><meta property="og:url" content="https://teamfightmanager2.org/guide/"><meta name="twitter:card" content="summary_large_image"><link rel="stylesheet" href="/styles.css"><script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebSite", "name": "Teamfight Manager 2 Database & Meta Tools", "url": "https://teamfightmanager2.org", "about": {"@type": "VideoGame", "name": "Teamfight Manager 2"}, "isAccessibleForFree": true}</script><script type="text/javascript">
    (function(c,l,a,r,i,t,y){
        c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    })(window, document, "clarity", "script", "x08x2tlgk8");
</script></head><body><header><div class="bar"><a class="logo" href="/">TFM2<span>Tools</span></a><nav><a href="/">Teamfight Manager 2 Database & Meta Tools</a><a href="/database/">Teamfight Manager 2 Database</a><a href="/champions/">Teamfight Manager 2 Champions</a><a href="/tier-list/">Teamfight Manager 2 Tier List</a><a href="/best-comps/">Teamfight Manager 2 Best Comps</a><a href="/mods/">Teamfight Manager 2 Mods</a><a href="/guide/">Teamfight Manager 2 Guide</a><a href="/draft-tool/">Teamfight Manager 2 Draft Tool</a><a href="/patch-notes/">Teamfight Manager 2 Patch Notes</a><a href="/workshop/">Teamfight Manager 2 Workshop</a></nav></div></header><section class="section"><h1>Teamfight Manager 2 Guide</h1><p class="lead">The short version: win your first season by fielding a balanced roster — one tank or engage champion, one main damage carry, one utility support — train between matches, and draft around your comp instead of chasing tier letters. Use the <a href="/champions/">champions database (英雄数据库)</a> to shortlist picks and the <a href="/draft-tool/">draft tool</a> on match day. This guide walks through the whole loop, from your first match to a checked team comp.</p>
<h2>Start here: what the game asks of you</h2>
<p>Teamfight Manager 2 is a manager game. You never control a champion inside the fight; you choose who plays, set their commands, and let the match resolve based on your preparation. That means every result traces back to three jobs only you can do:</p>
<ul>
<li><b>Build a team whose roles fit together.</b> A roster of five strong individual picks loses to a coordinated five-role comp almost every time.</li>
<li><b>Keep fatigue and morale in a usable range.</b> A tired or demoralized champion underperforms regardless of tier.</li>
<li><b>Spend a limited budget where it moves results.</b> Training points and signing funds are scarce; the sections below show where they pay off.</li>
</ul>
<p>Everything else — the tier list, counters, patch notes — exists to serve those three jobs. If a decision does not improve your next match or your roster's next three matches, skip it and save the resources.</p>
<h2>Your first match, step by step</h2>
<ol>
<li><b>Shortlist before the draft.</b> Open the <a href="/champions/">champions database</a> and note two candidates per role. If a ban takes your first choice, you should already know the fallback.</li>
<li><b>Ban what breaks your comp.</b> A single hard counter to your planned carry hurts more than banning a generically "strong" champion.</li>
<li><b>Fill roles in order:</b> tank or engage first, then your main damage carry, then utility, then flexible solo lanes. Role coverage beats raw ratings.</li>
<li><b>Set simple commands.</b> New managers lose more matches to mixed orders than to bad picks. Give carries a consistent damage plan and leave supports on protection.</li>
<li><b>Watch the first minute.</b> If your frontline collapses before your carry deals damage, the problem is engagement order, not champion strength.</li>
<li><b>Read the result screen.</b> Identify the champion that contributed least; that slot is your next training or signing target.</li>
</ol>
<h2>Reading champion roles and stats</h2>
<p>Every champion entry answers two questions: what job does this pick do, and what does it need to do that job well? Read the role first. A tank with modest defense numbers but a strong engage tool is still a tank — its value is starting fights on your terms, not absorbing the most damage. A carry with a fragile early game but strong scaling is a late-fight investment, not a bad pick.</p>
<p>Then read the stat spread as a checklist. Attack stats decide how much damage a champion converts per action; utility stats decide how much it enables teammates; defensive stats decide how long it survives to keep converting. A champion that needs three stats maxed is expensive to train, which matters in your first season when budgets are thin. The <a href="/champions/">champions database</a> lists each entry's role, current tier and comp fit, so you can compare candidates on the same scale instead of guessing from in-game text alone.</p>
<h2>Building a first team comp (worked example)</h2>
<p>Here is a full worked example, from roster input to checked output, using picks from the database.</p>
<p><b>Input:</b> your roster holds Lancer (Top / Engage), Sniper (Bot / Carry), Priest (Support / Utility) and Swordsman (Mid / Duelist).</p>
<p><b>Check against the beginner comp rule</b> — one tank or engage champion, one main damage carry, one utility support, at least one flexible solo lane:</p>
<ul>
<li>Engage: Lancer covers it. ✓</li>
<li>Main damage: Sniper covers it. ✓</li>
<li>Utility: Priest covers it. ✓</li>
<li>Flexible lane: Swordsman covers it. ✓</li>
</ul>
<p><b>Output:</b> the comp passes the checklist with no gaps, so its expected failure mode is a bad draft, not a broken comp. That tells you exactly where to spend attention: bans and fallback picks.</p>
<p><b>Checked output:</b> take the comp to the <a href="/draft-tool/">draft tool</a> and run the ban-pick checklist there — damage profile, engage source, ban targets. The tool flags one weakness: this comp's damage is mostly single-target from Sniper, so an area-damage mage like Pyromancer (Mid / Mage) is the natural fallback if Swordsman gets banned. Finally, cross-check tiers on the <a href="/tier-list/">tier list</a>: Lancer and Sniper currently sit in A tier, strong enough to build around without chasing S-tier picks that may not fit the comp.</p>
<p>This input → rule → checked output loop is the habit the whole game runs on. Every comp you build, beginner or advanced, should end with a verification step rather than a feeling.</p>
<h2>Morale, fatigue and training between matches</h2>
<p>Matches are won between games more often than in them. Fatigue rises with consecutive starts and hard training sessions; morale moves with results, rest and how realistic your expectations are. Three rules keep the roster healthy:</p>
<ul>
<li><b>Rotate the bench.</b> Start your least-tired champion of a suitable role when a match is low-stakes. A rested B-tier pick outperforms an exhausted A-tier one.</li>
<li><b>Train the stat the champion actually uses.</b> Lancer needs engage-relevant stats, Sniper needs attack, Priest needs utility. Training anything else is budget burned.</li>
<li><b>Rest before it is forced.</b> Schedule light weeks before playoff stretches; resting after morale has already collapsed costs twice as much.</li>
</ul>
<p>Do not chase maximum stats on every champion. In Early Access, patches shift numbers often enough that a well-rounded roster trained to "good enough" adapts faster than a hyper-specialized one.</p>
<h2>Early Access caveats: what patches change</h2>
<p>Teamfight Manager 2 is in Early Access, and that shapes how much you should trust any fixed advice — including this page. Balance patches adjust stat curves and cooldowns, which can move a champion a full tier overnight. New champions join the pool and occasionally invalidate an old comp assumption. Workshop mods change things further, and out-of-the-box balance does not apply to modded lobbies.</p>
<p>The practical habit: treat every tier letter and comp note as version-stamped, not permanent. This site's meta pages are designed to be updated quickly after patches instead of pretending one answer lasts forever. When a patch lands, re-check the <a href="/tier-list/">tier list</a> before your next draft, re-run your main comp through the <a href="/draft-tool/">draft tool</a> checklist, and verify anything surprising in-game before rebuilding your training plan around it.</p>
<h2>Where to go next: database, tier list, draft tool</h2>
<p>Each site page handles one stage of the loop above:</p>
<ul>
<li><a href="/champions/">Champions database (英雄数据库)</a> — shortlist picks by role before you ever enter a draft. Start here when signing new champions.</li>
<li><a href="/tier-list/">Tier list</a> — a patch-aware strength reference. Use it as a starting point for draft value, never as a final answer.</li>
<li><a href="/best-comps/">Best comps</a> — archetypes that survive patch changes: engage, poke, scaling, split-push and a balanced beginner comp.</li>
<li><a href="/draft-tool/">Draft tool</a> — the ban/pick checklist you run on match day to verify a comp before locking it.</li>
</ul>
<p>A normal week looks like: check the tier list, shortlist in the champions database, confirm your archetype against best comps, then run the draft tool on match day.</p>
<h2>Beginner questions, answered</h2>
<p><b>Do I have to follow the tier list?</b> No. Tier letters measure draft value in the current patch, not fit with your comp. An A-tier pick that completes your checklist beats an S-tier pick that duplicates a role you already covered.</p>
<p><b>How many champions should I sign in the first season?</b> Enough to cover every role twice — roughly ten — and no more. Each additional signing competes for the same training budget your starters need.</p>
<p><b>Should I ban counters or famous strong champions?</b> Ban whatever breaks your specific comp first. A generic strong pick that does not threaten your win condition can often be answered; a hard counter to your only carry cannot.</p>
<p><b>Why did I lose with higher-tier champions?</b> Almost always role overlap or fatigue. Re-run the comp checklist and check rest days before blaming pick quality.</p>
<p><b>Do I need mods?</b> Not to learn the game. Vanilla teaches the systems cleanly; visit the workshop guide later if modded balance interests you.</p>
<p><b>Is there one best comp?</b> No. Patches change too fast in Early Access. The balanced beginner comp — tank, carry, utility, flexible lanes — is the closest thing to a permanent answer, and even it needs a check each patch.</p>
</section><footer class="footer"><b>Unofficial fan site.</b> Teamfight Manager 2 Database & Meta Tools is not affiliated with Team Samoyed or Steam. Data and recommendations are version-stamped and should be verified in-game.<br><a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/sitemap.xml">Sitemap</a></footer><script src="/app.js"></script></body></html>"""


def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dist = os.path.join(repo_root, "dist")
    guide_dir = os.path.join(dist, "guide")
    os.makedirs(guide_dir, exist_ok=True)
    guide_path = os.path.join(guide_dir, "index.html")
    with open(guide_path, "w", encoding="utf-8") as f:
        f.write(GUIDE_HTML)

    # /guide must stay crawlable: no noindex on the page, no Disallow in
    # robots.txt, and the route must remain in the sitemap.
    assert "noindex" not in GUIDE_HTML.lower(), "guide page must not contain noindex"
    robots_path = os.path.join(dist, "robots.txt")
    if os.path.exists(robots_path):
        with open(robots_path, encoding="utf-8") as f:
            robots = f.read()
        assert "Disallow" not in robots, "robots.txt must not Disallow /guide"
    sitemap_path = os.path.join(dist, "sitemap.xml")
    if os.path.exists(sitemap_path):
        with open(sitemap_path, encoding="utf-8") as f:
            sitemap = f.read()
        assert "https://teamfightmanager2.org/guide/" in sitemap, "sitemap.xml must include /guide/"
    print("dist/guide/index.html written; robots.txt/sitemap.xml checked for /guide crawlability")


main()
