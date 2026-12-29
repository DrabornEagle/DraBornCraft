"""Kırık Gezgin: iki yapı, sekiz saç, dört zırh takımı. Hepsi aynı iskeleti paylaşır."""
from sdf import *
S = .574; C = .819                       # A duruşu: kol dikeyden 35 derece açık
SH = V(.185, 1.405, -.01); EL = SH+V(S, -C, 0)*.27; WR = EL+V(S, -C, .02)*.25; HD = WR+V(S, -C, .02)*.09
BONES = [('hips', None, (0, .95, 0)), ('spine', 'hips', (0, 1.07, 0)), ('chest', 'spine', (0, 1.23, 0)), ('neck', 'chest', (0, 1.47, -.01)), ('head', 'neck', (0, 1.55, 0)),
    ('armU.L', 'chest', tuple(SH)), ('armF.L', 'armU.L', tuple(EL)), ('hand.L', 'armF.L', tuple(WR)),
    ('armU.R', 'chest', (-SH[0], SH[1], SH[2])), ('armF.R', 'armU.R', (-EL[0], EL[1], EL[2])), ('hand.R', 'armF.R', (-WR[0], WR[1], WR[2])),
    ('legU.L', 'hips', (.095, .91, 0)), ('legL.L', 'legU.L', (.105, .5, .01)), ('foot.L', 'legL.L', (.11, .09, -.01)),
    ('legU.R', 'hips', (-.095, .91, 0)), ('legL.R', 'legU.R', (-.105, .5, .01)), ('foot.R', 'legL.R', (-.11, .09, -.01)),
    ('cape1', 'chest', (0, 1.42, -.12)), ('cape2', 'cape1', (0, 1.1, -.17)), ('cape3', 'cape2', (0, .75, -.2))]
SKIN, CL1, CL2, HAIR, LEA, MET = 1/8, 2/8, 3/8, 4/8, 0, 0
m_skin = (.52, 0, 0, SKIN); m_c1 = (.86, 0, 0, CL1); m_c2 = (.84, 0, 0, CL2); m_lea = (.66, 0, 0, 0); m_met = (.34, .9, 0, 0); m_gold = (.3, 1, 0, 0); m_glow = (.2, 0, 1, 0); m_hair = (.6, 0, 0, HAIR)
skin = '#e8c4a4'; c1 = '#d8d4cc'; c2 = '#d0ccc6'; lea = '#7a5238'; dark = '#4a3428'; gold = '#d9a441'; steel = '#9aa7b0'

def fold(freq=9, amp=.006, s=0): return lambda p, d: d+np.sin((p[..., 1]*freq*2+fbm(p*5, 2, s)*5))*amp

def base(b):
    f = b == 1; w = 1.0 if not f else .84; g = Sculpt(BONES, (12, 12, 2.2)); g.k = .04
    # gövde: gömlek + deri yelek
    g.ell((0, 1.33, .0), (.17*w, .13, .108), c1, 'chest', mat=m_c1)
    g.ell((0, 1.415, -.018), (.165*w, .055, .078), c1, 'chest', mat=m_c1)
    g.ell((0, 1.15, .002), (.128 if not f else .1, .16, .09 if not f else .08), c1, 'spine', mat=m_c1, disp=fold(11, .003, 1))
    g.ell((0, .965, -.004), (.135 if not f else .132, .1, .1), c2, 'hips', mat=m_c2)
    if f: g.sym = True; g.ell((.058, 1.335, .072), (.062, .06, .052), c1, 'chest', mat=m_c1); g.sym = False
    else: g.sym = True; g.ell((.075, 1.35, .062), (.085, .062, .045), c1, 'chest', mat=m_c1); g.sym = False
    # yelek (ince kabuk, önü açık)
    vw = .012
    g.add(lambda p: np.maximum(np.maximum(np.abs(np.sqrt((p[..., 0]/(.172*w+.012*(p[..., 1]-1.05)))**2+((p[..., 2]-.004)/(.12 if not f else .118))**2)-1.0)*.12-vw*.6, np.maximum(p[..., 1]-1.41-np.abs(p[..., 0])*.25, 1.02-p[..., 1])), (.028+np.clip(1.4-p[..., 1], 0, .4)*-.03+np.clip(p[..., 1]-1.25, 0, .2)*.35-np.abs(p[..., 0]))*(p[..., 2] > 0)-1e3*(p[..., 2] <= 0)).astype(F),
          (-.2, 1.0, -.15), (.2, 1.46, .15), lea, 'chest', mat=m_lea, k=.004, disp=rough(20, .004))
    for y in (1.1, 1.17, 1.24): g.cap((-.035, y, .118), (.035, y+.012, .118), .0045, .0045, gold, 'chest' if y > 1.18 else 'spine', mat=m_gold, k=.002)
    # etek: iki yana açılan kumaş
    def skirt(sgn):
        def fn(p):
            t = np.clip((1.0-p[..., 1])/.27, 0, 1); a = np.arctan2(p[..., 0], p[..., 2]); rr = 1+np.sin(a*9+fbm(p*6, 2, 3)*1.5)*.035*t
            e = np.sqrt((p[..., 0]/(.142+t*.062))**2+((p[..., 2]+.004)/(.108+t*.062))**2)/rr; d = np.abs(e-1)*.15-.0065
            hem = .735+np.abs(p[..., 0])*.22; d = np.maximum(d, np.maximum(p[..., 1]-1.0, hem-p[..., 1])); return np.maximum(d, -(p[..., 0]*sgn)-.012+t*.03).astype(F)
        return fn
    for sg, bn in ((1, 'legU.L'), (-1, 'legU.R')): g.add(skirt(sg), (-.23, .72, -.2), (.23, 1.0, .2), c1, bn, mat=m_c1, k=.003)
    g.sym = True
    g.ell(SH+V(-.004, .002, 0), (.066 if not f else .054, .064, .062 if not f else .054), c1, 'armU.L', mat=m_c1, k=.05)
    g.limb([SH, SH+(EL-SH)*.5+V(.004, .0, 0), EL], [.057*w, .06*w, .05*w], c1, 'armU.L', mat=m_c1, disp=fold(18, .0035, 3), k=.03)
    g.torus(SH+(EL-SH)*.86, .051*w, .012, c1, 'armU.L', R=(0, 0, 35), mat=m_c1, k=.006)
    g.limb([EL, EL+(WR-EL)*.35, WR], [.043*w, .046*w, .03*w], skin, 'armF.L', mat=m_skin, k=.012)
    g.cap(EL+(WR-EL)*.32, WR-V(S, -C, 0)*.012, .053*w, .041*w, lea, 'armF.L', mat=m_lea, k=.004, disp=rough(30, .003))
    for t in (.4, .62, .84): g.torus(EL+(WR-EL)*t, (.054-.014*t+.006)*w, .0055, dark, 'armF.L', R=(0, 0, 35), mat=m_lea, k=.002)
    g.ell(WR+V(S, -C, .02)*.045, (.026, .046, .039), skin, 'hand.L', R=(0, 0, 35), mat=m_skin, k=.02)
    pd = V(S, -C, .02)
    for i, z in enumerate((-.03, -.01, .01, .029)):
        o = WR+pd*.075+V(0, 0, z); L = (.05, .058, .056, .046)[i]
        g.limb([o, o+pd*L*.6+V(-.006, 0, z*.1), o+pd*L+V(-.024, -.004, z*.1)], [.0125, .0118, .0095], skin, 'hand.L', mat=m_skin, k=.007, sub=3)
    g.limb([WR+pd*.02+V(-.006, 0, .03), WR+pd*.05+V(-.014, 0, .055), WR+pd*.075+V(-.022, 0, .06)], [.014, .013, .011], skin, 'hand.L', mat=m_skin, k=.01, sub=3)
    # pantolon ve çizme
    g.limb([(.082, .93, 0), (.094, .72, .008), (.103, .5, .012)], [.086, .074, .054], c2, 'legU.L', mat=m_c2, k=.03, disp=fold(9, .005, 5))
    g.limb([(.103, .5, .012), (.107, .36, -.006), (.11, .14, -.01)], [.054, .058, .042], c2, 'legL.L', mat=m_c2, k=.03, disp=fold(12, .005, 6))
    g.limb([(.106, .39, -.002), (.109, .25, -.008), (.11, .1, -.01)], [.068, .061, .051], lea, 'legL.L', mat=m_lea, k=.004, disp=rough(16, .006))
    g.torus((.106, .39, -.002), .066, .016, c2, 'legL.L', sy=1.4, mat=(.95, 0, 0, 0), k=.006, disp=rough(40, .008))
    for y in (.3, .22, .14): g.torus((.109, y, -.006), .063-(.39-y)*.05, .0065, dark, 'legL.L', R=(8, 0, 0), mat=m_lea, k=.002); g.box((.109, y+.006, .056-(.39-y)*.045), (.012, .011, .006), gold, 'legL.L', mat=m_gold, k=.002, rd=.003)
    g.ell((.112, .056, .032), (.048, .05, .1), lea, 'foot.L', mat=m_lea, k=.03)
    g.box((.112, .014, .028), (.05, .014, .112), dark, 'foot.L', mat=m_lea, k=.004, rd=.012)
    g.sym = False
    # kemerler ve keseler
    g.torus((0, 1.0, -.002), .127 if not f else .12, .017, dark, 'hips', sy=1.7, mat=m_lea, k=.003)
    g.box((0, 1.0, .135 if not f else .13), (.032, .028, .01), gold, 'hips', mat=m_gold, k=.003, rd=.006); g.crystal((0, 1.0, .14), (0, 1.0, .162), .016, '#59f0d0', 'hips', mat=m_glow, k=.001)
    g.torus((0, .955, 0), .148, .0095, lea, 'hips', R=(0, 0, 12), sy=1.6, mat=m_lea, k=.003)
    g.box((-.158, .905, .03), (.026, .042, .036), lea, 'legU.R', R=(0, 0, -8), mat=m_lea, k=.005, rd=.014); g.box((-.163, .928, .03), (.027, .018, .039), dark, 'legU.R', R=(0, 0, -8), mat=m_lea, k=.003, rd=.009)
    g.cap((.165, .97, -.03), (.175, .86, -.05), .021, .017, lea, 'legU.L', mat=m_lea, k=.004); g.ell((.164, .985, -.03), (.012, .02, .012), gold, 'legU.L', mat=m_gold, k=.002)
    # atkı
    g.torus((0, 1.448, -.004), .083, .034, c2, 'chest', R=(14, 0, 0), sy=1.15, mat=m_c2, k=.014, disp=lambda p, d: d+np.sin(p[..., 1]*95+np.arctan2(p[..., 0], p[..., 2])*2.5)*.0065)
    g.torus((0, 1.488, -.012), .068, .026, c2, 'chest', R=(8, 0, 0), sy=1.1, mat=m_c2, k=.01, disp=lambda p, d: d+np.sin(p[..., 1]*110-np.arctan2(p[..., 0], p[..., 2])*2)*.005)
    # tek yanlı deri omuzluk
    c = SH+V(.012, .012, 0)
    for i in range(3): g.shell(c+V(.02*i, -.034*i, 0), (.088-.004*i, .066, .086), .007, lea if i % 2 == 0 else dark, 'armU.L', R=(0, 0, -26-7*i), mat=m_lea, cut=lambda q: -q[..., 1]-.004, k=.003)
    g.limb([c+V(-.03, .058, .03), c+V(-.1, .02, .1), (-.02, 1.27, .122), (-.13, 1.13, .06)], [.011]*4, dark, ['armU.L', 'chest', 'spine'], mat=m_lea, k=.003)
    g.cap((0, 1.42, -.015), (0, 1.56, .0), .055*w, .05*w, skin, 'neck', mat=m_skin, k=.01)
    return g.build(tris=15000, res=270, edge=.3)

def big(m, s=1.2):
    """Kahramanca oran: kafa boyunla birlikte büyütülür, omuza oturtulur."""
    c = V(0, 1.545, -.012); m['pos'] = c+(m['pos']-c)*s+V(0, -.018, .004); return m

def head(b):
    g = Sculpt(BONES, (12, 12, 2.2)); g.k = .02; f = b == 1; s = m_skin; H = 'head'
    lip = '#c98070' if f else '#c08a72'
    g.ell((0, 1.685, -.012), (.082, .098, .098), skin, H, mat=s)
    g.ell((0, 1.635, .018), (.066 if not f else .062, .078, .072), skin, H, mat=s, k=.04)
    g.ell((0, 1.578, .05), (.03 if not f else .023, .022, .026), skin, H, mat=s, k=.03)
    g.sym = True
    g.ell((.034, 1.6, .028), (.032 if not f else .026, .03, .042), skin, H, mat=s, k=.035)
    g.ell((.044, 1.648, .05), (.026, .02, .024), skin, H, mat=s, k=.03)
    g.limb([(.012, 1.707, .087), (.036, 1.712, .08), (.06, 1.703, .058)], [.0095, .0105, .008] if not f else [.007, .0075, .006], skin, H, mat=s, k=.018)
    g.ell((.0335, 1.683, .087), (.025, .0165, .018), skin, H, mat=s, op='s', k=.012)
    g.ell((.0815, 1.665, -.012), (.011, .03, .02), skin, H, R=(0, 20, -8), mat=s, k=.008)
    g.ell((.089, 1.667, -.006), (.007, .019, .011), '#c79c80', H, R=(0, 20, -8), mat=s, op='s', k=.005)
    g.ell((.0085, 1.641, .099), (.0072 if not f else .006, .0058, .009), skin, H, mat=s, k=.008)
    g.sym = False
    g.limb([(0, 1.705, .085), (0, 1.675, .1), (0, 1.645, .112 if not f else .107)], [.0078, .0072, .0094 if not f else .0076], skin, H, mat=s, k=.013)
    g.limb([(-.024, 1.6125, .078), (0, 1.6155, .0895), (.024, 1.6125, .078)], [.003, .0052, .003], lip, H, mat=(.4, 0, 0, SKIN), k=.006)
    g.limb([(-.021, 1.6065, .078), (0, 1.6035, .0885), (.021, 1.6065, .078)], [.003, .0058, .003], lip, H, mat=(.4, 0, 0, SKIN), k=.006)
    g.limb([(-.027, 1.6105, .082), (0, 1.6098, .0965), (.027, 1.6105, .082)], [.0006, .0017, .0006], '#7a443c', H, mat=(.5, 0, 0, SKIN), op='s', k=.003)
    g.cap((0, 1.49, -.012), (0, 1.6, -.005), .05 if not f else .043, .047 if not f else .041, skin, 'neck', mat=s, k=.03)
    return big(g.build(tris=7000, res=210, edge=.12, cav=.4))

def brow(b):
    g = Sculpt(BONES, (12, 12, 5)); g.sym = True; t = 1 if b == 0 else .72
    g.limb([(.013, 1.7055, .0985), (.036, 1.7135, .0935), (.0605, 1.704, .0705)], [.0042*t, .0048*t, .002], '#cfcfcf', 'head', mat=m_hair, k=.003, disp=rough(120, .0016))
    return big(g.build(tris=600, res=120))

# ---------- saçlar ----------
hc = '#d0d0d0'
def strands(g, pts, seed=0, tip=.004):
    for i, (P, r) in enumerate(pts): g.limb(P, list(np.linspace(r, tip, len(P)))if np.ndim(r) == 0 else r, hc, 'head', mat=m_hair, k=.012, sub=5)
def groove(freq=70, amp=.0035, s=0): return lambda p, d: d+np.sin(np.arctan2(p[..., 0], p[..., 2]+.02)*freq*.5+fbm(p*12, 2, s)*3)*amp
def cap_hair(g, low=1.69, th=.012, back=1.6):
    def cut(q):
        y = q[..., 1]; z = q[..., 2]; line = np.where(z > .03, .044, np.where(z > -.02, (low-1.69), back-1.69)); t = np.clip((z+.02)/.07, 0, 1); line = (back-1.69)*(1-np.clip((z+.06)/.05, 0, 1))+np.clip((z+.06)/.05, 0, 1)*((low-1.69)*(1-t)+.05*t)
        return line-y
    g.shell((0, 1.69, -.014), (.09, .106, .106), th, hc, 'head', cut=cut, mat=m_hair, k=.012, disp=groove())
def hair(i):
    g = Sculpt(BONES, (12, 12, 5)); g.k = .012; rng = np.random.RandomState(i+3)
    if i == 0:   # kısa dalgalı
        cap_hair(g); st = []
        for a in np.linspace(-1.25, 1.25, 9): st.append(([(np.sin(a)*.05, 1.79, .02+np.cos(a)*.02), (np.sin(a)*.088, 1.772+rng.uniform(-.01, .012), .03+np.cos(a)*.062), (np.sin(a)*.1+rng.uniform(-.01, .01), 1.735+abs(a)*-.02, .02+np.cos(a)*.085)], .02))
        for a in np.linspace(1.6, 4.7, 9): st.append(([(np.sin(a)*.07, 1.76, np.cos(a)*.06-.01), (np.sin(a)*.1, 1.7, np.cos(a)*.1-.012), (np.sin(a)*.1+rng.uniform(-.01, .01), 1.62, np.cos(a)*.105-.012)], .022))
        strands(g, st)
    elif i == 1: # uzun
        cap_hair(g, 1.66); st = []
        for a in np.linspace(1.05, 5.23, 15): st.append(([(np.sin(a)*.08, 1.75, np.cos(a)*.08-.012), (np.sin(a)*.105, 1.66, np.cos(a)*.1-.012), (np.sin(a)*.115, 1.55, np.cos(a)*.1-.03), (np.sin(a)*.1+rng.uniform(-.015, .015), 1.4+rng.uniform(-.03, .03), -.06+np.cos(a)*.075)], [.022, .026, .024, .006]))
        for a in (-.85, -.5, .55, .9): st.append(([(a*.03, 1.795, .03), (a*.09, 1.765, .085), (a*.12, 1.69, .078)], .015))
        strands(g, st)
    elif i == 2: # mohikan
        for k, z in enumerate(np.linspace(.075, -.1, 9)):
            y = 1.69+np.sqrt(max(.0, .106**2-(z+.014)**2)); st = [(0, y-.012, z), (rng.uniform(-.006, .006), y+.045, z-.012), (rng.uniform(-.01, .01), y+.085-abs(k-3)*.004, z-.045)]; g.limb(st, [.02, .02, .004], hc, 'head', mat=m_hair, k=.01)
        cap_hair(g, 1.70, .004, 1.63)
    elif i == 3: # at kuyruğu
        cap_hair(g, 1.68, .012, 1.64); g.torus((0, 1.75, -.118), .018, .009, gold, 'head', R=(60, 0, 0), mat=m_gold, k=.003)
        for a in np.linspace(0, 6.28, 7)[:-1]: g.limb([(np.sin(a)*.01, 1.755, -.12), (np.sin(a)*.03, 1.74, -.175+np.cos(a)*.02), (np.sin(a)*.034, 1.62, -.19+np.cos(a)*.025), (np.sin(a)*.012, 1.46, -.165)], [.016, .022, .02, .004], hc, 'head', mat=m_hair, k=.012)
        strands(g, [([(-.02, 1.795, .035), (.04, 1.78, .085), (.085, 1.71, .06)], .016), ([(-.02, 1.795, .035), (-.06, 1.78, .075), (-.088, 1.72, .05)], .014)])
    elif i == 4: # örgülü savaşçı
        cap_hair(g, 1.68, .009, 1.62); g.sym = True
        for x, z0 in ((.085, .03), (.09, -.03)):
            for t in np.linspace(0, 1, 9): g.ell((x+.012*np.sin(t*2), 1.7-t*.27, z0+.0+t*.02), (.0145-.005*t, .02, .0145-.005*t), hc, 'head', mat=m_hair, k=.005)
            g.torus((x+.01, 1.44, z0+.02), .009, .005, gold, 'head', mat=m_gold, k=.002)
        g.sym = False
        for x in np.linspace(-.05, .05, 5):
            for t in np.linspace(0, 1, 9): z = .085-t*.19; g.ell((x, 1.69+np.sqrt(max(0, 1-((z+.014)/.112)**2-(x/.1)**2))*.11, z), (.011, .009, .015), hc, 'head', mat=m_hair, k=.005)
    elif i == 5: # dikenli
        cap_hair(g, 1.69); 
        for a in np.linspace(0, 6.28, 13)[:-1]:
            for e in (.35, .85, 1.3):
                if np.cos(a) > .4 and e < .6: continue
                d = V(np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)); o = V(0, 1.69, -.014)+d*V(.088, .103, .103); L = rng.uniform(.045, .075); g.limb([o-d*.01, o+d*L*.5+V(0, .008, 0), o+d*L+V(0, .02, -.012)], [.022, .015, .002], hc, 'head', mat=m_hair, k=.01, sub=4)
    elif i == 6: # topuz
        cap_hair(g, 1.68, .011, 1.63); g.ell((0, 1.81, -.055), (.042, .04, .042), hc, 'head', mat=m_hair, k=.015, disp=groove(40, .004)); g.torus((0, 1.785, -.045), .032, .007, gold, 'head', R=(-30, 0, 0), mat=m_gold, k=.003)
        g.sym = True; strands(g, [([(.04, 1.77, .07), (.085, 1.72, .06), (.092, 1.62, .04)], .009)])
    elif i == 7: # kızıl yele: yana taralı
        cap_hair(g, 1.7, .006, 1.63); st = []
        for k, z in enumerate(np.linspace(.07, -.1, 10)):
            y = 1.795-abs(z+.01)*.25; st.append(([(.03, y-.02, z), (-.03, y+.03, z+.008), (-.095, y-.005, z+.01), (-.12, y-.09, z+.004), (-.105, y-.17+rng.uniform(-.02, .02), z-.005)], [.02, .027, .024, .018, .004]))
        strands(g, st)
    return big(g.build(tris=4200, res=150, edge=.45, cav=.7))

def beard():
    g = Sculpt(BONES, (12, 12, 5)); g.k = .012
    def cut(q): y = q[..., 1]; z = q[..., 2]; return np.maximum(y-(.02-np.clip(z, 0, .06)*.45), .0-z)
    g.shell((0, 1.612, .02), (.072, .066, .078), .007, hc, 'head', cut=cut, mat=m_hair, disp=groove(60, .003))
    for a in np.linspace(-1.1, 1.1, 9): g.limb([(np.sin(a)*.05, 1.585, .03+np.cos(a)*.045), (np.sin(a)*.045, 1.55, .035+np.cos(a)*.045), (np.sin(a)*.02, 1.5+abs(a)*.02, .05+np.cos(a)*.025)], [.016, .015, .003], hc, 'head', mat=m_hair, k=.01, sub=4)
    g.ell((0, 1.611, .1), (.021, .0085, .016), hc, 'head', op='s', k=.006, mat=m_hair)
    return big(g.build(tris=1700, res=110, edge=.4))

# ---------- pelerin ----------
def cape():
    g = Sculpt(BONES, (12, 12, 1.6)); r = '#d2cec8'
    for j, (y0, y1, bn) in enumerate(((1.44, 1.1, 'cape1'), (1.12, .75, 'cape2'), (.77, .33, 'cape3'))):
        def fn(p, y0=y0, y1=y1):
            t = np.clip((1.44-p[..., 1])/1.11, 0, 1); w = .145+t*.16; zc = -.1-t*.1-(p[..., 0]**2)*(-1.6+t*1.2)*1.0+np.sin(p[..., 0]*30)*.012*t+np.sin(p[..., 0]*30+2)*.01*t
            hem = .33+np.abs(np.sin(p[..., 0]*26))*.045
            d = np.maximum(np.abs(p[..., 2]-zc)*.8-.008, np.abs(p[..., 0])-w); d = np.maximum(d, hem-p[..., 1]); return np.maximum(d, np.maximum(p[..., 1]-y0, y1-p[..., 1])).astype(F)
        g.add(fn, (-.32, y1, -.36), (.32, y0, .02), r, bn, mat=(.88, 0, 0, CL1), k=.02)
    g.limb([(-.15, 1.43, -.06), (-.07, 1.455, .05), (0, 1.43, .1), (.07, 1.455, .05), (.15, 1.43, -.06)], [.022, .02, .014, .02, .022], r, 'chest', mat=(.88, 0, 0, CL1), k=.02)
    g.crystal((0, 1.415, .1), (0, 1.452, .118), .014, '#59f0d0', 'chest', mat=m_glow, k=.002)
    return g.build(tris=2600, res=150, edge=.25)

# ---------- zırhlar ----------
def armor(t):
    """0 deri, 1 demir, 2 buzul, 3 prizma"""
    pal = [('#6b4a2f', '#8c6a42', '#c79a4a', (.7, 0, 0)), ('#8d98a2', '#5a636c', '#d9a441', (.32, .92, 0)), ('#a9d3e6', '#5f8fb0', '#e8f6ff', (.18, .55, 0)), ('#1d3b40', '#26565a', '#ffc861', (.25, .85, 0))][t]
    a, b_, tr, mt = pal; mt = mt+(0,) if len(mt) == 3 else mt; g = Sculpt(BONES, ([12, 13, 6, 13][t], 13, 2.4)); g.k = .008; ds = [fold(14, .003), None, facet(9, .012), None][t]; tm = m_gold if t != 2 else (.15, .2, 0, 0); glow = ['#ffb45a', '#ff9a3c', '#7fe6ff', '#4dffd0'][t]
    front = lambda q: np.maximum(np.abs(q[..., 1]+.0)-.13, -.02-q[..., 2]*0-1)
    g.shell((0, 1.31, .008), (.2, .19, .15), .011, a, 'chest', mat=mt, cut=lambda q: np.maximum(np.maximum(q[..., 1]-.085, -q[..., 1]-.13), np.abs(q[..., 0])-.17), disp=ds)
    for i, y in enumerate((1.16, 1.1, 1.045)): g.shell((0, y, .004), (.165-.004*i, .07, .134), .009, b_, 'spine', mat=mt, cut=lambda q: np.abs(q[..., 1])-.034, k=.004)
    g.limb([(-.14, 1.4, .1), (0, 1.33, .168), (.14, 1.4, .1)], [.009]*3, tr, 'chest', mat=tm, k=.004); g.limb([(0, 1.33, .168), (0, 1.2, .158)], [.009, .007], tr, 'chest', mat=tm, k=.004)
    if t: g.crystal((0, 1.31, .15), (0, 1.375, .178), .024, glow, 'chest', mat=m_glow, k=.002, seed=t)
    g.sym = True
    for i in range(1+min(t, 2)):   # katmanlı omuzluk
        c = SH+V(.028+.022*i, .035-.045*i, 0); g.shell(c, (.1-.006*i, .075, .1), .01, a if i % 2 == 0 else b_, 'armU.L', R=(0, 0, -28-6*i), mat=mt, cut=lambda q: -q[..., 1]-.004, k=.005, disp=ds)
        g.torus(c+V(.0, -.002, 0), .097-.006*i, .0075, tr, 'armU.L', R=(0, 0, -28-6*i), mat=tm, k=.003)
    if t == 1: g.limb([SH+V(.07, .08, 0), SH+V(.1, .12, 0), SH+V(.1, .165, -.01)], [.018, .013, .002], tr, 'armU.L', mat=tm)
    if t == 2:
        for q, L in (((.05, .085, .03), .1), ((.075, .07, -.01), .13), ((.04, .09, -.045), .085)): g.crystal(SH+V(*q), SH+V(q[0]*1.7, q[1]+L, q[2]*1.5), .019, '#bdf0ff', 'armU.L', mat=(.1, 0, .35), k=.002, seed=int(L*100))
    if t == 3:
        for q, L in (((.07, .09, .0), .12), ((.09, .05, -.05), .1)): g.crystal(SH+V(*q), SH+V(q[0]*1.9, q[1]+L, q[2]*1.8-.02), .017, glow, 'armU.L', mat=m_glow, k=.002, seed=int(L*90))
    pd = V(S, -C, .015)
    g.cap(EL+pd*.05, WR-pd*.01, .066, .056, a, 'armF.L', mat=mt, disp=ds); g.torus(EL+pd*.05, .064, .009, tr, 'armF.L', R=(0, 0, 35), mat=tm, k=.003); g.torus(WR-pd*.012, .054, .008, tr, 'armF.L', R=(0, 0, 35), mat=tm, k=.003)
    g.ell(EL+V(.012, 0, -.025), (.045, .05, .04), b_, 'armF.L', mat=mt, R=(0, 0, 35)); g.ell(WR+pd*.045+V(.012, .004, 0), (.03, .05, .047), b_, 'hand.L', R=(0, 0, 35), mat=mt)
    g.limb([(.12, .93, .04), (.15, .85, .03), (.155, .75, .03)], [.05, .06, .045], a, 'legU.L', mat=mt, disp=ds, k=.01); g.limb([(.12, .96, .06), (.17, .86, .07), (.165, .74, .055)], [.008]*3, tr, 'legU.L', mat=tm, k=.003)
    g.ell((.107, .505, .055), (.055, .062, .035), a, 'legL.L', mat=mt, disp=ds); g.crystal((.107, .5, .08), (.107, .55, .11), .016, tr, 'legL.L', mat=tm, seed=2)
    g.limb([(.108, .44, .022), (.11, .3, .02), (.112, .12, .02)], [.07, .066, .056], a, 'legL.L', mat=mt, disp=ds); g.limb([(.108, .44, .092), (.11, .3, .088), (.112, .13, .078)], [.007]*3, tr, 'legL.L', mat=tm, k=.003)
    g.ell((.112, .06, .045), (.06, .055, .112), a, 'foot.L', mat=mt, disp=ds); g.box((.112, .016, .034), (.058, .017, .126), b_, 'foot.L', mat=mt, rd=.014)
    return g.build(tris=9000, res=250, edge=.5)

def helm(t):
    pal = [('#6b4a2f', '#c79a4a', (.7, 0, 0)), ('#8d98a2', '#d9a441', (.32, .92, 0)), ('#a9d3e6', '#e8f6ff', (.18, .55, 0)), ('#1d3b40', '#ffc861', (.25, .85, 0))][t]; a, tr, mt = pal; g = Sculpt(BONES, ([12, 13, 6, 13][t], 13, 2.4)); g.k = .008; H = 'head'; glow = ['', '#ff9a3c', '#7fe6ff', '#4dffd0'][t]; tm = m_gold if t != 2 else (.15, .2, 0, 0)
    if t == 0:   # avcı kapüşonu
        g.shell((0, 1.665, -.012), (.12, .15, .132), .011, a, H, mat=mt, cut=lambda q: np.maximum(.035-np.hypot(q[..., 0]*.95, (q[..., 1]+.01)*.75)*0-1, np.where(q[..., 2] > .03, .083-np.hypot(q[..., 0], (q[..., 1]+.02)*.72), -1)), disp=fold(16, .004))
        g.limb([(0, 1.8, -.03), (0, 1.8, -.11), (0, 1.74, -.17)], [.05, .035, .006], a, H, mat=mt, k=.03)
        g.torus((0, 1.5, -.01), .1, .028, a, 'neck', sy=1.3, mat=mt, k=.03, disp=fold(16, .004))
    else:
        def visor(q): return np.where(q[..., 2] > .02, np.minimum(.018-np.abs(q[..., 1]+.004)+np.abs(q[..., 0])*(.12 if t == 1 else .0), 1), -1)
        g.shell((0, 1.683, -.008), (.108, .128, .124), .0105, a, H, mat=mt, cut=lambda q: np.maximum(np.maximum(visor(q)*0-1, -q[..., 1]-.1), np.where((q[..., 2] > .02) & (np.abs(q[..., 0]) < .078), .021-np.abs(q[..., 1]-.002), np.where((q[..., 2] > .04) & (np.abs(q[..., 0]) < .017) & (q[..., 1] < 0), .02, -1))), disp=facet(9, .01) if t == 2 else None)
        g.limb([(0, 1.7, .118), (0, 1.78, .09), (0, 1.822, .0), (0, 1.78, -.1)], [.007, .011, .012, .008], tr, H, mat=tm, k=.004)
        g.limb([(-.095, 1.708, .055), (-.05, 1.712, .108), (0, 1.704, .123), (.05, 1.712, .108), (.095, 1.708, .055)], [.008]*5, tr, H, mat=tm, k=.004)
        g.sym = True
        if t == 1: g.limb([(.1, 1.73, -.01), (.165, 1.77, .0), (.19, 1.85, .02), (.175, 1.92, .05)], [.026, .022, .014, .002], '#e8dcc0', H, mat=(.5, 0, 0), k=.01)
        if t == 2:
            for q in ((.06, .12, .0, .13), (.095, .08, -.03, .11), (.03, .13, .03, .1)): g.crystal((q[0], 1.683+q[1]-.02, q[2]), (q[0]*1.7, 1.683+q[1]+q[3], q[2]-.03), .017, '#bdf0ff', H, mat=(.1, 0, .35), seed=int(q[3]*100))
        if t == 3: g.limb([(.1, 1.72, .03), (.14, 1.78, -.03), (.13, 1.88, -.11)], [.018, .014, .002], tr, H, mat=tm); g.crystal((.107, 1.69, .02), (.13, 1.74, -.0), .014, glow, H, mat=m_glow)
        g.sym = False
        if t == 3: g.crystal((0, 1.76, .1), (0, 1.86, .1), .02, glow, H, mat=m_glow)
    return big(g.build(tris=3600, res=170, edge=.5))

MODELS = {}
for b in (0, 1): MODELS[f'body{b}'] = (base, b); MODELS[f'head{b}'] = (head, b); MODELS[f'brow{b}'] = (brow, b)
for i in range(8): MODELS[f'hair{i}'] = (hair, i)
MODELS['beard'] = (beard,); MODELS['cape'] = (cape,)
for t in range(4): MODELS[f'armor{t}'] = (armor, t); MODELS[f'helm{t}'] = (helm, t)
