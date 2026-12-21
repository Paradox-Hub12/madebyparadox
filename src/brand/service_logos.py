import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textpath import text_path, metrics
from boxy import boxword
from shapely.affinity import translate as T, scale as SC

INK = '#16141A'; PAPER = '#F6F3EC'

def _d(g):
    polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    out = ''
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            cs = list(ring.coords)[:-1]
            out += 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in cs) + 'Z'
    return out

def svg(vb, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>\n'

def lockup(word, cj, cp):
    upm, capm, _ = metrics('mono', 800)
    capH = 0.6 * 88; sj = capH / (capm / upm)
    dj, ex = text_path('JUST', 'mono', 800, sj, 0, 88, track=0.02)
    x0 = ex + 14
    g, w2 = boxword(word.upper())
    dx = x0 + w2 + 10
    return svg(f'-2 -4 {dx+26} 96', f'<path d="{dj}" fill="{cj}"/><path d="{_d(T(g,x0,0))}" fill="{cp}"/><rect x="{dx}" y="68" width="20" height="20" fill="{cj}"/>')

_, WREF = boxword('STAPLE')
def icon(word, tile):
    s = 100 / (WREF + 30)
    g, w = boxword(word.upper()); tw = w + 30
    g = SC(g, s, s, origin=(0, 0)); x0 = (128 - tw * s) / 2; y0 = (128 - 88 * s) / 2
    g = T(g, x0, y0); dx = x0 + (w + 10) * s
    return svg('0 0 128 128', f'<rect width="128" height="128" rx="30" fill="{tile}"/><path d="{_d(g)}" fill="{INK}"/><rect x="{dx:.2f}" y="{y0+68*s:.2f}" width="{20*s:.2f}" height="{20*s:.2f}" fill="{INK}"/>')

SERVICES = {
    'forge':  ('Forge',  '#2F7BF5'),
    'craft':  ('Craft',  '#9B5CF6'),
    'draft':  ('Draft',  '#0A968F'),
    'figure': ('Figure', '#E0368F'),
    'seen':   ('Seen',   '#E2563F'),
    # Learning
    'know':   ('Know',   '#5E8F0C'),
    # Products added 8 Dec 2026
    'pixel':  ('Pixel',  '#C026D3'),
    'press':  ('Press',  '#0891B2'),
    'chalk':  ('Chalk',  '#64748B'),
    'claim':  ('Claim',  '#A4824A'),   # 12 Dec 2026
    'beam':   ('Beam',   '#7404B0'),   # 21 Dec 2026; on dark use #A445EB, icon letters cream
}

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    os.makedirs(out, exist_ok=True)
    for k, (w, c) in SERVICES.items():
        open(f'{out}/just{k}-lockup.svg', 'w').write(lockup(w, c, INK))
        open(f'{out}/just{k}-lockup-reverse.svg', 'w').write(lockup(w, c, PAPER))
        open(f'{out}/just{k}-icon.svg', 'w').write(icon(w, c))
    print(sorted(os.listdir(out)))
