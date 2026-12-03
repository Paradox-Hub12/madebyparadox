# User guides

Each product's user guide is one Markdown file here, written by **that app's chat**. The website turns it into a page in the site's design.

| File | Becomes | Also adds |
|---|---|---|
| `src/guides/<key>.md` (e.g. `staple.md`) | `https://madebyparadox.com/<key>/guide/` **and** `/<key>/guide/<Name>-User-Guide.pdf` | a **User guide** button on the product page, a **Download PDF** button on the guide, entries in the site map and `sitemap.xml` |

Keys: `staple`, `grade`, `flix`, `know` (products), `forge`, `craft`, `draft`, `figure` (services). No file means no guide page and no button. Files starting with `_` (like `_template.md`) are ignored.

**Screenshots** go in `/<key>/guide/img/` (e.g. `/staple/guide/img/merge.png`) and are written in the guide as `img/merge.png`. PNG or WebP, roughly 1600 px wide or less, under 500 KB each. That folder belongs to the app's chat too.

**Every guide comes with a PDF** (Justine's rule). `src/site/guide_pdf.py` prints the guide page to an A4 PDF with the site's print styles (light paper, MADE BY PARADOX logo, contents, page numbers). The check fails if a guide has no PDF, or if its text or screenshots changed since the PDF was made.

**To publish:** add or edit the `.md` (and images) → `python3 src/site/build.py` → `python3 src/site/guide_pdf.py <key>` → `python3 src/site/check.py` (must say `RESULT: PASS`) → commit → fetch and rebase onto `origin/main` → run build and check again → push. Or open a pull request and the website chat merges it. Don't edit the generated `/<key>/guide/index.html` or the PDF by hand. (`guide_pdf.py` needs Playwright: `pip install playwright`, plus Chromium via `python3 -m playwright install chromium` unless Google Chrome is installed.)

**In the app**, link to the guide at `/<key>/guide/` (e.g. a "Help" or "?" button).

## What you can write

```
---
title: How to use JustStaple
intro: Merge, arrange, split and shrink PDFs in your browser. Your files never leave your computer.
updated: 3 December 2026
---

## Getting started            ← each "## " heading is a section and goes in the contents list
Plain paragraphs. **bold**, *italic*, `a button label`, [a link](https://…), keys like [[Ctrl]] + [[Z]].

1. Numbered lines become numbered steps
2. Keep each step to one action

- Dashes make a plain list

![What the screen looks like](img/start.png "Optional caption under the picture")

> **Tip:** A line starting with > becomes a highlighted tip.

| Keys | What happens |
|---|---|
| [[Ctrl]] + [[S]] | Save |       ← a table: first row is the headings

### A smaller heading inside a section
```

Front matter (between the `---` lines) is optional: `title` (default "How to use <App>"), `intro` (shown under the title and used for search results), `updated` (shown as "Last updated …").

## Suggested sections
Getting started · one section per feature or task · Tips · Something went wrong? · Privacy (if the app handles files or data). Use the brand voice: short, plain, a little dry; say what to click, then stop.
