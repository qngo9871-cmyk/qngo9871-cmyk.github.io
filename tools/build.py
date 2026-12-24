#!/usr/bin/env python3
"""Build the Quyen Ngo Apps site from data/apps.json.

Writes index.html, apps/<slug>/index.html for every app, sitemap.xml and robots.txt.
Run after any change to data/apps.json (new app, new Short id, new screenshots):
    python3 tools/build.py
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://qngo9871-cmyk.github.io/"
BRAND = "Quyen Ngo Apps"
YT_CHANNEL = "https://www.youtube.com/channel/UCVJUFn2oqKdBjCVlSyq8hOA"
CATS = ["Surf", "Home & Garden", "Mindfulness & Sleep", "Games", "Travel & Outdoors", "Mac"]
CAT_BLURB = {
    "Surf": "Where to paddle out, right now.",
    "Home & Garden": "See the change on your own place before you pay for it.",
    "Mindfulness & Sleep": "Quiet tools for attention, anxiety and sleep, many on Apple Watch.",
    "Games": "Traditional board games with a strong computer opponent.",
    "Travel & Outdoors": "Stories and timing for the road, the coast and the water.",
    "Mac": "Control your Mac from your iPhone or Apple Watch.",
}

E = html.escape
apps = json.load(open(os.path.join(ROOT, "data", "apps.json")))
FAQ = json.load(open(os.path.join(ROOT, "data", "faq.json")))


def clean(t):
    """House style: no em dashes."""
    t = re.sub(r"\s*—\s*", ", ", t)
    return t.replace("–", "-")


def desc_html(text):
    out, lst = [], []

    def flush():
        if lst:
            out.append("<ul>" + "".join(f"<li>{E(x)}</li>" for x in lst) + "</ul>")
            lst.clear()

    for block in re.split(r"\n\s*\n", clean(text).strip()):
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        for l in lines:
            m = re.match(r"^[•\-\*·✓✔]\s*(.+)", l)
            if m:
                lst.append(m.group(1))
                continue
            flush()
            if len(l) < 48 and (l.isupper() or l.endswith(":")):
                out.append(f'<h3>{E(l.rstrip(":").title() if l.isupper() else l.rstrip(":"))}</h3>')
            else:
                out.append(f"<p>{E(l)}</p>")
        flush()
    return "\n".join(out)


def first_para(text, n=155):
    p = clean(text).strip().split("\n")
    s = " ".join(x.strip() for x in p[:3] if x.strip())
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def buy_label(a):
    if a["mac"]:
        return f"Get {a['short_name']} on the Mac App Store"
    return "Download on the App Store"


def price_note(a):
    if a["price"]:
        return f"{a['formatted_price']} on the App Store"
    return "Free to download"


def head(title, desc, url, image, extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="p:domain_verify" content="f4f49da29c6f645135b0f080ef1d6b20"/>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{SITE}favicon.png">
<link rel="stylesheet" href="{SITE}css/site.css">
{extra}</head>
<body>
<header class="top"><a class="brand" href="{SITE}">{BRAND}</a><nav><a href="{SITE}#apps">All apps</a><a href="{YT_CHANNEL}" target="_blank" rel="noopener">YouTube</a></nav></header>
"""


FOOT = f"""<footer class="foot"><p>&copy; {BRAND}. Apple, App Store, Apple Watch and Mac are trademarks of Apple Inc.</p></footer>
</body>
</html>
"""


def card(a):
    return f"""<a class="card" href="{SITE}apps/{a['slug']}/">
  <img src="{SITE}img/{a['slug']}/icon.png" alt="{E(a['short_name'])} app icon" width="96" height="96" loading="lazy">
  <span class="c-name">{E(a['short_name'])}</span>
  <span class="c-sub">{E(clean(a['subtitle'] or ''))}</span>
  <span class="c-price">{E(price_note(a))}</span>
</a>"""


def app_page(a):
    url = f"{SITE}apps/{a['slug']}/"
    title = f"{a['name']} for {'Mac' if a['mac'] else 'iPhone'} | {BRAND}"
    if len(title) > 70:
        title = f"{a['short_name']} for {'Mac' if a['mac'] else 'iPhone'} | {BRAND}"
    desc = f"{clean(a['subtitle'])}. {first_para(a['description'], 130)}"
    icon = f"{SITE}img/{a['slug']}/icon.png"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "SoftwareApplication",
                "name": a["name"],
                "description": first_para(a["description"], 300),
                "applicationCategory": a["genre"],
                "operatingSystem": "macOS" if a["mac"] else ("iOS, watchOS" if a["watch"] else "iOS"),
                "image": icon,
                "url": url,
                "sameAs": a["url"],
                "screenshot": [f"{SITE}img/{a['slug']}/{s}" for s in a["shots"]],
                "author": {"@type": "Person", "name": "Quyen Ngo"},
                "offers": {"@type": "Offer", "price": f"{a['price']:.2f}", "priceCurrency": "USD",
                           "url": a["url"], "availability": "https://schema.org/InStock"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": BRAND, "item": SITE},
                    {"@type": "ListItem", "position": 2, "name": a["short_name"], "item": url},
                ],
            },
        ],
    }
    faq = FAQ.get(a["slug"], [])
    if faq:
        ld["@graph"].append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in faq]})
    faq_html = ""
    if faq:
        faq_html = '<section class="faq"><h2>Questions</h2>' + "".join(
            f"<details><summary>{E(q)}</summary><p>{E(ans)}</p></details>" for q, ans in faq) + "</section>"
    extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n"
    shots = "".join(
        f'<img src="{SITE}img/{a["slug"]}/{s}" alt="{E(a["short_name"])} screenshot {i+1}" loading="lazy">'
        for i, s in enumerate(a["shots"])
    )
    short = ""
    if a.get("short"):
        short = f"""<section class="trailer"><h2>Watch it in action</h2>
<div class="vid"><iframe src="https://www.youtube-nocookie.com/embed/{a['short']}" title="{E(a['short_name'])} video" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></div></section>"""
    more = [x for x in apps if x["category"] == a["category"] and x["slug"] != a["slug"]]
    more_html = ""
    if more:
        more_html = f'<section class="more"><h2>More {E(a["category"])} apps</h2><div class="grid">' + "".join(card(x) for x in more) + "</div></section>"
    buy = f'<a class="buy" href="{a["url"]}" target="_blank" rel="noopener">{E(buy_label(a))}</a><p class="price">{E(price_note(a))}{" · needs Apple Watch" if a["watch"] else ""}</p>'
    body = f"""<main class="app">
<p class="crumb"><a href="{SITE}">{BRAND}</a> / {E(a['category'])}</p>
<div class="hero">
  <img class="icon" src="{icon}" alt="{E(a['short_name'])} app icon" width="160" height="160">
  <div>
    <h1>{E(a['name'])}</h1>
    <p class="sub">{E(clean(a['subtitle']))}</p>
    {buy}
  </div>
</div>
<div class="shots{' watch' if a['watch'] else ''}">{shots}</div>
{short}
<section class="desc">{desc_html(a['description'])}</section>
{faq_html}
<div class="buy-again">{buy}</div>
<p class="legal"><a href="{a['support']}">Support</a> · <a href="{a['privacy']}">Privacy policy</a></p>
{more_html}
</main>
"""
    os.makedirs(os.path.join(ROOT, "apps", a["slug"]), exist_ok=True)
    open(os.path.join(ROOT, "apps", a["slug"], "index.html"), "w").write(
        head(title, desc, url, icon, extra) + body + FOOT)


def index_page():
    desc = ("iPhone, Apple Watch and Mac apps by Quyen Ngo: SurfPick and Surf Near Me for surfers, "
            "Fence AI, PoolGlow and TrueRoom for home projects, meditation and sleep apps, board games and Australian road-trip stories.")
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": BRAND,
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}apps/{a['slug']}/", "name": a["name"]}
                              for i, a in enumerate(apps)]}
    extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n"
    secs = []
    for c in CATS:
        xs = [a for a in apps if a["category"] == c]
        if xs:
            secs.append(f'<section class="cat"><h2>{E(c)}</h2><p class="cat-blurb">{E(CAT_BLURB[c])}</p><div class="grid">'
                        + "".join(card(a) for a in xs) + "</div></section>")
    body = f"""<main class="home">
<section class="intro"><h1>Apps that do one thing well</h1>
<p>Small, focused apps for iPhone, Apple Watch and Mac, each built to do one job properly. Tap any app to see it in action and get it from the App Store.</p></section>
<div id="apps">{''.join(secs)}</div>
</main>
"""
    open(os.path.join(ROOT, "index.html"), "w").write(
        head(f"{BRAND}: iPhone, Apple Watch & Mac apps", desc, SITE, f"{SITE}img/og.jpg", extra) + body + FOOT)


def sitemap():
    urls = [SITE] + [f"{SITE}apps/{a['slug']}/" for a in apps]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(xml)
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")


for a in apps:
    app_page(a)
index_page()
sitemap()
print(f"{len(apps)} app pages + index + sitemap written")
