# Quyen Ngo Apps site (qngo9871-cmyk.github.io)

Marketing site for Q's iPhone / Apple Watch apps. Repo qngo9871-cmyk/qngo9871-cmyk.github.io (GitHub Pages user site, main/root). Q chose the free GitHub address on 2026-12-13 (no custom domain). The per-app *-legal repos (privacy/support URLs used by App Store Connect) are separate project sites under the same host and must keep working.

## Build
- Data: data/apps.json (one entry per app: slug, id, category, name, subtitle, App Store description, price, privacy/support URLs from ASC, shots, watch flag, short = YouTube Short id or null).
- `python3 tools/build.py` writes index.html, apps/<slug>/index.html, sitemap.xml, robots.txt. Run after ANY data change, commit + push.
- Each app page: App Store button first (and again at the end), screenshots, trailer Short when `short` is set, description (em dashes converted), Support/Privacy links, more apps in the same category, SoftwareApplication + Breadcrumb JSON-LD, og tags.
- Images: img/<slug>/icon.png + screenshots (US App Store via itunes lookup API, resized 420w). Surf Near Me + BiteCast are Watch apps: shots from surfcheck-legal/shots and bookcovers/trailers/app_assets/bitecast. img/og.jpg = share image (icon grid). favicon.png = "QN".
- MacTap is an iPhone app (controls a Mac), $29.99, NOT a Mac App Store app.

## Search Console
- URL-prefix property https://qngo9871-cmyk.github.io/ owned by eyeq111@gmail.com (Google /u/1/), verified by googlee0ae93021f2b3fbc.html (KEEP the file). Sitemap submitted 12-13.

## New app checklist
Add its entry to data/apps.json (fetch details from https://itunes.apple.com/lookup?id=<id>&country=us, privacy/support from ASC), add icon + shots, build, push. When its Short is live, set `short`, build, push. Use https://qngo9871-cmyk.github.io/apps/<slug>/ as the app's Marketing URL in App Store Connect at its next submission.

## Current State (2026-12-13)
- FAQ: data/faq.json (4 Q&As per app, facts only from the App Store description, no prices; rendered as a "Questions" section + FAQPage JSON-LD).
- Live: home + 15 app pages. No Shorts embedded yet (app Shorts upload after the 4 book Shorts; the hourly YouTube job sets `short` and rebuilds).
