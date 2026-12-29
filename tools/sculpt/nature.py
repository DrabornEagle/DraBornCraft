"""Ağaçlar, kayalar, madenler, bitkiler. 'extra.leaves': yaprak kümeleri [x,y,z,yarıçap]."""
from sdf import *
from bosses import noisecol, topmoss, GL, veins, glowcracks
R0 = [('root', None, (0, 0, 0))]
def tree(kind, lod=0):
    g = Sculpt(R0, (11, 5, .8)); rng = np.random.RandomState(dict(mese=3, hus=5, cam=7, akasya=9, yanik=11, sogut=13, kristal=15, olu=17, mantar=19, kaktus=21, mercan=23)[kind]); lv = []; g.k = .12; bk = bark(4, .05); up = V(0, 1, 0)
    def trunk(P, R, c, c2=None, moss=.6, **kw): g.limb(P, R, c, 'root', mat=(.9, 0, 0), disp=None if lod else bk, col2=c2, cfn=topmoss(2, 1, moss) if c2 else None, **kw)
    def roots(r, c, n=5, L=.7):
        if lod: return
        for i in range(n): a = i*6.28/n+rng.uniform(-.3, .3); trunk([(np.sin(a)*r*.4, .35, np.cos(a)*r*.4), (np.sin(a)*(r+L*.35), .1, np.cos(a)*(r+L*.35)), (np.sin(a)*(r+L), -.12, np.cos(a)*(r+L))], [r*.6, r*.38, .03], c, k=.12)
    if kind == 'mese':
        c, m = '#6b4a34', '#6f9438'; P = [(0, -.2, 0), (.08, 1.3, .05), (-.05, 2.6, 0), (.1, 3.6, .1)]; trunk(P, [.42, .3, .24, .16], c, m); roots(.4, c)
        for a, y, L, up_ in ((.3, 2.2, 1.9, 1.3), (2.2, 2.5, 1.8, 1.5), (4.0, 2.3, 1.9, 1.2), (5.3, 2.9, 1.5, 1.7), (1.3, 3.1, 1.3, 1.8)):
            d = V(np.sin(a), 0, np.cos(a)); e = d*L+V(0, y+up_, 0); trunk([(0, y, 0), tuple(d*L*.5+V(0, y+up_*.35, 0)), tuple(e)], [.17, .11, .05], c, m, k=.08); lv.append([*e, 1.15]); lv.append([*(e+V(rng.uniform(-.6, .6), .55, rng.uniform(-.6, .6))), .95]); lv.append([*(d*L*.62+V(0, y+up_*.85, 0)), .85])
        lv += [[0, 4.9, .1, 1.3], [.5, 5.3, -.4, .9], [-.6, 5.0, .5, .95]]; leafc = ['#5c9a2e', '#8fc244', '#3f7a2a']
    elif kind == 'hus':
        c = '#e6e0d2'; P = [(0, -.2, 0), (.12, 1.6, 0), (.0, 3.4, .1), (.1, 5.4, 0)]; g.limb(P, [.2, .16, .12, .05], c, 'root', mat=(.7, 0, 0), col2='#3a3430', cfn=lambda P, N: (np.sin(P[:, 1]*9+fbm(P*5, 2, 1)*5) > .72)*.9); 
        for i in range(9): a = i*2.4; y = 2.2+i*.38; L = 1.1-.07*i; d = V(np.sin(a), 0, np.cos(a)); e = d*L+V(0, y+.55, 0); trunk([(0, y, 0), tuple(d*L*.5+V(0, y+.35, 0)), tuple(e)], [.06, .045, .02], '#cfc6b4', k=.04); lv.append([*e, .72]); lv.append([*(d*L*.45+V(0, y+.75, 0)), .6])
        lv += [[.1, 5.7, 0, .7]]; leafc = ['#e8a02c', '#f5c84a', '#d9732a']
    elif kind == 'cam':
        c = '#5a4030'; trunk([(0, -.2, 0), (0, 2.5, 0), (.05, 6.4, 0)], [.3, .2, .04], c); roots(.28, c, 4, .45)
        for i in range(7):
            y = 1.35+i*.78; r = 1.75-i*.215; n = 9-i//2
            def fn(p, y=y, r=r, n=n, i=i):
                an = np.arctan2(p[..., 0], p[..., 2])+i*.7; rr = np.hypot(p[..., 0], p[..., 2]); q = rr/r; s = 1+.16*np.cos(an*n); top = y+.95*np.clip(1-q, 0, 1)**1.15; bot = y-.28*q*q+.25*(1-q)
                return np.maximum(np.maximum(p[..., 1]-top, bot-p[..., 1]), rr-r*s).astype(F)*.5
            g.add(fn, (-r*1.2, y-.35, -r*1.2), (r*1.2, y+1, r*1.2), '#2f6a4a', 'root', mat=(.9, 0, 0), k=.05, disp=None if lod else rough(5, .08), col2='#f4fbff', cfn=lambda P, N, y=y: np.clip((N[:, 1]-.25)*2.2+fbm(P*3, 2, 1), 0, 1))
        leafc = None
    elif kind == 'akasya':
        c = '#7a4e34'; trunk([(0, -.2, 0), (.3, 1.2, 0), (.1, 2.2, .1)], [.27, .2, .17], c); roots(.25, c, 4, .5)
        for a, L, h in ((.5, 1.9, 1.6), (2.4, 2.1, 1.4), (4.4, 1.8, 1.8)): d = V(np.sin(a), 0, np.cos(a)); e = V(.1, 2.2, .1)+d*L+V(0, h, 0); trunk([(.1, 2.1, .1), tuple(V(.1, 2.2, .1)+d*L*.45+V(0, h*.65, 0)), tuple(e)], [.14, .1, .05], c, k=.08); [lv.append([*(e+V(np.sin(b)*.75, .05, np.cos(b)*.75)), .72]) for b in (0, 2.1, 4.2)]
        leafc = ['#a8a23a', '#c9b84a', '#7f8a30']
    elif kind == 'yanik':
        c = '#2a2321'; trunk([(0, -.2, 0), (.15, 1.4, .1), (-.1, 2.8, 0), (.25, 4.1, .1)], [.32, .24, .17, .03], c); roots(.3, c)
        for a, y, L in ((.6, 1.9, 1.2), (2.8, 2.4, 1.1), (4.6, 2.0, 1.3), (1.7, 3.0, .8)): d = V(np.sin(a), 0, np.cos(a)); trunk([(0, y, 0), tuple(d*L*.5+V(0, y+.35, 0)), tuple(d*L+V(0, y+.4, 0)), tuple(d*L*1.15+V(0, y+.95, 0))], [.12, .08, .05, .008], c, k=.06)
        leafc = None
    elif kind == 'sogut':
        c = '#4d5a44'; trunk([(0, -.2, 0), (.25, 1.3, .1), (.1, 2.6, -.1), (.4, 3.5, 0)], [.42, .32, .26, .14], c, '#4fae8a', .4); roots(.45, c, 7, 1.0)
        for i, (a, L) in enumerate(((.2, 1.7), (1.5, 1.9), (2.8, 1.6), (4.1, 1.9), (5.4, 1.7))): d = V(np.sin(a), 0, np.cos(a)); e = d*L+V(.2, 3.6, 0); trunk([(.15, 2.7, 0), tuple(d*L*.5+V(.2, 3.7, 0)), tuple(e)], [.16, .1, .05], c, k=.08); [lv.append([*(e+V(rng.uniform(-.35, .35), -.55*k+.15, rng.uniform(-.35, .35))), .78-.1*k]) for k in range(4)]
        lv += [[.3, 4.2, 0, 1.0]]; leafc = ['#2f8f78', '#58c9a0', '#1f5f5c']
    elif kind == 'olu':
        c = '#1b2024'; trunk([(0, -.2, 0), (.3, 1.1, 0), (-.2, 2.1, .2), (.3, 3.4, -.1), (-.1, 4.4, .1)], [.36, .25, .2, .12, .01], c); roots(.35, c, 6, .9)
        for a, y, L in ((.4, 1.6, 1.0), (2.4, 2.3, 1.2), (4.6, 2.8, .9)): d = V(np.sin(a), 0, np.cos(a)); trunk([(0, y, 0), tuple(d*L*.6+V(0, y-.1, 0)), tuple(d*L+V(0, y+.6, 0))], [.13, .08, .008], c, k=.06)
        leafc = None
    elif kind == 'mantar':
        c = '#d9cfae'; g.limb([(0, -.2, 0), (.2, 1.5, .1), (.05, 3.4, 0)], [.42, .27, .24], c, 'root', mat=(.65, 0, 0), disp=None if lod else rough(4, .05), col2='#8fb8a4', cfn=noisecol(2, 1)); g.torus((.1, 2.7, .02), .3, .05, '#f1e6c8', 'root', sy=.6, mat=(.6, 0, 0))
        g.shell((.05, 3.35, 0), (1.9, 1.05, 1.9), .09, '#d9503a', 'root', cut=lambda q: -q[..., 1]-.05-np.sin(np.arctan2(q[..., 0], q[..., 2])*9)*.05, mat=(.4, 0, 0), k=.03, col2='#ff9a4a', cfn=lambda P, N: np.clip(1.6-(P[:, 1]-3.0)*1.3+fbm(P*1.5, 2, 3)*.8, 0, 1), disp=None if lod else rough(2, .07))
        for i in range(16): a, e = rng.uniform(0, 6.28), rng.uniform(.25, 1.4); g.ell(V(.05, 3.35, 0)+V(np.sin(a)*np.cos(e)*1.95, np.sin(e)*1.1, np.cos(a)*np.cos(e)*1.95), V(1, .6, 1)*rng.uniform(.08, .2), '#fff0c8', 'root', mat=(.4, 0, .45), k=.04)
        if not lod:
            for i in range(26): a = i*6.283/26; g.limb([(.05+np.sin(a)*.25, 3.3, np.cos(a)*.25), (.05+np.sin(a)*1.78, 3.32, np.cos(a)*1.78)], [.03, .03], '#8fffe0', 'root', mat=(.5, 0, .4), k=.02, sub=2)
        leafc = None
    elif kind == 'kaktus':
        rib = lambda p, d: d+np.sin(np.arctan2(p[..., 0], p[..., 2])*12)*.02; c = '#4f8a4a'; g.limb([(0, -.2, 0), (0, 1.6, 0), (0, 3.2, 0)], [.34, .36, .27], c, 'root', mat=(.7, 0, 0), disp=rib, col2='#a8c46a', cfn=noisecol(3, 1))
        for s, y, h in ((1, 1.2, 1.4), (-1, 1.7, 1.1)): g.limb([(0, y, 0), (s*.6, y+.08, 0), (s*.78, y+.45, 0), (s*.78, y+h, 0)], [.2, .2, .22, .18], c, 'root', mat=(.7, 0, 0), k=.1, col2='#a8c46a', cfn=noisecol(3, 1), disp=None if lod else rough(9, .02)); g.ell((s*.78, y+h+.16, 0), .11, '#ff7a5a', 'root', mat=(.5, 0, .2), k=.02, disp=None if lod else rough(14, .06))
        g.ell((0, 3.46, 0), .15, '#ffb03a', 'root', mat=(.5, 0, .2), k=.02, disp=None if lod else rough(12, .08)); leafc = None
    elif kind == 'kristal':
        for i in range(9): a = i*2.4; r = .0 if i == 0 else .35+.09*i; L = 3.6 if i == 0 else rng.uniform(1.0, 2.3); t = 0 if i == 0 else .35; g.crystal((np.sin(a)*r*.6, -.2, np.cos(a)*r*.6), (np.sin(a)*(r*.6+L*t), L, np.cos(a)*(r*.6+L*t)), .16+L*.075, ['#4fe0d0', '#f0c95a', '#e9f6f2'][i % 3], 'root', mat=(.08, 0, .3), k=.02, seed=i, sides=6)
        leafc = None
    elif kind == 'mercan':
        c = '#ff8a5c'
        for i in range(6): a = i*1.05; d = V(np.sin(a), 0, np.cos(a)); trunk([(0, -.1, 0), tuple(d*.4+V(0, .8, 0)), tuple(d*.7+V(0, 1.5+.2*(i % 3), 0))], [.16, .12, .07], c if i % 2 else '#ffb87a', k=.06)
        leafc = None
    m = g.build(tris=(420 if leafc is None else 220) if lod else (2600 if kind not in ('cam', 'mantar') else 3400), res=70 if lod else 190, edge=.35)
    m['extra'] = dict(leaves=[[round(float(q), 3) for q in l] for l in lv], leaf=leafc); return m
def rock(k):
    g = Sculpt(R0, (3, 5, .8)); g.k = .05; rng = np.random.RandomState(40+k); c, c2 = '#8f8b82', '#5f5c56'
    if k == 0: g.ell((0, .35, 0), (.95, .75, .8), c, 'root', disp=facet(1.7, .3, 1), col2=c2, cfn=noisecol(2, 1)); g.ell((.7, .1, .3), (.5, .4, .45), c, 'root', disp=facet(2, .25, 2), col2=c2, cfn=noisecol(2, 1))
    if k == 1: g.box((0, .9, 0), (.55, 1.3, .5), c, 'root', R=(4, 20, 7), rd=.1, taper=.35, disp=facet(1.5, .28, 3), col2=c2, cfn=noisecol(2, 1)); g.ell((.5, .1, .2), (.6, .5, .55), c, 'root', disp=facet(2, .25, 2), col2=c2, cfn=noisecol(2, 1))
    if k == 2: g.ell((0, .1, 0), (.5, .3, .42), c, 'root', disp=facet(3, .12, 4), col2=c2, cfn=noisecol(3, 1)); g.ell((-.55, .06, .3), (.26, .18, .24), c, 'root', disp=facet(4, .1, 5), k=.01)
    if k == 3:
        for i in range(5): g.box((0, .25+i*.5, 0), (1.15-.08*i+rng.uniform(-.12, .12), .27, .95-.07*i+rng.uniform(-.1, .1)), c, 'root', R=(0, rng.uniform(-14, 14), 0), rd=.1, disp=facet(1.6, .16, i), col2=c2, cfn=noisecol(2, i), k=.04)
    return g.build(tris=[700, 900, 320, 1100][k], res=110, edge=.6)
def ore(k):
    g = Sculpt(R0, (3, 13, 1.0)); g.k = .03; c = ['#7f7b74', '#6b6a68', '#756a5e', '#7d8890', '#4f5a5c', '#3a3230'][k]; n = ['#1d1c1e', '#d9793a', '#c9b7a4', '#8ff0ff', '#4dffd8', '#ff7a1e'][k]; mt = [(.35, .1, 0), (.3, .95, .05), (.35, .85, 0), (.08, 0, .55), (.06, 0, .8), (.2, 0, 1)][k]
    g.ell((0, .4, 0), (.72, .62, .66), c, 'root', disp=facet(2, .26, 6+k), mat=(.9, 0, 0), col2='#504c48', cfn=noisecol(2.5, 3)); rng = np.random.RandomState(k)
    for i in range(13 if k < 3 else 10):
        a, e = rng.uniform(0, 6.28), rng.uniform(.05, 1.4); d = V(np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)); p = V(0, .4, 0)+d*V(.66, .56, .6)
        if k < 3: g.ell(p, rng.uniform(.09, .19), n, 'root', mat=mt, disp=facet(8, .09, i), k=.01)
        else: g.crystal(p-d*.1, p+d*rng.uniform(.22, .5), rng.uniform(.06, .12), n, 'root', mat=mt, k=.01, seed=i)
    return g.build(tris=1300, res=130, edge=.5)
def bush(k):
    g = Sculpt(R0, (11, 5, 1.2)); g.k = .03; rng = np.random.RandomState(k); lv = []
    if k == 0:
        for i in range(6): a = i*1.05; d = V(np.sin(a), 0, np.cos(a)); g.limb([(0, 0, 0), tuple(d*.25+V(0, .35, 0)), tuple(d*.45+V(0, .6, 0))], [.035, .025, .01], '#6b4a34', 'root', mat=(.9, 0, 0)); lv.append([*(d*.36+V(0, .5, 0)), .38])
        lv.append([0, .72, 0, .42])
        for i in range(15): a, e = rng.uniform(0, 6.28), rng.uniform(.0, 1.3); g.ell(V(0, .5, 0)+V(np.sin(a)*np.cos(e)*.66, np.sin(e)*.55, np.cos(a)*np.cos(e)*.66), .055, '#e8402f', 'root', mat=(.2, 0, .12), k=.002)
        lc = ['#4f8a34', '#79b048', '#37682a']
    else:
        for i in range(16): a = i*2.4; L = rng.uniform(.5, .95); d = V(np.sin(a), 0, np.cos(a)); g.limb([tuple(d*.05), tuple(d*.16+V(0, L*.6, 0)), tuple(d*(.3+L*.15)+V(0, L, 0))], [.02, .017, .003], '#a8c25a', 'root', mat=(.8, 0, 0), k=.01, col2='#e8d88a', cfn=lambda P, N: np.clip(P[:, 1]*1.4-.3, 0, 1), sub=3)
        lc = None
    m = g.build(tris=900, res=110, edge=.3); m['extra'] = dict(leaves=[[round(float(q), 3) for q in l] for l in lv], leaf=lc); return m
def flower(k):
    g = Sculpt(R0, (12, 5, 2)); g.k = .01; c = ['#ff8a5c', '#ffd23f', '#7fe6ff', '#ff5a4a'][k]
    g.limb([(0, 0, 0), (.02, .2, 0), (0, .38, .02)], [.012, .01, .009], '#5f9a3a', 'root', mat=(.7, 0, 0))
    for i in range(6): a = i*np.pi/3; g.ell((np.sin(a)*.065, .39, .02+np.cos(a)*.065), (.045, .014, .045), c, 'root', mat=(.5, 0, .15), k=.012)
    g.ell((0, .405, .02), .03, '#ffe9a8', 'root', mat=(.5, 0, .4), k=.004); g.ell((.07, .1, 0), (.07, .01, .025), '#6fae44', 'root', R=(0, 20, 25), mat=(.7, 0, 0)); return g.build(tris=260, res=70, edge=.2)
TR = ('mese', 'hus', 'cam', 'akasya', 'yanik', 'sogut', 'kristal', 'olu', 'mantar', 'kaktus', 'mercan')
MODELS = {f't_{k}': (tree, k) for k in TR}; MODELS.update({f't_{k}_l': (tree, k, 1) for k in TR}); MODELS.update({f'rock{i}': (rock, i) for i in range(4)}); MODELS.update({f'ore{i}': (ore, i) for i in range(6)}); MODELS.update(bush0=(bush, 0), bush1=(bush, 1)); MODELS.update({f'flower{i}': (flower, i) for i in range(4)})
