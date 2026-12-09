"""Document (file-type) icons for Made by Paradox apps, e.g. .jchalk for JustChalk.
A Paper page with a folded corner, the app's own icon tile on it, and a band in the app colour
with the file extension in ink. Small sizes (16-32 px) drop the text so they stay clear.
Usage: python3 src/brand/doc_icon.py justchalk jchalk '#64748B' assets/img/justchalk-icon.svg <outdir>
Standard (9 Dec 2026): app icon = the product tile (full name + square full stop); file icon = this page with that tile, never initials."""
import sys, re, subprocess
from pathlib import Path
from PIL import Image
key, ext, col, icon_svg, out = sys.argv[1:6]
out = Path(out); out.mkdir(parents=True, exist_ok=True)
INK, PAPER, LINE = '#16141A', '#F6F3EC', '#BDB6A8'
tile = Path(icon_svg).read_text()
inner = re.sub(r'^<svg[^>]*>|</svg>\s*$', '', tile.strip())
sys.path.insert(0, str(Path(__file__).resolve().parent))
from textpath import text_path, metrics

def page(size_class):
    # 256 x 256 canvas, page 176 wide x 224 tall, centred
    x0, y0, w, h, f = 40, 16, 176, 224, 52      # f = folded-corner size
    body = (f'<path d="M{x0+10},{y0} H{x0+w-f} L{x0+w},{y0+f} V{y0+h-10} Q{x0+w},{y0+h} {x0+w-10},{y0+h} '
            f'H{x0+10} Q{x0},{y0+h} {x0},{y0+h-10} V{y0+10} Q{x0},{y0} {x0+10},{y0} Z" fill="{PAPER}" stroke="{LINE}" stroke-width="5"/>'
            f'<path d="M{x0+w-f},{y0} V{y0+f-8} Q{x0+w-f},{y0+f} {x0+w-f+8},{y0+f} H{x0+w} Z" fill="{col}" opacity=".45"/>')
    band_y = y0 + h - 58
    band = '' if size_class == 'small' else f'<path d="M{x0},{band_y} H{x0+w} V{y0+h-10} Q{x0+w},{y0+h} {x0+w-10},{y0+h} H{x0+10} Q{x0},{y0+h} {x0},{y0+h-10} Z" fill="{col}"/>'
    if size_class == 'small':
        ts = 150; tx = 128 - ts/2 - 4; ty = 84
        label = ''
    else:
        ts = 116; tx = 128 - ts/2; ty = 46
        upem, cap, _ = metrics('mono', 800); size = 26 * upem / cap
        d, adv = text_path('.' + ext.upper(), fam='mono', wght=800, size=size, track=0.04)
        sc = min(1, (w - 28) / adv)
        label = f'<g transform="translate({128 - adv*sc/2:.2f} {band_y + 29 + 13*sc:.2f}) scale({sc:.3f})"><path d="{d}" fill="{INK}"/></g>'
    t = f'<svg x="{tx}" y="{ty}" width="{ts}" height="{ts}" viewBox="0 0 128 128">{inner}</svg>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">{body}{band}{t}{label}</svg>'

for cls in ('large', 'small'):
    (out / f'{key}-document-icon{"" if cls=="large" else "-small"}.svg').write_text(page(cls))
imgs = {}
for s in (16, 20, 24, 32, 40, 48, 64, 96, 128, 256, 512):
    src = out / f'{key}-document-icon{"-small" if s <= 48 else ""}.svg'
    p = out / f'{key}-document-icon-{s}.png'
    subprocess.run(['rsvg-convert', '-w', str(s), '-h', str(s), str(src), '-o', str(p)], check=True)
    imgs[s] = Image.open(p).convert('RGBA')
big = imgs[256]
big.save(out / f'{key}-document.ico', sizes=[(s, s) for s in (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)],
         append_images=[imgs[s] for s in (16, 20, 24, 32, 40, 48, 64, 96, 128)])
print('ok', sorted(p.name for p in out.iterdir()))
