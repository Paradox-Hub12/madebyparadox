"""Print the "Get in touch" QR block that every Made by Paradox app must show.

Every app (HTML apps and desktop software) shows two QR codes, from its next version on:
  1. our website: the app's own page on madebyparadox.com, in the app's colour
     (assets/qr/madebyparadox-qr-<key>.svg; use 'home' for madebyparadox.com itself)
  2. WhatsApp: assets/qr/madebyparadox-whatsapp-qr.svg (always green)

Usage:
  python3 src/brand/qr_block.py staple            > block.html   # HTML snippet, QR codes built in (works offline)
  python3 src/brand/qr_block.py staple --light                    # for an app on a light background

The snippet is self-contained: the SVGs are embedded as data URIs, so it works in a
single-file HTML app with no internet. Desktop apps that can't show HTML use the PNG
files in assets/qr/ instead (1024 px wide), with the same captions.
"""
import base64, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QR = ROOT / 'assets' / 'qr'
WHATSAPP = 'https://wa.me/message/EUSMYCICRRTSM1'
NAMES = dict(staple='JustStaple', grade='JustGrade', flix='JustFlix', forge='JustForge', craft='JustCraft',
             draft='JustDraft', figure='JustFigure', seen='JustSeen', know='JustKnow', home='Made by Paradox')


def data_uri(path):
    return 'data:image/svg+xml;base64,' + base64.b64encode(path.read_bytes()).decode()


def block(key, light=False):
    if key not in NAMES:
        sys.exit(f'Unknown key {key!r}. Use one of: {", ".join(NAMES)}')
    site = 'madebyparadox.com' + ('' if key == 'home' else f'/{key}')
    ink, muted, line = ('#16141A', '#5F5A66', '#E2DDD3') if light else ('#F3EFE7', '#A8A2AE', '#2E2B33')
    web = data_uri(QR / f'madebyparadox-qr-{key}.svg')
    wa = data_uri(QR / 'madebyparadox-whatsapp-qr.svg')
    return f'''<!-- Made by Paradox: website + WhatsApp QR codes (from src/brand/qr_block.py {key}). Required in every app. -->
<section class="mbp-reach" aria-label="Get in touch with Made by Paradox">
<style>
.mbp-reach{{border-top:1px solid {line};padding-top:18px;margin-top:18px;font-family:Inter,system-ui,sans-serif;color:{ink}}}
.mbp-reach h3{{margin:0 0 4px;font:600 16px/1.3 "Chakra Petch",Inter,system-ui,sans-serif}}
.mbp-reach p{{margin:0 0 14px;font-size:13px;color:{muted}}}
.mbp-reach .mbp-qrs{{display:flex;flex-wrap:wrap;gap:16px}}
.mbp-reach a{{display:block;width:180px;color:inherit;text-decoration:none;font-size:12.5px;line-height:1.4;text-align:center}}
.mbp-reach img{{display:block;height:190px;width:auto;margin:0 auto 8px}}
.mbp-reach b{{display:block;font-weight:600}}
.mbp-reach span{{color:{muted}}}
</style>
<h3>Made by Paradox</h3>
<p>Custom apps and AI workflows, built around your business.</p>
<div class="mbp-qrs">
<a href="https://{site}/" target="_blank" rel="noopener"><img src="{web}" alt="QR code for {site}"><b>{site}</b><span>Updates, help and more apps</span></a>
<a href="{WHATSAPP}" target="_blank" rel="noopener"><img src="{wa}" alt="QR code to chat with Made by Paradox on WhatsApp"><b>Chat on WhatsApp</b><span>Questions, or an app made for you</span></a>
</div>
</section>'''


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    print(block(args[0], light='--light' in sys.argv))
