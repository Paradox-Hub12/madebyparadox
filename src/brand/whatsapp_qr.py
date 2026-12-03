"""Made by Paradox WhatsApp QR code -> assets/img/whatsapp-qr.svg
Boxy square modules in ink on paper, WhatsApp-green eyes, and the Twist X on a dark tile in the middle.
Run: python3 src/brand/whatsapp_qr.py   (needs: pip install qrcode)"""
import qrcode, pathlib
LINK = 'https://wa.me/message/EUSMYCICRRTSM1'
INK, PAPER, ORANGE, CREAM = '#16141A', '#F6F3EC', '#FF5B1F', '#F6F3EC'
GREEN = '#128C7E'   # WhatsApp's darker green: dark enough on paper for every scanner
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=0)
q.add_data(LINK); q.make(fit=True)
m = q.get_matrix(); n = len(m); B = 3                       # quiet zone in modules
S = n + 2 * B
eyes = [(0, 0), (0, n - 7), (n - 7, 0)]
def in_eye(r, c): return any(er <= r < er + 7 and ec <= c < ec + 7 for er, ec in eyes)
c0 = n // 2; hole = 9 if n >= 33 else 7                       # clear space for the logo tile
def in_hole(r, c): return abs(r - c0) <= hole // 2 and abs(c - c0) <= hole // 2
cells = ''.join(f'M{c+B},{r+B}h1v1h-1z' for r in range(n) for c in range(n) if m[r][c] and not in_eye(r, c) and not in_hole(r, c))
eye = ''
for er, ec in eyes:
    x, y = ec + B, er + B
    eye += (f'<path d="M{x},{y}h7v7h-7zM{x+1},{y+1}v5h5v-5z" fill="{INK}" fill-rule="evenodd"/>'
            f'<rect x="{x+2}" y="{y+2}" width="3" height="3" fill="{GREEN}"/>')
t = hole - 1; tx = c0 + B - t / 2                          # logo tile
k = t * 0.72 / 100; ox = tx + (t - 100 * k) / 2
x_mark = (f'<g transform="translate({ox:.3f} {ox:.3f}) scale({k:.4f})">'
          f'<path d="M92,6 L68,6 L53.33,27.52 L65.33,45.12ZM8,94 L32,94 L62,50 L38,50Z" fill="{CREAM}"/>'
          f'<path d="M32,6 L8,6 L38,50 L62,50ZM68,94 L92,94 L65.33,54.88 L53.33,72.48Z" fill="{ORANGE}"/></g>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" shape-rendering="crispEdges">'
       f'<title>Chat with Made by Paradox on WhatsApp</title>'
       f'<rect width="{S}" height="{S}" fill="{PAPER}"/><path d="{cells}" fill="{INK}"/>{eye}'
       f'<rect x="{tx:.3f}" y="{tx:.3f}" width="{t}" height="{t}" fill="{INK}"/>{x_mark}</svg>')
out = pathlib.Path(__file__).resolve().parents[2] / 'assets/img/whatsapp-qr.svg'
out.write_text(svg); print(out, n, 'modules')
