"""Build three motion variants of madebyparadox.com into site/v/{a,b,c}/ from the live site's own content."""
import os, sys, html, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src/brand'))
from boxy import boxword

OUT = os.environ.get('VARIANTS_OUT', str(ROOT / 'v'))
src = open(ROOT / 'src/site/build.py').read()
ns = {'__file__': str(ROOT / 'src/site/build.py')}
exec(src[:src.index("CSS = r'''")], ns)
APPS, SERVICES, STEPS, EMAIL = ns['APPS'], ns['SERVICES'], ns['STEPS'], ns['EMAIL']
extra_buttons, hint_html = ns['extra_buttons'], ns['hint_html']
ALL = APPS + SERVICES
KIND = {'staple': 'PDF tool', 'grade': 'Answer-sheet grading', 'flix': 'Movie & TV library',
        'forge': 'Websites', 'craft': 'Apps & software', 'draft': 'Documents & design', 'figure': 'Data & analysis'}
for a in ALL:
    a['svc'] = a in SERVICES
    a['kind'] = ('Service' if a['svc'] else 'Product') + ' · ' + KIND[a['k']]
e = html.escape

# ---------- inline boxy name (fill = currentColor, dot = --c) ----------
def _d(g):
    polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    out = ''
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            cs = list(ring.coords)[:-1]
            out += 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in cs) + 'Z'
    return out
NAMES = {}
for a in ALL:
    g, w = boxword(a['name'][4:].upper())
    NAMES[a['k']] = (_d(g), w)
def name_svg(k, cls='nm', dot='var(--c)'):
    d, w = NAMES[k]
    return (f'<svg class="{cls}" viewBox="0 0 {w+30:.0f} 88" aria-hidden="true" focusable="false" style="--ar:{(w+30)/88:.3f}">'
            f'<path d="{d}" fill="currentColor"/><rect x="{w+10:.0f}" y="68" width="20" height="20" fill="{dot}"/></svg>')

def pic(light, dark, alt, cls=''):
    return (f'<img class="{cls} lt" src="/assets/img/{light}" alt="{alt}">'
            f'<img class="{cls} dk" src="/assets/img/{dark}" alt="" aria-hidden="true">')

def words(text, start=0):
    out = []
    for i, w in enumerate(text.split(' ')):
        out.append(f'<span class="w"><span style="--i:{i+start}">{w}</span></span>')
    return ' '.join(out)

# ---------- page shell ----------
VNAME = {'a': 'A · The Deck', 'b': 'B · The Line-up', 'c': 'C · The Bands'}
def page(v, title, desc, body, key=None, bodycls='', accent=None, dark=False):
    sfx = f'-{key}' if key else ''
    style = f' style="--c:{accent}"' if accent else ''
    wm = pic(f'paradox-wordmark{sfx}.svg', f'paradox-wordmark{sfx}-reverse.svg', 'PARADOX')
    if dark:
        wm = f'<img src="/assets/img/paradox-wordmark{sfx}-reverse.svg" alt="PARADOX">'
    home = f'/v/{v}/'
    sign = (f'by-paradox{sfx}.svg', f'by-paradox{sfx}-reverse.svg')
    sg = f'<img src="/assets/img/{sign[1]}" alt="by PARADOX">' if dark else pic(sign[0], sign[1], 'by PARADOX')
    return f'''<!DOCTYPE html>
<html lang="en"{' class="dark"' if dark else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex">
<link rel="icon" href="/assets/img/paradox-mark{sfx}.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/BricolageGrotesque-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/v/base.css">
<link rel="stylesheet" href="/v/{v}.css">
<script src="/v/motion.js" defer></script>
<script src="/v/{v}.js" defer></script>
</head>
<body class="v{v} {bodycls}"{style}>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
<a class="home" href="{home}" aria-label="Paradox home">{wm}</a>
<nav aria-label="Main"><a href="{home}#products" data-jump="products">Products</a><a href="{home}#services" data-jump="services">Services</a><a href="mailto:{EMAIL}">Contact</a><a class="lab" href="/v/" title="Switch variant">{VNAME[v]}</a></nav>
</header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="row">
<div class="sign">{sg}</div>
<small><a href="/v/" class="vswitch">Motion lab: {VNAME[v]} · switch</a><br>Apps, services and learning. Made by Paradox. Say hello: <a href="mailto:{EMAIL}">{EMAIL}</a> · © 2026 Made by Paradox</small>
</div></footer>
</body>
</html>
'''

LEAD = 'Small apps that each do one job properly, and made-to-order websites, apps, documents and analysis. All made with passion. Simple on the surface, obsessive underneath.'
WHY_H = 'Made for the love of it.'
WHY_P = 'Every app and every service here comes from the same place: passion for making things properly. Someone needs something, and making it well is the fun part. That’s why the apps do one job without the clutter, and why the services have no price list.'

def actions(a):
    if a['svc']:
        return (f'<a class="btn" href="mailto:{EMAIL}?subject={a["name"]}%20project">Start a project <span class="arr">→</span></a>'
                f'<a class="btn ghost" href="../#services" data-jump="services">Other services</a><span class="plat">{a["platform"]}</span>')
    if a.get('open'):
        return (f'<a class="btn" href="{a["open"]}">Open {a["name"]} <span class="arr">→</span></a>'
                f'{extra_buttons(a)}<span class="plat">{a["platform"]}</span>'
                f'<p class="hint" style="flex:0 0 100%;font-size:14px;color:var(--muted);margin:2px 0 0"><span style="display:block;max-width:52ch">{hint_html(a)}</span></p>')
    return (f'<a class="btn" aria-disabled="true" role="link">Download · coming soon</a>'
            f'<a class="btn ghost" href="mailto:{EMAIL}?subject={a["name"]}">Tell me when it’s out</a><span class="plat">{a["platform"]}</span>')

def body_sections(a):
    feats = ''.join(f'<div data-reveal style="--i:{i}"><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(a['feats']))
    out = f'<section class="sec"><div class="wrap"><p class="over">{"What’s included" if a["svc"] else "What it does"}</p><div class="feats">{feats}</div></div></section>'
    if a['svc']:
        steps = ''.join(f'<div data-reveal style="--i:{i}"><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(STEPS))
        out += f'<section class="sec"><div class="wrap"><p class="over">How it works</p><div class="steps">{steps}</div></div></section>'
        price = ('<p class="lead" style="margin-top:14px">We do this because we love making things, not for the money. So there’s no price list. It’s up to you: pay what the work is worth to you, even if that’s the bare minimum. Almost free is fine. We do the job properly either way.</p>'
                 '<div class="promise" data-reveal><h3>Don’t like it? Pay nothing. Keep it anyway.</h3><p>If what we make isn’t for you, you owe us nothing for the work, and it’s still yours to keep.</p></div>'
                 '<p class="small">The only exception: things we buy in your name, like a domain or paid hosting, are paid at cost, because they belong to you. We always ask before buying anything.</p>')
    else:
        price = ('<p class="lead" style="margin-top:14px">Made for the love of it, not for the money. Use it, and if it helps, pay what it’s worth to you.</p>'
                 '<div class="promise" data-reveal><h3>Don’t like it? Pay nothing. Keep it anyway.</h3><p>No trial that runs out, no features locked away.</p></div>')
    out += f'<section class="sec price"><div class="wrap"><p class="over">Price</p><h2 style="margin-top:8px;font-size:clamp(32px,4vw,48px)" data-reveal>Pay what you feel.</h2>{price}</div></section>'
    return out

def nxt(a):
    i = ALL.index(a); return ALL[(i + 1) % len(ALL)]

def write(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(s)

# =====================================================================
# A: THE DECK
# =====================================================================
def a_card(a, i):
    return (f'<a class="card" href="/v/a/{a["k"]}/" data-card="{a["k"]}" style="--c:{a["col"]};--cd:{a["colD"]};--i:{i}">'
            f'<span class="ci"><span class="tile"><img src="/assets/img/just{a["k"]}-icon.svg" alt=""></span>'
            f'<span class="meta">{pic(f"just{a["k"]}-lockup.svg", f"just{a["k"]}-lockup-reverse.svg", a["name"], "lk")}'
            f'<span class="short">{a["short"]}</span><span class="go">Open <span class="arr">→</span></span></span></span></a>')

def a_home():
    pc = ''.join(a_card(a, i) for i, a in enumerate(APPS))
    sc = ''.join(a_card(a, i + 3) for i, a in enumerate(SERVICES))
    body = f'''<section class="deck" id="deck" aria-label="Apps and services">
<div class="stage">
<div class="hero-copy">
<p class="over">Paradox · apps and services</p>
<h1 class="words">{words('Just what you need')}<span class="dot">.</span></h1>
<p class="lead">{LEAD}</p>
<div class="acts"><a class="btn" href="#products" data-jump="products">See everything <span class="arr">↓</span></a><a class="btn ghost" href="mailto:{EMAIL}">Start a project</a></div>
</div>
<div class="board">
<div class="grp" id="products"><div class="glabel"><p class="over">Products</p><h2>Apps you can use.</h2></div><div class="row r3">{pc}</div></div>
<div class="grp" id="services"><div class="glabel"><p class="over">Services</p><h2>Made for you. Pay what you feel.</h2></div><div class="row r4">{sc}</div></div>
</div>
<p class="hint" aria-hidden="true"><span></span>Scroll to spread the deck</p>
</div>
</section>
<section class="sec why" id="why"><div class="wrap"><p class="over">Why</p><h2 data-reveal>{WHY_H}</h2><p class="lead" data-reveal style="--i:1">{WHY_P}</p></div></section>'''
    return page('a', 'Paradox · Just what you need.', 'Small apps and made-for-you services by Paradox.', body, bodycls='is-home')

def a_detail(a):
    n = nxt(a)
    body = f'''<section class="dhero"><div class="wrap dgrid">
<div class="dcopy">
<a class="backlink" href="/v/a/#deck" data-back><span>←</span> All apps and services</a>
<p class="over kind">{a['kind']}</p>
{pic(f"just{a['k']}-lockup.svg", f"just{a['k']}-lockup-reverse.svg", a['name'], 'dlock')}
<h1 class="words">{words(a['line'])}</h1>
<p class="brandline">Just what you need.</p>
<p class="lead" style="margin-top:18px">{a['about']}</p>
<div class="acts">{actions(a)}</div>
</div>
<div class="tile big" style="view-transition-name:tile-{a['k']}"><img src="/assets/img/just{a['k']}-icon.svg" alt="{a['name']} icon"></div>
</div></section>
{body_sections(a)}
<section class="sec nextsec"><div class="wrap"><p class="over">Next up</p>
<a class="nextcard" href="/v/a/{n['k']}/" data-card="{n['k']}" data-next style="--c:{n['col']};--cd:{n['colD']}">
<span class="tile" data-vt="tile-{n['k']}"><img src="/assets/img/just{n['k']}-icon.svg" alt=""></span>
<span class="meta">{pic(f"just{n['k']}-lockup.svg", f"just{n['k']}-lockup-reverse.svg", n['name'], 'lk')}<span class="short">{n['line']}</span></span>
<span class="go">Open <span class="arr">→</span></span></a></div></section>'''
    return page('a', f"{a['name']} · {a['line']}", f"{a['name']}: {a['short']}", body, a['k'], 'is-detail', a['col'])

# =====================================================================
# B: THE LINE-UP (dark)
# =====================================================================
def b_card(a, i):
    return (f'<a class="bcard" href="/v/b/{a["k"]}/" data-card="{a["k"]}" data-i="{i}" data-name="{a["name"]}" style="--c:{a["colD"]}">'
            f'<span class="face"><span class="just">JUST</span>{name_svg(a["k"], "nm", "#16141A")}</span>'
            f'<span class="info"><span class="kind">{a["kind"]}</span><span class="line">{a["line"]}</span>'
            f'<span class="short">{a["short"]}</span><span class="go">Open <span class="arr">→</span></span></span></a>')

def b_home():
    reel = ''.join(f'<span class="item" style="--c:{a["colD"]}">{name_svg(a["k"])}</span>' for a in ALL)
    cards = ('<div class="divider" id="products"><p class="over">Products</p><h2>Apps you can use.</h2><p>One job each. Download them or open them in your browser.</p></div>'
             + ''.join(b_card(a, i) for i, a in enumerate(APPS))
             + '<div class="divider" id="services"><p class="over">Services</p><h2>Made for you.</h2><p>Tell us what you need. Pay what you feel, or nothing if you don’t like it.</p></div>'
             + ''.join(b_card(a, i + 3) for i, a in enumerate(SERVICES)))
    ticks = ''.join(f'<button type="button" class="tick" data-go="{i}" style="--c:{a["colD"]}" aria-label="Show {a["name"]}"></button>' for i, a in enumerate(ALL))
    mq = '<span>Just what you need <b>✕</b> Made for the love of it <b>✕</b> Pay what you feel <b>✕</b> One job each <b>✕</b> </span>'
    why = ' '.join(f'<span class="ww">{w}</span>' for w in WHY_P.split(' '))
    body = f'''<section class="bhero wrap">
<p class="over">Paradox · apps and services</p>
<h1 class="slotline" aria-label="Just what you need."><span class="just" aria-hidden="true">JUST</span><span class="slot" aria-hidden="true"><span class="reel">{reel}</span></span></h1>
<p class="lead">{LEAD}</p>
<div class="acts"><a class="btn" href="#lineup" data-jump="products">See the line-up <span class="arr">↓</span></a><a class="btn ghost" href="mailto:{EMAIL}">Start a project</a></div>
</section>
<div class="marquee" aria-hidden="true"><div class="mq">{mq}{mq}{mq}{mq}</div></div>
<section class="rail" id="lineup" aria-label="Apps and services">
<div class="rail-stage">
<div class="rail-head wrap"><p class="over">The line-up</p><p class="count" aria-live="polite"><span class="cur">01</span> / 07 · <span class="nmlabel">JustStaple</span></p></div>
<div class="track">{cards}</div>
<div class="ticks wrap">{ticks}</div>
</div>
</section>
<section class="sec why" id="why"><div class="wrap"><p class="over">Why</p><h2>{WHY_H}</h2><p class="scrub">{why}</p></div></section>
<div class="curtain" aria-hidden="true"><div class="cin"><span class="just">JUST</span><span class="cname"></span></div></div>'''
    return page('b', 'Paradox · Just what you need.', 'Small apps and made-for-you services by Paradox.', body, bodycls='is-home', dark=True)

def b_detail(a):
    n = nxt(a)
    body = f'''<section class="bdhero"><div class="wrap">
<a class="backlink" href="/v/b/#lineup" data-back><span>←</span> The line-up</a>
<p class="over kind">{a['kind']}</p>
<div class="bigname"><span class="just">JUST</span>{name_svg(a['k'], 'nm', 'currentColor')}</div>
<h1 class="words">{words(a['line'])}</h1>
<p class="brandline">Just what you need.</p>
<p class="lead" style="margin-top:18px">{a['about']}</p>
<div class="acts">{actions(a)}</div>
</div></section>
{body_sections(a)}
<a class="bnext" href="/v/b/{n['k']}/" data-card="{n['k']}" data-next style="--c:{n['colD']}"><span class="wrap"><span class="over">Next up</span><span class="nn"><span class="just">JUST</span>{name_svg(n['k'], 'nm', '#16141A')}</span><span class="line">{n['line']} <span class="arr">→</span></span></span></a>
<div class="curtain" aria-hidden="true"><div class="cin"><span class="just">JUST</span><span class="cname"></span></div></div>
<template id="names">{''.join(f'<span data-k="{x["k"]}" data-c="{x["colD"]}">{name_svg(x["k"], "nm", "#16141A")}</span>' for x in ALL)}</template>'''
    return page('b', f"{a['name']} · {a['line']}", f"{a['name']}: {a['short']}", body, a['k'], 'is-detail', a['colD'], dark=True)

# =====================================================================
# C: THE BANDS
# =====================================================================
def c_band(a, i, extra=''):
    return (f'<a class="band{extra}" id="band-{a["k"]}" href="/v/c/{a["k"]}/" data-card="{a["k"]}" style="--c:{a["col"]};--bc:{a["colD"] if a["k"]=="flix" else a["col"]};--i:{i}">'
            f'<span class="bg"></span><span class="inner wrap">'
            f'<span class="bl"><span class="kind">{a["kind"]}</span><span class="name"><span class="just">JUST</span>{name_svg(a["k"], "nm", "#16141A")}</span><span class="line">{a["line"]}</span></span>'
            f'<span class="br"><img class="ic" src="/assets/img/just{a["k"]}-icon.svg" alt=""><span class="short">{a["short"]}</span><span class="go">Open <span class="arr">→</span></span></span>'
            f'</span></a>')

def breathe_words(t):
    out, i = [], 0
    ws = t.split(' ')
    for wi, w in enumerate(ws):
        chars = ''.join(f'<span class="ch" style="--i:{i+j}">{ch}</span>' for j, ch in enumerate(w)); i += len(w) + 1
        dot = '<span class="dot">.</span>' if wi == len(ws) - 1 else ''
        out.append(f'<span class="wd" aria-hidden="true">{chars}{dot}</span>')
    return ' '.join(out)

def c_home():
    spec = ''.join(f'<a href="#band-{a["k"]}" style="--c:{a["colD"] if a["k"]=="flix" else a["col"]};--i:{i}"><span class="tip">{a["name"]}</span></a>' for i, a in enumerate(ALL))
    pb = ''.join(c_band(a, i) for i, a in enumerate(APPS))
    sb = ''.join(c_band(a, i) for i, a in enumerate(SERVICES))
    body = f'''<section class="chero wrap">
<p class="over">Made by Paradox · apps, services and learning</p>
<h1 class="breathe" aria-label="Just what you need.">{breathe_words("Just what you need")}</h1>
<p class="lead">{LEAD}</p>
<div class="acts"><a class="btn" href="#products" data-jump="products">See everything <span class="arr">↓</span></a><a class="btn ghost" href="mailto:{EMAIL}">Start a project</a></div>
<nav class="spectrum" aria-label="Jump to an app or service">{spec}</nav>
</section>
<section class="bands" aria-label="Apps and services">
<div class="bandgroup" id="products"><div class="ghead wrap"><p class="over">Products</p><h2>Apps you can use.</h2><p>One job each. Download them or open them in your browser.</p></div><div class="stack">{pb}</div></div>
<div class="bandgroup" id="services"><div class="ghead wrap"><p class="over">Services</p><h2>Made for you.</h2><p>Tell us what you need. Pay what you feel, or nothing if you don’t like it.</p></div><div class="stack">{sb}</div></div>
</section>
<section class="sec why" id="why"><div class="wrap"><p class="over">Why</p><h2 data-reveal>{WHY_H}</h2><p class="lead" data-reveal style="--i:1">{WHY_P}</p></div></section>'''
    return page('c', 'Paradox · Just what you need.', 'Small apps and made-for-you services by Paradox.', body, bodycls='is-home')

def c_detail(a):
    n = nxt(a)
    bc = a['colD'] if a['k'] == 'flix' else a['col']
    body = f'''<section class="cdhead" style="--bc:{bc}"><span class="bg" style="view-transition-name:band-{a['k']}"></span>
<div class="wrap inner">
<a class="backlink" href="/v/c/#band-{a['k']}" data-back><span>←</span> All apps and services</a>
<p class="kind">{a['kind']}</p>
<div class="name"><span class="just">JUST</span>{name_svg(a['k'], 'nm', '#16141A')}</div>
<h1 class="words">{words(a['line'])}</h1>
</div></section>
<section class="cdintro"><div class="wrap"><p class="brandline">Just what you need.</p><p class="lead" style="margin-top:14px">{a['about']}</p><div class="acts">{actions(a)}</div></div></section>
{body_sections(a)}
<section class="nextsec"><div class="wrap"><p class="over">Next up</p></div>{c_band(n, 0, ' nextband').replace('data-card=', 'data-next data-card=')}</section>'''
    return page('c', f"{a['name']} · {a['line']}", f"{a['name']}: {a['short']}", body, a['k'], 'is-detail', a['col'])

# =====================================================================
# M: THE MASHUP (dark). C's breathing headline + B's endless slot in the hero,
# A's deck as a hand of playing cards, B's curtain and glows, A's app pages,
# dealt-card dropdowns for Products and Services, and their own pages.
# =====================================================================
JUSTON = {'flix': '#7A5600'}   # JUST on a coloured curtain: paper, except on yellow
LEARN = ns.get('LEARN', [])
for a in LEARN:
    a['svc'] = False; a['learn'] = True; a['kind'] = 'Product · Online classes'   # under Products for now
    if a['k'] not in NAMES:
        g, w = boxword(a['name'][4:].upper()); NAMES[a['k']] = (_d(g), w)
ALLM = APPS + LEARN + SERVICES
def nxtm(a): i = ALLM.index(a); return ALLM[(i + 1) % len(ALLM)]

def inline_logo(name, cls):
    """Inline the MADE BY PARADOX logo so its orange parts follow the page's live accent colour."""
    t = open(ROOT / 'assets/img' / name).read()
    t = t.replace('fill="#FF5B1F"', 'fill="currentColor"').replace('role="img"', f'class="{cls}" role="img"', 1)
    return t

def m_lk(a, cls='lk'):
    """Inline lockup: JUST in the app colour, the name in paper, square stop in the app colour."""
    return f'<span class="{cls}" aria-hidden="true"><span class="jw"><span class="j">JUST</span></span>{name_svg(a["k"], "nm")}</span>'

def m_idx(a):
    return f'<span class="idx br" aria-hidden="true"><img src="/assets/img/just{a["k"]}-icon.svg" alt=""></span>'

def m_card(a, i):
    """A playing card: the app's square icon as the corner mark (a small mirrored one opposite), then the app."""
    return (f'<a class="pc" href="/v/m/{a["k"]}/" data-card="{a["k"]}" data-name="{a["name"]}" style="--c:{a["colD"]};--i:{i}">'
            f'<span class="face">{m_idx(a)}<img class="ic" src="/assets/img/just{a["k"]}-icon.svg" alt="">'
            f'<span class="sr">{a["name"]}: </span>{m_lk(a)}<span class="sh">{a["short"]}</span>'
            f'<span class="go">Open <span class="arr">→</span></span></span></a>')

def m_mini(a, i):
    return (f'<a class="mcard" href="/v/m/{a["k"]}/" data-mcard="{a["k"]}" style="--c:{a["colD"]};--i:{i}">'
            f'<span class="mface"><img class="ic" src="/assets/img/just{a["k"]}-icon.svg" alt="">'
            f'<span class="sr">{a["name"]}: </span>{m_lk(a)}<span class="sh">{a["short"]}</span></span></a>')

GROUPS = {
    'products': dict(title='Products', h='Apps and classes you can use.', p='One job each. Open them in your browser, download them, or join a class. Pay what you feel.', items=APPS + LEARN),
    'services': dict(title='Services', h='Made for you.', p='Tell us what you need and we make it. Pay what you feel, or nothing if you don’t like it.', items=SERVICES),
}
CHEV = '<svg viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def m_mega(g):
    G = GROUPS[g]
    cards = ''.join(m_mini(a, i) for i, a in enumerate(G['items']))
    return (f'<div class="mega" id="mega-{g}" data-mega="{g}" role="region" aria-label="{G["title"]}" style="--n:{len(G["items"])}">'
            f'<div class="mintro"><p class="over">{G["title"]}</p><p class="mh">{G["h"]}</p><p class="mp">{G["p"]}</p>'
            f'<a class="mall" href="/v/m/{g}/">All {G["title"].lower()} <span class="arr">→</span></a></div>'
            f'<div class="mcards">{cards}</div></div>')

import hashlib
def ver(name):
    """Short content hash, so browsers fetch a changed style or script at once instead of a cached copy."""
    return hashlib.sha1((ROOT / 'v' / name).read_bytes()).hexdigest()[:8]

def m_page(title, desc, body, key=None, bodycls='', accent=None):
    sfx = f'-{key}' if key else ''
    style = f' style="--c:{accent};--accent:{accent};--g1:{accent};--g2:{accent}"' if accent else ''
    names = ''.join(f'<span data-k="{x["k"]}" data-c="{x["colD"]}" data-j="{JUSTON.get(x["k"], "#F6F3EC")}">{name_svg(x["k"], "nm", "currentColor")}</span>' for x in ALLM)
    mob = ''.join(f'<p class="over">{GROUPS[g]["title"]}</p><div class="mcards">{"".join(m_mini(a, i) for i, a in enumerate(GROUPS[g]["items"]))}</div><a class="mall" href="/v/m/{g}/">All {g} <span class="arr">→</span></a>' for g in GROUPS)
    dd = lambda g: (f'<div class="dd" data-dd="{g}"><a class="ddl" href="/v/m/{g}/">{GROUPS[g]["title"]}</a>'
                    f'<button type="button" class="ddb" aria-expanded="false" aria-controls="mega-{g}" aria-label="Show {g}">{CHEV}</button></div>')
    return f'''<!DOCTYPE html>
<html lang="en" class="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex">
<link rel="icon" href="/assets/img/paradox-mark{sfx}.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/ChakraPetch-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/v/base.css?v={ver('base.css')}">
<link rel="stylesheet" href="/v/m.css?v={ver('m.css')}">
<script src="/v/motion.js?v={ver('motion.js')}" defer></script>
<script src="/v/m.js?v={ver('m.js')}" defer></script>
</head>
<body class="vm {bodycls}"{style}>
<div class="glow" aria-hidden="true"><i class="g1"></i><i class="g2"></i></div>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
<a class="home" href="/v/m/" aria-label="Made by Paradox: home">{inline_logo('made-by-paradox-stacked-reverse.svg', 'mbp')}</a>
<nav class="mnav" aria-label="Main">{dd('products')}{dd('services')}<a href="mailto:{EMAIL}">Contact</a><a class="lab" href="/v/" title="Switch variant">M · Mashup</a></nav>
<button type="button" class="menub" aria-expanded="false" aria-controls="mob"><span>Menu</span><i></i></button>
</header>
{m_mega('products')}{m_mega('services')}
<div class="mob" id="mob" role="dialog" aria-label="Menu" aria-modal="true">{mob}<a class="mcontact" href="mailto:{EMAIL}">Say hello: {EMAIL}</a></div>
<main id="main">
{body}
</main>
<footer class="foot"><div class="row">
<div class="sign">{inline_logo('made-by-paradox-inline-reverse.svg', 'mbi')}</div>
<small><a href="/v/" class="vswitch">Motion lab: M · Mashup · switch</a><br>Apps, services and learning. Made by Paradox. Say hello: <a href="mailto:{EMAIL}">{EMAIL}</a> · © 2026 Made by Paradox</small>
</div></footer>
<div class="curtain" aria-hidden="true"><div class="cin"><span class="just">JUST</span><span class="cname"></span></div></div>
<template id="names">{names}</template>
</body>
</html>
'''

def m_home():
    rows = ''.join(f'<span class="row" style="--c:{a["colD"]}" data-k="{a["k"]}">{name_svg(a["k"])}</span>' for a in ALLM * 3)
    data = ''.join(f'<span data-k="{a["k"]}" data-c="{a["colD"]}" data-kind="{e(a["kind"])}" data-line="{e(a["line"])}" data-name="{a["name"]}"></span>' for a in ALLM)
    pips = ''.join(f'<button type="button" class="pip" data-go="{i}" style="--c:{a["colD"]}" aria-label="Show {a["name"]}"></button>' for i, a in enumerate(ALLM))
    def grp(g, off):
        G = GROUPS[g]; r = f'r{len(G["items"])}'
        cards = ''.join(m_card(a, i + off) for i, a in enumerate(G['items']))
        return (f'<div class="grp" id="{g}"><a class="ghead" href="/v/m/{g}/"><span class="gt">{G["title"]}<span class="dot">.</span></span>'
                f'<span class="gs">{G["h"]} <span class="all">See all <span class="arr">→</span></span></span></a><div class="cards {r}">{cards}</div></div>')
    why = ' '.join(f'<span class="ww">{w}</span>' for w in WHY_P.split(' '))
    body = f'''<section class="mhero wrap">
<div class="hl">
<p class="over">Made by Paradox · apps, services and learning</p>
<h1 class="breathe" aria-label="Just what you need.">{breathe_words("Just what you need")}</h1>
<p class="lead">{LEAD}</p>
<div class="acts"><a class="btn" href="#deck" data-jump="products">See everything <span class="arr">↓</span></a><a class="btn ghost" href="mailto:{EMAIL}">Start a project</a></div>
</div>
<div class="hr">
<div class="drum" aria-hidden="true"><span class="jw"><span class="just">JUST</span></span><span class="win"><span class="reel">{rows}</span></span></div>
<div class="sinfo" aria-live="polite"><p class="over skind">{ALL[0]["kind"]}</p><p class="sline">{ALL[0]["line"]}</p><a class="sopen" href="/v/m/{ALL[0]["k"]}/" data-scard="{ALL[0]["k"]}" style="--c:{ALL[0]["colD"]}">Open {ALL[0]["name"]} <span class="arr">→</span></a></div>
<div class="pips">{pips}</div>
<div hidden class="sdata">{data}</div>
</div>
</section>
<section class="deck" id="deck" aria-label="Apps and services">
<div class="stage">
<div class="dtitle" aria-hidden="true"><h2>Pick a card<span class="dot">.</span></h2><p>Hover to look closer. Scroll to deal them out.</p></div>
<div class="board">{grp('products', 0)}{grp('services', len(GROUPS['products']['items']))}</div>
</div>
</section>
<section class="sec why" id="why"><div class="wrap"><p class="over">Why</p><h2>{WHY_H}</h2><p class="scrub">{why}</p></div></section>'''
    return m_page('Made by Paradox · Just what you need.', 'Small apps, made-for-you services and online classes. Made by Paradox.', body, bodycls='is-home')

def m_group(g):
    G = GROUPS[g]; order = list(GROUPS); other = order[(order.index(g) + 1) % len(order)]; O = GROUPS[other]
    cards = ''.join(m_card(a, i) for i, a in enumerate(G['items']))
    extra = ''
    if g == 'services':
        steps = ''.join(f'<div data-reveal style="--i:{i}"><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(STEPS))
        extra = (f'<section class="sec"><div class="wrap"><p class="over">How it works</p><div class="steps">{steps}</div></div></section>'
                 '<section class="sec price"><div class="wrap"><p class="over">Price</p><h2 data-reveal>Pay what you feel.</h2><p class="lead" style="margin-top:14px">We do this because we love making things, not for the money. So there’s no price list. Pay what the work is worth to you, even if that’s the bare minimum. We do the job properly either way.</p>'
                 '<div class="promise" data-reveal><h3>Don’t like it? Pay nothing. Keep it anyway.</h3><p>If what we make isn’t for you, you owe us nothing for the work, and it’s still yours to keep.</p></div>'
                 '<p class="small">The only exception: things we buy in your name, like a domain or paid hosting, are paid at cost, because they belong to you. We always ask before buying anything.</p></div></section>')
    elif g == 'learning':
        extra = ''
    else:
        extra = ('<section class="sec price"><div class="wrap"><p class="over">Price</p><h2 data-reveal>Pay what you feel.</h2><p class="lead" style="margin-top:14px">Made for the love of it, not for the money. Use it, and if it helps, pay what it’s worth to you.</p>'
                 '<div class="promise" data-reveal><h3>Don’t like it? Pay nothing. Keep it anyway.</h3><p>No trial that runs out, no features locked away.</p></div></div></section>')
    body = f'''<section class="ghero wrap">
<a class="backlink" href="/v/m/#deck" data-mback><span>←</span> Home</a>
<p class="over">{G["title"]} · {len(G["items"])}</p>
<h1 class="words">{words(G["title"])}<span class="dot">.</span></h1>
<p class="gsub">{G["h"]}</p>
<p class="lead">{G["p"]}</p>
</section>
<section class="wrap"><div class="cards dealt r{len(G['items'])}">{cards}</div></section>
{extra}
<section class="sec"><div class="wrap"><a class="cross" href="/v/m/{other}/"><span class="over">Also made by Paradox</span><span class="ct">{O["title"]}<span class="dot">.</span></span><span class="cs">{O["h"]} <span class="arr">→</span></span></a></div></section>'''
    return m_page(f'Made by Paradox · {G["title"]}', G['p'], body, bodycls=f'is-group is-{g}')

def m_sections(a):
    if not a.get('learn'): return body_sections(a)
    feats = ''.join(f'<div data-reveal style="--i:{i}"><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(a['feats']))
    return f'<section class="sec"><div class="wrap"><p class="over">What’s inside</p><div class="feats">{feats}</div></div></section>'

def m_detail(a):
    n = nxtm(a); g = 'services' if a['svc'] else 'products'
    if a.get('learn'):
        acts = f'<a class="btn" href="{a["site"][1]}">{a["site"][0]} <span class="arr">→</span></a>{extra_buttons(a)}<span class="plat">{a["platform"]}</span>'
    else:
        acts = actions(a).replace('href="../#services" data-jump="services"', 'href="/v/m/services/"')
    body = f'''<section class="dhero"><div class="wrap dgrid">
<div class="dcopy">
<a class="backlink" href="/v/m/{g}/" data-mback><span>←</span> All {g}</a>
<p class="over kind">{a['kind']}</p>
<div class="dname">{m_lk(a)}<span class="sr">{a['name']}</span></div>
<h1 class="words">{words(a['line'])}</h1>
<p class="brandline">Just what you need.</p>
<p class="lead" style="margin-top:18px">{a['about']}</p>
<div class="acts">{acts}</div>
</div>
<div class="bigcard" aria-hidden="true" style="--c:{a['colD']}"><span class="face"><span class="idx tl"><img src="/assets/img/just{a['k']}-icon.svg" alt=""></span>{m_idx(a)}<img class="ic" src="/assets/img/just{a['k']}-icon.svg" alt="">{m_lk(a)}<span class="glare"></span></span></div>
</div></section>
{m_sections(a)}
<section class="sec nextsec"><div class="wrap"><p class="over">Next up</p>
<a class="nextcard" href="/v/m/{n['k']}/" data-card="{n['k']}" data-next style="--c:{n['colD']}">
<img class="ic" src="/assets/img/just{n['k']}-icon.svg" alt="">
<span class="meta"><span class="sr">{n['name']}: </span>{m_lk(n)}<span class="short">{n['line']}</span></span>
<span class="go">Open <span class="arr">→</span></span></a></div></section>'''
    return m_page(f"{a['name']} · {a['line']}", f"{a['name']}: {a['short']} Made by Paradox.", body, a['k'], 'is-detail', a['colD'])

# ---------- picker ----------
def picker():
    cards = ''.join(f'''<a class="pick" href="/v/{v}/" style="--c:{c}"><span class="over">Variant {v.upper()}</span><h2>{t}</h2><p>{d}</p><span class="go">Open <span class="arr">→</span></span></a>'''
        for v, c, t, d in [('a', '#2F7BF5', 'The Deck', 'The seven cards start as a fanned stack, spread into Products and Services as you scroll, and the picked card’s tile grows into its page.'),
                           ('b', '#FFC21A', 'The Line-up', 'Dark and kinetic. A slot-machine headline, a ticker that follows your scroll, and a rail where the centred card takes focus.'),
                           ('c', '#E0368F', 'The Bands', 'Bright colour bands that stack like cards as you scroll. The band you pick becomes the header of its page.'),
                           ('m', '#FF6A33', 'The Mashup', 'The best of all three: a breathing headline, an endless line-up, a hand of playing cards, colour curtains and dealt-card menus.')])
    body = f'<section class="wrap" style="padding:72px 0 40px"><p class="over">Made by Paradox · motion lab</p><h1 style="font-size:clamp(40px,7vw,80px);margin-top:12px">Four ways to move<span style="color:var(--orange)">.</span></h1><p class="lead" style="margin-top:16px">Same content as madebyparadox.com, four different centrepieces. Pick one to explore.</p><div class="picks">{cards}</div><p class="small" style="margin-top:28px"><a href="/">Back to the live site</a></p></section>'
    s = page('a', 'Made by Paradox · motion lab', 'Three motion variants of madebyparadox.com.', body, bodycls='is-picker')
    return s.replace('<link rel="stylesheet" href="/v/a.css">', '<style>.picks{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px;margin-top:36px}.pick{display:flex;flex-direction:column;gap:10px;padding:24px;border-radius:20px;background:var(--raised);border:1px solid var(--line);text-decoration:none;transition:transform var(--t-quick) var(--ease-out),border-color var(--t-quick)}.pick:hover{transform:translateY(-4px);border-color:var(--c)}.pick:active{transform:scale(.98)}.pick h2{font-size:32px}.pick p{color:var(--muted)}.pick .go{margin-top:auto;font:600 13px "JetBrains Mono",monospace;color:var(--c)}</style>').replace('<script src="/v/a.js" defer></script>', '')

if __name__ == '__main__':
    write(f'{OUT}/index.html', picker())
    write(f'{OUT}/a/index.html', a_home()); write(f'{OUT}/b/index.html', b_home()); write(f'{OUT}/c/index.html', c_home())
    for a in ALL:
        write(f'{OUT}/a/{a["k"]}/index.html', a_detail(a))
        write(f'{OUT}/b/{a["k"]}/index.html', b_detail(a))
        write(f'{OUT}/c/{a["k"]}/index.html', c_detail(a))
    write(f'{OUT}/m/index.html', m_home())
    for g in GROUPS: write(f'{OUT}/m/{g}/index.html', m_group(g))
    for a in ALLM: write(f'{OUT}/m/{a["k"]}/index.html', m_detail(a))
    print('built', len(ALL) * 3 + 5 + len(GROUPS) + len(ALLM), 'pages')
