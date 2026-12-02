"""Builds the live madebyparadox.com pages (home, 404, product + service pages, site.css, per-page logo colours).
Run from anywhere:  python3 src/site/build.py
Content (names, taglines, features, prices) lives in APPS / SERVICES below. Edit here, never in the HTML."""
import os, html
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]          # repo root
OUT = os.environ.get('SITE_OUT', str(ROOT))        # where pages are written (the check writes to a temp folder)
IMG_SRC = str(ROOT / 'assets/img') + '/'           # base logo SVGs are always read from the repo
DOMAIN = 'madebyparadox.com'
EMAIL = 'hello@madebyparadox.com'

APPS = [
  dict(k='staple', name='JustStaple', col='#F23B3B', colD='#F23B3B', tile='#F23B3B',
       line='All your PDF jobs, stapled together.',
       short='Combine, reorder, split and shrink PDFs.',
       about='Drop in your PDFs, put the pages in the order you want, and save one file. No account, no uploads, works offline.',
       feats=[('Combine', 'Merge any number of PDFs into one.'),
              ('Arrange', 'Drag pages into order. Rotate or delete the ones you don’t need.'),
              ('Split', 'Save some pages, or every page, as separate files.'),
              ('Shrink', 'Make big PDFs small enough to email.'),
              ('Fill in forms', 'Type into fillable forms and add a signature picture.'),
              ('Offline', 'Runs in your browser on your own computer.')],
       platform='Free · works offline', open='/staple/app/', privacy='/staple/app/privacy.html',
       # extra buttons after "Open": (label, link, download file name or '')
       more=[('Install the app', '/staple/app/?install', ''),
             ('Download (2.4 MB)', '/staple/download/JustStaple.html', 'JustStaple.html')],
       hint='<b>Install</b> keeps it on your computer with its own icon (Chrome or Edge), and it updates itself. <b>Download</b> is one file you can open in any browser or pass on, no internet needed. Your files never leave your computer.'),
  dict(k='grade', name='JustGrade', col='#0F9A4B', colD='#0F9A4B', tile='#0F9A4B',
       line='Grades, sorted.',
       short='Mark a stack of answer sheets in one go.',
       about='Scan a pile of bubble answer sheets, give it the answer key, and get every score back, with the doubtful answers flagged for you to check.',
       feats=[('Batch grading', 'A whole class of scanned sheets at once.'),
              ('Answer keys', 'Grade against one key or several versions.'),
              ('Checks itself', 'Faint, blank and double marks are flagged, not guessed.'),
              ('Forgiving scans', 'Upside-down and slightly tilted pages still read.'),
              ('Review table', 'Right, wrong, blank and multiple answers in colour.'),
              ('Export', 'Scores out to a spreadsheet.')],
       platform='Windows'),
  dict(k='flix', name='JustFlix', col='#B07D00', colD='#FFC21A', tile='#FFC21A',
       line='Your films and shows, one shelf.',
       short='A home for the films and series on your PC.',
       about='Point it at your movie folder and get a proper library: posters, series and episodes, and a player that plays everything.',
       feats=[('One library', 'Films and series together, sorted out for you.'),
              ('Built-in player', 'Plays just about any video file.'),
              ('Your colour', 'Pick any theme colour. Yellow is just the default.'),
              ('Trailers', 'Watch the trailer before you commit.'),
              ('No install', 'One portable file. Download and open.'),
              ('Private', 'Your library stays on your PC.')],
       platform='Windows · portable'),
]

SERVICES = [
  dict(k='forge', name='JustForge', col='#2F7BF5', colD='#2F7BF5',
       line='Your website, forged.',
       short='Websites designed, built and hosted for you.',
       about='Tell us what you need online. We design it, build it, put it on your own domain, and keep it running.',
       feats=[('Design', 'A look that fits your business, on phone and desktop.'),
              ('Build', 'Fast, simple sites that are easy to update.'),
              ('Any kind', 'Business sites, portfolios, menus, bookings, small shops.'),
              ('Domain and email', 'We help you get your name and your address.'),
              ('Hosting', 'Your site online, secure, with HTTPS.'),
              ('Care', 'Changes and fixes after launch, when you need them.')],
       platform='Service · websites'),
  dict(k='craft', name='JustCraft', col='#9B5CF6', colD='#9B5CF6',
       line='The app you need, made to fit.',
       short='Custom apps and tools for the job you do.',
       about='Tell us the job that eats your time. We make a tool that does it, for the web, your desktop or your phone.',
       feats=[('Web apps', 'Tools that run in any browser, online or offline.'),
              ('Desktop apps', 'Windows apps you download and open.'),
              ('Automations', 'The boring, repeated steps, done for you.'),
              ('Forms and trackers', 'Collect, check and total things without the mess.'),
              ('Your brand', 'Your name, colours and logo on it.'),
              ('Support', 'Updates and fixes as your needs change.')],
       platform='Service · apps and software'),
  dict(k='draft', name='JustDraft', col='#0A968F', colD='#0A968F',
       line='Documents that do the job.',
       short='Reports, decks, manuals and forms, done properly.',
       about='Send us the notes, the numbers and the deadline. You get back a document that is clear, consistent and ready to send.',
       feats=[('Reports', 'From rough notes to a finished, readable report.'),
              ('Presentations', 'Decks that are easy to follow.'),
              ('Manuals and SOPs', 'Step-by-step guides people actually use.'),
              ('Forms and templates', 'Fillable forms and reusable templates.'),
              ('Brand kits', 'Logos, colours and type, written down.'),
              ('Editing', 'Tidy up, restructure and proofread what you have.')],
       platform='Service · documents and design'),
  dict(k='figure', name='JustFigure', col='#E0368F', colD='#E0368F',
       line='Your numbers, figured out.',
       short='Spreadsheets, dashboards and analysis from your data.',
       about='Send us the spreadsheet nobody wants to open. We clean it, work out what it says, and give it back as answers you can use.',
       feats=[('Clean-up', 'Messy data made consistent and usable.'),
              ('Spreadsheets', 'Trackers and models with formulas that work.'),
              ('Dashboards', 'The numbers that matter, on one page.'),
              ('Analysis', 'What changed, why, and what to do about it.'),
              ('Reports', 'Findings written up in plain language.'),
              ('Regular updates', 'Monthly or weekly reports, kept up to date.')],
       platform='Service · data and analysis'),
]
STEPS = [('Tell us', 'What you need, who it is for, and when.'),
         ('Plan', 'We send back a short plan of what we\u2019ll make.'),
         ('Make', 'We make it and show you along the way.'),
         ('Hand over', 'You get it, with help after launch. Then you pay what you feel it\u2019s worth.')]

# Learning: the learning company, Made by Paradox. Its sites live on their own domains (site=).
LEARN = [
  dict(k='know', name='JustKnow', col='#5E8F0C', colD='#5E8F0C', tile='#5E8F0C',
       line='Whatever you need to know.',
       short='Online classes for school, exams and skills.',
       about='JustKnow is the learning side of Made by Paradox. Its front door is My Rough Pages: online classes, with a section of its own for each subject and exam.',
       feats=[('My Rough Pages', 'The front door. Online classes, with everything below one click away.'),
              ('CBSE', 'School subjects for CBSE students.'),
              ('SAT', 'Help getting ready for the SAT.'),
              ('More to come', 'Other exams and skills, added one at a time.')],
       platform='Web',
       site=('Open My Rough Pages', 'https://myroughpages.com'),
       more=[('CBSE', 'https://cbse.myroughpages.com', ''),
             ('SAT', 'https://sat.myroughpages.com', '')]),
]

def extra_buttons(a):
    """Ghost buttons after "Open X". With `more`, Privacy moves into the hint."""
    if not a.get('more'):
        return f'<a class="btn ghost" href="{a["privacy"]}">Privacy</a>'
    return ''.join(f'<a class="btn ghost" href="{h}"' + (f' download="{d}"' if d else '') + f'>{t}</a>'
                   for t, h, d in a['more'])


def hint_html(a):
    if a.get('more') and a.get('privacy'):
        return a['hint'] + f' <a href="{a["privacy"]}">Privacy</a>'
    return a['hint']


CSS = r'''
@font-face{font-family:"Bricolage";src:url(/assets/fonts/BricolageGrotesque-Variable.woff2) format("woff2");font-weight:200 800;font-display:swap}
@font-face{font-family:"Chakra Petch";src:url(/assets/fonts/ChakraPetch-Bold.woff2) format("woff2");font-weight:700;font-display:swap}
@font-face{font-family:"Chakra Petch";src:url(/assets/fonts/ChakraPetch-SemiBold.woff2) format("woff2");font-weight:600;font-display:swap}
@font-face{font-family:"Inter";src:url(/assets/fonts/Inter-Variable.woff2) format("woff2");font-weight:100 900;font-display:swap}
@font-face{font-family:"JetBrains Mono";src:url(/assets/fonts/JetBrainsMono-Variable.woff2) format("woff2");font-weight:100 800;font-display:swap}
:root{--surface:#F6F3EC;--raised:#FFFFFF;--ink:#16141A;--muted:#5F5A66;--line:#E2DDD3;--orange:#FF5B1F;--orange-text:#C2410C;--soft:#FFE4D6}
@media (prefers-color-scheme:dark){:root{--surface:#121016;--raised:#1C1A21;--ink:#F3EFE7;--muted:#A8A2AE;--line:#2E2B33;--orange:#FF6A33;--orange-text:#FF8A5C;--soft:#3A1E14}}
*{box-sizing:border-box;margin:0}
html{-webkit-text-size-adjust:100%}
body{background:var(--surface);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif}
a{color:inherit}
img{display:block;max-width:100%}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}
.over{font:600 12px/16px "JetBrains Mono",monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
h1,h2,h3{font-family:"Chakra Petch",Inter,sans-serif;font-weight:700;letter-spacing:-.01em;line-height:1.02}
h3{font-weight:600}
h1{font-size:clamp(40px,7vw,72px)}
h2{font-size:clamp(28px,4vw,40px)}
h3{font-size:20px;line-height:1.3}
.lead{font-size:18px;line-height:1.6;color:var(--muted);max-width:560px}
header.top{display:flex;align-items:center;justify-content:space-between;padding:22px 0}
header.top .home img{height:44px;width:auto}
@media (max-width:640px){header.top{gap:14px}header.top .home img{height:32px}header.top nav{gap:12px;font-size:13px}}
header.top nav{display:flex;gap:20px;font-weight:600;font-size:14px}
header.top nav a{text-decoration:none;color:var(--muted)}
header.top nav a:hover{color:var(--ink)}
.dk{display:none}
@media (prefers-color-scheme:dark){.lt{display:none}.dk{display:block}}
.hero{padding:72px 0 64px;border-bottom:1px solid var(--line)}
.hero .mark{width:120px;height:120px;margin-bottom:32px}
.hero h1 .dot{color:var(--orange)}
.hero .lead{margin-top:18px}
section{padding:64px 0}
.grid{display:grid;grid-template-columns:repeat(var(--cols,3),1fr);gap:20px;margin-top:28px}
.card{display:flex;flex-direction:column;gap:18px;background:var(--raised);border:1px solid var(--line);border-radius:12px;padding:24px;text-decoration:none;transition:transform .15s,border-color .15s}
.card:hover{transform:translateY(-2px);border-color:var(--c)}
.card .icon{width:64px;height:64px}
.card .lock{height:22px;width:auto;align-self:flex-start}
.card p{color:var(--muted)}
.card .go{margin-top:auto;font:600 13px "JetBrains Mono",monospace;color:var(--c)}
.btn{display:inline-flex;align-items:center;gap:8px;font-weight:600;font-size:16px;padding:12px 20px;border-radius:12px;text-decoration:none;border:0;cursor:pointer}
.btn.primary{background:var(--c,var(--orange));color:#16141A}
.btn.ghost{border:1px solid var(--line);color:var(--ink);background:transparent}
.btn[aria-disabled=true]{opacity:.55;cursor:default}
.apphero{padding:56px 0 48px;border-bottom:1px solid var(--line);display:grid;grid-template-columns:1fr auto;gap:40px;align-items:center}
.apphero .lock{height:clamp(34px,6vw,56px);width:auto;margin-bottom:24px}
.apphero .icon{width:168px;height:168px}
.apphero .acts{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px;align-items:center}
.apphero .plat{font:500 13px "JetBrains Mono",monospace;color:var(--muted)}
@media (max-width:980px){.grid{grid-template-columns:repeat(2,1fr)}}
@media (max-width:620px){.grid{grid-template-columns:1fr}}
@media (max-width:720px){.apphero{grid-template-columns:1fr}.apphero .icon{width:96px;height:96px;order:-1}}
.apphero .hint{margin-top:14px;font-size:14px;color:var(--muted);max-width:52ch}
.brandline{font:600 13px/16px "JetBrains Mono",monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--c,var(--orange-text));margin-top:12px}
.steps{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:20px;margin-top:28px;counter-reset:st}
.steps div{background:var(--raised);border:1px solid var(--line);border-radius:12px;padding:20px}
.steps div::before{counter-increment:st;content:'0' counter(st);font:600 13px "JetBrains Mono",monospace;color:var(--c)}
.steps h3{margin-top:6px}.steps p{color:var(--muted);margin-top:4px}
.promise{margin-top:24px;border-left:4px solid var(--c,var(--orange));background:var(--raised);border-radius:0 12px 12px 0;padding:18px 22px;max-width:620px}
.promise p{color:var(--muted);margin-top:4px}
.price .small{color:var(--muted);font-size:14px;margin-top:12px;max-width:560px}
.secthead{display:flex;justify-content:space-between;align-items:baseline;gap:20px;flex-wrap:wrap}
.secthead p{color:var(--muted);max-width:420px}
.feats{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:28px 32px;margin-top:28px}
.feats div{border-top:3px solid var(--c);padding-top:14px}
.feats p{color:var(--muted);margin-top:4px}
.about{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:start}
@media (max-width:720px){.about{grid-template-columns:1fr}}
footer{border-top:1px solid var(--line);padding:40px 0 56px;margin-top:24px}
footer .row{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap}
footer .sign img{height:22px;width:auto}
footer small{color:var(--muted);font-size:14px}
footer a{color:var(--c,var(--orange-text))}
'''

def pic(light, dark, alt, cls=''):
    return (f'<img class="{cls} lt" src="/assets/img/{light}" alt="{alt}">'
            f'<img class="{cls} dk" src="/assets/img/{dark}" alt="" aria-hidden="true">')

def page(title, desc, body, path, accent=None, sign=('made-by-paradox-inline.svg', 'made-by-paradox-inline-reverse.svg'), key=None):
    sfx = f'-{key}' if key else ''
    canon = f'https://{DOMAIN}{path}'
    style = f' style="--c:{accent}"' if accent else ''
    nav = '<a href="/#products">Products</a><a href="/#services">Services</a><a href="/#learning">Learning</a><a href="mailto:'+EMAIL+'">Contact</a>'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">
<meta name="theme-color" content="#F6F3EC" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#121016" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/assets/img/paradox-mark{sfx}.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/ChakraPetch-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body{style}>
<div class="wrap">
<header class="top"><a class="home" href="/" aria-label="Made by Paradox home">{pic(f'made-by-paradox-stacked{sfx}.svg',f'made-by-paradox-stacked{sfx}-reverse.svg','Made by Paradox')}</a><nav>{nav}</nav></header>
</div>
<main>
{body}
</main>
<footer><div class="wrap row">
<div class="sign">{pic(sign[0], sign[1], 'Made by Paradox')}</div>
<small>Apps, services and learning, made by Paradox. Say hello: <a href="mailto:{EMAIL}">{EMAIL}</a> · © 2026 Made by Paradox</small>
</div></footer>
</body>
</html>
'''

def cardgrid(items):
    return ''.join(f"""<a class="card" href="/{a['k']}/" style="--c:{a['col']}">
<img class="icon" src="/assets/img/just{a['k']}-icon.svg" alt="">
{pic(f"just{a['k']}-lockup.svg", f"just{a['k']}-lockup-reverse.svg", a['name'], 'lock')}
<p>{a['short']}</p>
<span class="go">Take a look →</span>
</a>""" for a in items)

def home():
    body = f"""<div class="wrap">
<section class="hero">
{pic('paradox-mark.svg','paradox-mark-reverse.svg','','mark')}
<p class="over">Made by Paradox · apps, services, learning</p>
<h1 style="margin-top:12px">Just what you need<span class="dot">.</span></h1>
<p class="lead">Small apps that each do one job properly, and made-to-order websites, apps, documents and analysis. All made with passion. Simple on the surface, obsessive underneath.</p>
</section>
<section id="products">
<div class="secthead"><div><p class="over">Products</p><h2 style="margin-top:8px">Apps you can use.</h2></div><p>One job each. Download them or open them in your browser.</p></div>
<div class="grid">{cardgrid(APPS)}</div>
</section>
<section id="services" style="border-top:1px solid var(--line)">
<div class="secthead"><div><p class="over">Services</p><h2 style="margin-top:8px">Made for you.</h2></div><p>Tell us what you need. We make it, from the first idea to the finished thing. Then you pay what you feel it\u2019s worth, or nothing if you don\u2019t like it.</p></div>
<div class="grid" style="--cols:4">{cardgrid(SERVICES)}</div>
</section>
<section id="learning" style="border-top:1px solid var(--line)">
<div class="secthead"><div><p class="over">Learning</p><h2 style="margin-top:8px">Learn anything.</h2></div><p>Online classes for school, exams and skills, under one roof.</p></div>
<div class="grid">{cardgrid(LEARN)}</div>
</section>
<section id="why" style="border-top:1px solid var(--line)">
<p class="over">Why</p>
<h2 style="margin-top:8px">Made for the love of it<span style="color:var(--orange)">.</span></h2>
<p class="lead" style="margin-top:14px">Every app and every service here comes from the same place: passion for making things properly. Someone needs something, and making it well is the fun part. That\u2019s why the apps do one job without the clutter, and why the services have no price list.</p>
</section>
</div>"""
    return page('Made by Paradox · Just what you need.', 'Small apps that each do one job, websites, apps, documents and analysis made for you, and online classes. Made by Paradox.', body, '/')

def app(a, service=False, learn=False):
    feats = ''.join(f'<div><h3>{t}</h3><p>{d}</p></div>' for t, d in a['feats'])
    if service:
        acts = f"""<a class="btn primary" href="mailto:{EMAIL}?subject={a['name']}%20project">Start a project</a>
<a class="btn ghost" href="/#services">Other services</a>"""
        steps = ''.join(f'<div><h3>{t}</h3><p>{d}</p></div>' for t, d in STEPS)
        extra_sec = f"""<section style="border-top:1px solid var(--line)"><p class="over">How it works</p><div class="steps">{steps}</div></section>
<section class="price" style="border-top:1px solid var(--line)"><p class="over">Price</p><h2 style="margin-top:8px">Pay what you feel.</h2><p class="lead" style="margin-top:14px">We do this because we love making things, not for the money. So there\u2019s no price list. It\u2019s up to you: pay what the work is worth to you, even if that\u2019s the bare minimum. Almost free is fine. We do the job properly either way.</p><div class="promise"><h3>Don\u2019t like it? Pay nothing. Keep it anyway.</h3><p>If what we make isn\u2019t for you, you owe us nothing for the work, and it\u2019s still yours to keep.</p></div><p class="small">The only exception: things we buy in your name, like a domain or paid hosting, are paid at cost, because they belong to you. We always ask before buying anything.</p></section>"""
        what = "What’s included"
    elif learn:
        acts = f"""<a class="btn primary" href="{a['site'][1]}">{a['site'][0]}</a>
{extra_buttons(a)}"""
        extra_sec = ''
        what = 'What’s inside'
    else:
        acts = f"""<a class="btn primary" href="{a['open']}">Open {a['name']}</a>
{extra_buttons(a)}""" if a.get('open') else f"""<a class="btn primary" aria-disabled="true" role="link">Download · coming soon</a>
<a class="btn ghost" href="mailto:{EMAIL}?subject={a['name']}">Tell me when it’s out</a>"""
        extra_sec = """<section class="price" style="border-top:1px solid var(--line)"><p class="over">Price</p><h2 style="margin-top:8px">Pay what you feel.</h2><p class="lead" style="margin-top:14px">Made for the love of it, not for the money. Use it, and if it helps, pay what it\u2019s worth to you.</p><div class="promise"><h3>Don\u2019t like it? Pay nothing. Keep it anyway.</h3><p>No trial that runs out, no features locked away.</p></div></section>"""
        what = 'What it does'
    body = f"""<div class="wrap">
<section class="apphero">
<div>
{pic(f"just{a['k']}-lockup.svg", f"just{a['k']}-lockup-reverse.svg", a['name'], 'lock')}
<h1>{a['line']}</h1>
<p class="brandline">Just what you need.</p>
<p class="lead" style="margin-top:18px">{a['about']}</p>
<div class="acts">
{acts}
<span class="plat">{a['platform']}</span>
</div>
{('<p class="hint">' + hint_html(a) + '</p>') if a.get('hint') else ''}
</div>
<img class="icon" src="/assets/img/just{a['k']}-icon.svg" alt="{a['name']} icon">
</section>
<section>
<p class="over">{what}</p>
<div class="feats">{feats}</div>
</section>
{extra_sec}
</div>"""
    sign = (f"made-by-paradox-inline-{a['k']}.svg", f"made-by-paradox-inline-{a['k']}-reverse.svg")
    out = page(f"{a['name']} · {a['line']}", f"{a['name']}: {a['short']} Made by Paradox.", body, f"/{a['k']}/", a['col'], sign, a['k'])
    extra = f'<style>@media (prefers-color-scheme:dark){{body{{--c:{a["colD"]} !important}}}}</style>'
    return out.replace('</head>', extra + '\n</head>')

def notfound():
    body = '''<div class="wrap"><section class="hero"><p class="over">404</p><h1 style="margin-top:12px">Nothing here<span class="dot">.</span></h1><p class="lead">That page doesn’t exist. <a href="/">Go to the home page</a>.</p></section></div>'''
    return page('Not found · Made by Paradox', 'Page not found.', body, '/404')

os.makedirs(OUT + '/assets', exist_ok=True)
IMG = OUT + '/assets/img/'
os.makedirs(IMG, exist_ok=True)
def recolour(src, dst, pairs):
    t = open(IMG_SRC + src).read()
    for a, b in pairs: t = t.replace(a, b)
    open(IMG + dst, 'w').write(t)
for a in APPS + SERVICES + LEARN:
    k, cl, cd = a['k'], a['col'], a['colD']
    recolour('paradox-wordmark.svg', f'paradox-wordmark-{k}.svg', [('#FF5B1F', cl)])
    recolour('paradox-wordmark-reverse.svg', f'paradox-wordmark-{k}-reverse.svg', [('#FF5B1F', cd)])
    recolour('paradox-mark.svg', f'paradox-mark-{k}.svg', [('#FF5B1F', cl)])
    recolour('by-paradox.svg', f'by-paradox-{k}.svg', [('#C2410C', cl), ('#FF5B1F', cl)])
    recolour('by-paradox-reverse.svg', f'by-paradox-{k}-reverse.svg', [('#FF8A5C', cd), ('#FF5B1F', cd)])
open(OUT + '/assets/site.css', 'w').write(CSS.strip() + '\n')
open(OUT + '/index.html', 'w').write(home())
open(OUT + '/404.html', 'w').write(notfound())
for a in APPS + SERVICES + LEARN:
    os.makedirs(f"{OUT}/{a['k']}", exist_ok=True)
    open(f"{OUT}/{a['k']}/index.html", 'w').write(app(a, a in SERVICES, a in LEARN))
open(OUT + '/CNAME', 'w').write(DOMAIN + '\n')
open(OUT + '/.nojekyll', 'w').write('')
print('ok')
