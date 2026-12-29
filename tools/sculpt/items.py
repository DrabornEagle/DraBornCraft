"""Eller, çanta ve üretim için eşyalar. Tutma noktası (0,0,0), alet +y yönünde uzanır."""
from sdf import *
from bosses import noisecol, GL
from nature import R0, bark
T = [dict(h='#7d7a74', e='#a8a49a', g='#7a5238', m=(.8, 0, 0), d=facet(9, .02)), dict(h='#9aa7b0', e='#dfe8ee', g='#5a3a26', m=(.3, .9, 0), d=None), dict(h='#6fc4e8', e='#dff6ff', g='#3d5a70', m=(.12, .1, .18), d=facet(8, .012)), dict(h='#f0c35a', e='#4dffd8', g='#17343c', m=(.22, .85, 0), d=None)]
def S_(): g = Sculpt(R0, (12, 13, 4)); g.k = .008; return g
def handle(g, y0, y1, r, t, c=None):
    c = c or T[t]['g']; g.limb([(0, y0, 0), (.006, (y0+y1)/2, 0), (0, y1, 0)], [r*1.15, r, r*1.05], c, 'root', mat=(.8, 0, 0), disp=rough(30, .004))
    for y in np.linspace(-.05, .07, 6): g.torus((0, y, 0), r*1.02, .006, '#2f2018', 'root', R=(8, 0, 0), mat=(.85, 0, 0), k=.002)
    g.ell((0, y0, 0), r*1.6, T[t]['e'] if t else '#8c6a42', 'root', mat=T[t]['m'], k=.006)
def edge_glow(g, t, P, r=.012):
    if t == 3: g.limb(P, [r]*len(P), '#4dffd8', 'root', mat=GL(), k=.003)
def axe(t):
    g = S_(); q = T[t]; handle(g, -.14, .62, .021, t); 
    def blade(p):
        x, y, z = p[..., 2], p[..., 1]-.5, p[..., 0]; w = .05+np.clip(x, 0, .3)*(.42 if t < 2 else .62)+np.clip(x-.12, 0, 1)**2*2.5; th = np.clip(.034-x*.105, .0025, .05)
        d = np.maximum(np.abs(y+x*.12)-w, np.abs(z)-th); arc = np.hypot(x-.06, y*.72)-.19; return np.maximum(np.maximum(d, arc), -x-.05).astype(F)*.8
    g.add(blade, (-.06, .2, -.06), (.06, .85, .29), q['h'], 'root', mat=q['m'], disp=q['d'], col2=q['e'], cfn=lambda P, N: np.clip((np.hypot(P[:, 2]-.06, (P[:, 1]-.5)*.72)-.15)*30, 0, 1)); g.box((0, .5, -.03), (.036, .05, .05), q['h'], 'root', rd=.012, mat=q['m'], disp=q['d'])
    if t == 0: [g.torus((0, y, .0), .042, .009, '#c9b48a', 'root', R=(12*s, 0, 0), mat=(.95, 0, 0), k=.002) for y, s in ((.46, 1), (.5, -1), (.54, 1))]
    if t: g.limb([(0, .55, -.06), (0, .56, -.12), (0, .6, -.18)], [.026, .018, .003], q['e'], 'root', mat=q['m'])
    if t >= 2: g.crystal((0, .62, 0), (0, .76, 0), .026, q['e'], 'root', mat=GL() if t == 3 else (.1, 0, .4))
    edge_glow(g, t, [(0, .68, .2), (0, .5, .245), (0, .3, .2)], .009); return g.build(tris=1700, res=150, edge=.6)
def pick(t):
    g = S_(); q = T[t]; handle(g, -.14, .62, .021, t); g.limb([(0, .44, .34), (0, .56, .2), (0, .6, 0), (0, .56, -.2), (0, .44, -.34)], [.004, .028, .04, .028, .004], q['h'], 'root', mat=q['m'], disp=q['d']); g.box((0, .59, 0), (.036, .046, .06), q['e'] if t else q['h'], 'root', rd=.012, mat=q['m'], disp=q['d'])
    if t == 0: [g.torus((0, .585+y, 0), .045, .009, '#c9b48a', 'root', R=(40*s, 0, 0), mat=(.95, 0, 0), k=.002) for y, s in ((0, 1), (0, -1))]
    if t >= 2: [g.crystal((0, .57, z*.5), (0, .72, z), .022, q['e'], 'root', mat=GL() if t == 3 else (.1, 0, .4), seed=i) for i, z in enumerate((-.12, 0, .12))]
    edge_glow(g, t, [(0, .47, .31), (0, .57, .2)]); edge_glow(g, t, [(0, .47, -.31), (0, .57, -.2)]); return g.build(tris=1500, res=150, edge=.6)
def sword(t):
    g = S_(); q = T[t]; handle(g, -.15, .1, .02, t); L = (.72, .88, .95, 1.05)[t]; w = (.05, .05, .058, .055)[t]
    def blade(p):
        y = p[..., 1]-.12; z = np.abs(p[..., 2]); x = np.abs(p[..., 0]); u = np.clip(y/L, 0, 1); ww = w*(1-.25*u)*(1+(.18*np.sin(u*9) if t == 2 else 0)+(.25*np.exp(-((u-.8)/.12)**2) if t == 3 else 0)); tip = (1-np.clip((u-.8)/.2, 0, 1)**1.6); ww = ww*tip+.0005
        d = np.maximum(z-ww, x-.013*np.clip(1-z/np.maximum(ww, 1e-4), .06, 1)*1.4); d = np.maximum(d, np.maximum(-y, y-L))
        if t: d = np.maximum(d, .0065-np.hypot(x-.018, z)*(u < .72)*1.0) if False else d
        return d.astype(F)*.8
    g.add(blade, (-.03, .1, -.09), (.03, .14+L, .09), q['h'], 'root', mat=q['m'], disp=q['d'], col2=q['e'], cfn=lambda P, N: np.clip((np.abs(P[:, 2])-.02)*60, 0, 1), k=.002)
    g.limb([(0, .145, -.13), (0, .11, -.06), (0, .105, 0), (0, .11, .06), (0, .145, .13)] if t else [(0, .11, -.09), (0, .11, .09)], [.012, .02, .026, .02, .012] if t else [.02, .02], '#d9a441' if t else '#6b4a34', 'root', mat=(.3, 1, 0) if t else (.85, 0, 0)); g.ell((0, -.17, 0), .03, q['e'], 'root', mat=GL() if t == 3 else q['m'])
    if t: g.crystal((.012, .1, 0), (.04, .1, 0), .018, ('', '#ff7a3a', '#7fe6ff', '#4dffd8')[t], 'root', mat=GL())
    if t == 2: [g.crystal((0, .2+i*.12, 0), (.05*(-1)**i, .3+i*.12, 0), .012, '#dff6ff', 'root', mat=(.1, 0, .4), seed=i) for i in range(4)]
    if t == 3: g.limb([(.0, .16, 0), (.0, .9, 0)], [.0155, .009], '#4dffd8', 'root', mat=GL(), k=.001)
    return g.build(tris=1700, res=190, edge=.6)
def bow():
    g = S_(); g.limb([(0, .62, -.16), (0, .45, .0), (0, .2, .06), (0, 0, .03), (0, -.2, .06), (0, -.45, 0), (0, -.62, -.16)], [.008, .018, .024, .02, .024, .018, .008], '#7a5238', 'root', mat=(.6, 0, 0), disp=rough(20, .004)); g.cap((0, .61, -.155), (0, -.61, -.155), .0035, .0035, '#f1e6c8', 'root', mat=(.8, 0, 0), k=.001)
    for y in (-.32, .32): g.torus((0, y, .045), .024, .008, '#d9a441', 'root', mat=(.3, 1, 0), k=.002)
    for y in np.linspace(-.06, .06, 6): g.torus((0, y, .031), .022, .006, '#2f2018', 'root', k=.002)
    g.crystal((0, .62, -.16), (0, .7, -.2), .014, '#59f0d0', 'root', mat=GL()); g.crystal((0, -.62, -.16), (0, -.7, -.2), .014, '#59f0d0', 'root', mat=GL()); return g.build(tris=1500, res=180, edge=.5)
def staff():
    g = S_(); g.limb([(0, -.6, 0), (.012, 0, 0), (-.01, .5, 0), (0, .72, 0)], [.018, .022, .021, .026], '#4a3428', 'root', mat=(.7, 0, 0), disp=bark(18, .008))
    for a in (0, 2.1, 4.2): g.limb([(0, .7, 0), (np.sin(a)*.09, .8, np.cos(a)*.09), (np.sin(a)*.1, .93, np.cos(a)*.1), (np.sin(a)*.03, 1.05, np.cos(a)*.03)], [.02, .018, .014, .003], '#d9a441', 'root', mat=(.3, 1, 0))
    g.crystal((0, .76, 0), (0, 1.0, 0), .05, '#4dffd8', 'root', mat=GL(.05), sides=6, sharp=.4); g.torus((0, .88, 0), .14, .007, '#f0c35a', 'root', R=(20, 0, 15), mat=(.3, 1, 0)); return g.build(tris=1700, res=180, edge=.5)
def hammer():
    g = S_(); handle(g, -.14, .5, .02, 1); g.box((0, .5, 0), (.05, .06, .13), '#8d98a2', 'root', rd=.014, mat=(.35, .9, 0)); g.box((0, .5, .12), (.058, .068, .025), '#d9a441', 'root', rd=.01, mat=(.3, 1, 0)); g.crystal((0, .5, -.1), (0, .5, -.24), .04, '#8d98a2', 'root', mat=(.35, .9, 0), sides=4); return g.build(tris=900, res=110, edge=.6)
def torch():
    g = S_(); g.limb([(0, -.2, 0), (0, .3, 0)], [.018, .026], '#6b4a34', 'root', mat=(.85, 0, 0), disp=rough(20, .006)); g.ell((0, .35, 0), (.045, .06, .045), '#c9b48a', 'root', mat=(.95, 0, 0), disp=rough(25, .012)); g.torus((0, .3, 0), .036, .01, '#8d98a2', 'root', mat=(.35, .9, 0)); g.ell((0, .39, 0), (.035, .04, .035), '#ffb04a', 'root', mat=GL(), disp=rough(20, .015)); return g.build(tris=700, res=110)
def rod():
    g = S_(); g.limb([(0, -.2, 0), (0, .5, .0), (0, 1.2, .1), (0, 1.75, .35)], [.018, .014, .009, .004], '#a8763f', 'root', mat=(.55, 0, 0)); g.torus((.02, .08, .02), .035, .014, '#d9a441', 'root', R=(0, 0, 90), mat=(.3, 1, 0)); return g.build(tris=500, res=170)
def mat_item(k):
    g = Sculpt(R0, (12, 13, 3)); g.k = .02; q = lambda *a, **k: k
    if k == 'odun': [g.cap((-.26, y, z), (.26, y+.01, z+.015), .085, .08, '#7a5238', 'root', mat=(.9, 0, 0), disp=bark(12, .02), col2='#d9b27a', k=.006, cfn=lambda P, N: (np.abs(P[:, 0]) > .3)*1.0) for y, z in ((0, -.09), (0, .09), (.145, 0))]
    if k == 'tas': g.ell((0, .1, 0), (.24, .18, .2), '#8f8b82', 'root', disp=facet(5, .08, 1)); g.ell((.2, .03, .12), (.12, .09, .1), '#7f7b72', 'root', disp=facet(7, .05, 2))
    if k == 'lif': [g.limb([(np.sin(i)*.03, -.2, np.cos(i)*.03), (np.sin(i)*.03, .05, np.cos(i)*.03), (np.sin(i)*.12, .3, np.cos(i)*.12)], [.02, .02, .004], '#c2c95a' if i % 2 else '#9db048', 'root', mat=(.8, 0, 0), k=.01) for i in range(12)]; g.torus((0, .02, 0), .055, .02, '#8c6a42', 'root')
    if k == 'recine': g.ell((0, .1, 0), (.13, .16, .13), '#ff9a2e', 'root', mat=(.06, 0, .45)); g.limb([(0, .2, 0), (.02, .3, 0), (.0, .36, 0)], [.08, .04, .004], '#ffb84a', 'root', mat=(.06, 0, .45))
    if k == 'komur': [g.ell(p, r, '#1f1e22', 'root', mat=(.4, .1, 0), disp=facet(8, .07, i), k=.005) for i, (p, r) in enumerate((((0, .1, 0), .15), ((.17, .05, .08), .1), ((-.14, .05, .1), .09)))]
    if k.startswith('kulce') : c, m = dict(kulceB=('#d9793a', (.28, .95, 0)), kulceD=('#b9c4cc', (.3, .9, 0)), kulceP=('#4dffd8', (.12, .3, .5)))[k]; [g.box(p, (.2, .05, .085), c, 'root', R=(0, r, 0), rd=.018, taper=.0, mat=m, k=.003) for p, r in (((0, .05, -.1), 4), ((0, .05, .1), -5), ((0, .152, 0), 14))]
    if k.startswith('cevher'): c, m = dict(cevherB=('#d9793a', (.3, .95, .05)), cevherD=('#c9b7a4', (.35, .85, 0)))[k]; g.ell((0, .1, 0), (.2, .16, .18), '#6b6660', 'root', disp=facet(5, .08, 1)); [g.ell((np.sin(i*2)*.15, .08+i*.025, np.cos(i*2)*.13), .06, c, 'root', mat=m, disp=facet(12, .03, i), k=.004) for i in range(6)]
    if k.startswith('kristal'): c = dict(kristalB='#7fe6ff', kristalP='#4dffd8', kristalK='#ff7a2e')[k]; [g.crystal((np.sin(i*2.1)*.04, 0, np.cos(i*2.1)*.04), (np.sin(i*2.1)*.17*(i > 0), .42-.07*i, np.cos(i*2.1)*.17*(i > 0)), .06, c, 'root', mat=(.06, 0, .55), seed=i, k=.004) for i in range(5)]
    if k == 'meyve': [g.ell(p, .085, '#e8402f', 'root', mat=(.18, 0, .08), k=.004) for p in ((-.08, .08, 0), (.08, .09, .03), (0, .1, -.1), (.0, .2, 0))]; g.ell((.02, .3, 0), (.1, .012, .04), '#5c9a2e', 'root', R=(0, 30, 20), mat=(.6, 0, 0))
    if k in ('et', 'etP'): c = '#c2473d' if k == 'et' else '#8f4f28'; g.ell((0, .1, 0), (.2, .13, .15), c, 'root', mat=(.35, 0, 0), disp=rough(7, .03), col2='#f1d9c4' if k == 'et' else '#5a2f18', cfn=noisecol(7, 2)); g.cap((.12, .12, 0), (.36, .16, 0), .032, .028, '#f1e6c8', 'root', mat=(.5, 0, 0)); g.ell((.38, .19, 0), .04, '#f1e6c8', 'root'); g.ell((.38, .13, 0), .04, '#f1e6c8', 'root')
    if k == 'mantarY': g.cap((0, 0, 0), (0, .16, 0), .05, .04, '#f1e6c8', 'root'); g.ell((0, .2, 0), (.17, .1, .17), '#2fae9a', 'root', mat=(.35, 0, .3)); g.ell((0, .09, 0), (.2, .07, .2), '#ffffff', 'root', op='s', k=.02)
    if k == 'post': g.box((0, .04, 0), (.24, .03, .18), '#b9793f', 'root', rd=.025, mat=(.95, 0, 0), disp=rough(9, .05)); g.cap((-.2, .1, -.08), (.2, .1, -.08), .06, .06, '#9a6233', 'root', mat=(.95, 0, 0), disp=rough(14, .02))
    if k == 'kemik': g.cap((-.18, .06, 0), (.18, .06, 0), .04, .04, '#e8ddc8', 'root'); [g.ell((s*.2, .06+q*.035, 0), .05, '#e8ddc8', 'root') for s in (-1, 1) for q in (-1, 1)]
    if k == 'oz': g.crystal((0, .16, 0), (0, .4, 0), .1, '#ff6b57', 'root', mat=GL(.05)); g.crystal((0, .2, 0), (0, -.04, 0), .1, '#ff6b57', 'root', mat=GL(.05)); g.torus((0, .18, 0), .19, .012, '#f0c35a', 'root', R=(20, 0, 20), mat=(.3, 1, 0)); g.torus((0, .18, 0), .23, .008, '#f0c35a', 'root', R=(-50, 0, 10), mat=(.3, 1, 0))
    if k == 'tohum': [g.ell((np.sin(i*2.4)*.05*np.sqrt(i), .03+.012*(i % 3), np.cos(i*2.4)*.05*np.sqrt(i)), (.03, .022, .042), '#c9a45a' if i % 2 else '#a8763f', 'root', R=(0, i*50, 0), k=.003) for i in range(14)]
    if k == 'bugday': [g.limb([(np.sin(i)*.02, -.1, np.cos(i)*.02), (np.sin(i)*.05, .2, np.cos(i)*.05), (np.sin(i)*.12, .42, np.cos(i)*.12)], [.008, .008, .03], '#e8b84a', 'root', k=.008, disp=rough(30, .01)) for i in range(9)]; g.torus((0, .06, 0), .045, .016, '#8c6a42', 'root')
    if k == 'ekmek': g.ell((0, .1, 0), (.26, .12, .15), '#c98a45', 'root', mat=(.6, 0, 0), disp=rough(6, .02), col2='#f1cf94', cfn=lambda P, N: (np.sin(P[:, 0]*32) > .75)*(N[:, 1] > .4)*1.0)
    if k in ('iksirC', 'iksirD', 'iksirS'): c = dict(iksirC='#ff4a3c', iksirD='#4dffd8', iksirS='#ffd23f')[k]; g.ell((0, .12, 0), (.13, .13, .13), c, 'root', mat=(.05, 0, .55)); g.cap((0, .24, 0), (0, .32, 0), .045, .04, '#cfe8e4', 'root', mat=(.1, 0, 0)); g.torus((0, .3, 0), .045, .014, '#d9a441', 'root', mat=(.3, 1, 0)); g.cap((0, .34, 0), (0, .38, 0), .036, .04, '#8c6a42', 'root', k=.004)
    if k == 'su': g.ell((0, .14, 0), (.13, .15, .09), '#8c5a34', 'root', mat=(.7, 0, 0), disp=rough(8, .015)); g.cap((0, .27, 0), (0, .34, 0), .035, .03, '#d9a441', 'root', mat=(.3, 1, 0)); g.limb([(-.1, .24, 0), (-.16, .36, 0), (0, .46, 0), (.16, .36, 0), (.1, .24, 0)], [.012]*5, '#5a3a26', 'root')
    if k == 'ok': g.cap((0, -.3, 0), (0, .28, 0), .01, .01, '#a8763f', 'root'); g.crystal((0, .24, 0), (0, .4, 0), .03, '#9aa7b0', 'root', mat=(.3, .9, 0), sides=4); [g.box((np.sin(a)*.03, -.24, np.cos(a)*.03), (.004, .07, .03), '#e85a3a', 'root', R=(0, np.degrees(a), 0), rd=.003, k=.002) for a in (0, 2.09, 4.19)]
    if k == 'anahtar': g.crystal((0, .1, 0), (0, .42, 0), .1, '#4dffd8', 'root', mat=GL(.05), sides=3); g.crystal((0, .16, 0), (0, -.1, 0), .1, '#ff6b57', 'root', mat=GL(.05), sides=3); [g.box((np.sin(a)*.17, .15, np.cos(a)*.17), (.02, .16, .02), '#f0c35a', 'root', R=(0, np.degrees(a), 12), rd=.005, mat=(.3, 1, 0)) for a in (0, 2.09, 4.19)]
    if k == 'kanat': [g.limb([(0, .05, 0), (s*.22, .28+.05*i, -.02), (s*(.42-.07*i), .12-.13*i, -.04)], [.035, .03, .004], '#7fe6d8' if i % 2 else '#f0c35a', 'root', mat=(.25, .2, .25), k=.01) for s in (-1, 1) for i in range(4)]; g.crystal((0, -.05, .02), (0, .2, .02), .05, '#4dffd8', 'root', mat=GL())
    if k == 'yumurta': g.ell((0, .2, 0), (.16, .21, .16), '#2c4a4a', 'root', mat=(.3, .2, 0), disp=scales(9, .02)); [g.crystal((np.sin(i*1.05)*.12, .06, np.cos(i*1.05)*.12), (np.sin(i*1.05)*.2, .16, np.cos(i*1.05)*.2), .03, '#f0c35a', 'root', mat=(.3, 1, 0), seed=i) for i in range(6)]
    m = g.build(tris=900, res=100, edge=.4); return m
MK = ('odun', 'tas', 'lif', 'recine', 'komur', 'kulceB', 'kulceD', 'kulceP', 'cevherB', 'cevherD', 'kristalB', 'kristalP', 'kristalK', 'meyve', 'et', 'etP', 'mantarY', 'post', 'kemik', 'oz', 'tohum', 'bugday', 'ekmek', 'iksirC', 'iksirD', 'iksirS', 'su', 'ok', 'anahtar', 'kanat', 'yumurta')
MODELS = {}
for t in range(4): MODELS[f'axe{t}'] = (axe, t); MODELS[f'pick{t}'] = (pick, t); MODELS[f'sword{t}'] = (sword, t)
MODELS.update(bow=(bow,), staff=(staff,), hammer=(hammer,), torch=(torch,), rod=(rod,)); MODELS.update({f'i_{k}': (mat_item, k) for k in MK})
