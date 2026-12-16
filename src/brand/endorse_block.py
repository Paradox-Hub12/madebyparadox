"""Print the "a JustKnow site" / "Website by JustForge" + MADE BY PARADOX blocks for sites that keep their own brand
(JustKnow: My Rough Page and its cbse. / sat. sites; JustForge: sites we built, e.g. trackalmanac.com, nexustimeline.com).

The block fits any theme: the logos' dark parts use the site's own text colour (currentColor), the
lime parts stay JustKnow lime, the captions use the site's text colour at lower strength, and the QR
codes sit on their own cream cards. Nothing else on the site changes.

What it holds, left to right (wraps on phones):
  1. the JustKnow logo + "A JustKnow site", linking to madebyparadox.com/know
  2. the two QR codes, same size, without their own MADE BY PARADOX line (website: madebyparadox.com/know; WhatsApp), captions outside
  3. the inline MADE BY PARADOX in lime, last, linking to madebyparadox.com

Two parts (Justine, 15 Dec 2026: no second footer):
  --footer  only the JustKnow logo + "A JustKnow site · Made by Paradox", for the empty right side of the
            site's own footer (top row, level with the site's logo), on every page.
  --about   the full block above (logo, both QR codes, MADE BY PARADOX), for the About page only.

Usage:  python3 src/brand/endorse_block.py know --footer > footer-mark.html
        python3 src/brand/endorse_block.py know --about --name "My Rough Page" > about-block.html
Images are built in (works offline).
"""
import base64, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMG, QR = ROOT / 'assets' / 'img', ROOT / 'assets' / 'qr'
WHATSAPP = 'https://wa.me/message/EUSMYCICRRTSM1'
BRANDS = {'know': ('JustKnow', '#5E8F0C')}
BRANDS['forge'] = ('JustForge', '#2F7BF5')
# wording per brand: (footer mark line, About sentence with {site}, About sentence without a site name, website QR caption)
WORDS = {
    'know':  ('A JustKnow site · Made by Paradox',
              '{site} is part of JustKnow, the learning side of Made by Paradox.', 'A JustKnow site. Made by Paradox.',
              'More from JustKnow'),
    'forge': ('Website by JustForge · Made by Paradox',
              '{site} was designed and built by JustForge, the website service of Made by Paradox.', 'Website by JustForge. Made by Paradox.',
              'Want a website like this?'),
}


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
    w = WORDS[key]
    line = w[1].format(site=site_name) if site_name else w[2]
    return f'''<!-- {name} · Made by Paradox block for the About page (src/brand/endorse_block.py {key} --about). Keep it unchanged. -->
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
<a class="mbp-qr" href="https://madebyparadox.com/{key}/" target="_blank" rel="noopener"><img src="{web}" alt="QR code for madebyparadox.com/{key}"><b>madebyparadox.com/{key}</b><span>{w[3]}</span></a>
<a class="mbp-qr" href="{WHATSAPP}" target="_blank" rel="noopener"><img src="{wa}" alt="QR code to chat with Made by Paradox on WhatsApp"><b>Chat on WhatsApp</b><span>Questions, or help</span></a>
</div>
<a class="mbp-madeby" href="https://madebyparadox.com/" target="_blank" rel="noopener">{madeby}</a>
</section>'''


def footer_mark(key='know'):
    name, col = BRANDS[key]
    lockup = inline_svg(IMG / f'just{key}-lockup.svg', name)
    return f'''<!-- {name} mark for the right side of the site's own footer (src/brand/endorse_block.py {key} --footer). Every page, unchanged. -->
<a class="mbp-know-mark" href="https://madebyparadox.com/{key}/" target="_blank" rel="noopener" aria-label="{WORDS[key][0]}">
<style>
.mbp-know-mark{{display:inline-flex;flex-direction:column;align-items:flex-end;gap:5px;color:inherit;text-decoration:none;font-family:inherit}}
.mbp-know-mark svg{{height:20px;width:auto;display:block}}
.mbp-know-mark span{{font-size:12px;line-height:1.3;opacity:.72;white-space:nowrap}}
@media (max-width:640px){{.mbp-know-mark{{align-items:flex-start}}}}
</style>
{lockup}<span>{WORDS[key][0]}</span>
</a>'''


if __name__ == '__main__':
    if '--footer' in sys.argv:
        args = [a for a in sys.argv[1:] if not a.startswith('--')]
        print(footer_mark(args[0] if args else 'know')); sys.exit()
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    name = sys.argv[sys.argv.index('--name') + 1] if '--name' in sys.argv else None
    if name in args: args.remove(name)
    print(block(args[0] if args else 'know', name))
