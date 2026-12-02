# madebyparadox.com

The Paradox website: home page and one page per Just app. Static HTML, hosted on GitHub Pages.

- `index.html`: home
- `staple/`, `grade/`, `flix/`: product pages
- `forge/`, `craft/`, `draft/`, `figure/`: service pages
- `assets/`: fonts, logos, CSS

App downloads go in each app repo’s GitHub Releases; link them from the app page’s Download button.

JustStaple: the installable web app lives in `staple/app/` (built from the JustStaple source with `pwa/build-pwa.js`), and the single-file offline copy in `staple/download/JustStaple.html`. Replace both together when JustStaple is updated.
