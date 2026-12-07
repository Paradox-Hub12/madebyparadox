"""Rebuild the Made by Paradox QR cards so the website and WhatsApp cards are exactly the same size.

Four versions of every card, all 50 units wide (website cards and the WhatsApp card match):
  -label         header text on the card ("VISIT OUR WEBSITE" / "CHAT ON WHATSAPP") + MADE BY PARADOX underneath
  (plain name)   no header, MADE BY PARADOX underneath: put the caption outside the card
  -label-nologo  header text, no MADE BY PARADOX
  -nologo        just the code, square

The QR codes themselves are taken from the tested files already in assets/qr (they are not regenerated),
so every code still scans. Run:  python3 src/brand/qr_cards.py   (then it writes SVG + 1024 px PNG).
"""
import re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from textpath import text_path, metrics

QR = Path(__file__).resolve().parents[2] / 'assets' / 'qr'
PAPER, INK = '#F6F3EC', '#16141A'
# key: (border/X colour, text colour on cream)
COL = dict(home=('#FF5B1F', '#C2410C'), staple=('#F23B3B', '#D62A2A'), grade=('#0F9A4B', '#0F9A4B'),
           flix=('#FFC21A', '#B07D00'), forge=('#2F7BF5', '#2F7BF5'), craft=('#9B5CF6', '#9B5CF6'),
           draft=('#0A968F', '#0A968F'), figure=('#E0368F', '#E0368F'), seen=('#E2563F', '#E2563F'),
           know=('#5E8F0C', '#5E8F0C'), whatsapp=('#16994F', '#16994F'))
W, PAD, Q = 50.0, 2.5, 45.0          # card width, inner margin, QR block size
HEAD = 5.0                           # header band height
LOGO_H = 6.06                        # MADE BY PARADOX strip height
CAP = 2.55                           # header cap height


def src(key):
    return QR / ('madebyparadox-whatsapp-qr' if key == 'whatsapp' else f'madebyparadox-qr-{key}')


def parts(key):
    """Pull the tested QR block and the inline MADE BY PARADOX block out of the existing files."""
    s = Path(str(src(key)) + '.svg').read_text() if key == 'whatsapp' else Path(str(src(key)) + '.svg').read_text()
    qr = re.search(r'<svg x="2\.5" y="2\.5" width="\d+" height="\d+" viewBox="0 0 (\d+) \1" shape-rendering="crispEdges">.*?</g></g></svg>', s, re.S)
    logo = re.search(r'<svg x="[\d.]+" y="[\d.]+" width="[\d.]+" height="[\d.]+" viewBox="-4 -4 791\.2 96">.*?</svg>', s, re.S)
    title = re.search(r'<title>(.*?)</title>', s).group(1)
    return qr.group(0), logo.group(0), title


def header(text, colour):
    upem, cap, _ = metrics('mono', 800)
    size = CAP * upem / cap
    d, adv = text_path(text, fam='mono', wght=800, size=size, track=0.06)
    x = (W - adv) / 2
    y = HEAD / 2 + CAP / 2 + 1.35        # baseline, centred in the band below the border
    return f'<g transform="translate({x:.3f} {y:.3f})"><path d="{d}" fill="{colour}"/></g>'


def card(key, label, logo):
    edge, text = COL[key]
    qr, logo_svg, title = parts(key)
    top = HEAD if label else 0.0
    h = top + PAD + Q + (LOGO_H if logo else PAD)
    qr = re.sub(r'<svg x="2\.5" y="2\.5" width="\d+" height="\d+"', f'<svg x="{PAD}" y="{top + PAD:.2f}" width="{Q:.0f}" height="{Q:.0f}"', qr, count=1)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.2f} {h:.2f}"><title>{title}</title>',
           f'<rect x="0.45" y="0.45" width="{W - 0.9:.2f}" height="{h - 0.9:.2f}" rx="3" fill="{PAPER}" stroke="{edge}" stroke-width="0.9"/>']
    if label:
        out.append(header('CHAT ON WHATSAPP' if key == 'whatsapp' else 'VISIT OUR WEBSITE', text))
    out.append(qr)
    if logo:
        lw = 35.10
        out.append(re.sub(r'<svg x="[\d.]+" y="[\d.]+" width="[\d.]+" height="[\d.]+"',
                          f'<svg x="{(W - lw) / 2:.2f}" y="{top + PAD + Q + 0.6:.2f}" width="{lw:.2f}" height="4.26"', logo_svg, count=1))
    out.append('</svg>')
    return '\n'.join(out)


def main():
    keys = list(COL)
    # read every source first: the plain files are overwritten below
    cache = {k: parts(k) for k in keys}
    global parts
    parts = lambda k: cache[k]
    for k in keys:
        base = str(src(k))
        for suffix, label, logo in [('-label', True, True), ('', False, True), ('-label-nologo', True, False), ('-nologo', False, False)]:
            svg = Path(base + suffix + '.svg'); svg.write_text(card(k, label, logo))
            subprocess.run(['rsvg-convert', '-w', '1024', '-o', base + suffix + '.png', str(svg)], check=True)
    print('wrote', len(keys) * 4, 'cards')


if __name__ == '__main__':
    main()
