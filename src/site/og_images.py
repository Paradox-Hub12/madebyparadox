"""Make the share pictures and icons that search engines and chat apps show for the site.

    python3 src/site/og_images.py

Run it after `python3 src/site/build.py` when you add a page or change a page's headline,
tagline or colour. It writes:
  /assets/og/<page>.jpg            1200 x 630 share picture for every page (og:image in each page's <head>)
  /assets/img/made-by-paradox-logo.png   512 x 512 logo on white (Organization logo for Google)
  /assets/img/favicon-48.png, apple-touch-icon.png   PNG icons next to the SVG favicon
check.py fails if a page's share picture is missing.
Needs Playwright with Chromium (or an installed Google Chrome, which it uses when present).
"""
import base64, functools, html, http.server, re, shutil, threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OG = ROOT / 'assets/og'
IMG = ROOT / 'assets/img'


def pages():
    """(slug, headline, description, accent, key) for every built page, read from the pages themselves."""
    out = []
    for f in sorted(ROOT.glob('**/index.html')):
        rel = f.relative_to(ROOT).as_posix()
        if '/app/' in rel or rel.startswith(('src/', 'node_modules/')) or '/download/' in rel: continue
        t = f.read_text()
        if 'property="og:image"' not in t: continue
        slug = re.search(r'/assets/og/([\w-]+)\.jpg', t).group(1)
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        head = html.unescape(re.sub(r'<[^>]+>', '', h1.group(1))).strip() if h1 else ''
        head = re.sub(r'\s+', ' ', head)
        desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', t).group(1))
        acc = re.search(r'--accent:(#[0-9A-Fa-f]{6})', t)
        key = slug.split('-')[0] if (ROOT / 'assets/img' / f'just{slug.split("-")[0]}-icon.svg').exists() else None
        out.append((slug, head, desc, acc.group(1) if acc else '#FF5B1F', key, slug.endswith('-guide')))
    return out


def svg(name, accent=None):
    t = (IMG / name).read_text()
    return t.replace('#FF5B1F', accent) if accent else t


def _font(fam, f):
    b = base64.b64encode((ROOT / 'assets/fonts' / f).read_bytes()).decode()
    return f"@font-face{{font-family:{fam};src:url(data:font/woff2;base64,{b}) format('woff2')}}"
FONTS = _font('Chakra', 'ChakraPetch-Bold.woff2') + _font('Inter', 'Inter-Variable.woff2') + _font('Mono', 'JetBrainsMono-Variable.woff2')


def card_html(slug, head, desc, acc, key, is_guide):
    logo = svg('made-by-paradox-inline-reverse.svg', acc)
    if key:
        big = f'<div class="lock">{svg(f"just{key}-lockup-reverse.svg")}</div>'
        kicker = 'User guide' if is_guide else ''
        art = f'<div class="card"><img src="assets/img/just{key}-icon.svg" alt=""></div>'
    else:
        big, kicker = '', ''
        art = f'<div class="card mark">{svg("paradox-mark-reverse.svg")}</div>'
    if len(desc) > 150: desc = desc[:desc.rfind(' ', 0, 147)] + '…'
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
{FONTS}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;overflow:hidden;background:#0E0D11;color:#F6F3EC;font-family:Inter,sans-serif;position:relative}}
.glow{{position:absolute;right:-180px;top:-220px;width:760px;height:760px;border-radius:50%;background:radial-gradient(closest-side,{acc}66,transparent)}}
.grain{{position:absolute;inset:0;background:linear-gradient(180deg,transparent 60%,#00000055)}}
.wrap{{position:absolute;inset:64px 72px 56px;display:flex;flex-direction:column}}
.logo svg{{height:40px;width:auto}}
.kick{{font-family:Mono;font-size:22px;letter-spacing:.12em;text-transform:uppercase;color:{acc};margin-top:54px}}
.lock{{margin-top:44px}} .lock svg{{height:92px;width:auto;max-width:640px}}
.kick+.lock{{margin-top:16px}}
h1{{font-family:Chakra;font-size:{64 if key else 82}px;line-height:1.02;max-width:{690 if key else 760}px;margin-top:{28 if key else 64}px}}
p{{font-size:25px;line-height:1.4;color:#BDB7C2;max-width:640px;margin-top:20px}}
.url{{margin-top:auto;font-family:Mono;font-size:22px;color:#8F8996}}
.card{{position:absolute;right:86px;top:150px;width:300px;height:400px;border-radius:26px;background:#1C1A21;box-shadow:0 0 0 2px {acc},0 40px 80px -20px #000;transform:rotate(6deg);display:grid;place-items:center}}
.card img,.card svg{{width:170px;height:170px}}
</style></head><body><div class="glow"></div><div class="grain"></div>{art}
<div class="wrap"><div class="logo">{logo}</div>{f'<div class="kick">{kicker}</div>' if kicker else ''}{big}
<h1>{html.escape(head)}</h1><p>{html.escape(desc)}</p><div class="url">madebyparadox.com</div></div></body></html>'''


def main():
    from playwright.sync_api import sync_playwright
    H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    H.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}'
    OG.mkdir(parents=True, exist_ok=True)
    chrome = shutil.which('google-chrome') or '/usr/bin/google-chrome'
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome) if Path(chrome).exists() else p.chromium.launch()
        pg = b.new_page(viewport={'width': 1200, 'height': 630})
        for slug, head, desc, acc, key, guide in pages():
            pg.set_content(card_html(slug, head, desc, acc, key, guide).replace('<head>', f'<head><base href="{base}/">'), wait_until='load')
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
            pg.screenshot(path=str(OG / f'{slug}.jpg'), type='jpeg', quality=86)
            print('og', slug)
        # logo for Google (must read well on white) and PNG icons
        icons = [('made-by-paradox-logo.png', 512, f'<div style="width:512px;height:512px;background:#fff;display:grid;place-items:center">'
                  f'<div style="width:420px">{svg("made-by-paradox-stacked.svg")}</div></div>'),
                 ('favicon-48.png', 48, f'<div style="width:48px;height:48px">{svg("paradox-mark.svg")}</div>'),
                 ('apple-touch-icon.png', 180, f'<div style="width:180px;height:180px;background:#0E0D11;display:grid;place-items:center">'
                  f'<div style="width:124px;height:124px">{svg("paradox-mark-reverse.svg")}</div></div>')]
        for name, size, inner in icons:
            pg.set_viewport_size({'width': size, 'height': size})
            pg.set_content(f'<style>*{{margin:0}}svg{{width:100%;height:auto;display:block}}html,body{{background:transparent}}</style>{inner}')
            pg.screenshot(path=str(IMG / name), omit_background=True); print('icon', name)
        b.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
