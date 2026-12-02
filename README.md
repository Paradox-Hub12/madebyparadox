# madebyparadox.com

The Paradox website: products (JustStaple, JustGrade, JustFlix) and services (JustForge, JustCraft, JustDraft, JustFigure). Static HTML on GitHub Pages; domain and email (Zoho) at Hostinger.

**Working on this repo? Read [CLAUDE.md](CLAUDE.md) first.** It explains who owns which files, how to rebuild, and the check that must pass before every push.

```
python3 src/site/build.py      # rebuild the live pages from src/site/build.py
python3 src/site/variants.py   # rebuild the motion-lab pages in /v/
python3 src/site/check.py      # whole-site check: must print RESULT: PASS
```

JustStaple: the installable web app lives in `staple/app/` and the single-file offline copy in `staple/download/JustStaple.html` (both owned by the JustStaple chat). Replace both together when JustStaple is updated.
