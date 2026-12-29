"""Yedi muhafız. Model ölçeği ~2-4 birimdir; oyunda 4-9 kat büyütülür."""
from sdf import *
GL = lambda r=.2: (r, 0, 1, 0)
def noisecol(freq=2, s=3, sharp=2.2): return lambda P, N: np.clip(fbm(P*freq, 4, s)*sharp+.45, 0, 1)
def topmoss(freq=3, s=1, bias=.1): return lambda P, N: np.clip((N[:, 1]*.9+fbm(P*freq, 3, s)*1.3-bias)*2.2, 0, 1)
def veins(freq=2.4, s=0, w=.07):
    def g(P, N): f1, f2, _ = worley(P*freq+fbm(P*freq*1.4, 2, s)[..., None]*.4, s); return np.exp(-((f2-f1)/w)**2)
    return g
def glowcracks(m, freq, color, s=0, w=.06, mask=None, k=1.0):
    """Çatlakların içini ışıldayan renge boyar."""
    P = m['pos']; t = veins(freq, s, w)(P, m['nor'])*k
    if mask is not None: t = t*mask(P)
    t = np.clip(t, 0, 1)[:, None]; m['col'] = m['col']*(1-t)+hexc(color)*t; m['mat'][:, 2] = np.maximum(m['mat'][:, 2], t[:, 0]); return m

def verdanor():
    """Kökler Kralı: kabuktan dev, göğüs kafesinde yaşayan kalp, yapraklı taç."""
    B = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 1.25, 0)), ('spine', 'hips', (0, 1.5, 0)), ('chest', 'spine', (0, 1.85, 0)), ('head', 'chest', (0, 2.35, .22)), ('jaw', 'head', (0, 2.28, .3)),
         ('armU.L', 'chest', (.62, 2.2, 0)), ('armF.L', 'armU.L', (1.0, 1.62, .05)), ('hand.L', 'armF.L', (1.18, .98, .16)), ('armU.R', 'chest', (-.62, 2.2, 0)), ('armF.R', 'armU.R', (-1.0, 1.62, .05)), ('hand.R', 'armF.R', (-1.18, .98, .16)),
         ('legU.L', 'hips', (.3, 1.2, 0)), ('legL.L', 'legU.L', (.4, .62, .06)), ('foot.L', 'legL.L', (.42, .12, 0)), ('legU.R', 'hips', (-.3, 1.2, 0)), ('legL.R', 'legU.R', (-.4, .62, .06)), ('foot.R', 'legL.R', (-.42, .12, 0)), ('heart', 'chest', (0, 1.88, .2))]
    g = Sculpt(B, (11, 7, .9)); g.k = .09; b1, b2, mo = '#6e4a30', '#4a2f20', '#7da03a'; bk = bark(4.5, .05); wood = dict(mat=(.88, 0, 0), disp=bk, col2=mo, cfn=topmoss(2.5, 1, .35))
    g.ell((0, 2.02, -.05), (.56, .42, .4), b1, 'chest', **wood); g.ell((0, 1.55, -.02), (.34, .4, .29), b1, 'spine', **wood); g.ell((0, 1.24, 0), (.4, .24, .32), b1, 'hips', **wood)
    g.ell((0, 1.9, .3), (.25, .3, .24), b2, 'chest', op='s', k=.05, mat=(.9, 0, 0))
    g.ell((0, 1.88, .17), (.15, .18, .13), '#b8ff4a', 'heart', mat=GL(), disp=rough(7, .05))
    g.sym = True
    for a, (y0, x1, y1) in enumerate(((2.12, .2, 2.0), (2.02, .25, 1.88), (1.86, .22, 1.72))): g.limb([(.33, y0+.06, .18), (x1, y0-.02, .36), (.04, y1-.04, .38)], [.055, .045, .02], b2, 'chest', mat=(.85, 0, 0), disp=bk, k=.03)
    g.limb([(.45, 2.22, -.02), (.72, 2.26, -.02), (.85, 1.98, .0), (1.0, 1.62, .05)], [.24, .27, .2, .17], b1, ['chest', 'armU.L', 'armU.L'], **wood)
    g.limb([(1.0, 1.62, .05), (1.14, 1.35, .1), (1.18, .98, .16)], [.17, .24, .2], b1, 'armF.L', **wood)
    g.limb([(1.0, 1.7, -.02), (1.22, 1.72, -.16), (1.28, 1.95, -.26)], [.09, .06, .008], b2, 'armF.L', mat=(.85, 0, 0), disp=bk)
    g.ell((1.2, .84, .2), (.2, .2, .2), b1, 'hand.L', **wood)
    for q in ((1.3, .62, .34, .1), (1.18, .55, .42, .1), (1.06, .6, .36, .09), (1.02, .78, .38, .085)): g.limb([(1.2, .8, .22), ((1.2+q[0])/2+.02, (.8+q[1])/2, (.22+q[2])/2+.07), q[:3]], [q[3], q[3]*.85, .025], b2, 'hand.L', mat=(.8, 0, 0), disp=bk, k=.03)
    g.limb([(.28, 1.24, 0), (.38, .92, .04), (.4, .62, .06)], [.24, .22, .17], b1, 'legU.L', **wood); g.limb([(.4, .62, .06), (.43, .36, .02), (.42, .1, 0)], [.17, .19, .2], b1, 'legL.L', **wood)
    for a in np.linspace(-.9, 2.6, 5): g.limb([(.42, .16, 0), (.42+np.sin(a)*.26, .09, np.cos(a)*.26), (.42+np.sin(a)*.46, .02, np.cos(a)*.46)], [.13, .09, .02], b2, 'foot.L', mat=(.85, 0, 0), disp=bk, k=.05)
    # omuz mantarları ve sarmaşık
    for x, y, z, r in ((.72, 2.5, .02, .13), (.55, 2.45, -.2, .1), (.86, 2.34, -.2, .085)): g.cap((x, y-.14, z), (x, y, z), .035, .03, '#e8dcc0', 'armU.L', mat=(.7, 0, 0), k=.02); g.ell((x, y, z), (r, r*.5, r), '#ff8a3d', 'armU.L', mat=(.4, 0, .35), k=.01)
    # kafa
    g.sym = False; g.ell((0, 2.42, .24), (.2, .25, .21), b1, 'head', **wood); g.limb([(0, 2.52, .42), (0, 2.42, .5), (0, 2.34, .47)], [.05, .045, .05], b1, 'head', mat=(.85, 0, 0), disp=bk, k=.04)
    g.ell((0, 2.2, .3), (.15, .1, .17), b1, 'jaw', mat=(.85, 0, 0), disp=bk, k=.03); g.ell((0, 2.275, .44), (.12, .022, .1), '#1c120a', 'jaw', op='s', k=.02)
    for a in np.linspace(-.7, .7, 6): g.limb([(np.sin(a)*.14, 2.2, .3+np.cos(a)*.13), (np.sin(a)*.13, 2.05, .34+np.cos(a)*.1), (np.sin(a)*.08, 1.86+abs(a)*.08, .38)], [.045, .035, .006], mo, 'jaw', mat=(.95, 0, 0), disp=rough(9, .03), k=.03)
    g.sym = True; g.limb([(.04, 2.52, .42), (.12, 2.55, .4), (.2, 2.5, .3)], [.04, .05, .03], b2, 'head', mat=(.85, 0, 0), disp=bk, k=.03); g.ell((.092, 2.46, .405), (.05, .032, .05), '#d8ff5a', 'head', mat=GL(), k=.004)
    for P, R in (([(.1, 2.6, .2), (.26, 2.86, .14), (.52, 3.0, .08), (.66, 3.3, .1)], [.07, .06, .045, .01]), ([(.28, 2.88, .14), (.3, 3.12, .2), (.24, 3.38, .26)], [.045, .035, .008]), ([(.5, 2.99, .08), (.76, 3.04, .02), (.92, 3.18, .02)], [.04, .03, .006]), ([(.06, 2.64, .18), (.1, 2.92, .1), (.08, 3.2, .04)], [.05, .035, .006])): g.limb(P, R, b2, 'head', mat=(.75, 0, 0), disp=bk, k=.03)
    rng = np.random.RandomState(4); lv = []
    for c, r in (((.62, 3.2, .1), .2), ((.25, 3.3, .24), .17), ((.86, 3.12, .02), .16), ((.09, 3.1, .06), .17), ((.45, 3.02, .1), .15), ((.7, 2.42, -.1), .2)):
        for sx in (1, -1): lv.append([sx*c[0], c[1], c[2], r])
    m = g.build(tris=26000, res=300, edge=.45); m['extra'] = dict(leaves=lv, leafBones=['head']*10+['armU.L', 'armU.R']); return glowcracks(m, 1.7, '#8df02a', 3, .02, lambda P: np.clip(1-np.linalg.norm((P-V(0, 1.9, .2))/V(.75, .75, .7), axis=1), 0, 1)*1.6)

def sahruk():
    """Kum Yılanı: kumtaşı zırhlı dev solucan-yılan. -z boyunca uzanır."""
    n = 14; L = .62; B = [('head', None, (0, 0, 0))]+[(f'seg{i}', 'head' if i == 0 else f'seg{i-1}', (0, 0, -.35-i*L)) for i in range(n)]+[('jawT', 'head', (0, .18, .1)), ('jawL', 'head', (.2, -.12, .1)), ('jawR', 'head', (-.2, -.12, .1))]
    g = Sculpt(B, (4, 7, .8)); g.k = .1; a, b, c = '#c4723c', '#8f4426', '#e8c48a'; lay = lambda P, N: np.clip(np.sin(P[:, 1]*16+fbm(P*2, 3, 2)*4)*.5+.5, 0, 1)
    R = lambda i: .46*np.sin(np.clip(.55+i/n*1.9, 0, 1.75))*(1-(i/n)**4*.8) if i < n else .08
    for i in range(n):
        z0 = -.35-i*L; r0, r1 = max(R(i), .1), max(R(i+1), .07); g.cap((0, 0, z0+.05), (0, 0, z0-L+.05), r0*.86, r1*.86, '#d99a5c', f'seg{i}', mat=(.8, 0, 0), disp=rough(4, .03), k=.12)
        g.torus((0, -.02, z0-L*.38), r0*.72, r0*.33, a, f'seg{i}', R=(90, 0, 0), sy=1.05, mat=(.72, 0, 0), k=.03, disp=cracks(2.2, .05, .1, i), col2=c, cfn=lay)
        s = (1-i/n)*.75+.25
        g.limb([(0, r0*.8, z0-L*.2), (0, r0*1.05+.2*s, z0-L*.5), (0, r0*1.0+.3*s, z0-L*.95)], [.14*s, .09*s, .01], b, f'seg{i}', mat=(.6, 0, 0), k=.04)
        g.sym = True; g.limb([(r0*.75, .05, z0-L*.25), (r0*1.15+.05, .1, z0-L*.5), (r0*1.1+.18*s, .06, z0-L*.98)], [.12*s, .075*s, .01], b, f'seg{i}', mat=(.6, 0, 0), k=.04); g.sym = False
    zt = -.35-n*L; g.crystal((0, 0, zt+.25), (0, .1, zt-.75), .11, '#ffb347', f'seg{n-1}', mat=(.2, 0, .7), k=.02, sides=5)
    g.ell((0, 0, -.1), (.46, .44, .42), a, 'head', mat=(.75, 0, 0), disp=cracks(2.4, .05, .1, 20), col2=c, cfn=lay); g.ell((0, 0, .3), (.27, .27, .5), '#3a120a', 'head', op='s', k=.05, mat=(.5, 0, 0))
    g.ell((0, 0, -.06), (.16, .16, .16), '#ff7a1e', 'head', mat=GL(), k=.03)
    for bn, an in (('jawT', 90), ('jawL', -30), ('jawR', 210)):
        d = V(np.cos(np.radians(an)), np.sin(np.radians(an)), 0); t = V(-d[1], d[0], 0); z = V(0, 0, 1)
        g.limb([d*.34, d*.43+z*.35, d*.33+z*.72, d*.1+z*1.0], [.24, .23, .16, .03], a, bn, mat=(.72, 0, 0), disp=cracks(2.4, .05, .1, 21), col2=c, cfn=lay, k=.05)
        g.limb([d*.5+z*.05, d*.68+z*.3, d*.62+z*.7], [.12, .1, .015], b, bn, mat=(.6, 0, 0), k=.05)
        for k, (zz, s) in enumerate(((.3, 1), (.48, 1), (.65, .85), (.8, .7))):
            for q in (-1, 1): o = d*(.3-.05*k)+z*zz+t*q*(.13-.02*k); g.limb([o+d*.04, o-d*.12*s+z*.02, o-d*.24*s-z*.05], [.045*s, .03*s, .004], '#fff1d0', bn, mat=(.3, 0, 0), k=.012, sub=3)
        for q in (-1, 1): g.ell(d*.5+z*.16+t*q*.14, (.05, .05, .07), '#ffd23f', bn, mat=GL(), k=.006)
    m = g.build(tris=26000, res=430, edge=.5); return glowcracks(m, 2.0, '#ff8a2a', 8, .03, lambda P: np.clip(fbm(P*1.2, 2, 3)*2.5, 0, 1))

def iskaryn():
    """Ayna Ejderi: buz kristali sırtlı ejderha."""
    B = [('root', None, (0, 0, 0)), ('body', 'root', (0, 1.25, 0)), ('chest', 'body', (0, 1.35, .45)), ('neck1', 'chest', (0, 1.55, .85)), ('neck2', 'neck1', (0, 1.9, 1.2)), ('head', 'neck2', (0, 2.25, 1.45)), ('jaw', 'head', (0, 2.17, 1.55)),
         ('tail1', 'body', (0, 1.2, -.55)), ('tail2', 'tail1', (0, 1.05, -1.1)), ('tail3', 'tail2', (0, .9, -1.7)), ('tail4', 'tail3', (0, .85, -2.3))]
    for s, x in (('L', 1), ('R', -1)): B += [(f'wing1.{s}', 'chest', (x*.3, 1.6, .35)), (f'wing2.{s}', f'wing1.{s}', (x*1.15, 2.05, .15)), (f'wing3.{s}', f'wing2.{s}', (x*2.1, 1.95, .0)),
        (f'armU.{s}', 'chest', (x*.36, 1.2, .5)), (f'armF.{s}', f'armU.{s}', (x*.46, .75, .42)), (f'hand.{s}', f'armF.{s}', (x*.46, .15, .6)), (f'legU.{s}', 'body', (x*.36, 1.15, -.35)), (f'legL.{s}', f'legU.{s}', (x*.5, .7, -.15)), (f'foot.{s}', f'legL.{s}', (x*.5, .15, -.4))]
    g = Sculpt(B, (6, 13, 1.1)); g.k = .1; a, b, cy = '#4f9cc9', '#b9e2f5', '#35dcff'; ic = dict(mat=(.32, .05, 0), disp=scales(7, .018), col2=b, cfn=lambda P, N: np.clip(.6-N[:, 1]*.9+fbm(P*3, 2, 1)*.8, 0, 1))
    g.ell((0, 1.25, 0), (.42, .42, .72), a, 'body', **ic); g.ell((0, 1.3, .5), (.42, .46, .46), a, 'chest', **ic)
    g.limb([(0, 1.45, .75), (0, 1.62, 1.0), (0, 1.92, 1.22), (0, 2.22, 1.42)], [.33, .25, .2, .17], a, ['neck1', 'neck1', 'neck2'], **ic)
    g.limb([(0, 1.2, -.5), (0, 1.1, -1.0), (0, .95, -1.6), (0, .86, -2.2), (0, .9, -2.9)], [.34, .24, .16, .1, .02], a, ['tail1', 'tail2', 'tail3', 'tail4'], **ic)
    for i, z in enumerate((-3.0, -2.85, -2.7)): g.crystal((0, .9, z+.25), (0, 1.15+.1*i, z-.15), .07, cy, 'tail4', mat=(.08, 0, .5), k=.01, seed=i); g.crystal((0, .9, z+.25), (0, .62-.05*i, z-.1), .06, cy, 'tail4', mat=(.08, 0, .5), k=.01, seed=i+5)
    # sırt kristalleri
    rng = np.random.RandomState(2); sp = [((0, 2.28, 1.3), 'neck2', .22), ((0, 2.02, 1.12), 'neck2', .3), ((0, 1.86, .86), 'neck1', .38), ((0, 1.72, .55), 'chest', .52), ((0, 1.65, .22), 'body', .6), ((0, 1.62, -.12), 'body', .55), ((0, 1.52, -.45), 'body', .46), ((0, 1.36, -.8), 'tail1', .38), ((0, 1.2, -1.2), 'tail2', .3), ((0, 1.06, -1.6), 'tail3', .24), ((0, .97, -2.0), 'tail3', .18)]
    for i, (p, bn, L) in enumerate(sp):
        for q in (0, 1, -1): g.crystal((p[0]+q*.1, p[1]-.12, p[2]), (q*L*.45, p[1]+L*(1 if q == 0 else .62), p[2]-L*.45), .09*(.5+L) if q == 0 else .06*(.5+L), cy if (i+q) % 3 == 0 else b, bn, mat=(.08, 0, .45 if (i+q) % 3 == 0 else .12), k=.015, seed=i*3+q)
    # kafa
    g.ell((0, 2.3, 1.55), (.19, .17, .24), a, 'head', **ic); g.limb([(0, 2.31, 1.65), (0, 2.28, 1.9), (0, 2.23, 2.12)], [.15, .115, .06], a, 'head', **ic); g.limb([(0, 2.17, 1.58), (0, 2.12, 1.82), (0, 2.13, 2.05)], [.12, .08, .035], a, 'jaw', mat=(.35, 0, 0), k=.02)
    g.sym = True
    g.limb([(.07, 2.42, 1.75), (.15, 2.43, 1.62), (.2, 2.4, 1.45)], [.03, .045, .03], b, 'head', mat=(.2, 0, 0), k=.03); g.ell((.135, 2.345, 1.71), (.035, .03, .05), '#ffe27a', 'head', mat=GL(), k=.004)
    g.limb([(.1, 2.42, 1.45), (.2, 2.62, 1.2), (.24, 2.72, .85), (.18, 2.92, .6)], [.075, .06, .04, .006], b, 'head', mat=(.12, 0, .1), k=.03, disp=facet(6, .03)); g.crystal((.15, 2.28, 1.4), (.42, 2.32, 1.08), .05, cy, 'head', mat=(.1, 0, .5), k=.015); g.crystal((.12, 2.18, 1.42), (.32, 2.05, 1.12), .04, cy, 'head', mat=(.1, 0, .5), k=.015)
    for z, s in ((2.08, 1), (1.98, .8), (1.88, .7), (1.78, .6)): g.limb([(.05+.02*(2.1-z)*3, 2.2, z), (.055+.02*(2.1-z)*3, 2.08+.02*(1-s), z+.01)], [.02*s, .002], '#f4fbff', 'head', mat=(.15, 0, 0), k=.006, sub=2)
    # bacaklar
    leg = [((.33, 1.25, .5), (.47, .98, .4), (.46, .75, .42), 'armU.L'), ((.46, .75, .42), (.47, .45, .52), (.46, .15, .6), 'armF.L'), ((.3, 1.2, -.35), (.5, .95, -.22), (.5, .7, -.15), 'legU.L'), ((.5, .7, -.15), (.52, .42, -.36), (.5, .15, -.4), 'legL.L')]
    for p, q, r, bn in leg: up = bn.startswith(('armU', 'legU')); g.limb([p, q, r], [.21, .19, .13] if up else [.13, .11, .085], a, bn, **ic)
    for bn, x, z in (('hand.L', .46, .62), ('foot.L', .5, -.36)):
        g.ell((x, .1, z+.05), (.13, .08, .16), a, bn, mat=(.3, 0, 0), k=.05)
        for q in (-.09, 0, .09): g.limb([(x+q, .1, z+.14), (x+q*1.3, .09, z+.27), (x+q*1.4, .01, z+.36)], [.045, .035, .004], b, bn, mat=(.12, 0, .1), k=.02, sub=3)
    # kanatlar
    g.limb([(.3, 1.6, .35), (.7, 1.95, .3), (1.15, 2.05, .15)], [.12, .09, .07], a, 'wing1.L', **ic); g.limb([(1.15, 2.05, .15), (1.65, 2.18, .08), (2.1, 1.95, 0)], [.07, .055, .045], a, 'wing2.L', **ic); g.limb([(2.1, 1.95, 0), (2.7, 1.75, -.15), (3.15, 1.35, -.35)], [.045, .03, .006], a, 'wing3.L', **ic)
    g.crystal((1.15, 2.05, .15), (1.2, 2.42, .28), .05, cy, 'wing1.L', mat=(.1, 0, .6), k=.01)
    tips = [((2.1, 1.95, 0), (2.35, 1.35, -.85), 'wing3.L'), ((2.1, 1.95, 0), (1.75, 1.2, -1.15), 'wing2.L'), ((1.15, 2.05, .15), (1.1, 1.2, -1.1), 'wing1.L')]
    for p, q, bn in tips: g.limb([p, tuple((np.array(p)+q)/2+V(0, .12, -.05)), q], [.04, .03, .006], b, bn, mat=(.2, 0, .1), k=.015)
    def tri(P0, P1, P2, bn, sag):
        P0, P1, P2 = [np.array(p, F) for p in (P0, P1, P2)]; nn = np.cross(P1-P0, P2-P0); nn /= np.linalg.norm(nn); c0 = (P0+P1+P2)/3
        def fn(p):
            d = np.abs((p-P0)@nn+sag*np.exp(-np.sum((p-c0)**2, -1)*3))-.011
            for A, C, O in ((P0, P1, P2), (P1, P2, P0), (P2, P0, P1)):
                e = np.cross(C-A, nn); e /= np.linalg.norm(e); e = -e if (O-A)@e > 0 else e; bul = .18 if A is P1 and C is P2 else 0
                mid = (A+C)/2; d = np.maximum(d, (p-A)@e+(bul*.45)*np.exp(-np.sum((p-mid)**2, -1)*4))
            return d.astype(F)
        lo = np.minimum(np.minimum(P0, P1), P2)-.08; hi = np.maximum(np.maximum(P0, P1), P2)+.08
        g.add(fn, lo, hi, '#7fd4f0', bn, mat=(.25, 0, .18), k=.015, col2='#2f7fb0', cfn=noisecol(3, 4))
    tri((2.1, 1.95, 0), (3.15, 1.35, -.35), (2.35, 1.35, -.85), 'wing3.L', .05); tri((2.1, 1.95, 0), (2.35, 1.35, -.85), (1.75, 1.2, -1.15), 'wing3.L', .05); tri((1.6, 2.14, .08), (2.1, 1.95, 0), (1.75, 1.2, -1.15), 'wing2.L', .04); tri((1.15, 2.05, .15), (1.75, 1.2, -1.15), (1.1, 1.2, -1.1), 'wing2.L', .06); tri((1.15, 2.05, .15), (2.1, 1.97, .02), (1.75, 1.2, -1.15), 'wing2.L', .02); tri((1.15, 2.05, .15), (1.1, 1.2, -1.1), (.32, 1.3, -.5), 'wing1.L', .06); tri((.32, 1.55, .3), (1.15, 2.05, .15), (.32, 1.3, -.5), 'wing1.L', .05)
    return g.build(tris=32000, res=420, edge=.55, cav=.45)

def ferrox():
    """Ocak Devi: bazalt levhalar, göğsünde fırın, bir kolu çekiç."""
    B = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 1.15, 0)), ('spine', 'hips', (0, 1.4, 0)), ('chest', 'spine', (0, 1.75, 0)), ('head', 'chest', (0, 2.3, .18)), ('jaw', 'head', (0, 2.22, .28)),
         ('armU.L', 'chest', (.72, 2.12, 0)), ('armF.L', 'armU.L', (1.08, 1.58, .05)), ('hand.L', 'armF.L', (1.2, .95, .15)), ('armU.R', 'chest', (-.72, 2.12, 0)), ('armF.R', 'armU.R', (-1.08, 1.58, .05)), ('hand.R', 'armF.R', (-1.2, .95, .15)),
         ('legU.L', 'hips', (.32, 1.1, 0)), ('legL.L', 'legU.L', (.42, .6, .05)), ('foot.L', 'legL.L', (.44, .12, 0)), ('legU.R', 'hips', (-.32, 1.1, 0)), ('legL.R', 'legU.R', (-.42, .6, .05)), ('foot.R', 'legL.R', (-.44, .12, 0))]
    g = Sculpt(B, (8, 13, .8)); g.k = .035; a, b, la, br = '#3d3836', '#5a4d47', '#ff6a1a', '#c98a3a'; rk = dict(mat=(.8, .1, 0), disp=facet(2.6, .09, 4), col2=b, cfn=noisecol(2.2, 7)); lv = dict(mat=GL(.5), disp=rough(6, .03)); mt = dict(mat=(.35, .95, 0))
    # iç lav gövdesi
    g.ell((0, 1.9, 0), (.45, .38, .3), la, 'chest', **lv); g.ell((0, 1.45, 0), (.26, .32, .22), la, 'spine', **lv); g.ell((0, 1.14, 0), (.32, .2, .24), a, 'hips', **rk)
    g.box((0, 2.02, -.08), (.56, .34, .34), a, 'chest', rd=.12, **rk); g.box((0, 1.98, .3), (.23, .2, .16), '#1a0d08', 'chest', op='s', rd=.05, k=.03); g.ell((0, 1.98, .2), (.19, .17, .08), '#ffb03a', 'chest', mat=GL(.4), disp=rough(9, .04), k=.01)
    for x in (-.13, -.045, .045, .13): g.box((x, 1.98, .315), (.013, .2, .016), br, 'chest', rd=.006, k=.004, **mt)
    g.box((0, 2.2, .3), (.29, .035, .05), br, 'chest', rd=.015, k=.006, **mt); g.box((0, 1.76, .3), (.29, .035, .05), br, 'chest', rd=.015, k=.006, **mt)
    for y, w in ((1.58, .33), (1.42, .29), (1.27, .33)): g.box((0, y, .02), (w, .062, .27), a, 'spine', rd=.04, k=.01, **rk)
    # bacalar
    for x, z, h in ((-.3, -.34, .75), (.3, -.34, .6), (0, -.4, .9)): g.cap((x, 2.2, z), (x*1.15, 2.2+h, z-.12), .11, .085, b, 'chest', mat=(.6, .4, 0), k=.02, disp=rough(5, .02)); g.torus((x*1.15, 2.2+h, z-.12), .085, .025, br, 'chest', k=.01, **mt); g.ell((x*1.15, 2.2+h+.01, z-.12), (.062, .05, .062), la, 'chest', mat=GL(.4), k=.005)
    # örs kafa
    g.box((0, 2.42, .2), (.18, .16, .2), a, 'head', rd=.06, **rk); g.limb([(0, 2.55, .1), (0, 2.6, .35), (0, 2.56, .62)], [.1, .08, .02], b, 'head', mat=(.4, .8, 0), k=.03); g.box((0, 2.57, .0), (.24, .05, .28), b, 'head', rd=.025, mat=(.4, .8, 0), k=.02)
    g.box((0, 2.24, .3), (.15, .06, .15), a, 'jaw', rd=.03, k=.01, **rk); g.box((0, 2.315, .38), (.12, .02, .08), la, 'head', rd=.01, mat=GL(.4), k=.006)
    g.sym = True
    g.box((.085, 2.44, .39), (.05, .022, .03), '#ffd23f', 'head', R=(0, 0, -14), rd=.012, mat=GL(), k=.004); g.limb([(.17, 2.5, .1), (.36, 2.56, .12), (.46, 2.78, .2), (.4, 2.95, .3)], [.075, .07, .045, .006], b, 'head', mat=(.35, .85, 0), k=.02)
    for x in (.04, .1): g.limb([(x, 2.28, .44), (x, 2.37, .455)], [.018, .004], br, 'jaw', k=.004, sub=2, **mt)
    g.ell((.75, 2.1, 0), (.2, .2, .2), la, 'armU.L', **lv); g.box((.82, 2.26, 0), (.29, .2, .3), a, 'armU.L', R=(0, 0, -22), rd=.1, **rk); g.torus((.83, 2.2, 0), .3, .03, br, 'armU.L', R=(0, 0, -22), k=.01, **mt)
    for q in (-.14, 0, .14): g.limb([(.86, 2.42, q), (.95, 2.62, q*1.4), (.94, 2.78, q*1.6)], [.05, .035, .004], b, 'armU.L', mat=(.35, .85, 0), k=.015, sub=4)
    g.limb([(.78, 2.05, 0), (1.08, 1.58, .05)], [.15, .12], la, 'armU.L', **lv); g.box((.96, 1.8, .02), (.17, .16, .17), a, 'armU.L', R=(0, 0, 30), rd=.06, **rk)
    g.ell((1.08, 1.58, .05), (.15, .15, .15), b, 'armF.L', mat=(.4, .8, 0))
    g.limb([(1.08, 1.58, .05), (1.2, .95, .15)], [.13, .13], la, 'armF.L', **lv); g.box((1.15, 1.25, .1), (.24, .25, .24), a, 'armF.L', R=(-8, 0, 10), rd=.09, **rk); g.torus((1.18, 1.03, .13), .21, .035, br, 'armF.L', R=(-8, 0, 10), k=.01, **mt)
    g.limb([(.3, 1.12, 0), (.42, .6, .05)], [.18, .13], la, 'legU.L', **lv); g.box((.37, .9, .03), (.2, .19, .2), a, 'legU.L', R=(0, 0, 10), rd=.08, **rk); g.ell((.42, .6, .1), (.15, .13, .15), b, 'legL.L', mat=(.4, .8, 0))
    g.limb([(.42, .6, .05), (.44, .15, 0)], [.13, .13], la, 'legL.L', **lv); g.box((.44, .34, .02), (.21, .2, .22), a, 'legL.L', rd=.08, **rk); g.box((.45, .09, .1), (.24, .09, .33), a, 'foot.L', rd=.05, **rk); g.torus((.44, .17, .0), .2, .03, br, 'foot.L', k=.01, **mt)
    g.sym = False
    # sol el yumruk, sağ el dev çekiç
    g.box((1.23, .78, .18), (.19, .17, .19), a, 'hand.L', rd=.07, **rk)
    for i in range(3): g.box((1.13+i*.1, .68, .32), (.045, .1, .06), b, 'hand.L', rd=.025, k=.01, mat=(.5, .5, 0))
    g.cap((-1.2, .95, .15), (-1.24, .62, .2), .1, .1, b, 'hand.R', mat=(.4, .8, 0)); g.box((-1.24, .42, .22), (.27, .24, .42), a, 'hand.R', rd=.06, **rk)
    for z in (-.12, .56): g.box((-1.24, .42, z), (.29, .26, .045), br, 'hand.R', rd=.02, k=.008, **mt)
    g.box((-1.24, .42, .66), (.2, .17, .05), la, 'hand.R', rd=.03, mat=GL(.4), k=.01)
    m = g.build(tris=30000, res=330, edge=.5); return glowcracks(m, 2.1, '#ff6a10', 11, .03, lambda P: np.clip(fbm(P*1.5, 2, 9)*3+.2, 0, 1))

def mycella():
    """Spor Ana: ışıyan şapkalı, dokunaçlı bataklık kraliçesi. Havada süzülür."""
    nt = 8; B = [('root', None, (0, 0, 0)), ('body', 'root', (0, 1.6, 0)), ('chest', 'body', (0, 2.0, 0)), ('head', 'chest', (0, 2.45, .05)), ('cap', 'head', (0, 2.75, 0)),
        ('armU.L', 'chest', (.26, 2.2, 0)), ('armF.L', 'armU.L', (.58, 1.9, .1)), ('hand.L', 'armF.L', (.8, 1.55, .3)), ('armU.R', 'chest', (-.26, 2.2, 0)), ('armF.R', 'armU.R', (-.58, 1.9, .1)), ('hand.R', 'armF.R', (-.8, 1.55, .3))]
    for i in range(nt):
        a = i*2*np.pi/nt+.2; d = np.array([np.sin(a), 0, np.cos(a)])
        for j, (r, y) in enumerate(((.3, 1.35), (.5, .9), (.62, .45))): B.append((f't{i}_{j}', 'body' if j == 0 else f't{i}_{j-1}', tuple(d*r+np.array([0, y, 0]))))
    g = Sculpt(B, (12, 5, 1.2)); g.k = .06; fl, dk, cy, wm = '#cfe8d8', '#2f6b66', '#46ffd2', '#ff9d5c'
    skinm = dict(mat=(.35, 0, .06), col2='#8fc9b8', cfn=noisecol(3, 2))
    g.ell((0, 2.05, 0), (.22, .27, .16), fl, 'chest', **skinm); g.ell((0, 1.72, 0), (.15, .25, .13), fl, 'body', **skinm); g.cap((0, 2.2, 0), (0, 2.45, .03), .075, .07, fl, 'chest', **skinm)
    g.sym = True; g.ell((.09, 2.08, .11), (.095, .09, .08), fl, 'chest', **skinm)
    g.limb([(.2, 2.2, 0), (.4, 2.1, .02), (.58, 1.9, .1)], [.085, .06, .05], fl, 'armU.L', **skinm); g.limb([(.58, 1.9, .1), (.7, 1.72, .22), (.8, 1.55, .3)], [.05, .055, .035], dk, 'armF.L', mat=(.4, 0, 0), k=.02)
    for q in ((.98, 1.42, .36), (.95, 1.34, .46), (.86, 1.28, .48), (.76, 1.34, .44)): g.limb([(.8, 1.55, .3), ((.8+q[0])/2+.03, (1.55+q[1])/2+.03, (.3+q[2])/2+.03), q], [.035, .024, .005], dk, 'hand.L', mat=(.35, 0, 0), k=.02)
    g.limb([(.18, 2.24, -.05), (.36, 2.42, -.16), (.5, 2.38, -.3), (.62, 2.1, -.42)], [.07, .06, .045, .006], cy, 'chest', mat=(.3, 0, .55), k=.03)
    g.sym = False
    # elbise: mantar yaprakları
    for r0, r1, y0, y1, c in ((.15, .5, 1.72, 1.12, dk), (.14, .4, 1.8, 1.35, '#3f8f80'), (.13, .3, 1.88, 1.55, '#5fb89c')):
        def fn(p, r0=r0, r1=r1, y0=y0, y1=y1):
            t = np.clip((y0-p[..., 1])/(y0-y1), 0, 1); an = np.arctan2(p[..., 0], p[..., 2]); R = r0+(r1-r0)*t**1.5; rr = np.hypot(p[..., 0], p[..., 2]); hem = y1+np.sin(an*8)*.05
            return np.maximum(np.abs(rr-R*(1+np.sin(an*16)*.035*t))*.7-.014, np.maximum(p[..., 1]-y0, hem-p[..., 1])).astype(F)
        g.add(fn, (-r1-.1, y1-.1, -r1-.1), (r1+.1, y0, r1+.1), c, 'body', mat=(.4, 0, 0), k=.01, col2=cy, cfn=lambda P, N, y1=y1: np.clip(1-(P[:, 1]-y1)*7, 0, 1))
    # kafa
    g.ell((0, 2.52, .05), (.13, .16, .13), fl, 'head', **skinm); g.ell((0, 2.44, .11), (.07, .07, .07), fl, 'head', k=.05, **skinm)
    g.sym = True; g.ell((.055, 2.525, .165), (.042, .024, .03), '#0d2a28', 'head', op='s', k=.012); g.ell((.055, 2.525, .15), (.034, .02, .022), '#ffe08a', 'head', mat=GL(), k=.003); g.ell((.035, 2.6, .165), (.012, .02, .012), cy, 'head', mat=GL(), k=.003); g.sym = False
    g.ell((0, 2.455, .178), (.032, .007, .02), '#4a1f22', 'head', op='s', k=.006); g.crystal((0, 2.6, .165), (0, 2.68, .2), .02, wm, 'head', mat=GL(), k=.003)
    # şapka
    def cut(q): return -q[..., 1]-.06-np.sin(np.arctan2(q[..., 0], q[..., 2])*10)*.03
    g.shell((0, 2.72, 0), (.98, .62, .98), .05, '#e0573a', 'cap', cut=cut, mat=(.32, 0, 0), k=.03, disp=rough(3, .05), col2='#ffb45e', cfn=lambda P, N: np.clip((3.3-P[:, 1])*1.1-.2+fbm(P*2.5, 3, 6)*.7, 0, 1))
    rng = np.random.RandomState(7)
    for i in range(26):
        a, e = rng.uniform(0, 6.28), rng.uniform(.25, 1.4); d = V(np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)); g.ell(V(0, 2.72, 0)+d*V(1.0, .64, 1.0), V(1, .6, 1)*rng.uniform(.035, .11), '#bdfff0', 'cap', mat=(.3, 0, .8), k=.02)
    for i in range(28): a = i*2*np.pi/28; g.limb([(np.sin(a)*.14, 2.72, np.cos(a)*.14), (np.sin(a)*.55, 2.8, np.cos(a)*.55), (np.sin(a)*.93, 2.7, np.cos(a)*.93)], [.018, .028, .014], '#ffd9a8', 'cap', mat=(.5, 0, .25), k=.015, sub=4)
    for i in range(12): a = i*2*np.pi/12+.1; r = .86; L = rng.uniform(.4, .95); g.limb([(np.sin(a)*r, 2.7, np.cos(a)*r), (np.sin(a)*r*1.03, 2.7-L*.5, np.cos(a)*r*1.03), (np.sin(a)*r*.98, 2.7-L, np.cos(a)*r*.98)], [.02, .012, .012], cy, 'cap', mat=(.3, 0, .7), k=.01, sub=4); g.ell((np.sin(a)*r*.98, 2.7-L, np.cos(a)*r*.98), .035, cy, 'cap', mat=GL(), k=.01)
    for i in range(nt):
        a = i*2*np.pi/nt+.2; P = [np.array([np.sin(a)*r, y, np.cos(a)*r]) for r, y in ((.12, 1.6), (.3, 1.35), (.5, .9), (.62, .45), (.5, .05))]; g.limb(P, [.09, .1, .075, .05, .008], dk, ['body', f't{i}_0', f't{i}_1', f't{i}_2'], mat=(.3, 0, 0), k=.04, disp=scales(9, .012), col2=cy, cfn=lambda P, N: np.clip(np.sin(P[:, 1]*26)*2-1.1, 0, 1))
    return g.build(tris=30000, res=330, edge=.4, cav=.5)

def prizmark():
    """Boyut Yargıcı: maskeli yüzü, dönen halkaları ve kopuk elleri olan geometrik varlık."""
    B = [('root', None, (0, 0, 0)), ('core', 'root', (0, 1.8, 0)), ('head', 'core', (0, 2.45, .1)), ('ring1', 'core', (0, 1.8, 0)), ('ring2', 'core', (0, 1.8, 0)), ('halo', 'head', (0, 2.75, -.15)), ('hand.L', 'root', (1.25, 1.7, .4)), ('hand.R', 'root', (-1.25, 1.7, .4)), ('skirt', 'core', (0, 1.4, 0))]
    for i in range(4): B += [(f'wing{i}.L', 'core', (.35, 2.2-i*.18, -.25)), (f'wing{i}.R', 'core', (-.35, 2.2-i*.18, -.25))]
    g = Sculpt(B, (13, 6, 1.3)); g.k = .012; wh, gd, cy, co, dk = '#eef0ea', '#e2a73e', '#39e6e0', '#ff6b57', '#17343c'; W = dict(mat=(.22, .1, 0)); GD = dict(mat=(.24, 1, 0))
    g.crystal((0, 1.55, 0), (0, 2.25, 0), .3, cy, 'core', mat=GL(.05), sharp=.4, sides=8); g.crystal((0, 1.9, 0), (0, 1.05, 0), .3, cy, 'core', mat=GL(.05), sharp=.6, sides=8)
    # gövde kabuğu
    for a in range(6):
        an = a*np.pi/3+.52; d = V(np.sin(an), 0, np.cos(an)); g.box(d*.36+V(0, 1.86, 0), (.13, .32, .035), wh, 'core', R=(-8, np.degrees(an), 0), rd=.012, **W); g.box(d*.4+V(0, 1.86, 0), (.02, .3, .02), gd, 'core', R=(-8, np.degrees(an), 0), rd=.006, **GD); g.box(d*.33+V(0, 1.38, 0), (.095, .2, .03), dk, 'skirt', R=(14, np.degrees(an), 0), rd=.012, mat=(.25, .7, 0)); g.crystal(d*.42+V(0, 1.2, 0), d*.55+V(0, .62, 0), .075, gd if a % 2 else wh, 'skirt', seed=a, **(GD if a % 2 else W))
    g.box((0, 2.2, 0), (.36, .05, .26), gd, 'core', rd=.03, **GD); g.cap((0, 2.2, 0), (0, 2.4, .05), .07, .06, dk, 'core', mat=(.25, .7, 0))
    # maske
    g.ell((0, 2.52, .1), (.17, .25, .15), wh, 'head', **W); g.crystal((0, 2.42, .12), (0, 2.12, .2), .1, wh, 'head', sides=5, **W); g.limb([(0, 2.62, .245), (0, 2.5, .28), (0, 2.44, .255)], [.018, .022, .014], wh, 'head', k=.02, **W); g.limb([(0, 2.8, .1), (0, 2.65, .24), (0, 2.6, .26)], [.02, .018, .006], gd, 'head', **GD)
    g.crystal((0, 2.645, .22), (0, 2.72, .28), .035, co, 'head', mat=GL())
    g.sym = True
    g.limb([(.035, 2.55, .235), (.085, 2.565, .22), (.14, 2.6, .17)], [.012, .022, .006], '#0b1c20', 'head', op='s', k=.01); g.limb([(.045, 2.553, .222), (.085, 2.565, .207), (.125, 2.588, .175)], [.008, .013, .004], cy, 'head', mat=GL(), k=.002); g.limb([(.09, 2.52, .23), (.1, 2.42, .2), (.08, 2.32, .19)], [.006, .008, .002], gd, 'head', k=.002, **GD)
    for i, (x, y, L) in enumerate(((.13, 2.72, .45), (.17, 2.62, .36), (.08, 2.78, .6))): g.crystal((x, y-.05, .02), (x*2.6, y+L, -.12), .045, gd if i != 1 else wh, 'head', seed=i, sides=4, **(GD if i != 1 else W))
    # kanat kırıkları
    for i in range(4):
        L = (1.75, 1.6, 1.3, .95)[i]; an = np.radians((52, 26, 0, -28)[i]); d = V(np.cos(an), np.sin(an), -.25); d = d/np.linalg.norm(d); o = V(.35, 2.2-i*.18, -.25); up = V(-np.sin(an), np.cos(an), 0)
        g.box(o+d*L*.55, (L*.42, .1-.012*i, .02), wh, f'wing{i}.L', R=(0, 14, np.degrees(an)), rd=.008, **W); g.crystal(o+d*L*.85, o+d*L*1.3, .1, cy, f'wing{i}.L', sides=4, seed=i, mat=GL(.1)); g.box(o+d*L*.5+up*.1, (L*.4, .018, .03), gd, f'wing{i}.L', R=(0, 14, np.degrees(an)), rd=.006, **GD); g.crystal(o+d*.3, o-d*.05, .06, gd, f'wing{i}.L', **GD)
    # eller
    g.ell((1.25, 1.7, .4), (.13, .17, .07), wh, 'hand.L', k=.02, **W); g.torus((1.25, 1.88, .39), .1, .025, gd, 'hand.L', **GD); g.crystal((1.25, 1.72, .46), (1.25, 1.72, .52), .05, co, 'hand.L', mat=GL())
    for x, L in ((-.1, .26), (-.035, .32), (.035, .31), (.1, .25)): g.limb([(1.25+x, 1.6, .41), (1.25+x*1.2, 1.6-L*.5, .46), (1.25+x*1.15, 1.6-L, .47)], [.034, .029, .005], wh, 'hand.L', k=.012, **W)
    g.limb([(1.13, 1.72, .42), (1.0, 1.66, .5), (.97, 1.54, .54)], [.036, .03, .006], wh, 'hand.L', k=.012, **W); g.sym = False
    # halkalar
    def ringn(p, d): return d-np.where(np.sin(np.arctan2(p[..., 0], p[..., 2]+.0)*12) > .6, .02, 0)
    g.torus((0, 1.8, 0), .95, .035, gd, 'ring1', R=(18, 0, 12), sy=1.8, disp=None, **GD); g.torus((0, 1.8, 0), 1.2, .028, wh, 'ring2', R=(78, 0, 18), sy=1.8, **W)
    M1, M2 = rot(18, 0, 12), rot(78, 0, 18)
    for i in range(8): a = i*np.pi/4; p = M1@V(np.sin(a)*.95, 0, np.cos(a)*.95)+V(0, 1.8, 0); q = M1@V(np.sin(a)*1.12, 0, np.cos(a)*1.12)+V(0, 1.8, 0); g.crystal(p, q, .045, cy if i % 2 else co, 'ring1', mat=GL(), sides=4); p = M2@V(np.sin(a)*1.2, 0, np.cos(a)*1.2)+V(0, 1.8, 0); g.box(p, (.06, .06, .06), gd, 'ring2', R=(45, i*45, 45), rd=.008, **GD)
    g.torus((0, 2.75, -.15), .42, .018, gd, 'halo', R=(80, 0, 0), sy=1.6, **GD)
    for i in range(12): a = i*np.pi/6; d = V(np.sin(a), np.cos(a), -.05); g.crystal(V(0, 2.75, -.15)+d*.42, V(0, 2.75, -.15)+d*(.66 if i % 3 == 0 else .54), .028, gd if i % 3 else cy, 'halo', sides=4, mat=GL() if i % 3 == 0 else (.24, 1, 0))
    return g.build(tris=30000, res=380, edge=.35, cav=.35)

def kharzul():
    """Dünya Yutan: hiçlik gözü, üç ağız, obsidyen kırıkları ve dokunaçlar."""
    nt = 6; B = [('core', None, (0, 0, 0)), ('eye', 'core', (0, .1, .55)), ('lidT', 'core', (0, .1, .1)), ('lidB', 'core', (0, .1, .1)), ('jaw', 'core', (0, -.55, .2))]
    dirs = []
    for i in range(nt):
        a = i*2*np.pi/nt+np.pi/6; d = np.array([np.sin(a), -.15+.35*np.cos(a), -.25]); d /= np.linalg.norm(d); d = np.array([np.sin(a), np.cos(a)*.9, -.35]); d /= np.linalg.norm(d); dirs.append(d)
        for j in range(5): B.append((f't{i}_{j}', 'core' if j == 0 else f't{i}_{j-1}', tuple(d*(.75+j*.52)+np.array([0, 0, .06*j*j]))))
    g = Sculpt(B, (8, 13, .9)); g.k = .08; ob, ob2, em, cy = '#16191d', '#2c343a', '#ff5a1f', '#35ffe0'; rk = dict(mat=(.28, .35, 0), disp=facet(2.3, .14, 3), col2=ob2, cfn=noisecol(2.5, 4))
    g.ell((0, 0, -.15), (.85, .82, .78), ob, 'core', **rk); g.ell((0, .1, .62), (.5, .42, .5), '#050607', 'core', op='s', k=.08, mat=(.3, 0, 0))
    g.ell((0, .1, .36), (.36, .36, .34), '#ffd9a0', 'eye', mat=(.08, 0, .8), k=.004, cfn=None)
    g.shell((0, .1, .32), (.45, .43, .43), .04, ob2, 'lidT', cut=lambda q: np.maximum(.12-q[..., 1]+np.abs(q[..., 0])*.25, -q[..., 2]-.1), mat=(.3, .3, 0), k=.02, disp=facet(5, .05)); g.shell((0, .1, .32), (.45, .43, .43), .04, ob2, 'lidB', cut=lambda q: np.maximum(q[..., 1]+.14+np.abs(q[..., 0])*.2, -q[..., 2]-.1), mat=(.3, .3, 0), k=.02, disp=facet(5, .05))
    # alt ağız
    g.ell((0, -.52, .5), (.42, .16, .4), '#1a0603', 'core', op='s', k=.06, mat=(.5, 0, 0)); g.limb([(-.42, -.6, .25), (-.3, -.78, .55), (0, -.86, .7), (.3, -.78, .55), (.42, -.6, .25)], [.12, .13, .13, .13, .12], ob, 'jaw', k=.05, **{k: v for k, v in rk.items()}); g.ell((0, -.55, .3), (.26, .1, .2), em, 'core', mat=GL(), k=.02)
    for x in np.linspace(-.34, .34, 8): z = .72-abs(x)*.75; g.limb([(x, -.74, z), (x*.95, -.58, z+.04), (x*.88, -.46, z)], [.045, .03, .004], '#e8ddc8', 'jaw', mat=(.3, 0, 0), k=.012, sub=3); g.limb([(x*.96, -.34, z+.02), (x*.95, -.48, z+.05), (x*.9, -.6, z+.02)], [.045, .03, .004], '#e8ddc8', 'core', mat=(.3, 0, 0), k=.012, sub=3)
    # obsidyen taç ve sırt kırıkları
    rng = np.random.RandomState(9)
    for i in range(34):
        a, e = rng.uniform(0, 6.28), rng.uniform(-1.2, 1.5); d = V(np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e))
        if d[2] > .35 and d[1] < .75: continue
        L = rng.uniform(.25, .75)*(1.35 if d[1] > .3 else 1); g.crystal(d*V(.7, .68, .62)+V(0, 0, -.15), d*(V(.8, .78, .75)+L)+V(0, L*.2, -.15), .07+L*.12, [ob, ob2, cy][0 if i % 5 else 2], 'core', sides=5, seed=i, k=.02, mat=(.12, .3, 0 if i % 5 else .7))
    for i, d in enumerate(dirs):
        P = [d*(.55+j*.52)+np.array([0, 0, .06*j*j]) for j in range(6)]; P.append(P[-1]+d*.35+np.array([0, 0, .25])); R = [.22, .2, .17, .135, .1, .065, .01]
        g.limb(P, R, ob, ['core']+[f't{i}_{j}' for j in range(5)], k=.06, mat=(.35, .25, 0), disp=facet(3, .09, i), col2=ob2, cfn=noisecol(3, i))
        for j in range(1, 6):
            for s in (-1, 1): t = np.cross(d, [0, 0, 1]); t /= np.linalg.norm(t); o = P[j]; g.crystal(o, o+t*s*(R[j]*2.4)+d*.12, R[j]*.42, ob2, f't{i}_{min(j-1, 4)}', sides=4, k=.02, mat=(.2, .4, 0), seed=j)
            g.ell(P[j]+np.array([0, 0, R[j]*.95]), R[j]*.36, em if i % 2 else cy, f't{i}_{min(j-1, 4)}', mat=GL(), k=.01)
    m = g.build(tris=34000, res=380, edge=.6); P = m['pos']; e = (P-V(0, .1, .36))/V(.36, .36, .34); on = (np.abs(np.linalg.norm(e, axis=1)-1) < .06) & (m['mat'][:, 2] > .5) & (P[:, 2] > .4)
    r = np.hypot(e[:, 0], e[:, 1]); an = np.arctan2(e[:, 1], e[:, 0]); iris = hexc('#ff6a1f')*(0.7+.5*np.sin(an*18+r*20))[:, None]; m['col'][on] = np.where((r < .2)[:, None], V(.01, .01, .01), np.where((r < .62)[:, None], np.clip(iris, 0, 1), hexc('#ffe3b0')))[on]; m['mat'][on & (r < .2), 2] = 0
    return glowcracks(m, 2.0, '#ff4a10', 5, .022, lambda P: np.clip(fbm(P*1.7, 2, 3)*3+.3, 0, 1)*(np.linalg.norm(P-V(0, .1, .36), axis=1) > .5))

MODELS = dict(verdanor=(verdanor,), sahruk=(sahruk,), iskaryn=(iskaryn,), ferrox=(ferrox,), mycella=(mycella,), prizmark=(prizmark,), kharzul=(kharzul,))
