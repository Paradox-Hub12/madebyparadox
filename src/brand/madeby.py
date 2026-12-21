"""MADE BY PARADOX: the master logo (December 2026).

Two layouts, both in the custom boxy capitals:
  stacked  MADE BY small above PARADOX, left-aligned (preferred wherever both lines fit)
  inline   small MADE BY on the baseline, then PARADOX (tight spaces: footers, sign-offs, narrow headers)

Writes to /assets/img/:
  made-by-paradox-{stacked,inline}.svg            ink + orange (light backgrounds)
  made-by-paradox-{stacked,inline}-reverse.svg    paper + orange (dark backgrounds)
  made-by-paradox-{stacked,inline}-mono.svg       one colour (currentColor)
  made-by-paradox-{stacked,inline}-<key>[-reverse].svg   per product/service page: MADE BY and the X take that page's colour
Run:  python3 src/brand/madeby.py   (pip install shapely fonttools)
"""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from boxy import word, boxword
from shapely.geometry import Polygon, box
from shapely.affinity import translate as T, scale as SC
from shapely.ops import unary_union

INK, PAPER, OR = '#16141A', '#F6F3EC', '#FF5B1F'
A = [(8, 6), (32, 6), (92, 94), (68, 94)]
B = [(68, 6), (92, 6), (32, 94), (8, 94)]

def _d(g):
    ps = [g] if g.geom_type == 'Polygon' else list(g.geoms); o = ''
    for p in ps:
        for r in [p.exterior, *p.interiors]:
            cs = list(r.coords)[:-1]; o += 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in cs) + 'Z'
    return o

def mark(ca, cb, tx, ty, gap=5.5):
    """Twist X: stroke A over B at the top, under it at the bottom."""
    PA, PB = Polygon(A), Polygon(B); top = box(-20, -20, 120, 50); bot = box(-20, 50, 120, 120)
    Bd = PB.difference(PA.buffer(gap, join_style=2).intersection(top))
    Ad = PA.difference(PB.buffer(gap, join_style=2).intersection(bot))
    return f'<g transform="translate({tx:.2f} {ty:.2f})"><path d="{_d(Bd)}" fill="{cb}"/><path d="{_d(Ad)}" fill="{ca}"/></g>'

def svg(vb, body, title='Made by Paradox'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n'

WG, WX = word()                 # PARADOX letters (P..O); the X is the Twist X mark
WEND = WX + 2 + 84              # right edge of the X

def madeby():
    g1, w1 = boxword('MADE'); g2, w2 = boxword('BY')
    return unary_union([g1, T(g2, w1 + 44, 0)]), w1 + 44 + w2
MB, MBW = madeby()

def paradox(x0, y0, cw, cx):
    return f'<path d="{_d(T(WG, x0, y0))}" fill="{cw}"/>' + mark(cx, cw, x0 + WX + 2 - 8, y0 - 6)

def stacked(cm, cw, cx, s=.36, gap=14):
    g = SC(MB, s, s, origin=(0, 0)); y0 = 88 * s + gap
    return svg(f'-4 -4 {WEND + 8:.1f} {y0 + 96:.1f}', f'<path d="{_d(g)}" fill="{cm}"/>' + paradox(0, y0, cw, cx))

def inline(cm, cw, cx, s=.40, gap=22):
    g = SC(MB, s, s, origin=(0, 0)); g = T(g, 0, 88 - 88 * s); x0 = MBW * s + gap
    return svg(f'-4 -4 {x0 + WEND + 8:.1f} 96', f'<path d="{_d(g)}" fill="{cm}"/>' + paradox(x0, 0, cw, cx))

def page_colours():
    """(key, light colour, dark colour) for every product and service, read from the site generator."""
    src = (ROOT / 'src/site/build.py').read_text()
    ns = {'__file__': str(ROOT / 'src/site/build.py')}
    end = min(i for i in (src.find("CSS = r'''"), src.find('\nimport sys, hashlib')) if i > 0)
    exec(src[:end], ns)
    have = [(a['k'], a['col'], a['colD']) for a in ns['APPS'] + ns['SERVICES'] + ns.get('LEARN', [])]
    return have + [u for u in UPCOMING if u[0] not in {h[0] for h in have}]

# Products with a name and colour but no website page yet (8 Dec 2026). Remove once they're in build.py.
UPCOMING = [('pixel', '#C026D3', '#C026D3'), ('press', '#0891B2', '#0891B2'), ('chalk', '#64748B', '#64748B'), ('claim', '#A4824A', '#A4824A'), ('beam', '#7404B0', '#A445EB')]

if __name__ == '__main__':
    out = ROOT / 'assets/img'; out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, f in (('stacked', stacked), ('inline', inline)):
        files[f'made-by-paradox-{name}.svg'] = f(OR, INK, OR)
        files[f'made-by-paradox-{name}-reverse.svg'] = f(OR, PAPER, OR)
        files[f'made-by-paradox-{name}-mono.svg'] = f('currentColor', 'currentColor', 'currentColor')
        for k, cl, cd in page_colours():
            files[f'made-by-paradox-{name}-{k}.svg'] = f(cl, INK, cl)
            files[f'made-by-paradox-{name}-{k}-reverse.svg'] = f(cd, PAPER, cd)
    for n, c in files.items():
        (out / n).write_text(c)
    print(f'wrote {len(files)} files to {out}')
