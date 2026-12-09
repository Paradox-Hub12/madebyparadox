<!-- Made by Paradox app checklist (see CLAUDE.md, "Every new app or new version"). Tick what applies. -->
**What changed**


**Checklist**
- [ ] "Made by Paradox" everywhere in the app (never "by Paradox"), including any Windows version
- [ ] Both QR codes (website page + WhatsApp) in About / Help, including any Windows version
- [ ] Installable web app: manifest `"id"` is `"/<key>/app/"`; new service-worker cache name
- [ ] HTML version: `local=(...)` on the app's entry in `src/site/build.py`
- [ ] User guide and its PDF updated
- [ ] Windows/other downloads: release files and tag handed to Justine; download buttons point at the new tag
- [ ] `python3 src/site/check.py` says `RESULT: PASS`
