"""DraBornCraft kıtası: biçim, aşınma, biyom ağırlıkları, yollar, ilgi noktaları.
Çıktı: client/public/assets/world.bin (gz) = başlık JSON + yükseklik (u16) + biyom (2×rgba8, 512²) + yardımcı (rgba8, 512²)."""
import numpy as np, json, gzip, struct, os
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from skimage.graph import MCP_Geometric
from PIL import Image
N = 1024; S = 2.0; H = 1024
Z, X = np.mgrid[0:N, 0:N].astype(np.float32) * S - H
def fbm(seed, wl, oct=5, gain=.5, ridged=False):
    r = np.random.default_rng(seed); o = np.zeros((N, N), np.float32); a = 1; t = 0
    for k in range(oct):
        n = int(np.ceil(2048 / wl * 2**k)) + 4
        if n > 700: break
        g = r.random((n, n)).astype(np.float32); s = 2**k / wl; v = map_coordinates(g, [(Z + H) * s + 1, (X + H) * s + 1], order=3, mode='nearest', prefilter=False)
        v = (v - .5) * 1.9 + .5; v = 1 - np.abs(v * 2 - 1) if ridged else v; o += v * a; t += a; a *= gain
    return o / t
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t*t*(3 - 2*t)
def lerp(a, b, t): return a + (b - a) * t
wx, wz = (fbm(1, 300, 6, .55) - .5) * 430, (fbm(2, 300, 6, .55) - .5) * 430; WX, WZ = X + wx, Z + wz
C = dict(filiz=(0, 600), kanyon=(610, 330), buzul=(0, -650), kor=(600, -380), batak=(-610, 350), prizma=(-600, -360), hiclik=(0, 0)); names = list(C)
D = np.stack([np.hypot(WX - c[0], WZ - c[1]) - (0 if n != 'hiclik' else 40) for n, c in C.items()]); D[6] = np.hypot(X + wx*.2, Z + wz*.2) * 1.28 + 40
W = np.exp(-(D - D.min(0)) / 26); W /= W.sum(0)
n0 = fbm(77, 160, 5); R = np.hypot(X, Z); cont = R + (fbm(3, 460, 7, .52) - .5) * 760; land = sm(985, 850, cont) * sm(1012, 905, np.maximum(np.abs(X), np.abs(Z)) + (n0 - .5) * 90)
n1, n2, n3 = fbm(4, 300, 6), fbm(5, 120, 5), fbm(6, 420, 6, .52, True)
def terr(h, step, sharp): q = h / step; f = np.floor(q); t = q - f; return (f + sm(.5 - sharp, .5 + sharp, t)) * step
hf = 13 + (n1 - .42) * 46 + (n2 - .5) * 16 + 10 * sm(90, 20, np.hypot(X - 40, Z - 690))
hk0 = 26 + (n1 - .4) * 110 + (n2 - .5) * 22; can = np.abs(fbm(7, 210, 4) - .5) * 2; hk = terr(hk0, 15, .16) * sm(.03, .16, can) + 5 + sm(.03, .5, can) * 14; dune = (.5 + .5*np.sin((X*.8 + Z*.45 + (n1 - .5)*190) * .075)) * 7; hk = lerp(hk, 10 + dune + (n1 - .5)*18, sm(210, 120, np.hypot(X - 700, Z - 430)))
hb = 34 + sm(.35, .95, n3) * 175 + (n2 - .5) * 30
rv = np.hypot(X - 640, Z + 430) + (n2 - .5) * 40; cone = 178 * np.exp(-rv / 170); hv = 14 + (n1 - .4) * 50 + fbm(8, 90, 4, .5, True) * 18 + cone; hv = np.where(rv < 92, np.minimum(hv, lerp(74, hv, sm(66, 92, rv))), hv)
hs = -.4 + (n1 - .47) * 13 + (n2 - .5) * 6.5
hp = 38 + terr((n1 - .35) * 120, 12, .1) + (n2 - .5) * 4
hc = 7 + sm(60, 150, R) * 12 + 44 * np.exp(-((R + (n2 - .5)*60 - 188) / 34)**2) + (n2 - .5) * 10 * sm(60, 120, R)
h = (np.stack([hf, hk, hb, hv, hs, hp, hc]) * gaussian_filter(W, (0, 9, 9))).sum(0); h = h * land - 26 * (1 - land) + (n2 - .5) * 5
# Denize ulaşan nehirler
def poly(pts, wob, seed):
    P = np.array(pts, float); t = np.linspace(0, 1, 260); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; d /= d[-1]; x = np.interp(t, d, P[:, 0]); z = np.interp(t, d, P[:, 1]); r = np.random.default_rng(seed); k = gaussian_filter(r.standard_normal((2, 260)), (0, 12)) * wob * 4.6 * np.sin(np.pi*np.clip(t, 0.02, .98))
    return gaussian_filter(x + k[0], 4), gaussian_filter(z + k[1], 4)
from scipy.spatial import cKDTree
def dist(px, pz): t = cKDTree(np.c_[px, pz]); return t.query(np.c_[X.ravel(), Z.ravel()], workers=-1)[0].reshape(N, N).astype(np.float32)
riv = np.minimum.reduce([dist(*poly(p, w, s)) for p, w, s in [([(170, 300), (120, 480), (210, 640), (150, 800), (260, 980)], 46, 1), ([(-330, 170), (-300, 420), (-370, 640), (-330, 960)], 50, 2), ([(250, -300), (310, -520), (260, -760), (330, -980)], 40, 3)]])
h = np.minimum(h, lerp(-3.6, h, sm(7, 46, riv + (n2 - .5) * 14)))
# Damla aşınması
r = np.random.default_rng(9)
def erode(h, batches, n, steps):
    for b in range(batches):
        p = r.random((n, 2)) * (N - 4) + 2; v = np.zeros((n, 2)); sp = np.ones(n); wat = np.ones(n); sed = np.zeros(n)
        for s in range(steps):
            i = p.astype(int); f = p - i; a = h[i[:, 0], i[:, 1]]; bx = h[i[:, 0], i[:, 1]+1]; c = h[i[:, 0]+1, i[:, 1]]; d = h[i[:, 0]+1, i[:, 1]+1]
            g = np.stack([(c - a)*(1 - f[:, 1]) + (d - bx)*f[:, 1], (bx - a)*(1 - f[:, 0]) + (d - c)*f[:, 0]], 1); ho = (a*(1-f[:, 0]) + c*f[:, 0])*(1-f[:, 1]) + (bx*(1-f[:, 0]) + d*f[:, 0])*f[:, 1]
            v = v*.55 - g*.45; l = np.linalg.norm(v, axis=1, keepdims=True); v = v / np.maximum(l, 1e-6); q = np.clip(p + v, 1, N - 3); j = q.astype(int); e = q - j
            hn = (h[j[:, 0], j[:, 1]]*(1-e[:, 0]) + h[j[:, 0]+1, j[:, 1]]*e[:, 0])*(1-e[:, 1]) + (h[j[:, 0], j[:, 1]+1]*(1-e[:, 0]) + h[j[:, 0]+1, j[:, 1]+1]*e[:, 0])*e[:, 1]
            dh = hn - ho; cap = np.maximum(-dh, .02) * sp * wat * 3.2; dep = np.where(dh > 0, np.minimum(dh, sed), np.where(sed > cap, (sed - cap)*.25, -np.minimum((cap - sed)*.28, -dh))); dep = np.where(ho < -1, sed*.4, dep); sed -= dep
            for oz, ox, w in ((0, 0, (1-f[:, 0])*(1-f[:, 1])), (0, 1, (1-f[:, 0])*f[:, 1]), (1, 0, f[:, 0]*(1-f[:, 1])), (1, 1, f[:, 0]*f[:, 1])): h += np.bincount((i[:, 0]+oz)*N + i[:, 1]+ox, dep*w, N*N).reshape(N, N)
            sp = np.sqrt(np.maximum(sp*sp - dh*.6, .05)); wat *= .975; p = q
    return h
h0 = h.copy(); h = erode(h.astype(np.float64), 9, 26000, 46).astype(np.float32); h = lerp(h, gaussian_filter(h, 1.1), .55)
keep = np.clip(W[1]*.55 + W[5]*.8, 0, 1); h = lerp(h, h0, gaussian_filter(keep, 3) * .7)
# Arenalar
AR = dict(verdanor=(-190, 470, 46), sahruk=(700, 430, 62), iskaryn=(30, -730, 58), ferrox=(640, -430, 52), mycella=(-690, 420, 46), prizmark=(-650, -390, 50), kharzul=(0, 0, 74))
arena = np.zeros((N, N), np.float32)
for k, (x, z, rad) in AR.items():
    d = np.hypot(X - x, Z - z) + (n2 - .5) * 14; m = d < rad; lv = float(np.median(h[m])); lv = max(lv, 3.5 if k != 'ferrox' else 74); t = sm(rad + 26, rad, d); h = lerp(h, lv + (n2 - .5) * .5, t); arena = np.maximum(arena, sm(rad + 4, rad - 8, d)); AR[k] = (x, z, rad, round(lv, 2))
# Doğuş yeri ve yol taşları
WS = dict(filiz=(70, 720, 'Filiz Ocağı'), filiz2=(-60, 380, 'Kök Geçidi'), kanyon=(470, 300, 'Kızıl Eşik'), kanyon2=(760, 250, 'Güneş Sekisi'), buzul=(-70, -520, 'Buzul Kapısı'), kor=(470, -300, 'Kor Sınırı'), batak=(-480, 330, 'Fısıltı İskelesi'), prizma=(-470, -290, 'Prizma Basamağı'), hiclik=(150, 150, 'Hiçlik Kıyısı'), sahil=(330, 700, 'Kumsal Feneri'))
def flat(x, z, r0, r1, mn=2.2):
    global h
    d = np.hypot(X - x, Z - z); lv = max(float(h[d < r0].mean()), mn); h = lerp(h, lv, sm(r1, r0, d)); return round(lv, 2)
ws = [dict(id=k, x=x, z=z, y=flat(x, z, 9, 24), ad=a) for k, (x, z, a) in WS.items()]
# Yollar: eğim maliyetli en kısa yol
q = 4; hh = gaussian_filter(h, 2)[::q, ::q]; gz, gx = np.gradient(hh, S*q); sl = np.hypot(gx, gz); cost = 1 + (sl*7)**2 + np.where(hh < 1.2, 26, 0)
idx = lambda x, z: (int((z + H) / S / q), int((x + H) / S / q)); road = np.full((N, N), 999, np.float32); roads = []; P = {w['id']: (w['x'], w['z']) for w in ws}; P.update({k: v[:2] for k, v in AR.items()})
for a, b in [('filiz', 'verdanor'), ('filiz', 'filiz2'), ('verdanor', 'filiz2'), ('filiz2', 'hiclik'), ('hiclik', 'kharzul'), ('hiclik', 'kanyon'), ('kanyon', 'sahruk'), ('kanyon', 'kanyon2'), ('kanyon', 'kor'), ('kor', 'ferrox'), ('kor', 'buzul'), ('buzul', 'iskaryn'), ('buzul', 'prizma'), ('prizma', 'prizmark'), ('prizma', 'batak'), ('batak', 'mycella'), ('batak', 'filiz2'), ('filiz', 'sahil')]:
    m = MCP_Geometric(cost); m.find_costs([idx(*P[a])], [idx(*P[b])]); t = np.array(m.traceback(idx(*P[b])), float) * q * S - H; k = max(3, min(9, len(t)//6)); t = np.c_[gaussian_filter(t[:, 0], k*.5, mode='nearest'), gaussian_filter(t[:, 1], k*.5, mode='nearest')]
    s = np.linspace(0, len(t) - 1, len(t)*5); z, x = np.interp(s, range(len(t)), t[:, 0]), np.interp(s, range(len(t)), t[:, 1]); y = gaussian_filter(map_coordinates(h, [(z + H)/S, (x + H)/S], order=1), 22, mode='nearest'); y = np.maximum(y, 1.3)
    T = cKDTree(np.c_[x, z]); d, i = T.query(np.c_[X.ravel(), Z.ravel()], distance_upper_bound=22, workers=-1); d = d.reshape(N, N); i = np.minimum(i.reshape(N, N), len(x)-1); h = np.where(d < 20, lerp(h, y[i], sm(15, 3.2, d)), h); road = np.minimum(road, np.where(np.isfinite(d), d, 999)); roads.append([[round(float(u)), round(float(v))] for u, v in zip(x[::14], z[::14])])
h = h.astype(np.float32); gz, gx = np.gradient(h, S); slope = np.hypot(gx, gz)
# İlgi noktaları
def at(x, z): return float(map_coordinates(h, [[(z + H)/S], [(x + H)/S]], order=1)[0])
def sat(x, z): return float(map_coordinates(slope, [[(z + H)/S], [(x + H)/S]], order=1)[0])
poi = []; used = [(w['x'], w['z']) for w in ws] + [(a[0], a[1]) for a in AR.values()]
def place(kind, n, ok, mind=70, tries=4000):
    c = 0
    for _ in range(tries):
        if c >= n: break
        x, z = r.uniform(-880, 880, 2); y = at(x, z); w = {k: float(W[i][int((z+H)/S), int((x+H)/S)]) for i, k in enumerate(names)}
        if y < 2.5 or sat(x, z) > .28 or not ok(w, x, z, y) or min(np.hypot(x-u, z-v) for u, v in used) < mind: continue
        used.append((x, z)); poi.append(dict(t=kind, x=round(x, 1), z=round(z, 1), y=round(y, 2), r=round(float(r.uniform(0, 6.28)), 2), b=max(w, key=w.get))); c += 1
for b in names[:6]: place('portal', 1, lambda w, x, z, y, b=b: w[b] > .8 and 180 < np.hypot(x, z) < 860, 90)
for b in names[:6]: place('kamp', 3, lambda w, x, z, y, b=b: w[b] > .6, 80)
for b in names[:6]: place('harabe', 3, lambda w, x, z, y, b=b: w[b] > .6, 80)
for b in names[:6]: place('sandik', 6, lambda w, x, z, y, b=b: w[b] > .5, 45)
place('ada', 14, lambda w, x, z, y: w['prizma'] + w['hiclik'] > .7, 50)
for p in poi:
    if p['t'] in ('portal', 'kamp', 'harabe'): p['y'] = flat(p['x'], p['z'], 7, 20)
h = np.clip(h, -30, 225)
flow = gaussian_filter(np.clip(h0 - h, 0, 6), 2); wet = np.clip(sm(5, .5, h) * .8 + sm(60, 14, riv) * .5, 0, 1); lava = sm(30, 22, rv) * 0
for a in ([(640, -430), (560, -330), (500, -420)], ): pass
q8 = lambda a: (np.clip(zoom(a, .5, order=1), 0, 1) * 255 + .5).astype(np.uint8)
Ws = gaussian_filter(W, (0, 2, 2)); b1 = np.stack([q8(Ws[i]) for i in range(4)], -1); b2 = np.stack([q8(Ws[4]), q8(Ws[5]), q8(Ws[6]), q8(arena)], -1); aux = np.stack([q8(sm(4.2, 1.6, road)), q8(wet), q8(np.clip(flow/4, 0, 1)), q8(np.clip(gaussian_filter(h, 6) - h, -6, 6)/12 + .5)], -1)
lo, hi = float(h.min()), float(h.max()); u16 = ((h - lo) / (hi - lo) * 65535 + .5).astype(np.uint16); d = np.diff(u16.astype(np.int32), axis=1, prepend=0).astype(np.int64) & 0xffff; d = d.astype(np.uint16); planes = np.stack([(d & 255).astype(np.uint8), (d >> 8).astype(np.uint8)])
head = json.dumps(dict(n=N, size=2048, lo=lo, hi=hi, biomes=names, centers=C, arenas={k: list(v) for k, v in AR.items()}, waystones=ws, poi=poi, roads=roads, spawn=[70, 728]), separators=(',', ':'), ensure_ascii=False).encode(); head += b' ' * (-len(head) % 4)
out = b'DBW1' + struct.pack('<I', len(head)) + head + planes.tobytes() + b1.tobytes() + b2.tobytes() + aux.tobytes(); O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../client/public/assets/world.bin'); open(O, 'wb').write(gzip.compress(out, 9)); print('dünya', os.path.getsize(O)//1024, 'KB', 'poi', len(poi), 'yükseklik', lo, hi)
cols = np.array([[92, 150, 52], [205, 120, 66], [222, 236, 244], [70, 58, 60], [66, 92, 66], [110, 200, 178], [58, 66, 84]], np.float32); img = (W[..., None] * cols[:, None, None]).sum(0); sh = np.clip(.75 + (gx*.6 + gz*.6) * -.6, .3, 1.4); img = img * sh[..., None]; img = np.where((h < 0)[..., None], np.array([40, 110, 140]) * np.clip(1 + h/30, .3, 1)[..., None], img); img = lerp(img, np.array([190, 150, 100]), (sm(4.2, 1.6, road) * .8)[..., None])
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); from PIL import ImageDraw; dr = ImageDraw.Draw(im); col = dict(portal='#ff3b2f', kamp='#ffd24a', harabe='#ffffff', sandik='#ff9a2a', ada='#4dffd8')
for p in poi: x, y = (p['x']+H)/2, (p['z']+H)/2; dr.ellipse([x-4, y-4, x+4, y+4], fill=col[p['t']])
for x, z, rad, _ in AR.values(): dr.ellipse([(x-rad+H)/2, (z-rad+H)/2, (x+rad+H)/2, (z+rad+H)/2], outline='#ff2a2a', width=3)
im.save('/tmp/claude-0/s/106013625339/scratchpad/world.png')
