"""Yapı parçaları (3 m ızgara) ve dünya yapıları. Ahşap ve taş seçenekli."""
from sdf import *
from bosses import noisecol, topmoss, GL, glowcracks
from nature import R0, bark
WD, WD2, ST, ST2, IR, GO = '#9a6a42', '#6b4630', '#9c978c', '#6f6b63', '#7f8a92', '#d9a441'
def G(d=(12, 3, 1.4)): g = Sculpt(R0, d); g.k = .012; return g
def plank(g, c, h, rng, axis='x', **k): g.box(c, h, WD, 'root', R=(rng.uniform(-.6, .6), rng.uniform(-.6, .6), rng.uniform(-.6, .6)), rd=.022, mat=(.85, 0, 0), disp=rough(5, .012, 2, int(rng.randint(99))), col2=WD2, cfn=lambda P, N, s=int(rng.randint(99)): np.clip(fbm(P*(V(1, 7, 7) if axis == 'x' else V(7, 1, 7) if axis == 'y' else V(7, 7, 1)), 3, s)*1.6+.4, 0, 1), k=.006, **k)
def block(g, c, h, rng): t = rng.uniform(.8, 1.1); g.box(c, h, hexc(ST)*t, 'root', rd=.05, mat=(.92, 0, 0), disp=rough(4, .035, 3, int(rng.randint(99))), col2=ST2, cfn=noisecol(3, int(rng.randint(99))), k=.012)
def bricks(g, x0, x1, y0, y1, z, d, rng, hole=None):
    y = y0; r = 0
    while y < y1-.05:
        h = min(rng.uniform(.34, .44), y1-y); h = y1-y if y1-y-h < .2 else h; x = x0
        while x < x1-.05:
            w = rng.uniform(.5, .85); w = x1-x if x1-x-w < .3 else w; c = (x+w/2, y+h/2)
            if not (hole and hole[0] < c[0] < hole[1] and hole[2] < c[1] < hole[3]):
                block(g, (c[0], c[1], z), (w/2, h/2, d*rng.uniform(.9, 1.08)), rng)
            x += w
        y += h; r += 1
def piece(k, s):
    g = G((12 if not s else 3, 3, 1.2)); rng = np.random.RandomState(hash(k) % 997 if False else sum(map(ord, k))+s); W = 1.5; H = 3.0
    if k == 'temel':
        if s: [block(g, (x, -.18, z), (.36, .24, .36), rng) for x in np.linspace(-1.12, 1.12, 4) for z in np.linspace(-1.12, 1.12, 4)]
        else: [plank(g, (0, 0, z), (1.49, .07, .18), rng) for z in np.linspace(-1.31, 1.31, 8)]; [plank(g, (x, -.2, 0), (.1, .13, 1.45), rng, 'z') for x in (-1.3, 0, 1.3)]; [g.cap((x, -.9, z), (x, 0, z), .13, .12, WD2, 'root', disp=bark(6, .03)) for x in (-1.3, 1.3) for z in (-1.3, 1.3)]
    if k in ('duvar', 'kapi', 'pencere'):
        hole = dict(duvar=None, kapi=(-.62, .62, -.1, 2.25), pencere=(-.62, .62, 1.0, 2.1))[k]
        if s: bricks(g, -1.5, 1.5, 0, H, 0, .16, rng, hole)
        else:
            for x in np.linspace(-1.31, 1.31, 8):
                if hole and abs(x) < .6:
                    if hole[2] > .5: plank(g, (x, hole[2]/2, 0), (.18, hole[2]/2, .06), rng, 'y')
                    plank(g, (x, (hole[3]+H)/2, 0), (.18, (H-hole[3])/2, .06), rng, 'y')
                else: plank(g, (x, H/2, 0), (.18, H/2, .06), rng, 'y')
            for x in (-1.42, 1.42): g.box((x, H/2, 0), (.1, H/2, .12), WD2, 'root', rd=.03, mat=(.85, 0, 0), disp=rough(5, .015))
            for y in (.12, 2.88): g.box((0, y, 0), (1.45, .1, .12), WD2, 'root', rd=.03, mat=(.85, 0, 0), disp=rough(5, .015))
            if not hole: g.box((0, 1.5, .09), (1.72, .075, .04), WD2, 'root', R=(0, 0, 44), rd=.02, mat=(.85, 0, 0))
        if hole: fr = (GO, (.35, 1, 0)) if s else (WD2, (.8, 0, 0)); [g.box((x, (hole[2]+hole[3])/2, 0), (.06, (hole[3]-hole[2])/2+.05, .2), fr[0], 'root', rd=.02, mat=fr[1]) for x in (hole[0], hole[1])]; g.box((0, hole[3], 0), (.72, .07, .21), fr[0], 'root', rd=.02, mat=fr[1]); 
        if k == 'pencere': g.box((0, 1.0, 0), (.74, .06, .24), WD2, 'root', rd=.02); g.box((0, 1.55, 0), (.03, .52, .03), WD2, 'root', rd=.01); g.box((0, 1.55, 0), (.58, .03, .03), WD2, 'root', rd=.01); g.box((0, 1.55, 0), (.58, .5, .012), '#ffcf7a', 'root', rd=.004, mat=(.1, 0, .5), k=.002)
    if k == 'cati':
        M = rot(-45, 0, 0)
        for i in range(6):
            for j in range(6): t = (i+.5)/6; w = .26; g.box((-1.25+j*.5+rng.uniform(-.02, .02), t*3-.02, 1.5-t*3), (w, .045, .36), ('#a8452f', '#2f6b66')[s], 'root', R=(45-7, 0, rng.uniform(-1.5, 1.5)), rd=.03, mat=(.7, 0, 0), disp=rough(6, .02, 2, i*7+j), k=.004, col2=('#7a2f22', '#1d4a4a')[s], cfn=noisecol(4, i+j))
        for x in (-1.3, 1.3): g.box((x, 1.42, 0), (.07, .08, 2.1), WD2, 'root', R=(45, 0, 0), rd=.02)
        g.cap((-1.5, 3.02, -1.5), (1.5, 3.02, -1.5), .09, .09, WD2 if not s else GO, 'root', mat=(.8, 0, 0) if not s else (.3, 1, 0))
    if k == 'merdiven':
        for i in range(8): (block if s else plank)(g, (0, .19+i*.375-.09, 1.31-i*.375), (1.4, .09 if not s else .19, .2), rng)
        if not s: [g.box((x, 1.42, 0), (.06, .15, 2.1), WD2, 'root', R=(45, 0, 0), rd=.03) for x in (-1.3, 1.3)]
    if k == 'cit': [g.limb([(x, -.3, 0), (x+rng.uniform(-.03, .03), .7, 0), (x, 1.35, 0)], [.1, .09, .015], WD, 'root', mat=(.9, 0, 0), disp=bark(7, .03)) for x in np.linspace(-1.32, 1.32, 9)]; [g.box((0, y, .08), (1.48, .06, .04), WD2, 'root', rd=.02) for y in (.4, .95)]
    return g.build(tris=1500 if k != 'cati' else 1900, res=150, edge=.45)
def st(k):
    g = G(); rng = np.random.RandomState(sum(map(ord, k)))
    if k == 'tezgah':
        [plank(g, (0, .92, z), (.85, .05, .14), rng) for z in (-.27, 0, .27)]; [g.box((x, .45, z), (.065, .46, .065), WD2, 'root', rd=.02, disp=rough(6, .01)) for x in (-.72, .72) for z in (-.3, .3)]; plank(g, (0, .28, 0), (.72, .035, .28), rng); g.box((-.5, 1.03, .1), (.1, .06, .1), IR, 'root', rd=.02, mat=(.35, .9, 0)); g.cap((-.5, 1.1, .1), (-.5, 1.1, -.18), .02, .02, IR, 'root', mat=(.35, .9, 0)); g.box((.35, .99, 0), (.22, .012, .13), IR, 'root', R=(0, 24, 0), rd=.004, mat=(.3, .9, 0)); g.box((.2, 1.0, -.1), (.07, .025, .04), WD2, 'root', R=(0, 24, 0), rd=.01); g.cap((.45, .42, 0), (.45, .42, .18), .07, .07, WD, 'root'); g.cap((.3, .4, -.05), (.3, .4, .2), .08, .08, WD, 'root')
    if k == 'firin':
        g.box((0, .62, 0), (.62, .62, .55), ST, 'root', rd=.12, taper=.22, mat=(.92, 0, 0), disp=facet(3.2, .1, 1), col2=ST2, cfn=noisecol(3, 1)); g.ell((0, .48, .5), (.3, .3, .35), '#1a1210', 'root', op='s', k=.04); g.ell((0, .34, .32), (.22, .12, .16), '#ff8a2a', 'root', mat=GL(), disp=rough(12, .05)); g.cap((0, 1.1, -.1), (0, 1.95, -.1), .24, .17, ST2, 'root', mat=(.92, 0, 0), disp=facet(4, .07, 2)); g.torus((0, 1.93, -.1), .17, .04, IR, 'root', mat=(.35, .9, 0)); [g.limb([(np.cos(a)*.33, .48+np.sin(a)*.33, .54), (np.cos(a+.35)*.33, .48+np.sin(a+.35)*.33, .54)], [.05, .05], GO, 'root', mat=(.35, 1, 0), sub=2) for a in np.linspace(-.1, 2.9, 8)]
    if k == 'ors': g.cap((0, 0, 0), (0, .45, 0), .34, .3, WD2, 'root', disp=bark(6, .04)); g.box((0, .55, 0), (.2, .06, .15), IR, 'root', rd=.03, mat=(.4, .9, 0)); g.box((0, .68, 0), (.13, .1, .1), IR, 'root', rd=.03, mat=(.4, .9, 0)); g.box((0, .82, 0), (.34, .075, .16), IR, 'root', rd=.02, mat=(.35, .92, 0)); g.crystal((.25, .82, 0), (.68, .86, 0), .1, IR, 'root', sides=8, mat=(.35, .92, 0)); g.torus((0, .32, 0), .325, .03, GO, 'root', mat=(.35, 1, 0))
    if k == 'simya': 
        [plank(g, (0, .85, z), (.75, .045, .16), rng) for z in (-.16, .16)]; [g.limb([(x, 0, z), (x*.92, .45, z*.9), (x, .84, z)], [.07, .04, .06], WD2, 'root') for x in (-.6, .6) for z in (-.24, .24)]
        for x, z, r, c in ((-.42, .02, .13, '#4dffd8'), (.02, -.08, .16, '#ff6b57'), (.42, .06, .11, '#ffd23f')): g.ell((x, .9+r, z), r, c, 'root', mat=(.06, 0, .6), k=.004); g.cap((x, .9+r*2, z), (x, .95+r*2.6, z), r*.33, r*.28, '#cfe8e4', 'root', mat=(.08, 0, 0)); g.torus((x, .96+r*2.6, z), r*.33, .014, GO, 'root', mat=(.3, 1, 0))
        g.limb([(-.42, 1.32, .02), (-.2, 1.5, 0), (.02, 1.42, -.08)], [.018]*3, GO, 'root', mat=(.3, 1, 0))
    if k == 'prizmatez': g.box((0, .22, 0), (.6, .22, .6), ST2, 'root', rd=.05, mat=(.8, 0, 0), disp=facet(3, .05, 1)); g.box((0, .5, 0), (.48, .08, .48), GO, 'root', rd=.03, mat=(.3, 1, 0)); g.crystal((0, .75, 0), (0, 1.75, 0), .24, '#4dffd8', 'root', mat=GL(.05)); g.crystal((0, .95, 0), (0, .6, 0), .24, '#4dffd8', 'root', mat=GL(.05)); g.torus((0, 1.15, 0), .5, .03, GO, 'root', R=(18, 0, 14), mat=(.3, 1, 0)); g.torus((0, 1.15, 0), .62, .022, '#eef0ea', 'root', R=(-40, 0, 30), mat=(.25, .2, 0)); [g.crystal((np.sin(a)*.48, .5, np.cos(a)*.48), (np.sin(a)*.55, .95, np.cos(a)*.55), .06, '#ff6b57', 'root', mat=GL(), seed=int(a*9)) for a in (0, 1.57, 3.14, 4.71)]
    if k == 'ates': [g.ell((np.sin(a)*.5, .06, np.cos(a)*.5), (.15, .12, .13), ST, 'root', disp=facet(6, .06, i)) for i, a in enumerate(np.linspace(0, 6.28, 10)[:-1])]; [g.cap((np.sin(a)*.4, .05, np.cos(a)*.4), (-np.sin(a)*.08, .34, -np.cos(a)*.08), .065, .05, '#3a2a20', 'root', disp=bark(9, .03)) for a in (0, 1.25, 2.5, 3.77, 5.0)]; g.ell((0, .1, 0), (.26, .1, .26), '#ff7a1e', 'root', mat=GL(), disp=rough(9, .06))
    if k == 'sandik': g.box((0, .27, 0), (.5, .26, .33), WD, 'root', rd=.03, disp=rough(5, .012), col2=WD2, cfn=lambda P, N: (np.sin(P[:, 1]*38) > .8)*1.0); g.add(lambda p: np.maximum(np.hypot(p[..., 1]-.5, p[..., 2])-.335, np.maximum(np.abs(p[..., 0])-.5, .5-p[..., 1])).astype(F), (-.5, .5, -.34), (.5, .86, .34), WD, 'root', col2=WD2, cfn=lambda P, N: (np.sin(np.arctan2(P[:, 1]-.5, P[:, 2])*14) > .8)*1.0, disp=rough(5, .012)); [g.add(lambda p, x=x: np.maximum(np.maximum(np.maximum(np.hypot(np.maximum(p[..., 1]-.5, 0), p[..., 2])-.36, np.abs(p[..., 0]-x)-.045), -p[..., 1]), -(np.hypot(np.maximum(p[..., 1]-.5, 0), p[..., 2])-.3)).astype(F), (x-.05, 0, -.36), (x+.05, .87, .36), IR, 'root', mat=(.35, .9, 0)) for x in (-.4, .4)]; g.box((0, .5, .35), (.09, .1, .03), GO, 'root', rd=.02, mat=(.3, 1, 0)); g.crystal((0, .5, .37), (0, .5, .42), .035, '#4dffd8', 'root', mat=GL())
    if k == 'yatak': g.box((0, .22, 0), (.55, .1, 1.05), WD2, 'root', rd=.04); g.box((0, .38, .02), (.5, .1, .98), '#efe6d4', 'root', rd=.08, mat=(.95, 0, 0), disp=rough(5, .02)); g.box((0, .44, .3), (.53, .08, .7), '#c8462f', 'root', rd=.07, mat=(.95, 0, 0), disp=rough(4, .04)); g.ell((0, .52, -.72), (.36, .1, .2), '#f7f0e2', 'root', mat=(.95, 0, 0)); [g.cap((x, 0, z), (x, .62 if z < 0 else .45, z), .06, .05, WD2, 'root') for x in (-.5, .5) for z in (-1, 1)]; g.box((0, .55, -1.0), (.5, .25, .04), WD, 'root', rd=.03)
    if k == 'tarla': g.box((0, .06, 0), (.98, .1, .98), '#5a3d28', 'root', rd=.03, mat=(1, 0, 0), disp=lambda p, d: d+np.sin(p[..., 0]*14)*.035+fbm(p*6, 3, 1)*.03); [g.box(c, h, WD2, 'root', rd=.02) for c, h in (((0, .08, 1), (1.05, .1, .05)), ((0, .08, -1), (1.05, .1, .05)), ((1, .08, 0), (.05, .1, 1.05)), ((-1, .08, 0), (.05, .1, 1.05)))]
    if k == 'mesale': g.limb([(0, 0, 0), (0, .9, 0), (0, 1.7, 0)], [.05, .04, .05], WD2, 'root', disp=bark(9, .02)); g.shell((0, 1.8, 0), (.15, .15, .15), .02, IR, 'root', mat=(.35, .9, 0), cut=lambda q: q[..., 1]-.02); g.ell((0, 1.82, 0), (.11, .1, .11), '#ffa03a', 'root', mat=GL(), disp=rough(14, .04))
    if k == 'kapikanat': [plank(g, (.6+x, 1.1, 0), (.14, 1.09, .045), rng, 'y') for x in (-.42, -.14, .14, .42)]; [g.box((.6, y, 0), (.56, .06, .065), IR, 'root', rd=.015, mat=(.35, .9, 0)) for y in (.35, 1.85)]; g.torus((1.02, 1.05, .08), .06, .014, GO, 'root', R=(90, 0, 0), mat=(.3, 1, 0))
    return g.build(tris=2000, res=150, edge=.5)
def poi(k):
    g = G((3, 5, .7)); rng = np.random.RandomState(sum(map(ord, k))); sm = dict(mat=(.9, 0, 0), col2='#6f9438', cfn=topmoss(2, 1, .45))
    if k == 'yoltasi':
        g.box((0, .15, 0), (.95, .2, .95), ST, 'root', rd=.06, disp=facet(2.5, .06, 1), **sm); g.box((0, 1.7, 0), (.42, 1.6, .24), ST, 'root', rd=.06, taper=.3, disp=facet(2, .08, 2), **sm); g.ell((0, 2.45, 0), (.24, .24, .5), ST2, 'root', op='s', k=.02); g.crystal((0, 2.35, 0), (0, 2.72, 0), .11, '#4dffd8', 'root', mat=GL(.05)); g.crystal((0, 2.45, 0), (0, 2.2, 0), .11, '#4dffd8', 'root', mat=GL(.05)); g.torus((0, 2.45, 0), .25, .03, GO, 'root', R=(90, 0, 0), sy=1.5, mat=(.3, 1, 0))
        for s in (-1, 1): g.crystal((s*.65, 0, .5), (s*.8, 1.0, .6), .12, ST, 'root', mat=(.9, 0, 0), sides=5, seed=s+3)
        m = g.build(tris=2200, res=170, edge=.5); return glowcracks(m, 2.2, '#4dffd8', 3, .03, lambda P: (P[:, 1] > .5)*(np.abs(P[:, 0]) < .3)*(fbm(P*2, 2, 1) > 0)*1.0)
    if k == 'portal':
        for i in range(19):
            a = -.55+i*(np.pi+1.1)/18; R = 2.6; c = (np.cos(a)*R, 2.75+np.sin(a)*R, 0); g.box(c, (.36, .3, .42), ST, 'root', R=(0, 0, np.degrees(a)), rd=.05, disp=facet(2, .08, i), **sm)
            if i % 3 == 0: g.crystal((np.cos(a)*(R+.25), 2.75+np.sin(a)*(R+.25), 0), (np.cos(a)*(R+.95), 2.75+np.sin(a)*(R+.95), 0), .13, ('#4dffd8', '#ff6b57', '#ffd23f')[i//3 % 3], 'root', mat=GL(), seed=i)
        [g.box((0, .12+i*.0-.1, 1.0-i*.0), (2.4-.3*i, .16+.14*i, 1.3-.3*i), ST2, 'root', rd=.05, disp=facet(2, .06, i), **sm) for i in range(3)]; return g.build(tris=3400, res=190, edge=.5)
    if k == 'sunak':
        [g.box((0, .16+i*.3, 0), (3.0-.6*i, .18, 3.0-.6*i), ST if i % 2 else ST2, 'root', R=(0, 45*(i % 2)*0, 0), rd=.05, disp=facet(1.5, .07, i), **sm) for i in range(3)]; g.cap((0, .9, 0), (0, 1.7, 0), .42, .5, ST, 'root', disp=facet(3, .06, 4)); g.torus((0, 1.72, 0), .5, .08, GO, 'root', mat=(.3, 1, 0)); g.ell((0, 1.85, 0), (.38, .2, .38), '#1a1210', 'root', op='s', k=.02); g.crystal((0, 1.75, 0), (0, 2.5, 0), .17, '#ff6b57', 'root', mat=GL(.05))
        for i in range(4): a = i*np.pi/2+np.pi/4; x, z = np.sin(a)*3.3, np.cos(a)*3.3; g.limb([(x, 0, z), (x*1.03, 1.5, z*1.03), (x*.82, 3.0, z*.82)], [.36, .28, .04], ST2, 'root', disp=facet(2, .1, i), **sm); g.crystal((x*.95, 1.7, z*.95), (x*.78, 2.0, z*.78), .1, '#ff6b57', 'root', mat=GL(), seed=i)
        return g.build(tris=3400, res=190, edge=.5)
    if k == 'sutun': [g.cap((0, .5+i*.95, 0), (0, 1.35+i*.95, 0), .5, .47, ST, 'root', k=.02, mat=(.9, 0, 0), disp=lambda p, d, i=i: d+np.sin(np.arctan2(p[..., 0], p[..., 2])*12)*.025+fbm(p*2, 3, i)*.05, col2='#6f9438', cfn=topmoss(2, 1, .5)) for i in range(4)]; g.box((0, .15, 0), (.75, .2, .75), ST2, 'root', rd=.05, disp=facet(2, .06, 1)); g.crystal((0, 3.9, 0), (.5, 5.0, .2), .42, ST, 'root', sides=5, mat=(.9, 0, 0)); return g.build(tris=1300, res=150, edge=.5)
    if k == 'kemer': [g.box((x, 1.7, 0), (.5, 1.8, .55), ST, 'root', rd=.08, disp=facet(1.6, .12, 1+x), **sm) for x in (-2.1, 2.1)]; [g.box((np.cos(a)*2.1, 3.4+np.sin(a)*1.5, 0), (.4, .45, .5), ST, 'root', R=(0, 0, np.degrees(a)), rd=.06, disp=facet(2, .09, i), **sm) for i, a in enumerate(np.linspace(.1, 2.3, 7))]; return g.build(tris=1600, res=160, edge=.5)
    if k == 'cadir':
        def tent(p): y = p[..., 1]; w = 1.7*(1-np.clip(y/2.3, 0, 1)**.85)+.02; d = np.maximum(np.abs(np.abs(p[..., 0])-w)*.75-.03, np.abs(p[..., 2])-1.7+y*.12); d = np.maximum(d, np.maximum(-y, y-2.3)); return (d+np.sin(p[..., 2]*6+y*3)*.012).astype(F)
        g.add(tent, (-1.8, 0, -1.75), (1.8, 2.35, 1.75), '#d9723a', 'root', mat=(.95, 0, 0), col2='#f0e0c0', cfn=lambda P, N: (np.sin(P[:, 2]*3.7) > .25)*1.0, k=.02); [g.cap((s*.1, 2.5, z), (-s*1.75, 0, z), .05, .05, WD2, 'root') for s in (-1, 1) for z in (-1.7, 1.7)]; g.cap((0, 2.32, -1.85), (0, 2.32, 1.85), .05, .05, WD2, 'root'); return g.build(tris=1500, res=150, edge=.4)
    if k == 'hazine': m = st('sandik'); return m
    if k == 'ada': g.ell((0, -.2, 0), (3.4, .5, 3.1), '#7da03a', 'root', mat=(.95, 0, 0), disp=rough(1.2, .25)); g.limb([(0, -.4, 0), (.3, -1.8, .2), (-.1, -3.6, 0)], [2.7, 1.5, .1], '#7a6552', 'root', k=.35, disp=lambda p, d: np.maximum(facet(.9, .7, 1)(p, d), p[..., 1]+.3), col2='#4f4338', cfn=noisecol(1, 1)); [g.crystal((x, -1.5, z), (x*1.3, -3.2, z*1.3), .28, '#4dffd8', 'root', mat=(.1, 0, .6), seed=int(x*9+20)) for x, z in ((1.2, .5), (-1.1, .8), (.2, -1.3))]; return g.build(tris=1700, res=130, edge=.5)
    if k == 'blok': g.box((0, 0, 0), (.5, .5, .5), '#e9e6dc', 'root', rd=.05, mat=(.35, .1, 0), disp=None); g.box((0, .47, 0), (.47, .045, .47), GO, 'root', rd=.02, mat=(.3, 1, 0)); [g.box((s*.5*(1-ax), 0, s*.5*ax), (.012 if not ax else .28, .28, .012 if ax else .28), '#4dffd8', 'root', rd=.005, mat=(.1, 0, .7), k=.004) for s in (-1, 1) for ax in (0, 1)]; return g.build(tris=500, res=90, edge=.6)
PC = ('temel', 'duvar', 'kapi', 'pencere', 'cati', 'merdiven'); SK = ('tezgah', 'firin', 'ors', 'simya', 'prizmatez', 'ates', 'sandik', 'yatak', 'tarla', 'mesale', 'kapikanat'); PK = ('yoltasi', 'portal', 'sunak', 'sutun', 'kemer', 'cadir', 'ada', 'blok')
MODELS = {f'b_{k}{s}': (piece, k, s) for k in PC for s in (0, 1)}; MODELS['b_cit0'] = (piece, 'cit', 0); MODELS.update({f's_{k}': (st, k) for k in SK}); MODELS.update({f'p_{k}': (poi, k) for k in PK})
