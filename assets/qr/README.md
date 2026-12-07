# Made by Paradox QR codes

**Rule (Justine, 7 December 2026): every app shows two QR codes, from its next version on.**
That covers HTML apps and desktop software: JustStaple, JustGrade, JustFlix and every app after them.

1. **Our website:** the app's own page on madebyparadox.com, in the app's colour: `madebyparadox-qr-<key>.svg` (or `.png`).
   For something without its own page, use `madebyparadox-qr-home.svg` (madebyparadox.com).
2. **WhatsApp:** `madebyparadox-whatsapp-qr.svg` (or `.png`), always green.

## Where they go
- In the app's **About / Help** screen (required), under a "Made by Paradox" heading, side by side, with these captions:
  - website: **madebyparadox.com/<key>** · *Updates, help and more apps*
  - WhatsApp: **Chat on WhatsApp** · *Questions, or an app made for you*
- Optional extra places: a Settings or "Get in touch" panel, the last page of the user guide, a splash or empty screen.
- Both codes are clickable links on screen (website and `https://wa.me/message/EUSMYCICRRTSM1`).
- Show them at least 140 px wide on screen. Don't recolour, crop or redraw them, and keep the cream card.

## How to add them
- **HTML apps:** `python3 src/brand/qr_block.py <key>` prints a ready-made HTML block with both codes built in
  (no internet needed). Add `--light` for apps on a light background. Paste it into the About / Help screen.
- **Desktop apps** (e.g. Python or Electron): use the PNG files (1024 px wide), shown at the same size, with the same captions.

## Files
| File | What |
|---|---|
| `madebyparadox-qr-<key>.svg/.png` | Website code for one page, with the inline MADE BY PARADOX (default) |
| `madebyparadox-qr-<key>-nologo.svg/.png` | Square version without the logo line, when the brand is already shown next to it |
| `madebyparadox-whatsapp-qr.svg/.png` | WhatsApp code, all green, "CHAT ON WHATSAPP" |
| `madebyparadox-whatsapp-qr-nologo.svg/.png` | WhatsApp code without the logo line |

Keys: home, staple, grade, flix, forge, craft, draft, figure, seen, know. All codes were test-scanned.
