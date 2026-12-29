"""3B logo: yontulmuş taş harfler, altın kenar, kristal kırıklar."""
from sdf import *
from scipy.ndimage import distance_transform_edt
from PIL import Image, ImageDraw, ImageFont
from bosses import GL, noisecol
from nature import R0
import os
def font_path():
    here = os.path.dirname(os.path.abspath(__file__)); return os.path.join(here, 'logo.ttf')
def field(txt, size=300, track=6):
    f = ImageFont.truetype(font_path(), size); 
    try: f.set_variation_by_axes([850])
    except Exception: pass
    w = int(sum(f.getlength(c)+track for c in txt))+80; im = Image.new('L', (w, size+140), 0); d = ImageDraw.Draw(im); x = 40; cen = []
    for c in txt: d.text((x, 40), c, 255, font=f); cen.append(x+f.getlength(c)/2); x += f.getlength(c)+track
    a = np.array(im) > 127; ys, xs = np.where(a); a = a[ys.min()-30:ys.max()+30, xs.min()-30:xs.max()+30]
    return (distance_transform_edt(~a)-distance_transform_edt(a)).astype(F)
def text(g, txt, H, cx, cy, z, depth, color, col2, mat, grow=0, bev=.05, disp=None, amp=1, glow=None):
    D = field(txt); s = H/(D.shape[0]-60); W = D.shape[1]*s; h2 = D.shape[0]*s
    def fn(p):
        u = (p[..., 0]-cx+W/2)/s; v = (cy+h2/2-p[..., 1])/s
        d2 = map_coordinates(D, np.stack([v.ravel(), u.ravel()]), order=1, mode='nearest').reshape(u.shape)*s-grow; dz = np.abs(p[..., 2]-z)-depth
        b = bev; q = np.maximum(d2+b, 0)+np.maximum(dz+b, 0)-b; return np.maximum(np.maximum(d2, dz), q*.72).astype(F)
    lo = (cx-W/2-.05-grow, cy-h2/2-.05-grow, z-depth); hi = (cx+W/2+.05+grow, cy+h2/2+.05+grow, z+depth); g.add(fn, lo, hi, color, 'root', mat=mat, disp=disp, col2=col2, cfn=noisecol(2.6, 3) if col2 else None, k=.006)
def logo():
    g = Sculpt(R0, (3, 13, .9)); top = lambda P, N: np.clip((P[:, 1]+.75)*.8+fbm(P*2.5, 3, 2)*.35, 0, 1)
    text(g, 'DraBorn', 1.75, 0, .82, 0, .3, '#c8bfae', '#8f8371', (.85, 0, 0), bev=.09, disp=lambda p, d: cracks(1.6, .06, .07, 2)(p, d)+fbm(p*7, 2, 1)*.012)
    text(g, 'DraBorn', 1.75, 0, .82, -.12, .22, '#e0a23c', None, (.28, 1, 0), grow=.085, bev=.05)
    text(g, 'CRAFT', 1.12, 0, -.78, .12, .24, '#f2500f', '#ff9320', (.12, .1, .2), bev=.08, disp=facet(3.5, .05, 3))
    text(g, 'CRAFT', 1.12, 0, -.78, -.02, .2, '#1d3a3c', None, (.35, .7, 0), grow=.075, bev=.05)
    rng = np.random.RandomState(5)
    for s in (-1, 1):
        for i in range(7): y = -.8+i*.1-.12*i; x = s*(2.15+i*.2); L = 1.15-.12*i; g.crystal((x, -.8, -.1), (x+s*(.35+.12*i), -.8+L, -.15+rng.uniform(-.1, .15)), .15-.01*i, ['#4dffd8', '#ffd23f', '#ff6b57'][i % 3], 'root', mat=(.06, 0, .3), seed=i+3+s, k=.004)
        g.limb([(s*1.85, -1.2, -.05), (s*2.7, -1.12, -.05), (s*3.5, -.72, -.05), (s*3.95, -.05, -.05)], [.07, .09, .07, .01], '#e0a23c', 'root', mat=(.28, 1, 0), k=.02)
    return g.build(tris=42000, res=520, edge=.55, cav=.6)
MODELS = dict(logo=(logo,))
