"""Print the "a JustKnow site · MADE BY PARADOX" footer block for sites that keep their own brand
(My Rough Page and its cbse. / sat. sites first).

The block fits any theme: the logos' dark parts use the site's own text colour (currentColor), the
lime parts stay JustKnow lime, the captions use the site's text colour at lower strength, and the QR
codes sit on their own cream cards. Nothing else on the site changes.

What it holds, left to right (wraps on phones):
  1. the JustKnow logo + "A JustKnow site", linking to madebyparadox.com/know
  2. the two QR codes, same size, without their own MADE BY PARADOX line (website: madebyparadox.com/know; WhatsApp), captions outside
  3. the inline MADE BY PARADOX in lime, last, linking to madebyparadox.com

Usage:  python3 src/brand/endorse_block.py [know] [--name "My Rough Page"]  > footer-block.html
Paste it at the bottom of the site's footer, on every page. Images are built in (works offline).
"""
import base64, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMG, QR = ROOT / 'assets' / 'img', ROOT / 'assets' / 'qr'
WHATSAPP = 'https://wa.me/message/EUSMYCICRRTSM1'
BRANDS = {'know': ('JustKnow', '#5E8F0C')}


def inline_svg(path, label):
    """The logo as inline SVG, with its ink parts following the site's text colour."""
    s = path.read_text()
    s = s.replace('fill="#16141A"', 'fill="currentColor"')
    s = re.sub(r'<title>.*?</title>', '', s)
    s = s.replace('<svg ', f'<svg role="img" aria-label="{label}" focusable="false" ', 1)
    return s


def data_uri(path):
    return 'data:image/svg+xml;base64,' + base64.b64encode(path.read_bytes()).decode()


def block(key='know', site_name=None):
    name, col = BRANDS[key]
    lockup = inline_svg(IMG / f'just{key}-lockup.svg', name)
    madeby = inline_svg(IMG / f'made-by-paradox-inline-{key}.svg', 'Made by Paradox')
    # the -nologo cards: MADE BY PARADOX is already in this block, so the codes don't repeat it
    web, wa = data_uri(QR / f'madebyparadox-qr-{key}-nologo.svg'), data_uri(QR / 'madebyparadox-whatsapp-qr-nologo.svg')
    line = f'{site_name} is a {name} site. Made by Paradox.' if site_name else f'A {name} site. Made by Paradox.'
    return f'''<!-- {name} · Made by Paradox footer block (src/brand/endorse_block.py {key}). Keep on every page, unchanged. -->
<section class="mbp-endorse" aria-label="{name} and Made by Paradox">
<style>
.mbp-endorse{{--mbp-c:{col};color:inherit;font-family:inherit;border-top:1px solid color-mix(in srgb,currentColor 18%,transparent);margin-top:24px;padding:22px 0 8px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:22px 32px}}
.mbp-endorse a{{color:inherit;text-decoration:none}}
.mbp-endorse .mbp-brand{{display:flex;flex-direction:column;align-items:flex-start;gap:6px;min-width:200px}}
.mbp-endorse .mbp-brand svg{{height:26px;width:auto;display:block}}
.mbp-endorse .mbp-small{{font-size:13px;line-height:1.45;opacity:.72;margin:0;max-width:34ch}}
.mbp-endorse .mbp-qrs{{display:flex;gap:16px;flex-wrap:wrap}}
.mbp-endorse .mbp-qr{{display:block;width:150px;text-align:center;font-size:11.5px;line-height:1.35}}
.mbp-endorse .mbp-qr img{{display:block;width:132px;height:132px;margin:0 auto 6px}}
.mbp-endorse .mbp-qr b{{display:block;font-weight:600}}
.mbp-endorse .mbp-qr span{{opacity:.72}}
.mbp-endorse .mbp-madeby svg{{height:18px;width:auto;display:block}}
@media (max-width:640px){{.mbp-endorse{{flex-direction:column;align-items:flex-start}}.mbp-endorse .mbp-qrs{{flex-wrap:nowrap;gap:12px}}.mbp-endorse .mbp-qr{{width:132px}}.mbp-endorse .mbp-qr img{{width:118px;height:118px}}}}
</style>
<a class="mbp-brand" href="https://madebyparadox.com/{key}/" target="_blank" rel="noopener">{lockup}<p class="mbp-small">{line}</p></a>
<div class="mbp-qrs">
<a class="mbp-qr" href="https://madebyparadox.com/{key}/" target="_blank" rel="noopener"><img src="{web}" alt="QR code for madebyparadox.com/{key}"><b>madebyparadox.com/{key}</b><span>More from {name}</span></a>
<a class="mbp-qr" href="{WHATSAPP}" target="_blank" rel="noopener"><img src="{wa}" alt="QR code to chat with Made by Paradox on WhatsApp"><b>Chat on WhatsApp</b><span>Questions, or help</span></a>
</div>
<a class="mbp-madeby" href="https://madebyparadox.com/" target="_blank" rel="noopener">{madeby}</a>
</section>'''


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    name = sys.argv[sys.argv.index('--name') + 1] if '--name' in sys.argv else None
    if name in args: args.remove(name)
    print(block(args[0] if args else 'know', name))
