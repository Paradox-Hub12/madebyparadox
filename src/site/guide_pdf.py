"""Make the PDF of every user guide: /<key>/guide/<Name>-User-Guide.pdf.

Every guide on the site must come with a PDF (Justine, 3 Dec 2026). Run this after
`python3 src/site/build.py` whenever a guide's text or screenshots change:

    python3 src/site/guide_pdf.py            # all guides written in src/guides/
    python3 src/site/guide_pdf.py grade      # just one

It prints the guide page (/<key>/guide/) with the site's print styles: light paper, the
MADE BY PARADOX logo, contents, page numbers. Next to each PDF it writes pdf-source.txt, a
fingerprint of the guide's text and screenshots, so check.py can tell when a PDF is out of date.
Needs Playwright with Chromium: pip install playwright && python3 -m playwright install chromium
(or an installed Google Chrome, which it uses when present).
"""
import functools, hashlib, http.server, shutil, sys, threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUIDES = ROOT / 'src/guides'


def fingerprint(key):
    """Hash of the guide's Markdown and its screenshots. check.py computes the same."""
    h = hashlib.sha1((GUIDES / f'{key}.md').read_bytes())
    img = ROOT / key / 'guide' / 'img'
    if img.exists():
        for f in sorted(img.rglob('*')):
            if f.is_file():
                h.update(f.relative_to(img).as_posix().encode()); h.update(f.read_bytes())
    return h.hexdigest()


def names():
    ns = {'__file__': str(ROOT / 'src/site/build.py')}
    src = (ROOT / 'src/site/build.py').read_text()
    exec(src[:src.index('# ===================== PAGE TEMPLATES')], ns)
    return {a['k']: a['name'] for a in ns['APPS'] + ns['SERVICES'] + ns.get('LEARN', [])}


def main(keys):
    from playwright.sync_api import sync_playwright
    allnames = names()
    keys = keys or sorted(f.stem for f in GUIDES.glob('*.md') if f.stem in allnames)
    if not keys: print('No guides in src/guides/.'); return
    handler = functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}'
    with sync_playwright() as p:
        chrome = shutil.which('google-chrome')
        b = p.chromium.launch(executable_path=chrome, args=['--no-sandbox']) if chrome else p.chromium.launch()
        pg = b.new_page()
        pg.emulate_media(media='print', reduced_motion='reduce')
        for k in keys:
            page = ROOT / k / 'guide' / 'index.html'
            if not page.exists(): sys.exit(f'/{k}/guide/ is missing: run python3 src/site/build.py first')
            name = allnames[k]
            pg.goto(f'{base}/{k}/guide/', wait_until='networkidle')
            pg.evaluate('document.fonts.ready')
            pg.wait_for_timeout(400)
            out = ROOT / k / 'guide' / f'{name}-User-Guide.pdf'
            foot = (f'<div style="width:100%;font:9px Inter,Arial,sans-serif;color:#8A8590;padding:0 16mm;display:flex;justify-content:space-between">'
                    f'<span>{name} user guide · Made by Paradox · madebyparadox.com/{k}/guide/</span>'
                    f'<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
            pg.pdf(path=str(out), format='A4', print_background=True, display_header_footer=True,
                   header_template='<div></div>', footer_template=foot,
                   margin={'top': '16mm', 'bottom': '18mm', 'left': '16mm', 'right': '16mm'})
            (out.parent / 'pdf-source.txt').write_text(fingerprint(k) + '\n')
            print(f'made {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)')
        b.close()
    srv.shutdown()


if __name__ == '__main__':
    main(sys.argv[1:])
