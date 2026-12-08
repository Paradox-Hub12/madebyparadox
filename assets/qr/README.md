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

## Files (all cards are the same width, and a website card and the WhatsApp card of the same version are exactly the same size)
| Version | Website | WhatsApp | Use |
|---|---|---|---|
| **With label** | `madebyparadox-qr-<key>-label` | `madebyparadox-whatsapp-qr-label` | "VISIT OUR WEBSITE" / "CHAT ON WHATSAPP" on the card. Posters, flyers, print, anywhere with no caption next to it. |
| **Plain** | `madebyparadox-qr-<key>` | `madebyparadox-whatsapp-qr` | No label on the card: write the caption outside, under it. Apps, websites, cards with captions. |
| Label, no logo | `madebyparadox-qr-<key>-label-nologo` | `madebyparadox-whatsapp-qr-label-nologo` | When MADE BY PARADOX is already right next to it. |
| Code only | `madebyparadox-qr-<key>-nologo` | `madebyparadox-whatsapp-qr-nologo` | Square. Tight spaces, with the brand and caption shown nearby. |

Each comes as `.svg` and `.png` (1024 px wide). Always use the website and WhatsApp codes in the same version, side by side, at the same size.
Keys: home, staple, grade, flix, forge, craft, draft, figure, seen, know. All codes were test-scanned.
To rebuild them (for example after adding a product): `python3 src/brand/qr_cards.py`.
