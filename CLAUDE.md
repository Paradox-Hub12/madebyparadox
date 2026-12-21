# madebyparadox.com: rules for every chat and person working here

This repo **is** the live website (GitHub Pages → https://madebyparadox.com). Every push to `main` goes live within a minute or two. Several chats work here at once (one per app plus a website chat), so follow these rules.

## Who owns what
| Path | Owner | How to change it |
|---|---|---|
| `index.html`, `404.html`, `/<product or service>/index.html`, `/products/`, `/services/`, `/about/`, `/contact/`, `/privacy/`, `/terms/`, `/disclaimer/`, `/site-map/`, `assets/site.css`, `assets/site.js`, `sitemap.xml`, `robots.txt`, `assets/img/paradox-wordmark-*`, `by-paradox-*`, `paradox-mark-*` (per-page colours; `made-by-paradox-*` come from `src/brand/madeby.py`) | **Website chat** | Edit `src/site/build.py`, then run it. **Never hand-edit these files**: the next rebuild overwrites them and the check fails. |
| `src/site/style/` (base.css, site.css, motion.js, site.js) | Website chat | The site's look and motion. `build.py` bundles them into `assets/site.css` and `assets/site.js`. |
| `/<app>/app/` (e.g. `/staple/app/`) | **That app's chat** | Anything inside its own folder. Nothing outside it. |
| `src/guides/<key>.md` + `/<key>/guide/img/` (user guide text + screenshots) | **That app's chat** | Write the guide in Markdown; `build.py` makes `/<key>/guide/` and the **User guide** button, and `src/site/guide_pdf.py` makes its PDF. See `src/guides/README.md`. Never edit the generated `/<key>/guide/index.html` or PDF by hand. |
| `assets/img/*` base logos, `assets/fonts/` | Brand | Generate with `src/brand/` scripts; follow the brand guide. |
| `CNAME`, `.nojekyll`, `.github/` | Website chat | Don't touch. `CNAME` must stay `madebyparadox.com`. |

## Golden rules
1. **Pull before you push.** `git fetch` and rebase onto `origin/main` first. Another chat may have pushed minutes ago.
2. **Never delete files you didn't create.** Never sync a build folder by deleting and replacing the repo. The check blocks deletions unless the commit message contains `[allow-delete]`.
3. **App chats: prefer a pull request.** Put your app in `/<app>/app/`. If the product page needs a new button or text (e.g. "Open JustX"), add the fields to that app's entry in `src/site/build.py` (see `open`, `privacy`, `hint` on JustStaple) and rebuild. Don't edit the page HTML. **If your app has an HTML (browser) version**, add `local=('HTML app' or 'HTML version', 'one-sentence note')` to its entry: the page then shows *Runs in your browser · Stays on your computer · Windows · Mac · Linux* (see JustStaple and JustFlix). **If your app can be installed**, its `manifest.webmanifest` needs its own `"id"`: `"/<key>/app/"`. Never `"./"`: browsers resolve it against the site root, so every app would get the same id and be merged into one installed app (JustStaple keeps `"./"` for its existing installs; the check blocks any repeat).
4. **Every app shows our two QR codes** (from its next version on, HTML apps and desktop software alike): the website code for the app's own page (`assets/qr/madebyparadox-qr-<key>.svg`) and the WhatsApp code (`assets/qr/madebyparadox-whatsapp-qr.svg`), in the About / Help screen, with the captions in `assets/qr/README.md`. HTML apps: `python3 src/brand/qr_block.py <key>` prints the ready-made block. Desktop apps: use the PNGs.
5. **Every build has a version number** (Justine, 14 Dec 2026). One number per release, `MAJOR.MINOR.PATCH` (start at 1.0.0; a fix adds to the last number, 1.2.7 → 1.2.8; new features the middle one, 1.2.8 → 1.3.0; a big redesign the first, 1.9.0 → 2.0.0). It lives in **one place** in the app and everything reads it from there (web and HTML apps: `const APP_VERSION = "1.2.8"`; Windows apps: one constant that also feeds the file properties). It shows:
   - in the app's **About / Help screen** as "Version 1.2.8", next to the QR codes, and small in mono ("v1.2.8") at the bottom of Settings or the menu;
   - in **Windows file properties** (File version and Product version) and the installer's title;
   - in **release file names and tags**: tag `<key>-v1.2.8`, files `JustFlix-1.2.8-Setup.exe`, `JustFlix-1.2.8-Portable.exe`, `JustGrade-1.2.8.zip`. Files kept on the site (`/<key>/download/*.html`) keep their fixed names so links don't break, but carry the version inside;
   - in the web app's **service-worker cache name** (`justflix-1.2.8-…`), so updates reach people;
   - on the **product page** (the "Version" line in `facts`) and in the user guide's opening line ("This guide covers JustX 1.2.8").
   Raise the number for **every** build you give anyone, even a one-line fix. Never ship two different builds with the same number.
6. **Run the check before every push, after rebasing:** `python3 src/site/check.py` (needs Python 3.12+, plus `pip install shapely`). It must say `RESULT: PASS`; gate the push on that text (a `| tail` pipe hides failures). GitHub runs it again on every push and pull request and flags failures with a red ✗.
7. **Big files** (installers, .exe, .zip) go in GitHub Releases, not the site. Nothing over 50 MB.
8. **Brand:** always write the brand as **Made by Paradox** (never just "Paradox" or "by Paradox"). No "love" wording ("made for the love of it"): say passion instead ("Driven by passion."). Follow the brand guide (colours, boxy logos, "JUST" in mono, MADE BY PARADOX logo (stacked in headers, inline in footers; generate with `src/brand/madeby.py`), "Just what you need." under each tagline, pay-what-you-feel pricing). App colours: Staple #F23B3B, Grade #0F9A4B, Flix #FFC21A (text #B07D00), Forge #2F7BF5, Craft #9B5CF6, Draft #0A968F, Figure #E0368F, Seen #E2563F, Know #5E8F0C (Learning group), Pixel #C026D3, Press #0891B2, Chalk #64748B, Claim #A4824A, Beam #7404B0 (on dark backgrounds #A445EB; its icon letters are cream, not ink) (new products, 8–21 Dec 2026: logos in `assets/img/`, no website pages yet).

## Every new app or new version: checklist
Before you open the pull request (or push), make sure:
1. **Brand wording:** "Made by Paradox" everywhere in the app (title bar, About, footer, installer, file properties). Never "by Paradox" or "by PARADOX".
2. **Both QR codes** in the About / Help screen: the website code for the app's own page and the WhatsApp code (rule 4).
3. **Version number** raised and shown (rule 5): `APP_VERSION`, About screen, cache name, file names and tag, the product page's Version line.
4. **Installable web app:** its own manifest `"id"`: `"/<key>/app/"` (rule 3). New version → new service-worker cache name, so people get it.
5. **HTML version:** `local=(...)` on its entry in `src/site/build.py` (rule 3).
6. **User guide + PDF** updated for what changed (`src/guides/<key>.md`, then `guide_pdf.py <key>`).
7. **Windows or other downloads:** the files go in a GitHub Release (only Justine can upload: give her the files, the tag and the steps); point the download buttons at the new tag in the same pull request or straight after.
8. `python3 src/site/check.py` says `RESULT: PASS`.

The site check enforces 1–4 for web apps and downloadable HTML apps (`*/app/index.html`, `*/download/*.html`), and the guide PDF rule. It can't read Windows programs: confirm 1 and 2 for those in the pull request description. The pull request template on GitHub lists the same points.

## User guides (written by each app's chat)
- One Markdown file per product: `src/guides/<key>.md` (`staple`, `grade`, `flix`, `know`, …). Screenshots in `/<key>/guide/img/`, written as `img/name.png`.
- `python3 src/site/build.py` turns it into `https://madebyparadox.com/<key>/guide/` and adds a **User guide** button to the product page, plus entries in the site map and `sitemap.xml`. No file means no page and no button.
- **Every guide also comes as a PDF.** After building, run `python3 src/site/guide_pdf.py <key>`: it makes `/<key>/guide/<Name>-User-Guide.pdf`, which the guide page offers as **Download PDF**. The check fails if a guide (Markdown or a hand-made page) has no PDF, or if a Markdown guide changed since its PDF was made.
- The format, the sections to include, and a copy-ready start (`src/guides/_template.md`) are in `src/guides/README.md`.
- In the app itself, link to `/<key>/guide/` for help.
- Then check, commit, rebase and push as usual, or open a pull request.

## Adding a new product or service
1. Add an entry to `APPS` or `SERVICES` in `src/site/build.py` (key, name, colours, line, short, about, feats, platform).
2. Make its logos with `src/brand/` (lockup, reverse lockup, icon) and copy them into `assets/img/`.
3. Run `python3 src/site/build.py`, then `python3 src/site/og_images.py` (its share picture), then `python3 src/site/check.py`. (Products and services also need a line in `KIND` in build.py, and the MADE BY PARADOX logos from `src/brand/madeby.py`.)
4. Commit, pull/rebase, push.

## Search (SEO)
- `build.py` gives every page its title, description, canonical link, share tags and structured data (JSON-LD). Products and services can set `seo=(title, description)`; apps also `facts` (the "At a glance" list) and `faq`. Keep them true: never add ratings or reviews we don't have.
- Share pictures: `python3 src/site/og_images.py` makes `/assets/og/<page>.jpg` (and the PNG logo and icons). Run it after adding a page or changing a headline, tagline or colour. The check fails if a page's picture is missing, or two pages share a title or description.
- `sitemap.xml` has `<lastmod>` dates from `src/site/lastmod.json`, which `build.py` updates when a page's content changes. Commit it with the pages.
- After each push that changes the sitemap, the IndexNow workflow tells Bing and other IndexNow engines about pages changed that day. The key file is the 32-character `.txt` at the root: don't delete it.

## Layout
```
index.html, 404.html, <key>/index.html   generated live pages (plus products/, services/, about/, contact/,
                                         privacy/, terms/, disclaimer/, site-map/, sitemap.xml, robots.txt)
<key>/app/                               an app owned by its chat (e.g. staple/app)
assets/                                  site.css + site.js (generated), fonts, img
src/site/build.py                        live-site generator: all page content on top, page templates below
src/site/style/                          the site's CSS and JS sources (dark design, motion)
src/guides/                              user guides in Markdown (one per product, by its app chat)
src/site/check.py                        whole-site integrity check
src/brand/                               logo generators (boxy letters, Twist X) + fonts
.github/workflows/site-check.yml         runs the check on GitHub
```
