"""Generates the master logo SVGs (Twist X mark, PARADOX wordmark, Just lockups, app icons) into src/brand/out/.
Copy what you need into /assets/img/. Requires: pip install fonttools uharfbuzz shapely"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textpath import text_path, metrics
INK='#16141A'; PAPER='#F6F3EC'; OR='#FF5B1F'; MUTED='#5F5A66'
A=[(8,6),(32,6),(92,94),(68,94)]
B=[(68,6),(92,6),(32,94),(8,94)]
def poly(p): return ' '.join(f'{x},{y}' for x,y in p)
from shapely.geometry import Polygon, box
def _d(g):
    polys=[g] if g.geom_type=='Polygon' else list(g.geoms)
    out=''
    for p in polys:
        for ring in [p.exterior,*p.interiors]:
            cs=list(ring.coords)[:-1]
            out+='M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in cs)+'Z'
    return out
def mark(uid, ca, cb, tx=0, ty=0, s=1.0, gap=5.5):
    """Impossible crossing: A over B in the top half, B over A in the bottom half."""
    PA,PB=Polygon(A),Polygon(B)
    top=box(-20,-20,120,50); bot=box(-20,50,120,120)
    Bd=PB.difference(PA.buffer(gap,join_style=2).intersection(top))
    Ad=PA.difference(PB.buffer(gap,join_style=2).intersection(bot))
    return f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.4f})"><path d="{_d(Bd)}" fill="{cb}"/><path d="{_d(Ad)}" fill="{ca}"/></g>'
def svg(vb, body, w=None):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>\n'
files={}
# 1 mark variants
files['paradox-mark.svg']=svg('0 0 100 100', mark('m', OR, INK))
files['paradox-mark-reverse.svg']=svg('0 0 100 100', mark('m', OR, PAPER))
files['paradox-mark-mono.svg']=svg('0 0 100 100', mark('m', 'currentColor', 'currentColor'))
S=100; base=100
# 2 wordmark: boxy custom letters + Twist X
from boxy import word
from shapely.affinity import translate as _tr
_wg,_wx=word()
def wordmark(cw, ca, cb, uid):
    xs=_wx+2
    return svg(f'-4 -4 {xs+84+8} 96', f'<path d="{_d(_wg)}" fill="{cw}"/>'+mark(uid,ca,cb,xs-8,-6,1.0))
files['paradox-wordmark.svg']=wordmark(INK,OR,INK,'w')
files['paradox-wordmark-reverse.svg']=wordmark(PAPER,OR,PAPER,'w')
files['paradox-wordmark-mono.svg']=wordmark('currentColor','currentColor','currentColor','w')
# 3 Just lockups: "just" medium muted + PRODUCT extra-bold + orange dot
PRODUCTS={'staple':('Staple','#F23B3B','#F23B3B'),'grade':('Grade','#0F9A4B','#0F9A4B'),'flix':('Flix','#B07D00','#FFC21A')}
def lockup(word, cj, cp, dot):
    from textpath import metrics
    from boxy import boxword
    from textpath import text_path
    from shapely.affinity import translate as T
    upm,capm,_=metrics('mono',800)
    capH=0.6*88; sj=capH/(capm/upm)
    dj,ex=text_path('JUST','mono',800,sj,0,88,track=0.02)
    x0=ex+14
    g,w2=boxword(word.upper())
    d2=_d(T(g,x0,0)); dx=x0+w2+10
    return svg(f'-2 -4 {dx+20+6} 96', f'<path d="{dj}" fill="{cj}"/><path d="{d2}" fill="{cp}"/><rect x="{dx}" y="68" width="20" height="20" fill="{dot}"/>')
for k,(word,accL,accD) in PRODUCTS.items():
    files[f'just{k}-lockup.svg']=lockup(word, accL, INK, accL)
    files[f'just{k}-lockup-reverse.svg']=lockup(word, accD, PAPER, accD)
# 4 app icons: accent tile, ink abbreviation, orange-free (dot in ink)
ABBR={'staple':'STAPLE','grade':'GRADE','flix':'FLIX'}
def icon(k):
    from boxy import boxword
    from shapely.affinity import translate as T, scale as SC
    word,_,acc=PRODUCTS[k]
    gG,wG=boxword('STAPLE'); s=100/(wG+30)
    g,w=boxword(word.upper()); tw=w+30
    g=SC(g,s,s,origin=(0,0)); x0=(128-tw*s)/2; y0=(128-88*s)/2
    g=T(g,x0,y0); dx=x0+(w+10)*s
    return svg('0 0 128 128', f'<rect width="128" height="128" rx="30" fill="{acc}"/><path d="{_d(g)}" fill="{INK}"/><rect x="{dx:.2f}" y="{y0+68*s:.2f}" width="{20*s:.2f}" height="{20*s:.2f}" fill="{INK}"/>')
for k in PRODUCTS: files[f'just{k}-icon.svg']=icon(k)
# app icon template for future products: ink tile with orange X
files['app-icon-template.svg']=svg('0 0 128 128','<rect width="128" height="128" rx="30" fill="#16141A"/>'+mark('t',OR,PAPER,24,24,0.8))
import os
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
for n,c in files.items():
    os.makedirs(OUTDIR, exist_ok=True); open(os.path.join(OUTDIR, n),'w').write(c)
print(sorted(files))

for k,(word,accL,accD) in PRODUCTS.items():
    files[f'paradox-mark-{k}.svg']=svg('0 0 100 100', mark('p',accL,INK))
    files[f'paradox-mark-{k}-reverse.svg']=svg('0 0 100 100', mark('p',accD,PAPER))
    open(f'{OUTDIR}/paradox-mark-{k}.svg','w').write(files[f'paradox-mark-{k}.svg'])
    open(f'{OUTDIR}/paradox-mark-{k}-reverse.svg','w').write(files[f'paradox-mark-{k}-reverse.svg'])

# ---- "by PARADOX" sign-off ----
def signoff(cby, cword, cx, uid):
    from textpath import metrics
    upm,capm,xh=metrics('mono',500)
    sz=(0.62*88)/(xh/upm)*0.62   # x-height ~38% of cap height
    d1,w1=text_path('by',fam='mono',wght=500,size=sz,x=0,y=76,track=-0.09)
    from shapely.affinity import translate as T
    x0=w1+0.22*88
    g=T(_wg,x0,0)
    xs=x0+_wx+2
    return svg(f'-4 -4 {xs+84+8} 104', f'<path d="{d1}" fill="{cby}"/><path d="{_d(g)}" fill="{cword}"/>'+mark(uid,cx,cword,xs-8,-6,1.0))
SO={}
SO['by-paradox.svg']=signoff('#C2410C',INK,OR,'s')
SO['by-paradox-reverse.svg']=signoff('#FF8A5C',PAPER,OR,'s')
SO['by-paradox-mono.svg']=signoff('currentColor','currentColor','currentColor','s')
for k,(word,accL,accD) in PRODUCTS.items():
    SO[f'by-paradox-{k}.svg']=signoff(accL,INK,accL,'s')
    SO[f'by-paradox-{k}-reverse.svg']=signoff(accD,PAPER,accD,'s')
import os
os.makedirs(OUTDIR,exist_ok=True)
for n,c in SO.items(): open(f'{OUTDIR}/{n}','w').write(c)
