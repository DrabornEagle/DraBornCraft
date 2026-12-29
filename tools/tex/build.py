"""Prosedürel, dikişsiz doku seti. 2048 px üretir; HD (512) ve Full HD (2048/1024) webp yazar.
Katman = renk (rgb) + yüzey (nx, ny, yükseklik). Kullanım: python3 build.py [katman no…]"""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates, gaussian_filter
N = 2048
OUT = os.path.join(os.path.dirname(__file__), '../../client/public/assets/tex')
FHD = os.path.join(os.path.dirname(__file__), '../../dist-packs/fullhd')
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32) / 255
def nrm(a): a = a - a.min(); return a / max(a.max(), 1e-6)
def fbm(seed, lo=2, hi=1024, beta=1.0, aniso=(1, 1)):
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.standard_normal((N, N)).astype(np.float32))
    ky = np.fft.fftfreq(N)[:, None] * N * aniso[1]; kx = np.fft.rfftfreq(N)[None] * N * aniso[0]
    k = np.sqrt(kx*kx + ky*ky); a = np.where((k >= lo) & (k <= hi), np.maximum(k, 1.)**(-1-beta), 0)
    g = np.fft.irfft2(f * a, s=(N, N)).astype(np.float32); g = (g - g.mean()) / g.std(); return np.clip(g * .2 + .5, 0, 1)
def warp(a, u, v, amt): return map_coordinates(a, [(yy + (v - .5) * amt) * N % N, (xx + (u - .5) * amt) * N % N], order=1, mode='grid-wrap').astype(np.float32)
def worley(seed, n, sx=1., sy=1., wu=None, wv=None, amt=0, k=2, jitter=None):
    r = np.random.default_rng(seed); P = r.random((n, 2)) * (sx, sy); T = cKDTree(P, boxsize=(sx, sy))
    X = xx * sx; Y = yy * sy
    if wu is not None: X = (X + (wu - .5) * amt) % sx; Y = (Y + (wv - .5) * amt) % sy
    q = np.stack([np.minimum(X, sx*.999999).ravel(), np.minimum(Y, sy*.999999).ravel()], 1); d, i = T.query(q, k=k, workers=1)
    s = np.sqrt(n / (sx*sy)); d = (d * s).astype(np.float32).reshape(N, N, k); return d, i.reshape(N, N, k), r.random(n).astype(np.float32)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t*t*(3-2*t)
def ramp(t, cols, pos=None):
    C = np.stack([hexc(c) for c in cols]); p = np.linspace(0, 1, len(cols)) if pos is None else pos
    return np.stack([np.interp(t, p, C[:, i]) for i in range(3)], -1).astype(np.float32)
def mix(a, b, t): return a + (b - a) * (t[..., None] if a.ndim == 3 and np.ndim(t) == 2 else t)
def strokes(seed, n, L, W, cols, ang=None, spread=3.14, shape='blade', S=N):
    """Çizim: çok sayıda yaprak/ot; kenardan taşan öğeler karşı kenarda yinelenir."""
    r = np.random.default_rng(seed); im = Image.new('RGB', (S, S), cols[0]); hm = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); dh = ImageDraw.Draw(hm)
    C = [np.array(hexc(c)) * 255 for c in cols]
    for i in range(n):
        t = i / n; x, y = r.random(2) * S; a = (ang if ang is not None else 0) + (r.random() - .5) * 2 * spread; l = L * r.uniform(.6, 1.35); w = W * r.uniform(.7, 1.3)
        c = C[r.integers(len(C))] * r.uniform(.82, 1.12) * (.42 + .62 * t); ux, uy = np.cos(a), np.sin(a); px, py = -uy, ux; b = r.uniform(-.25, .25) * l
        if shape == 'blade': pts = [(0, -w), (l*.5, -w*.8 + b*.4), (l, b), (l*.5, w*.8 + b*.4), (0, w)]
        elif shape == 'leaf': pts = [(0, 0), (l*.2, -w*.8), (l*.5, -w), (l*.8, -w*.6), (l, 0), (l*.8, w*.6), (l*.5, w), (l*.2, w*.8)]
        P = [(x + p*ux + q*px, y + p*uy + q*py) for p, q in pts]; cc = tuple(int(v) for v in np.clip(c, 0, 255)); hh = int(70 + 185*t*r.uniform(.8, 1))
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                if -2*L < x+ox < S+2*L and -2*L < y+oy < S+2*L:
                    Q = [(u+ox, v+oy) for u, v in P]; d.polygon(Q, fill=cc); dh.polygon(Q, fill=hh)
                    if shape == 'leaf': d.line([Q[0], Q[4]], fill=tuple(int(v*.72) for v in cc), width=3)
                    else: d.line([Q[0], Q[1], Q[2]], fill=tuple(min(255, int(v*1.22)) for v in cc), width=2)
    return np.asarray(im, np.float32) / 255, np.asarray(hm, np.float32) / 255

def cimen():
    c, h = strokes(1, 26000, 120, 8, ['#3f6b22', '#5c8f2c', '#7bab35', '#4a7a2a', '#8fae3e'], spread=3.14); n = fbm(2, 2, 60, .9)
    c = c * (.78 + .5 * n[..., None]); return mix(c, ramp(n, ['#6b5a2c', '#a5a044']), sm(.62, .85, fbm(3, 3, 200, .8)) * .35), gaussian_filter(h, 1, mode='wrap'), 1.0
def orman():
    c, h = strokes(4, 5200, 130, 38, ['#6b3f1f', '#8f5524', '#a86c2c', '#5a3a20', '#b5842f', '#74502a'], shape='leaf'); n = fbm(5, 2, 300, .8)
    return c * (.72 + .55 * n[..., None]), gaussian_filter(h, 1.2, mode='wrap'), 1.0
def toprak():
    n = fbm(6, 3, 900, .95); u, v = fbm(7, 2, 40), fbm(8, 2, 40); d, i, r = worley(9, 700, wu=u, wv=v, amt=.03); peb = sm(.42, .18, d[..., 0]) * (r[i[..., 0]] > .55); fine = fbm(10, 60, 1000, .3)
    h = n * .6 + peb * .45 * (1 - d[..., 0]) + fine * .18; c = ramp(np.clip(n*.75 + fine*.25, 0, 1), ['#33211a', '#5e4027', '#8a6239', '#a8804c'])
    return mix(c, ramp(r[i[..., 0]], ['#6f6355', '#9a8b74', '#7c6a58']), peb * .8), nrm(h), 1.1
def kaya():
    u, v = fbm(11, 2, 30), fbm(12, 2, 30); d, i, r = worley(13, 38, sx=1, sy=1, wu=u, wv=v, amt=.16); d2, i2, r2 = worley(14, 210, wu=v, wv=u, amt=.07)
    e = d[..., 1] - d[..., 0]; e2 = d2[..., 1] - d2[..., 0]; cr = sm(0, .16, e); cr2 = sm(0, .1, e2); n = fbm(15, 3, 1000, .9); strat = fbm(16, 6, 700, .9, (1, .18))
    plane = (r[i[..., 0]] * .5 + r2[i2[..., 0]] * .25); h = plane * .55 + n * .35 + strat * .3; h = h * (.25 + .75*cr) * (.72 + .28*cr2)
    c = ramp(np.clip(nrm(h) * .8 + strat * .25, 0, 1), ['#2c2d2f', '#55565a', '#7d7b76', '#a39d90']); lich = sm(.66, .78, fbm(17, 4, 260, .7)) * sm(.45, .7, h); return mix(c, ramp(n, ['#6d7a4c', '#9aa36a']), lich * .55), nrm(h), 1.5
def kum():
    w = fbm(18, 2, 20, 1.2); w2 = fbm(19, 2, 60, 1.); ph = (yy * 26 + (w - .5) * 9 + (w2 - .5) * 2.2) * 2 * np.pi; rp = .5 + .5 * np.sin(ph + .55 * np.sin(ph)); amp = .45 + .55 * sm(.3, .7, fbm(20, 2, 12)); g = fbm(21, 200, 1024, -.2)
    h = rp * amp * .7 + w * .35 + g * .16; return ramp(np.clip(h * .85 + g * .16 - .05, 0, 1), ['#a8683a', '#cf9a5a', '#e6bd7e', '#f5dca6']), nrm(h), .75
def yosun():
    c, h = strokes(22, 36000, 34, 7, ['#2f5a24', '#4c7f2e', '#6f9f3a', '#3a6b2c', '#93b84c']); u, v = fbm(23, 2, 30), fbm(24, 2, 30); d, i, r = worley(25, 90, wu=u, wv=v, amt=.1); b = 1 - np.clip(d[..., 0], 0, 1)**1.6
    return c * (.45 + .8 * b[..., None]), nrm(gaussian_filter(h, 1, mode='wrap') * .4 + b), 1.1
def buz():
    u, v = fbm(26, 2, 40), fbm(27, 2, 40); d, i, r = worley(28, 26, wu=u, wv=v, amt=.1); d2, _, _ = worley(29, 120, wu=v, wv=u, amt=.06); e = d[..., 1] - d[..., 0]; e2 = d2[..., 1] - d2[..., 0]
    cr = np.exp(-e * 26) + .45 * np.exp(-e2 * 34); n = fbm(30, 2, 300, 1.1); bub = sm(.2, .05, worley(31, 1500)[0][..., 0]) * sm(.5, .7, n); c = ramp(np.clip(n * .8 + r[i[..., 0]] * .3, 0, 1), ['#2f7ba6', '#6fbcd8', '#a9e0ec', '#dff6fa'])
    return mix(mix(c, np.ones_like(c) * .97, np.clip(cr, 0, 1) * .75), np.ones_like(c), bub * .5), nrm(n * .5 - cr * .45), .55
def catlak():
    u, v = fbm(32, 2, 60), fbm(33, 2, 60); d, i, r = worley(34, 95, wu=u, wv=v, amt=.05); e = d[..., 1] - d[..., 0]; pl = sm(.0, .2, e); n = fbm(35, 4, 1000, .8); cup = sm(0, .7, e)
    h = pl * (.55 + r[i[..., 0]] * .15 + cup * .12) + n * .2; return ramp(np.clip(h * .9 + n * .15, 0, 1), ['#2a1610', '#6f3d24', '#a9643a', '#c98a54']), nrm(h), 1.3
def bazalt():
    u, v = fbm(36, 2, 30), fbm(37, 2, 30); d, i, r = worley(38, 60, wu=u, wv=v, amt=.03); e = d[..., 1] - d[..., 0]; pl = sm(0, .13, e); n = fbm(39, 4, 1000, .75); pit = sm(.3, .12, worley(40, 2600)[0][..., 0]) * sm(.45, .6, fbm(41, 3, 80))
    h = pl * (.5 + r[i[..., 0]] * .4) + n * .28 - pit * .2; return ramp(np.clip(h * .8, 0, 1), ['#0e0d10', '#26242a', '#403c42', '#5d5656']), nrm(h), 1.3
def kar():
    n = fbm(42, 2, 200, 1.25); g = fbm(43, 150, 1024, -.1); w = fbm(44, 2, 40, 1.1, (.5, 1.4)); h = n * .7 + w * .4 + g * .1; return ramp(np.clip(h * .8 + g * .12, 0, 1), ['#9fc0da', '#d3e4ef', '#f1f7fb', '#ffffff']), nrm(h), .55
def camur():
    n = fbm(45, 2, 500, 1.1); w = fbm(46, 2, 60, 1.); pud = sm(.5, .36, w); h = n * .5 + w * .6; h = np.maximum(h, .45 + 0*h); tw = fbm(47, 8, 800, .5, (1, .4)); c = ramp(np.clip(n * .8 + tw * .2, 0, 1), ['#17201a', '#2f3a28', '#4c4f33', '#6b6844'])
    return mix(c, ramp(n, ['#14251f', '#24453a']), pud * .75), nrm(h + tw * .12), .9
def kabuk():
    w = fbm(48, 2, 20, 1.); w2 = fbm(49, 3, 60, 1.); d, i, r = worley(50, 170, sx=3.2, sy=1, wu=w, wv=w2, amt=.22); e = d[..., 1] - d[..., 0]; pl = sm(.0, .42, e); f = fbm(51, 8, 1000, .7, (.8, .12)); n = fbm(52, 4, 1000, .8)
    h = pl * .7 + f * .32 * pl + n * .15; return ramp(np.clip(h * .9, 0, 1), ['#1c120d', '#4b3424', '#7a5a3e', '#a08460']), nrm(h), 1.7
def lif():
    w = fbm(53, 2, 14, 1.2); f = fbm(54, 6, 1000, .55, (1, .06)); rings = .5 + .5 * np.sin((xx * 9 + (w - .5) * 2.6) * 2 * np.pi); n = fbm(55, 60, 1000, .2); h = f * .7 + rings * .22 + n * .12
    return ramp(np.clip(h * .95, 0, 1), ['#5e3c22', '#94683c', '#bd8f58', '#dcb77e']), nrm(h), .8
def metal():
    s = fbm(56, 20, 1024, .1, (.03, 1)); s2 = fbm(57, 20, 1024, .1, (1, .05)); n = fbm(58, 2, 100, 1.); d = sm(.26, .06, worley(59, 260)[0][..., 0]); h = .6 + (s - .5) * .35 + (s2 - .5) * .15 + (n - .5) * .45 - d * .16
    return ramp(np.clip(h, 0, 1), ['#55585c', '#8b8f94', '#b9bcc0', '#e2e4e6']), nrm(h), .5
def kurk():
    c, h = strokes(60, 30000, 105, 5, ['#8a7a68', '#a89880', '#c4b59c', '#75675a', '#d8ccb6'], ang=1.57, spread=.42); n = fbm(61, 2, 60, 1.); return c * (.7 + .6 * n[..., None]), nrm(gaussian_filter(h, .8, mode='wrap') + n * .5), 1.0
def kristal():
    u, v = fbm(62, 2, 20), fbm(63, 2, 20); d, i, r = worley(64, 44, wu=u, wv=v, amt=.02); d2, i2, r2 = worley(65, 300, wu=v, wv=u, amt=.02); a = r[i[..., 0]] * 6.28; pl = (np.cos(a) * (xx * 7 % 1 - .5) + np.sin(a) * (yy * 7 % 1 - .5)) * 0; e = d[..., 1] - d[..., 0]; e2 = d2[..., 1] - d2[..., 0]
    h = r[i[..., 0]] * .45 + r2[i2[..., 0]] * .3 + sm(0, .09, e) * .25 + sm(0, .06, e2) * .12; n = fbm(66, 3, 400, .9); c = ramp(np.clip(r[i[..., 0]] * .6 + r2[i2[..., 0]] * .3 + n * .2, 0, 1), ['#1f4f52', '#3f9d94', '#8fdcc4', '#e9f3c8'])
    return mix(c, np.ones_like(c), np.exp(-e * 40) * .5), nrm(h + n * .15), 1.2

LAY = [cimen, orman, toprak, kaya, kum, yosun, buz, catlak, bazalt, kar, camur, kabuk, lif, metal, kurk, kristal]
def down(a, s): return a.reshape(s, N//s, s, N//s, -1).mean((1, 3))
def job(k):
    c, h, st = LAY[k](); c = np.clip(c, 0, 1); h = np.clip(h, 0, 1)
    # Işık kaydı dokuda kalmasın diye büyük ölçekli parlaklık farkı kısılır.
    lum = c.mean(-1); big = gaussian_filter(lum, 160, mode='wrap'); c = np.clip(c * (lum.mean() / np.maximum(big, .02))[..., None]**.6, 0, 1)
    for s, d, qc, qn in ((512, OUT, 86, 88), (2048, FHD, 82, 0), (1024, FHD, 0, 86)):
        os.makedirs(d, exist_ok=True); hs = down(h, s)[..., 0]; cs = down(c**2.2, s)**(1/2.2)
        if qc: Image.fromarray((np.clip(cs, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{d}/c{k:02d}.webp', quality=qc, method=5)
        if qn:
            g = st * s / 512 * 7; nx = (np.roll(hs, 1, 1) - np.roll(hs, -1, 1)) * g; ny = (np.roll(hs, 1, 0) - np.roll(hs, -1, 0)) * g; nz = np.sqrt(nx*nx + ny*ny + 1)
            Image.fromarray((np.clip(np.stack([nx/nz*.5+.5, ny/nz*.5+.5, hs], -1), 0, 1) * 255 + .5).astype(np.uint8)).save(f'{d}/n{k:02d}.webp', quality=qn, method=5)
    return k, LAY[k].__name__

def leafcards(S, d):
    """2×2 yaprak kümesi atlası: geniş yaprak, ince yaprak, iğne, sarkık söğüt. Renk gri tondur; ağaç kendi rengini verir."""
    q = S // 2; im = Image.new('RGBA', (S*2, S*2), (0, 0, 0, 0)); r = np.random.default_rng(5)
    for t in range(4):
        W = S; tile = Image.new('RGBA', (W, W), (120, 120, 120, 0)); dr = ImageDraw.Draw(tile); k = W / 256
        def leaf(x, y, a, l, w, c):
            ux, uy = np.cos(a), np.sin(a); p = lambda s, o: (x + s*ux - o*uy, y + s*uy + o*ux); g = int(c)
            dr.polygon([p(0, 0), p(l*.25, -w*.8), p(l*.55, -w), p(l*.82, -w*.5), p(l, 0), p(l*.82, w*.5), p(l*.55, w), p(l*.25, w*.8)], fill=(g, g, g, 255))
            dr.line([p(0, 0), p(l*.9, 0)], fill=(int(g*.75),)*3 + (255,), width=max(1, int(1.4*k)))
            dr.polygon([p(l*.1, 0), p(l*.25, w*.8), p(l*.55, w), p(l*.82, w*.5), p(l*.95, 0)], fill=(min(255, int(g*1.13)),)*3 + (255,))
        if t < 3:
            n = (120, 150, 260)[t]
            for i in range(n):
                a = r.random() * 6.28; R = np.sqrt(r.random()) * 92 * k; f = i / n; x, y = W/2 + np.cos(a)*R, W/2 + np.sin(a)*R; c = 95 + 135*f * r.uniform(.8, 1.05)
                if t == 0: leaf(x, y, a + r.uniform(-.9, .9), r.uniform(24, 36)*k, r.uniform(9, 13)*k, c)
                elif t == 1: leaf(x, y, a + r.uniform(-1.2, 1.2), r.uniform(18, 30)*k, r.uniform(4.5, 7)*k, c)
                else: leaf(x, y, a + r.uniform(-.5, .5), r.uniform(26, 40)*k, 1.9*k, c)
        else:
            for i in range(34):
                x = r.uniform(26, 230)*k; y = r.uniform(4, 60)*k; L = r.uniform(110, 190)*k; f = i / 34
                for j in range(26):
                    yy_ = y + L*j/26; xx_ = x + np.sin(j*.22 + i)*5*k; leaf(xx_, yy_, 1.57 + (.7 if j % 2 else -.7) + r.uniform(-.2, .2), 17*k, 3.6*k, 90 + 130*f*r.uniform(.8, 1.05))
        im.paste(tile, ((t % 2)*W, (t // 2)*W))
    a = np.asarray(im, np.float32); al = a[..., 3]; rgb = a[..., :3]; b = rgb * (al[..., None] > 0); w = (al > 0).astype(np.float32)
    B = np.stack([gaussian_filter(b[..., i], 14) for i in range(3)], -1); Wt = gaussian_filter(w, 14)[..., None]; fill = B / np.maximum(Wt, 1e-3); rgb = np.where(al[..., None] > 0, rgb, np.clip(fill, 0, 255))
    Image.fromarray(np.dstack([rgb, al]).astype(np.uint8)).save(f'{d}/leaf.webp', quality=88, method=5, exact=True)
if __name__ == '__main__':
    ks = [int(a) for a in sys.argv[1:]] or list(range(16)); os.makedirs(OUT, exist_ok=True); os.makedirs(FHD, exist_ok=True)
    with Pool(4) as p:
        for k, n in p.imap_unordered(job, ks): print(k, n, flush=True)
    leafcards(512, OUT); leafcards(1024, FHD)
