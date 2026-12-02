# madebyparadox.com: rules for every chat and person working here

This repo **is** the live website (GitHub Pages → https://madebyparadox.com). Every push to `main` goes live within a minute or two. Several chats work here at once (one per app plus a website chat), so follow these rules.

## Who owns what
| Path | Owner | How to change it |
|---|---|---|
| `index.html`, `404.html`, `/<product or service>/index.html`, `assets/site.css`, `assets/img/paradox-wordmark-*`, `by-paradox-*`, `paradox-mark-*` (per-page colours; `made-by-paradox-*` come from `src/brand/madeby.py`) | **Website chat** | Edit `src/site/build.py`, then run it. **Never hand-edit these files**: the next rebuild overwrites them and the check fails. |
| `v/` (motion lab: variants A, B, C) | Website chat | Edit `src/site/variants.py` (pages) or `v/*.css`, `v/*.js` (motion), then run `python3 src/site/variants.py`. |
| `/<app>/app/` (e.g. `/staple/app/`) | **That app's chat** | Anything inside its own folder. Nothing outside it. |
| `assets/img/*` base logos, `assets/fonts/` | Brand | Generate with `src/brand/` scripts; follow the brand guide. |
| `CNAME`, `.nojekyll`, `.github/` | Website chat | Don't touch. `CNAME` must stay `madebyparadox.com`. |

## Golden rules
1. **Pull before you push.** `git fetch` and rebase onto `origin/main` first. Another chat may have pushed minutes ago.
2. **Never delete files you didn't create.** Never sync a build folder by deleting and replacing the repo. The check blocks deletions unless the commit message contains `[allow-delete]`.
3. **App chats: prefer a pull request.** Put your app in `/<app>/app/`. If the product page needs a new button or text (e.g. "Open JustX"), add the fields to that app's entry in `src/site/build.py` (see `open`, `privacy`, `hint` on JustStaple) and rebuild. Don't edit the page HTML.
4. **Run the check before every push:** `python3 src/site/check.py` (needs Python 3.12+, plus `pip install shapely`). It must say `RESULT: PASS`. GitHub runs it again on every push and pull request and flags failures with a red ✗.
5. **Big files** (installers, .exe, .zip) go in GitHub Releases, not the site. Nothing over 50 MB.
6. **Brand:** always write the brand as **Made by Paradox** (never just "Paradox" or "by Paradox"). Follow the brand guide (colours, boxy logos, "JUST" in mono, MADE BY PARADOX logo (stacked in headers, inline in footers; generate with `src/brand/madeby.py`), "Just what you need." under each tagline, pay-what-you-feel pricing). App colours: Staple #F23B3B, Grade #0F9A4B, Flix #FFC21A (text #B07D00), Forge #2F7BF5, Craft #9B5CF6, Draft #0A968F, Figure #E0368F, Know #5E8F0C (Learning group).

## Adding a new product or service
1. Add an entry to `APPS` or `SERVICES` in `src/site/build.py` (key, name, colours, line, short, about, feats, platform).
2. Make its logos with `src/brand/` (lockup, reverse lockup, icon) and copy them into `assets/img/`.
3. Run `python3 src/site/build.py`, then `python3 src/site/variants.py`, then `python3 src/site/check.py`.
4. Commit, pull/rebase, push.

## Layout
```
index.html, 404.html, <key>/index.html   generated live pages
<key>/app/                               an app owned by its chat (e.g. staple/app)
assets/                                  site.css (generated), fonts, img
v/                                       motion lab (3 redesign variants, noindex)
src/site/build.py                        live-site generator + all page content
src/site/variants.py                     motion-lab generator
src/site/check.py                        whole-site integrity check
src/brand/                               logo generators (boxy letters, Twist X) + fonts
.github/workflows/site-check.yml         runs the check on GitHub
```
