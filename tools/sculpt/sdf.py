"""DraBornCraft heykel motoru: işaretli mesafe alanlarından kemikli, boyalı model üretir.

Her ilkel (küre, kapsül, kutu, levha...) bir kemiğe, bir renge ve bir malzemeye bağlıdır.
Alan ızgarada birleştirilir, yüzey çıkarılır, sadeleştirilir; renk, oyuk gölgesi, kenar
aşınması ve deri ağırlıkları aynı ilkellerden hesaplanır.
"""
import json, struct, zlib
import numpy as np
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification

F = np.float32

def V(*a): return np.array(a, F)
def hexc(h):
    h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], F) / 255
    return c

def rot(rx=0, ry=0, rz=0):
    rx, ry, rz = np.radians([rx, ry, rz]); cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    X = np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]); Y = np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); Z = np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return (Y @ X @ Z).astype(F)

# ---------- gürültü ----------
def _h(ix, iy, iz, s):
    s = int(s*1 if s == int(s) else s*97)
    n = (ix.astype(np.int64)*374761393 + iy.astype(np.int64)*668265263 + iz.astype(np.int64)*2147483647 + s*1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffffff).astype(F) / 0xffffff

def noise(p, s=0):
    i = np.floor(p); f = (p - i).astype(F); i = i.astype(np.int64); u = f*f*(3-2*f)
    x, y, z = i[..., 0], i[..., 1], i[..., 2]; r = 0
    for dx in (0, 1):
        wx = u[..., 0] if dx else 1-u[..., 0]
        for dy in (0, 1):
            wy = u[..., 1] if dy else 1-u[..., 1]
            for dz in (0, 1):
                wz = u[..., 2] if dz else 1-u[..., 2]
                r = r + _h(x+dx, y+dy, z+dz, s)*wx*wy*wz
    return r*2-1

def fbm(p, o=4, s=0):
    a, r = 0.5, 0
    for k in range(o): r = r + a*noise(p, s+k); p = p*2.03+1.7; a *= .5
    return r

def worley(p, s=0):
    """En yakın iki hücre uzaklığı (f1, f2) ve hücre kimliği."""
    i = np.floor(p).astype(np.int64); f = p - i
    f1 = np.full(p.shape[:-1], 9, F); f2 = f1.copy(); idv = np.zeros_like(f1)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                a, b, c = i[..., 0]+dx, i[..., 1]+dy, i[..., 2]+dz
                ox, oy, oz = _h(a, b, c, s), _h(a, b, c, s+7), _h(a, b, c, s+13)
                d = np.sqrt((dx+ox-f[..., 0])**2 + (dy+oy-f[..., 1])**2 + (dz+oz-f[..., 2])**2).astype(F)
                near = d < f1
                f2 = np.where(near, f1, np.minimum(f2, d)); idv = np.where(near, ox, idv); f1 = np.where(near, d, f1)
    return f1, f2, idv

# ---------- hazır yüzey bozmaları ----------
def rough(freq=3, amp=.03, o=3, s=0): return lambda p, d: d + fbm(p*freq, o, s)*amp
def bark(freq=6, amp=.04, s=0):
    def g(p, d):
        q = p*V(freq, freq*.22, freq); f1, f2, _ = worley(q + fbm(p*2, 2, s)[..., None]*.6, s)
        return d - np.clip(f2-f1, 0, .5)*amp*2 + amp*.5
    return g
def cracks(freq=2, amp=.05, width=.12, s=0):
    def g(p, d):
        f1, f2, i = worley(p*freq + fbm(p*freq*1.5, 2, s)[..., None]*.35, s)
        return d + np.exp(-((f2-f1)/width)**2)*amp - (i-.5)*amp*.6
    return g
def facet(freq=2, amp=.08, s=0):
    def g(p, d):
        f1, f2, i = worley(p*freq, s); return d + (f1-.45)*amp + (i-.5)*amp*.5
    return g
def scales(freq=8, amp=.02, s=0):
    def g(p, d):
        f1, _, _ = worley(p*freq, s); return d + (f1-.4)*amp*2
    return g

class Prim:
    __slots__ = ('fn','lo','hi','col','mat','bone','k','op','disp','col2','cfn','name')

class Sculpt:
    def __init__(self, bones, detail=(3, 3, 1.0)):
        """bones: [(ad, ebeveyn, (x,y,z))]"""
        self.bones = bones; self.bi = {b[0]: i for i, b in enumerate(bones)}
        self.pos = {b[0]: np.array(b[2], F) for b in bones}
        self.prims = []; self.detail = detail; self.sym = False
        self.k = .03

    # ----- çekirdek ekleme -----
    def add(self, fn, lo, hi, color, bone, mat=(.75, 0, 0), k=None, op='u', disp=None, col2=None, cfn=None, mirror=None):
        def one(fn, lo, hi, bone):
            p = Prim(); p.fn, p.lo, p.hi = fn, np.array(lo, F), np.array(hi, F)
            p.col = hexc(color) if isinstance(color, str) else np.array(color, F)
            p.col2 = None if col2 is None else (hexc(col2) if isinstance(col2, str) else np.array(col2, F))
            p.mat = tuple(mat) + (0,)*(4-len(mat)); p.bone = bone; p.k = self.k if k is None else k; p.op = op; p.disp = disp; p.cfn = cfn
            self.prims.append(p)
        one(fn, lo, hi, bone)
        m = self.sym if mirror is None else mirror
        if m:
            lo2, hi2 = np.array(lo, F).copy(), np.array(hi, F).copy(); lo2[0], hi2[0] = -hi[0], -lo[0]
            def flip(p, fn=fn): return fn(p*V(-1, 1, 1))
            b2 = bone[:-2]+'.R' if bone.endswith('.L') else bone
            old = disp
            one(flip, lo2, hi2, b2)

    # ----- ilkeller -----
    def ell(self, c, r, color, bone, R=None, **kw):
        c, r = np.array(c, F), np.array(r if np.ndim(r) else (r, r, r), F); M = None if R is None else rot(*R)
        def fn(p):
            q = p-c
            if M is not None: q = q @ M
            k0 = np.linalg.norm(q/r, axis=-1); k1 = np.linalg.norm(q/(r*r), axis=-1)
            return np.where(k0 < 1e-4, -r.min(), k0*(k0-1)/np.maximum(k1, 1e-6)).astype(F)
        m = r.max() if M is not None else r
        self.add(fn, c-m, c+m, color, bone, **kw)

    def cap(self, a, b, r1, r2, color, bone, **kw):
        a, b = np.array(a, F), np.array(b, F); ba = b-a; L2 = float(ba@ba)+1e-9
        def fn(p):
            pa = p-a; h = np.clip((pa@ba)/L2, 0, 1)
            return (np.linalg.norm(pa-h[..., None]*ba, axis=-1) - (r1+(r2-r1)*h)).astype(F)
        m = max(r1, r2); self.add(fn, np.minimum(a, b)-m, np.maximum(a, b)+m, color, bone, **kw)

    def limb(self, pts, rs, color, bone, sub=6, **kw):
        """Noktalardan geçen yumuşak kıvrımlı uzuv; bone liste ise parçalara dağıtılır."""
        P = np.array(pts, float); R = np.array(rs, float); n = len(P)
        t = np.linspace(0, n-1, (n-1)*sub+1)
        def cr(A, t):
            i = np.clip(np.floor(t).astype(int), 0, n-2); f = (t-i)[:, None] if A.ndim > 1 else t-i
            a, b, c, d = A[np.maximum(i-1, 0)], A[i], A[i+1], A[np.minimum(i+2, n-1)]
            return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f**2+(-a+3*b-3*c+d)*f**3)
        Q = cr(P, t); r = np.maximum(cr(R, t), .001)
        bl = bone if isinstance(bone, (list, tuple)) else [bone]*(n-1)
        for s in range(n-1):
            q = Q[s*sub:(s+1)*sub+1].astype(F); rr = r[s*sub:(s+1)*sub+1].astype(F)
            def fn(p, q=q, rr=rr):
                d = None
                for j in range(len(q)-1):
                    ba = q[j+1]-q[j]; L = float(ba@ba)+1e-9; pa = p-q[j]; h = np.clip((pa@ba)/L, 0, 1)
                    e = np.linalg.norm(pa-h[..., None]*ba, axis=-1)-(rr[j]+(rr[j+1]-rr[j])*h)
                    d = e if d is None else np.minimum(d, e)
                return d.astype(F)
            m = rr.max(); self.add(fn, q.min(0)-m, q.max(0)+m, color, bl[s], **kw)

    def box(self, c, h, color, bone, R=None, rd=.02, taper=0, **kw):
        """taper: +y ucunda x/z daralması (0..1)"""
        c, h = np.array(c, F), np.array(h, F); M = None if R is None else rot(*R)
        def fn(p):
            q = p-c
            if M is not None: q = q @ M
            if taper:
                s = 1-taper*np.clip((q[..., 1]/h[1]+1)*.5, 0, 1); hh = np.stack([h[0]*s, np.full_like(s, h[1]), h[2]*s], -1)
            else: hh = h
            a = np.abs(q)-hh+rd
            return (np.linalg.norm(np.maximum(a, 0), axis=-1)+np.minimum(a.max(-1), 0)-rd).astype(F)
        m = np.linalg.norm(h) if M is not None else h
        self.add(fn, c-m, c+m, color, bone, **kw)

    def torus(self, c, R1, r2, color, bone, R=None, sy=1, **kw):
        c = np.array(c, F); M = None if R is None else rot(*R)
        def fn(p):
            q = p-c
            if M is not None: q = q @ M
            return (np.sqrt((np.sqrt(q[..., 0]**2+q[..., 2]**2)-R1)**2+(q[..., 1]/sy)**2)-r2).astype(F)
        m = R1+r2*max(1, sy); self.add(fn, c-m, c+m, color, bone, **kw)

    def shell(self, c, r, th, color, bone, R=None, cut=None, **kw):
        """Elips kabuğu; cut(q) > 0 olan yer atılır (zırh levhası, kapüşon, gölgelik)."""
        c, r = np.array(c, F), np.array(r if np.ndim(r) else (r, r, r), F); M = None if R is None else rot(*R)
        def fn(p):
            q = p-c
            if M is not None: q = q @ M
            k0 = np.linalg.norm(q/r, axis=-1); k1 = np.linalg.norm(q/(r*r), axis=-1)
            d = np.abs(k0*(k0-1)/np.maximum(k1, 1e-6))-th
            if cut is not None: d = np.maximum(d, cut(q))
            return d.astype(F)
        m = (r.max() if M is not None else r)+th; self.add(fn, c-m, c+m, color, bone, **kw)

    def crystal(self, base, tip, r, color, bone, sides=6, sharp=.35, seed=0, **kw):
        """Çok yüzlü sivri kristal."""
        a, b = np.array(base, F), np.array(tip, F); ax = b-a; L = float(np.linalg.norm(ax)); ax = ax/L
        t = np.cross(ax, V(0, 1, 0) if abs(ax[1]) < .9 else V(1, 0, 0)); t /= np.linalg.norm(t); u = np.cross(ax, t)
        rng = np.random.RandomState(abs(int(seed))); ang = (np.arange(sides)+rng.uniform(-.25, .25, sides))*2*np.pi/sides; rr = r*rng.uniform(.82, 1.1, sides)
        def fn(p):
            q = p-a; y = q@ax; x = q@t; z = q@u; d = -y-r*.4
            for A, ri in zip(ang, rr):
                e = x*np.cos(A)+z*np.sin(A); d = np.maximum(d, e-ri*(.75+.25*np.clip(y/L/(1-sharp), 0, 1)))
                n = np.hypot(sharp*L, ri); d = np.maximum(d, ((y-L)*ri+e*sharp*L)/n)
            return d.astype(F)
        m = r*1.3; self.add(fn, np.minimum(a, b)-m, np.maximum(a, b)+m, color, bone, **kw)

    # ----- alan -----
    def _apply(self, p, pr):
        d = pr.fn(p); return pr.disp(p, d).astype(F) if pr.disp is not None else d

    def build(self, tris=8000, res=140, glow_edges=0, edge=.35, cav=.55, warp=None, paint=None, smooth_color=1.0):
        lo = np.min([p.lo for p in self.prims if p.op == 'u'], 0)-.06; hi = np.max([p.hi for p in self.prims if p.op == 'u'], 0)+.06
        h = float((hi-lo).max()/res); n = np.ceil((hi-lo)/h).astype(int)+2
        ax = [lo[i]+np.arange(n[i], dtype=F)*h for i in range(3)]
        D = np.full(n, 1e3, F)
        for pr in self.prims:
            m = pr.k*1.2+h*3+.03
            a = np.clip(np.floor((pr.lo-m-lo)/h).astype(int), 0, n-1); b = np.clip(np.ceil((pr.hi+m-lo)/h).astype(int)+1, 1, n)
            if (b <= a).any(): continue
            sl = tuple(slice(a[i], b[i]) for i in range(3))
            G = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1).astype(F)
            d = self._apply(G, pr); o = D[sl]; k = max(pr.k, 1e-4)
            if pr.op == 'u':
                e = np.maximum(k-np.abs(o-d), 0)/k; D[sl] = np.minimum(o, d)-e*e*k*.25
            else:
                e = np.maximum(k-np.abs(o+d), 0)/k; D[sl] = np.maximum(o, -d)+e*e*k*.25
        D = np.minimum(D, h*30+.2)
        v, f, _, _ = marching_cubes(D, 0.0)
        f = f[:, ::-1]
        if len(f) > tris: v, f = fast_simplification.simplify(v.astype(F), f.astype(np.int32), target_count=int(tris))
        used, inv = np.unique(f, return_inverse=True); v = v[used]; f = inv.reshape(-1, 3)
        S = lambda q: map_coordinates(D, q.T, order=1, mode='nearest')
        def grad(q, e=.8):
            return np.stack([S(q+np.eye(3)[i]*e)-S(q-np.eye(3)[i]*e) for i in range(3)], -1)
        for _ in range(2):
            g = grad(v); L = np.linalg.norm(g, axis=1, keepdims=True); v = v-g/np.maximum(L, 1e-6)*np.clip(S(v)/h, -.6, .6)[:, None]
        g = grad(v, 1.0); N = (g/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)).astype(F)
        P = (lo+v*h).astype(F)
        # yönü kontrol et
        fn = np.cross(P[f[:, 1]]-P[f[:, 0]], P[f[:, 2]]-P[f[:, 0]])
        if (fn*N[f].mean(1)).sum() < 0: f = f[:, ::-1]
        # oyuk gölgesi
        ao = np.zeros(len(v)); wt = 0
        for s, w in ((2, .9), (4.5, .8), (9, .6), (16, .4)):
            ao += w*np.clip((s*h-S(v+N*s))/(s*h), 0, 1); wt += w
        ao = np.clip(1-ao/wt*1.5, .12, 1)
        curv = sum(S(v+np.eye(3)[i]*1.6)+S(v-np.eye(3)[i]*1.6) for i in range(3))-6*S(v)
        curv = np.clip(curv/h*.35, -1, 1)
        # renk ve ağırlık
        nb = len(self.bones); C = np.zeros((len(P), 3)); M = np.zeros((len(P), 4)); W = np.zeros((len(P), nb)); T = np.zeros(len(P))
        best = np.full(len(P), 1e9); sk = np.array([p.k for p in self.prims]); ds = []
        for pr in self.prims:
            inside = ((P > pr.lo-.35) & (P < pr.hi+.35)).all(1); d = np.full(len(P), 1e3, F)
            if inside.any(): d[inside] = self._apply(P[inside][None], pr)[0]
            if pr.op != 'u': d = np.abs(d)+h*.4
            ds.append(d); best = np.minimum(best, d)
        kc = max(h*.3*smooth_color, 1e-4)
        for pr, d in zip(self.prims, ds):
            w = np.exp(-np.clip((d-best)/kc, 0, 40)); w[w < 1e-3] = 0
            c = pr.col[None]
            if pr.col2 is not None or pr.cfn is not None:
                t = pr.cfn(P, N) if pr.cfn is not None else np.clip(fbm(P*4, 3, 5)*1.4+.5, 0, 1)
                c = pr.col+(pr.col2-pr.col)*t[:, None] if pr.col2 is not None else pr.col*t[:, None]
            C += w[:, None]*c; M += w[:, None]*np.array(pr.mat); T += w
            if pr.op == 'u':
                kb = max(pr.k*.55, h*1.5); W[:, self.bi[pr.bone]] += np.exp(-np.clip((d-best)/kb, 0, 40))
        C /= T[:, None]; M /= T[:, None]
        # tint bölgesi karışmaz: en yakın ilkelden alınır
        M[:, 3] = np.array([p.mat[3] for p in self.prims])[np.argmin(np.array(ds), 0)]
        var = 1+fbm(P*3.1/np.maximum((hi-lo).max()/2, .3), 3, 11)*.35
        C = C*var[:, None]
        C = C*(1-cav*np.clip(-curv, 0, 1)[:, None]*.6)
        C = C+(1-C)*np.clip(curv, 0, 1)[:, None]*edge*.35
        if paint is not None: C, M = paint(P, N, C, M, curv, ao)
        order = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, order, 1); w4[w4 < .02*w4[:, :1]] = 0; w4 /= w4.sum(1, keepdims=True)
        out = dict(pos=P, nor=N, col=np.clip(C, 0, 1), ao=ao, mat=np.clip(M, 0, 1), ji=order, jw=w4, idx=f, bones=self.bones, detail=self.detail)
        return out

# ---------- paketleme ----------
def pack(models, path):
    """Tüm modeller tek sıkıştırılmış dosyada: JSON başlık + ikili tamponlar."""
    head, buf = {}, bytearray()
    def put(a):
        while len(buf) % 4: buf.append(0)
        o = len(buf); buf.extend(a.tobytes()); return o
    for name, m in models.items():
        P = m['pos']; lo, hi = P.min(0), P.max(0); sc = np.maximum(hi-lo, 1e-5)
        q = np.round((P-lo)/sc*65535).astype(np.uint16); q = np.concatenate([q, np.zeros((len(q), 1), np.uint16)], 1)
        nn = np.round(m['nor']*127).astype(np.int8); nn = np.concatenate([nn, np.zeros((len(nn), 1), np.int8)], 1)
        c = np.round(np.concatenate([m['col'], m['ao'][:, None]], 1)*255).astype(np.uint8)
        t = np.round(m['mat']*255).astype(np.uint8); nv = len(P); idx = m['idx'].astype(np.uint16 if nv < 65536 else np.uint32)
        # köşe önbelleği için üçgenleri uzamsal sırala
        e = dict(nv=nv, ni=int(idx.size), lo=[round(float(x), 5) for x in lo], sc=[round(float(x), 5) for x in sc], p=put(q), n=put(nn), c=put(c), m=put(t), i=put(idx), d=[float(x) for x in m['detail']])
        if len(m['bones']) > 1:
            w = np.round(m['jw']*255).astype(int); w[:, 0] += 255-w.sum(1)
            e['j'] = put(m['ji'].astype(np.uint8)); e['w'] = put(np.clip(w, 0, 255).astype(np.uint8))
            nm = [b[0] for b in m['bones']]
            e['b'] = [[b[0], nm.index(b[1]) if b[1] else -1]+[round(float(x), 4) for x in b[2]] for b in m['bones']]
        if m.get('extra'): e['x'] = json.loads(json.dumps(m['extra'], default=float))
        head[name] = e
    j = json.dumps(head, separators=(',', ':')).encode(); j += b' '*((4-len(j) % 4) % 4)
    raw = b'DBM1'+struct.pack('<I', len(j))+j+bytes(buf)
    co = zlib.compressobj(9, zlib.DEFLATED, 31); z = co.compress(raw)+co.flush()
    open(path, 'wb').write(z); return len(raw), len(z)

def save(m, path): np.savez_compressed(path, **{k: (json.dumps(v, default=float) if k in ('bones', 'detail', 'extra') else v) for k, v in m.items()})
def load(path):
    z = np.load(path, allow_pickle=False); m = {k: z[k] for k in z.files}
    for k in ('bones', 'detail', 'extra'):
        if k in m: m[k] = json.loads(str(m[k]))
    return m
