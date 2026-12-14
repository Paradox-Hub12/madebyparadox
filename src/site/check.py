"""Whole-site integrity check for madebyparadox.com.

Run before every push:   python3 src/site/check.py
GitHub runs it on every push and pull request (.github/workflows/site-check.yml).
Exit code 1 = something is broken. Each problem says what to do.
"""
import sys, os, re, subprocess, tempfile, filecmp
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[2]
DOMAIN = 'madebyparadox.com'
errors, warnings = [], []
def err(m): errors.append(m)
def warn(m): warnings.append(m)

# ---------- content model (from the generator, the single source of truth) ----------
src = (ROOT / 'src/site/build.py').read_text()
ns = {'__file__': str(ROOT / 'src/site/build.py')}
exec(src[:src.index("# ===================== PAGE TEMPLATES")], ns)
APPS, SERVICES = ns['APPS'], ns['SERVICES']
ALL = APPS + SERVICES + ns.get('LEARN', [])

# ---------- HTML parsing ----------
class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.refs, self.ids, self.meta = [], set(), {}
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        for k in ('href', 'src'):
            if a.get(k) is not None and tag != 'base': self.refs.append((tag, k, a[k]))
        if tag == 'meta' and a.get('name'): self.meta[a['name']] = a.get('content', '')

SKIP_DIRS = {'.git', 'src', 'node_modules', '.github'}
pages = [p for p in ROOT.rglob('*.html') if not (set(p.relative_to(ROOT).parts) & SKIP_DIRS)]
parsed = {}
for p in pages:
    h = P()
    try: h.feed(p.read_text(errors='replace'))
    except Exception as e: err(f'{p.relative_to(ROOT)}: HTML could not be parsed ({e})')
    parsed[p] = h

def resolve(page, url):
    url = url.split('#')[0].split('?')[0]
    if not url: return page
    t = (ROOT / url.lstrip('/')) if url.startswith('/') else (page.parent / url)
    t = Path(os.path.normpath(t))
    if t.is_dir() or url.endswith('/'): t = t / 'index.html'
    return t

# ---------- 1. every internal link and asset exists ----------
EXTERNAL = re.compile(r'^(https?:|mailto:|tel:|data:|blob:|javascript:|//)', re.I)
for page, h in parsed.items():
    rel = page.relative_to(ROOT)
    for tag, attr, url in h.refs:
        if not url or EXTERNAL.match(url) or '${' in url or '{{' in url: continue
        if url.startswith('#'):
            frag = url[1:]
            if frag and frag not in h.ids: err(f'{rel}: link to "#{frag}" but no element has id="{frag}" on this page')
            continue
        t = resolve(page, url)
        if not t.exists(): err(f'{rel}: broken {attr} "{url}" (nothing at /{t.relative_to(ROOT) if ROOT in t.parents else t})')
        elif '#' in url and t.suffix == '.html':
            frag = url.split('#', 1)[1].split('?')[0]
            th = parsed.get(t)
            if frag and th and frag not in th.ids: err(f'{rel}: link "{url}" points to #{frag}, which does not exist on that page')

# ---------- 2. required site structure ----------
cname = ROOT / 'CNAME'
if not cname.exists() or cname.read_text().strip() != DOMAIN: err(f'CNAME must exist and contain exactly "{DOMAIN}" (without it GitHub Pages drops the custom domain)')
if not (ROOT / '.nojekyll').exists(): err('.nojekyll is missing (GitHub Pages would hide folders starting with _)')
FOOTER = ['/about/', '/contact/', '/privacy/', '/terms/', '/disclaimer/', '/site-map/']
GROUP_PAGES = ['/products/', '/services/']
for f in ['index.html', '404.html', 'assets/site.css', 'assets/site.js', 'sitemap.xml', 'robots.txt'] + [u.strip('/') + '/index.html' for u in FOOTER + GROUP_PAGES]:
    if not (ROOT / f).exists(): err(f'{f} is missing')
home = ROOT / 'index.html'
home_links = {resolve(home, u) for _, a, u in parsed.get(home, P()).refs if a == 'href' and not EXTERNAL.match(u or '')}
for a in ALL:
    pg = ROOT / a['k'] / 'index.html'
    if not pg.exists(): err(f'/{a["k"]}/ page for {a["name"]} is missing: run python3 src/site/build.py'); continue
    if pg not in home_links: err(f'home page does not link to /{a["k"]}/ ({a["name"]})')
    t = pg.read_text()
    if f'--accent:{a["colD"]}' not in t: err(f'/{a["k"]}/ does not use its brand colour {a["colD"]} (the page accent drives the header logo, sign-off and links)')
    if a.get('open'):
        app = resolve(pg, a['open'])
        if not app.exists(): err(f'{a["name"]} page links to its app at {a["open"]} but the app is not there')
for p in [home, ROOT / '404.html'] + [ROOT / a['k'] / 'index.html' for a in ALL] + [ROOT / u.strip('/') / 'index.html' for u in FOOTER + GROUP_PAGES]:
    if p.exists():
        t = p.read_text(); rel = p.relative_to(ROOT)
        if 'class="mbi"' not in t: err(f'{rel}: missing the inline MADE BY PARADOX sign-off in the footer')
        if 'hello@madebyparadox.com' not in t: err(f'{rel}: missing the hello@madebyparadox.com contact')
        if 'class="mbp"' not in t: err(f'{rel}: missing the stacked MADE BY PARADOX logo in the header')
        for u in FOOTER:
            if f'href="{u}"' not in t: err(f'{rel}: footer is missing its link to {u}')
        if 'class="cookieb"' not in t: err(f'{rel}: footer is missing "Cookie settings"')

# anything under /v/ (old motion lab, removed 2 Dec 2026) must stay out of search engines
for p in (ROOT / 'v').rglob('*.html') if (ROOT / 'v').exists() else []:
    if 'noindex' not in parsed[p].meta.get('robots', ''): err(f'{p.relative_to(ROOT)}: motion-lab page must have <meta name="robots" content="noindex">')

# user guides: src/guides/<key>.md -> /<key>/guide/, linked from the product page
gdir = ROOT / 'src/guides'
if gdir.exists():
    keys = {a['k'] for a in ALL}
    for f in sorted(gdir.glob('*.md')):
        if f.name == 'README.md' or f.name.startswith('_'): continue
        k = f.stem
        if k not in keys: err(f'src/guides/{f.name}: no product or service has the key "{k}" (use one of: {", ".join(sorted(keys))})'); continue
        if not (ROOT / k / 'guide' / 'index.html').exists(): err(f'/{k}/guide/ is missing: run python3 src/site/build.py')
        pg = ROOT / k / 'index.html'
        if pg.exists() and f'href="/{k}/guide/"' not in pg.read_text(): err(f'/{k}/ has no "User guide" button: run python3 src/site/build.py')

# every user guide comes with a PDF (Justine, 3 Dec 2026), and a Markdown guide's PDF must be up to date
sys.path.insert(0, str(ROOT / 'src/site'))
from guide_pdf import fingerprint
for a in ALL:
    k = a['k']; gpage = ROOT / k / 'guide' / 'index.html'
    if not gpage.exists(): continue
    pdf = ROOT / k / 'guide' / f'{a["name"]}-User-Guide.pdf'
    if not pdf.exists():
        err(f'/{k}/guide/ has no PDF: every user guide needs /{k}/guide/{pdf.name} (python3 src/site/guide_pdf.py {k})'); continue
    if (gdir / f'{k}.md').exists():
        src_file = pdf.parent / 'pdf-source.txt'
        if not src_file.exists() or src_file.read_text().strip() != fingerprint(k):
            err(f'/{k}/guide/{pdf.name} is out of date with src/guides/{k}.md or its screenshots: run python3 src/site/guide_pdf.py {k}')

# app downloads live in GitHub Releases: warn when a linked file isn't there yet (needs internet; skipped offline)
import urllib.request, urllib.error
dl_links = sorted({m for f in ROOT.glob('*/index.html') for m in re.findall(r'href="(https://github\.com/[^"]+/releases/download/[^"]+)"', f.read_text())})
for u in dl_links:
    try:
        urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=8)
    except urllib.error.HTTPError as x:
        if x.code == 404: warn(f'download link not found (upload it to a GitHub Release): {u}')
    except Exception:
        break   # no internet here: skip the download check

# style sources must be well-formed: a stray line or unclosed comment silently drops the rules after it
import re as _re
for f in sorted((ROOT / 'src/site/style').glob('*.css')):
    t = f.read_text(); rel = f.relative_to(ROOT)
    if t.count('/*') != t.count('*/'): err(f'{rel}: a /* comment */ is not closed properly')
    bare = _re.sub(r'/\*.*?\*/', '', t, flags=_re.S)
    if bare.count('{') != bare.count('}'): err(f'{rel}: the {{ and }} brackets don\'t match')
    for n, line in enumerate(bare.splitlines(), 1):
        l = line.strip()
        if l and not _re.search(r'[{};]$|^[}@]|^\.|^[a-z#:*\[]', l) : err(f'{rel}: line {n} looks like stray text: "{l[:60]}"')

# ---------- 2b. search engines and sharing (SEO) ----------
# Every generated page needs: a unique <title> and description, a canonical URL, a share picture
# that exists (made by src/site/og_images.py), and structured data (JSON-LD) that parses.
import json as _json
seen_t, seen_d = {}, {}
for f in sorted(ROOT.glob('**/index.html')):
    rel = f.relative_to(ROOT).as_posix()
    if set(f.relative_to(ROOT).parts) & SKIP_DIRS or '/app/' in rel or '/download/' in rel: continue
    t = f.read_text(errors='replace')
    if 'property="og:image"' not in t: continue      # not one of build.py's pages
    ti = re.search(r'<title>(.*?)</title>', t, re.S); de = re.search(r'<meta name="description" content="(.*?)"', t)
    if not ti or not ti.group(1).strip(): err(f'{rel}: no <title>')
    elif ti.group(1) in seen_t: err(f'{rel}: same <title> as {seen_t[ti.group(1)]}: every page needs its own')
    else: seen_t[ti.group(1)] = rel
    if not de or len(de.group(1)) < 50: err(f'{rel}: the meta description is missing or too short (write one or two sentences)')
    elif de.group(1) in seen_d: err(f'{rel}: same description as {seen_d[de.group(1)]}')
    else: seen_d[de.group(1)] = rel
    if 'rel="canonical"' not in t: err(f'{rel}: no canonical link')
    og = re.search(r'property="og:image" content="https://[^/]+(/assets/og/[\w-]+\.jpg)"', t)
    if not og or not (ROOT / og.group(1).lstrip('/')).exists():
        err(f'{rel}: its share picture {og.group(1) if og else "(none)"} is missing: run python3 src/site/og_images.py')
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try: _json.loads(m)
        except ValueError as x: err(f'{rel}: structured data (JSON-LD) is not valid JSON: {x}')
for f in ['assets/img/made-by-paradox-logo.png', 'assets/img/favicon-48.png', 'assets/img/apple-touch-icon.png']:
    if not (ROOT / f).exists(): err(f'/{f} is missing: run python3 src/site/og_images.py')

# ---------- 2c. installable web apps each have their own identity ----------
# A browser identifies an installed app by its manifest "id", resolved against the SITE's root, not the app's
# folder: "./" in /staple/app/ and in /grade/app/ both become https://madebyparadox.com/, so the browser
# merges the two apps (JustStaple's window opened JustGrade, 9 Dec 2026). Every app needs its own id.
from urllib.parse import urljoin as _uj
_ids = {}
for mf in sorted(ROOT.glob('*/app/manifest.webmanifest')) + sorted(ROOT.glob('*/app/manifest.json')):
    rel = mf.relative_to(ROOT).as_posix()
    try: m = _json.loads(mf.read_text())
    except ValueError as x: err(f'{rel}: not valid JSON: {x}'); continue
    murl = f'https://{DOMAIN}/{rel}'
    start = _uj(murl, m.get('start_url', ''))
    origin = f'https://{DOMAIN}/'
    app_id = _uj(origin, m['id']).split('#')[0] if m.get('id') else start.split('#')[0]
    if app_id in _ids:
        err(f'{rel}: its app id {app_id} is the same as {_ids[app_id]}: browsers would treat them as one app. '
            f'Set "id" to its own folder, e.g. "/{rel.split("/")[0]}/app/"')
    else: _ids[app_id] = rel

# ---------- 2d. every app follows the app rules (CLAUDE.md "Every new app or version") ----------
# Checked in each web app (/<key>/app/index.html) and each downloadable HTML app (/<key>/download/*.html):
#   - the brand is written "Made by Paradox": never a bare "by Paradox" / "by PARADOX"
#   - both QR codes: a link to the app's own page madebyparadox.com/<key>/ and the WhatsApp chat (src/brand/qr_block.py)
#   - a version number: const APP_VERSION = "x.y.z", the same as in the web app's sw.js cache name
# Windows programs can't be read here: their chats confirm the same in the pull request.
# Apps listed in APP_RULES_PENDING already have a fix promised for their next version: warnings, not errors.
WHATSAPP_LINK = 'wa.me/message/EUSMYCICRRTSM1'
# Version-number rule added 14 Dec 2026: these apps get APP_VERSION in their next version (warnings until then).
VERSION_PENDING = {'flix': 'JustFlix: version number due in its next version (14 Dec 2026)',
                   'grade': 'JustGrade: version number due in its next version (14 Dec 2026)'}
APP_RULES_PENDING = {'flix': 'JustFlix: fix promised in its next version (9 Dec 2026)'}
for f in sorted(list(ROOT.glob('*/app/index.html')) + list(ROOT.glob('*/download/*.html'))):
    rel = f.relative_to(ROOT).as_posix(); key = rel.split('/')[0]
    t = f.read_text(errors='replace')
    problems = []
    bare = re.findall(r'(?<![Mm]ade )(?<![Mm]ade&nbsp;)\bby (?:Paradox|PARADOX)\b', t)
    if bare: problems.append(f'says "by Paradox" {len(bare)} time(s): write "Made by Paradox"')
    if WHATSAPP_LINK not in t: problems.append('has no WhatsApp QR code (python3 src/brand/qr_block.py ' + key + ')')
    if f'madebyparadox.com/{key}/' not in t: problems.append(f'has no website QR code for madebyparadox.com/{key}/')
    # version number (CLAUDE.md rule 5): one APP_VERSION constant, MAJOR.MINOR.PATCH, matching the service-worker cache name
    vm = re.search(r'APP_VERSION\s*=\s*["\'](\d+\.\d+\.\d+)["\']', t)
    if not vm:
        (warn if key in VERSION_PENDING else err)(f'{rel}: has no version number: add const APP_VERSION = "1.2.3" and show it in the About screen (CLAUDE.md rule 5)'
            + (f'  [{VERSION_PENDING[key]}]' if key in VERSION_PENDING else ''))
    else:
        sw = f.parent / 'sw.js'
        if rel.endswith('/app/index.html') and sw.exists() and f'-{vm.group(1)}' not in sw.read_text(errors='replace'):
            err(f'{rel}: APP_VERSION is {vm.group(1)} but sw.js has a different cache name: give the cache the same version so the update reaches people')
    for pr in problems:
        (warn if key in APP_RULES_PENDING else err)(f'{rel}: {pr}' + (f'  [{APP_RULES_PENDING[key]}]' if key in APP_RULES_PENDING else ''))

# ---------- 3. generated pages match the generator (no hand edits) ----------
def regen(script, env_key, rel_out, include):
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, **{env_key: tmp})
        r = subprocess.run([sys.executable, str(ROOT / script)], env=env, capture_output=True, text=True)
        if r.returncode: err(f'{script} failed to run:\n{r.stderr.strip()[-800:]}'); return
        for f in Path(tmp).rglob('*'):
            if f.is_dir() or not include(f): continue
            rel = f.relative_to(tmp); live = ROOT / rel_out / rel
            if not live.exists(): err(f'/{rel_out / rel} is missing: run python3 {script}')
            elif not filecmp.cmp(f, live, shallow=False):
                err(f'/{(rel_out / rel).as_posix()} differs from what {script} generates. Someone edited the generated file by hand: put the change in {script} and rebuild')
try:
    import shapely  # noqa: F401  (build.py draws the boxy app names with it)
except ImportError:
    err('shapely is not installed, so the pages cannot be compared with build.py: pip install shapely')
regen('src/site/build.py', 'SITE_OUT', Path('.'), lambda f: f.suffix in ('.html', '.css', '.js', '.xml', '.txt') or f.name in ('CNAME',))

# ---------- 4. nothing deleted by accident ----------
base = os.environ.get('CHECK_BASE')
try:
    if not base:
        base = subprocess.run(['git', 'rev-parse', 'HEAD~1'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if base:
        d = subprocess.run(['git', 'diff', '--name-only', '--diff-filter=D', f'{base}', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.split()
        msg = subprocess.run(['git', 'log', '-1', '--pretty=%B'], cwd=ROOT, capture_output=True, text=True).stdout
        if d:
            text = 'files deleted in this change:\n  ' + '\n  '.join(d[:30]) + ('\n  …' if len(d) > 30 else '')
            if '[allow-delete]' in msg: warn(text + '\n  (allowed by [allow-delete] in the commit message)')
            else: err(text + '\n  If this is on purpose, put [allow-delete] in the commit message. Never delete files another chat or app owns.')
except FileNotFoundError:
    pass

# ---------- 5. size limits ----------
for f in ROOT.rglob('*'):
    if f.is_file() and '.git' not in f.parts and f.stat().st_size > 50 * 1024 * 1024:
        err(f'{f.relative_to(ROOT)} is {f.stat().st_size // 1048576} MB. Put big downloads in GitHub Releases, not the site')

# ---------- report ----------
print(f'Checked {len(pages)} HTML pages, {len(ALL)} products and services.')
for w in warnings: print('WARNING:', w)
for e in errors: print('ERROR:', e)
if os.environ.get('GITHUB_ACTIONS'):
    for w in warnings: print(f'::warning::{w.splitlines()[0]}')
    for e in errors: print(f'::error::{e.splitlines()[0]}')
print('RESULT:', 'FAIL' if errors else 'PASS', f'({len(errors)} errors, {len(warnings)} warnings)')
sys.exit(1 if errors else 0)
