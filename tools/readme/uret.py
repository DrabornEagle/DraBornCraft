#!/usr/bin/env python3
# README görsellerini üretir: docs/gorsel/{baslik,muhafizlar,dugme-oyna,dugme-apk,ayrac}.svg
# Yazılar font dosyasından çizgiye çevrilir, bu yüzden her cihazda aynı görünür.
# Çalıştırma: client/ içinde npm ci, sonra python3 tools/readme/uret.py (fonttools, brotli, Pillow gerekir)
import base64, io, math, random
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image

KOK = Path(__file__).resolve().parents[2]
CIK = KOK / 'docs/gorsel'
FD = KOK / 'client/node_modules/@fontsource-variable'
rnd = random.Random(7)


class Yazi:
    def __init__(self, aile, dosya, kalin):
        self.f = []
        for alt in ('latin', 'latin-ext'):
            t = instantiateVariableFont(TTFont(FD / aile / 'files' / f'{dosya}-{alt}-wght-normal.woff2'), {'wght': kalin})
            self.f.append((t, t.getBestCmap(), t.getGlyphSet(), t['head'].unitsPerEm))

    def ciz(self, metin, x, y, boy, hiza='sol', ara=0):
        parca, k = [], 0
        for c in metin:
            for t, cm, gs, em in self.f:
                if ord(c) in cm:
                    break
            else:
                raise ValueError(f'{c!r} fontta yok')
            parca.append((gs, cm[ord(c)], k, boy / em)); k += gs[cm[ord(c)]].width * boy / em + ara
        x -= {'sol': 0, 'orta': (k - ara) / 2, 'sag': k - ara}[hiza]
        d = []
        for gs, ad, dx, s in parca:
            p = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); gs[ad].draw(TransformPen(p, (s, 0, 0, -s, x + dx, y))); d.append(p.getCommands())
        return ''.join(d)


GOTIK, KALIN, NORMAL = Yazi('grenze-gotisch', 'grenze-gotisch', 700), Yazi('exo-2', 'exo-2', 700), Yazi('exo-2', 'exo-2', 500)


def veri(im, tur='webp', kalite=82):
    b = io.BytesIO(); im.save(b, tur, quality=kalite, **({'method': 6} if tur == 'webp' else {}))
    return f'data:image/{tur};base64,' + base64.b64encode(b.getvalue()).decode()


def yaz(ad, w, h, govde, baslik, stil=''):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{baslik}"><title>{baslik}</title><style>{stil}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{govde}</svg>\n'
    (CIK / ad).write_text(s, encoding='utf8'); print(ad, len(s) // 1024, 'KB')


def dag(y, gen, puan, tohum, w=1280, h=560):
    r = random.Random(tohum); n = 2 ** puan; p = [0.0] * (n + 1); a = gen; ad = n
    while ad > 1:
        for i in range(0, n, ad):
            p[i + ad // 2] = (p[i] + p[i + ad]) / 2 + r.uniform(-a, a)
        a *= .52; ad //= 2
    return f'M-40 {h}' + ''.join(f'L{-40 + i * (w + 80) / n:.0f} {y + v:.0f}' for i, v in enumerate(p)) + f'L{w + 40} {h}Z'


# --- Başlık: 2D, 2.5D ve 3D arasında dönüşen yedi bölge bloğu ---
RENK = ['#8fd14f', '#ff9a4a', '#a9e4ff', '#ff5a2a', '#7fbf6a', '#5fffd0', '#4fc7c0']
IKI = dict(A=(-.72, -.72), B=(.72, -.72), C=(.72, .72), D=(-.72, .72), E=(.72, -.72), F=(.72, .72), G=(0, -.72))
IZO = dict(A=(-.87, -.5), B=(0, 0), C=(0, 1), D=(-.87, .5), E=(.87, -.5), F=(.87, .5), G=(0, -1))
UC = dict(A=(-1.05, -.45), B=(.2, -.12), C=(.16, 1.16), D=(-.88, .66), E=(1.0, -.55), F=(.84, .42), G=(-.06, -.84))
YUZ = [('ABCD', 1.0), ('BEFC', .62), ('AGEB', 1.32)]


def ton(r, k):
    v = [int(r[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{max(0, min(255, round(c * k if k <= 1 else c + (255 - c) * (k - 1) * 1.5))):02x}' for c in v)


def blok(cx, cy, s, renk, gec):
    o = []
    for yuz, k in YUZ:
        nk = [' '.join(f'{cx + H[c][0] * s:.1f},{cy + H[c][1] * s:.1f}' for c in yuz) for H in (IKI, IZO, UC)]
        d = ';'.join([nk[0], nk[0], nk[1], nk[1], nk[2], nk[2], nk[0]])
        o.append(f'<polygon points="{nk[1]}" fill="{ton(renk, k)}" stroke="#07130f" stroke-width="2.5" stroke-linejoin="round"><animate attributeName="points" dur="12s" begin="{gec:.2f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.27;.33;.6;.66;.94;1" keySplines="{";".join([".6 0 .2 1"] * 6)}" values="{d}"/></polygon>')
    return ''.join(o)


def baslik():
    W, H = 1280, 560
    logo = Image.open(KOK / 'client/src/ui/logo.webp').convert('RGBA').resize((1000, 350), Image.LANCZOS)
    halka = ''.join(f'<path d="M{math.cos(a) * 214:.1f} {math.sin(a) * 214:.1f}A214 214 0 0 1 {math.cos(a + .2) * 214:.1f} {math.sin(a + .2) * 214:.1f}L{math.cos(a + .2) * 190:.1f} {math.sin(a + .2) * 190:.1f}A190 190 0 0 0 {math.cos(a) * 190:.1f} {math.sin(a) * 190:.1f}Z"/>' for a in (i * math.tau / 24 for i in range(24)) if rnd.random() > .12)
    def catlak(x, y, n, ad, yon):
        d = f'M{x} {y}'
        for _ in range(n): x += yon * rnd.uniform(16, 46); y += rnd.uniform(-34, 40); d += f'L{x:.0f} {y:.0f}'
        return f'<path class="cat" style="animation-delay:{ad}s" pathLength="1" d="{d}"/>'
    kor = ''.join(f'<circle class="kor" style="animation-delay:{-rnd.random() * 9:.1f}s;animation-duration:{rnd.uniform(6, 11):.1f}s" cx="{rnd.uniform(20, W - 20):.0f}" cy="{H - 40}" r="{rnd.uniform(1.4, 3.6):.1f}" fill="{rnd.choice(["#ffc94d", "#ff7a2f", "#4dffd0"])}"/>' for _ in range(34))
    def kirik(x, y, s, r, g):
        return f'<g transform="translate({x} {y})"><g class="yuz" style="animation-delay:{-g}s"><g><polygon points="0,{-s} {s * .8:.0f},{s * .5:.0f} {-s * .7:.0f},{s * .7:.0f}" fill="{r}"/><polygon points="0,{-s} {s * .1:.0f},{s * .2:.0f} {-s * .7:.0f},{s * .7:.0f}" fill="#07130f" opacity=".35"/><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{14 + g * 3}s" repeatCount="indefinite"/></g></g></g>'
    kirikler = ''.join(kirik(*v) for v in [(96, 120, 26, '#4dffd0', 1), (190, 286, 15, '#ffc94d', 3), (1172, 96, 30, '#ff7a2f', 2), (1096, 262, 17, '#4dffd0', 4), (1228, 250, 13, '#a9e4ff', 5), (60, 262, 11, '#ff7a2f', 6)])
    bloklar = ''.join(blok(640 + (i - 3) * 112, 470, 43, RENK[i], -.35 * (6 - i)) for i in range(7))
    etiket = ''
    for i, (t, kt) in enumerate([('2D', '0;.27;.33;.94;1|1;1;.28;.28;1'), ('2.5D', '0;.27;.33;.6;.66;1|.28;.28;1;1;.28;.28'), ('3D', '0;.6;.66;.94;1|.28;.28;1;1;.28')]):
        k, v = kt.split('|'); x, y = 640 + (i - 1) * 86, 398
        etiket += f'<path d="{GOTIK.ciz(t, x, y, 34, "orta")}" fill="#ffc94d" opacity="{1 if i == 1 else .28}"><animate attributeName="opacity" dur="12s" repeatCount="indefinite" keyTimes="{k}" values="{v}"/></path>'
    g = f'''<defs><linearGradient id="gok" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#062a2b"/><stop offset=".45" stop-color="#0f6257"/><stop offset=".72" stop-color="#e08a3f"/><stop offset=".86" stop-color="#ff7a2f"/></linearGradient>
<radialGradient id="isik"><stop offset="0" stop-color="#d8fff2" stop-opacity=".95"/><stop offset=".35" stop-color="#4dffd0" stop-opacity=".5"/><stop offset="1" stop-color="#4dffd0" stop-opacity="0"/></radialGradient>
<linearGradient id="yer" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c2a22"/><stop offset="1" stop-color="#07130f"/></linearGradient><clipPath id="k"><rect width="{W}" height="{H}" rx="26"/></clipPath></defs>
<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="url(#gok)"/><g transform="translate(640 196)"><circle class="nab" r="330" fill="url(#isik)"/><g class="don" fill="#eafff8" opacity=".82">{halka}</g></g>
<g fill="none" stroke="#d8fff2" stroke-width="3" stroke-linejoin="round">{catlak(860, 150, 9, 0, 1)}{catlak(420, 130, 9, 2.2, -1)}{catlak(700, 20, 6, 4.1, 1)}</g>
<path class="d1" d="{dag(330, 74, 6, 5)}" fill="#1c5a4f"/><path class="d2" d="{dag(386, 52, 6, 11)}" fill="#123d35"/><path d="{dag(446, 24, 6, 3)}" fill="url(#yer)"/>{kor}{kirikler}
<g class="logo"><image x="245" y="24" width="790" height="277" href="{veri(logo, kalite=88)}"/></g>{etiket}{bloklar}</g>'''
    yaz('baslik.svg', W, H, g, 'DraBornCraft: 2D, 2.5D ve 3D arasında dönüşen hayatta kalma ve üretim oyunu', '.don{animation:don 60s linear infinite}@keyframes don{to{transform:rotate(360deg)}}.nab{animation:nab 6s ease-in-out infinite}@keyframes nab{50%{transform:scale(1.12);opacity:.75}}.logo{animation:yuz 6s ease-in-out infinite}.yuz{animation:yuz 7s ease-in-out infinite}@keyframes yuz{50%{transform:translateY(-9px)}}.d1{animation:kay 24s ease-in-out infinite}.d2{animation:kay 15s ease-in-out infinite reverse}@keyframes kay{50%{transform:translateX(-26px)}}.cat{stroke-dasharray:1;stroke-dashoffset:1;animation:cat 6.5s ease-out infinite}@keyframes cat{0%{stroke-dashoffset:1;opacity:1}18%{stroke-dashoffset:0;opacity:1}42%,100%{stroke-dashoffset:0;opacity:0}}.kor{opacity:0;animation:kor 8s linear infinite}@keyframes kor{0%{opacity:0;transform:translate(0,0)}12%{opacity:.95}80%{opacity:.5}100%{opacity:0;transform:translate(46px,-420px)}}')


# --- Yedi muhafız ---
BOSS = [('Verdanor', 'Kökler Kralı', 'Filiz Vadisi'), ('Sahruk', 'Kum Yılanı', 'Kızıl Kanyon'), ('Iskaryn', 'Ayna Ejderi', 'Buzul Taç'), ('Ferrox', 'Ocak Devi', 'Kor Ocağı'), ('Mycella', 'Spor Ana', 'Fısıltı Bataklığı'), ('Prizmark', 'Boyut Yargıcı', 'Prizma Yaylası'), ('Kharzul', 'Dünya Yutan', 'Hiçlik Krateri')]


def muhafizlar():
    serit = Image.open(KOK / 'client/src/ui/muhafiz.webp').convert('RGB'); b = serit.height; w, h, a = 285, 330, 20; o = []
    kh = Image.open(KOK / 'client/public/assets/ui/kapak.jpg').convert('RGB').crop((436, 128, 1000, 448))
    for i, (ad, un, yer) in enumerate(BOSS):
        x, y = (i % 4) * (w + a), (i // 4) * (h + a); g = w if i < 6 else 2 * w + a; r = RENK[i]
        im = veri(serit.crop((i * b, 0, i * b + b, b)).resize((w, w), Image.LANCZOS)) if i < 6 else veri(kh.resize((g, round(g * 320 / 564)), Image.LANCZOS), kalite=86)
        boy = w if i < 6 else round(g * 320 / 564)
        o.append(f'<g transform="translate({x} {y})"><clipPath id="c{i}"><path d="M18 0H{g}V{h - 18}L{g - 18} {h}H0V18Z"/></clipPath><g clip-path="url(#c{i})"><rect width="{g}" height="{h}" fill="#0a211b"/><g class="res" style="transform-origin:{g / 2}px {boy / 2}px;animation-delay:{-i * 1.3}s"><image width="{g}" height="{boy}" href="{im}"/></g><rect y="{h - 150}" width="{g}" height="150" fill="url(#alt)"/><rect class="par" style="animation-delay:{i * .55}s" x="-120" y="-40" width="70" height="{h + 80}" fill="#fff" opacity=".16" transform="skewX(-18)"/></g><path class="cer" style="animation-delay:{-i * .8}s" d="M18 1.5H{g - 1.5}V{h - 18}L{g - 18} {h - 1.5}H1.5V18Z" fill="none" stroke="{r}" stroke-width="3"/><path d="{GOTIK.ciz(ad, 18, h - 52, 42)}" fill="#fff4dc"/><path d="{KALIN.ciz(un, 18, h - 22, 19)}" fill="{r}"/><path d="{NORMAL.ciz(yer, g - 18, h - 22, 15, "sag")}" fill="#c6dad1"/></g>')
    yaz('muhafizlar.svg', 4 * w + 3 * a, 2 * h + a, '<defs><linearGradient id="alt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07130f" stop-opacity="0"/><stop offset=".62" stop-color="#07130f" stop-opacity=".9"/><stop offset="1" stop-color="#07130f"/></linearGradient></defs>' + ''.join(o), 'Yedi muhafız: ' + ', '.join(f'{a} ({u}, {y})' for a, u, y in BOSS), '.res{animation:res 9s ease-in-out infinite}@keyframes res{50%{transform:scale(1.07)}}.cer{animation:cer 5.6s ease-in-out infinite}@keyframes cer{50%{opacity:.35}}.par{animation:par 7.5s ease-in-out infinite}@keyframes par{0%,55%{transform:skewX(-18deg) translateX(0)}85%,100%{transform:skewX(-18deg) translateX(900px)}}')


def dugme(ad, ust, alt, r1, r2, yazi, simge):
    W, H = 460, 104
    g = f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{r1}"/><stop offset="1" stop-color="{r2}"/></linearGradient><clipPath id="k"><path d="M20 4H456V80L436 100H4V24Z"/></clipPath></defs><path d="M20 4H456V80L436 100H4V24Z" fill="url(#g)"/><g clip-path="url(#k)"><rect class="p" x="-110" y="-20" width="60" height="150" fill="#fff" opacity=".4"/></g><g transform="translate(58 52)" fill="{yazi}" class="s">{simge}</g><path d="{GOTIK.ciz(ust, 104, 52, 38)}" fill="{yazi}"/><path d="{KALIN.ciz(alt, 105, 78, 17)}" fill="{yazi}" opacity=".85"/>'
    yaz(ad, W, H, g, ust, '.p{animation:p 4.5s ease-in-out infinite}@keyframes p{0%,50%{transform:skewX(-20deg) translateX(0)}90%,100%{transform:skewX(-20deg) translateX(660px)}}.s{animation:s 2.6s ease-in-out infinite}@keyframes s{50%{translate:0 -4px}}')


def ayrac():
    r = random.Random(4); x, d = 0, 'M0 20'
    while x < 1200: x += r.uniform(18, 60); d += f'L{min(x, 1200):.0f} {20 + r.uniform(-13, 13):.0f}'
    yaz('ayrac.svg', 1200, 40, f'<defs><linearGradient id="g"><stop offset="0" stop-color="#4dffd0"/><stop offset=".5" stop-color="#ffc94d"/><stop offset="1" stop-color="#ff7a2f"/></linearGradient></defs><path d="{d}" fill="none" stroke="url(#g)" stroke-width="3" stroke-linejoin="round" opacity=".45"/><path class="i" pathLength="1" d="{d}" fill="none" stroke="url(#g)" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>', '', '.i{stroke-dasharray:.12 1;stroke-dashoffset:.12;animation:i 5s linear infinite}@keyframes i{to{stroke-dashoffset:-1}}')


if __name__ == '__main__':
    baslik(); muhafizlar(); ayrac()
    dugme('dugme-oyna.svg', 'Tarayıcıda oyna', 'Kurulum yok, hemen başla', '#ffb25a', '#ff5a2a', '#2a0f04', '<path d="M-16 -24L26 0L-16 24Z"/>')
    dugme('dugme-apk.svg', 'Android APK', 'Kendini güncelleyen launcher', '#8fffe2', '#1fb894', '#04231c', '<path d="M-6 -26H6V-2H20L0 20L-20 -2H-6Z"/><rect x="-22" y="24" width="44" height="6"/>')
