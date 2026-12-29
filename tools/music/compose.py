"""DraBornCraft müzikleri: beste kodla yazılır, çalgılar fluidsynth, vurmalılar ve sinematik katmanlar numpy ile üretilir.
Kullanım: python3 compose.py [parça…]"""
import numpy as np, mido, subprocess, sys, os, tempfile
from scipy.signal import fftconvolve, butter, sosfilt
from multiprocessing import Pool
SR = 44100; SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../client/public/assets/muzik')
SC = dict(minor=[0,2,3,5,7,8,10], harm=[0,2,3,5,7,8,11], dorian=[0,2,3,5,7,9,10], major=[0,2,4,5,7,9,11], mixo=[0,2,4,5,7,9,10], hicaz=[0,1,4,5,7,8,10], phryg=[0,1,3,5,7,8,10], lydian=[0,2,4,6,7,9,11], locr=[0,1,3,5,6,8,10])
THEME = [(-3,1.5),(0,.5),(2,1),(1,1),(0,2),(-2,1),(-1,1),(-3,1.5),(-1,.5),(2,1),(3,1),(1,3),(-1,1),(0,1.5),(1,.5),(2,1),(4,1),(5,2),(4,1),(3,1),(4,1.5),(3,.5),(2,1),(1,1),(0,4)]; THC = [0,5,2,6,0,3,4,0]
ST, TR, PZ, HA, TI, CH, OO, TP, TB, HN, BR, OB, EH, BN, FL, SH, CE, MU, GL, BE, MA, SA, VC, CB, PI, OR, GTR, DST, SQ, SW, PAD, BOW, SI, SHN, SAN, VN = 48,44,45,46,47,52,53,56,57,60,61,68,69,70,73,77,8,10,9,14,12,11,42,43,0,19,29,30,80,81,89,92,104,111,15,40

class Song:
    def __init__(s, bpm, root, scale, bar=4, seed=1):
        s.bpm, s.root, s.sc, s.bar, s.ev, s.fx, s.t0, s.r = bpm, root, SC[scale], bar, [], [], 0, np.random.default_rng(seed); s.ch = {}
    def n(s, d, o=0): return s.root + 12*o + 12*(d//7) + s.sc[d % 7]
    def note(s, prog, p, t, d, v, pan=64):
        k = (prog, pan)
        if k not in s.ch: s.ch[k] = len(s.ch)
        j = s.r.uniform(-.012, .012); s.ev.append((s.ch[k], int(np.clip(p, 12, 115)), max(0, s.t0 + t + j), d, int(np.clip(v + s.r.uniform(-5, 5), 8, 127))))
    def go(s, bars): s.t0 += bars * s.bar
    def pad(s, prog, ch, o=0, v=60, pan=64, vo=(0, 2, 4), L=1):
        for i, c in enumerate(ch):
            for k in vo: s.note(prog, s.n(c + k, o), i*s.bar*L, s.bar*L*1.02, v, pan)
    def ost(s, prog, ch, pat, step=.5, o=0, v=62, pan=64, ln=.9, acc=4):
        n = int(round(s.bar/step))
        for i, c in enumerate(ch):
            for j in range(n):
                q = pat[(j) % len(pat)]
                if q is None: continue
                s.note(prog, s.n(c + q, o), i*s.bar + j*step, step*ln, v + (12 if j % acc == 0 else 0), pan)
    def bass(s, prog, ch, rh=(0,), o=-2, v=80, ln=None, pan=64):
        for i, c in enumerate(ch):
            for j, t in enumerate(rh): e = rh[j+1] if j+1 < len(rh) else s.bar; s.note(prog, s.n(c, o), i*s.bar + t, ln or (e - t)*.95, v, pan)
    def mel(s, progs, m, o=0, v=84, harm=None, t=0, leg=1.03, pan=64):
        T = t
        for d, l in m:
            if d is not None:
                for p in (progs if isinstance(progs, tuple) else (progs,)):
                    s.note(p, s.n(d, o), T, l*leg, v, pan)
                    if harm: s.note(p, s.n(d + harm, o), T, l*leg, v*.8, pan)
            T += l
    def hit(s, name, bars, pat, step=.5, g=1., pan=0.):
        for i in range(bars):
            for j, c in enumerate(pat):
                if c != '.': s.fx.append((name, s.t0 + i*s.bar + j*step, g * (1. if c == 'X' else .6 if c == 'x' else .32), pan))
    def one(s, name, t, g=1., pan=0.): s.fx.append((name, s.t0 + t, g, pan))

# --- Vurmalı ve sinematik sesler -------------------------------------------------
def env(n, a, d): t = np.arange(n)/SR; return np.minimum(t/a, 1) * np.exp(-t/d)
def bp(x, lo, hi): return sosfilt(butter(2, [lo/(SR/2), min(hi/(SR/2), .99)], 'band', output='sos'), x)
RN = np.random.default_rng(3)
def S_taiko(f=62): n = int(SR*1.4); t = np.arange(n)/SR; ph = 2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t/.035)))/SR; return np.tanh((np.sin(ph)*np.exp(-t/.36) + bp(RN.standard_normal(n), 120, 900)*np.exp(-t/.05)*.9)*1.6)*.8
def S_boom(): n = int(SR*3.6); t = np.arange(n)/SR; return np.tanh((np.sin(2*np.pi*np.cumsum(34*(1+2.4*np.exp(-t/.07)))/SR)*np.exp(-t/1.1) + bp(RN.standard_normal(n), 30, 300)*np.exp(-t/.5)*1.2)*1.7)*.85
def S_snare(): n = int(SR*.5); t = np.arange(n)/SR; return (bp(RN.standard_normal(n), 700, 7000)*np.exp(-t/.09) + np.sin(2*np.pi*190*t)*np.exp(-t/.06)*.5)*.7
def S_anvil():
    n = int(SR*1.6); t = np.arange(n)/SR; return sum(np.sin(2*np.pi*f*t + p)*np.exp(-t/d)*a for f, d, a, p in ((831,.5,.4,0),(1377,.4,.35,1),(2213,.28,.3,2),(3491,.2,.25,3),(5210,.09,.3,0)))*.55 + bp(RN.standard_normal(n), 2000, 9000)*np.exp(-t/.02)*.6
def S_dum(): n = int(SR*.7); t = np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(88*(1+.6*np.exp(-t/.03)))/SR)*np.exp(-t/.17)*.95
def S_tek(): n = int(SR*.25); t = np.arange(n)/SR; return (np.sin(2*np.pi*620*t)*np.exp(-t/.03) + bp(RN.standard_normal(n), 1800, 8000)*np.exp(-t/.022))*.55
def S_zil(): n = int(SR*.7); t = np.arange(n)/SR; return sum(np.sin(2*np.pi*f*t)*np.exp(-t/.22) for f in (4210, 5630, 7340))*.12
def S_hat(): n = int(SR*.12); t = np.arange(n)/SR; return bp(RN.standard_normal(n), 6000, 15000)*np.exp(-t/.025)*.5
def S_kick(): n = int(SR*.45); t = np.arange(n)/SR; return np.tanh(np.sin(2*np.pi*np.cumsum(48*(1+5*np.exp(-t/.018)))/SR)*np.exp(-t/.16)*1.8)*.85
def S_wood(): n = int(SR*.3); t = np.arange(n)/SR; return (np.sin(2*np.pi*410*t)*np.exp(-t/.045) + np.sin(2*np.pi*1130*t)*np.exp(-t/.02)*.6)*.7
def S_cym(): n = int(SR*3.2); t = np.arange(n)/SR; return bp(RN.standard_normal(n), 3000, 14000)*np.exp(-t/.9)*.5
def S_rise(): n = int(SR*3.); t = np.arange(n)/SR; x = RN.standard_normal(n); return bp(x, 500, 9000)*(t/3)**3*.5 + np.sin(2*np.pi*np.cumsum(120*2**(t*1.1))/SR)*(t/3)**2*.18
def S_rev(): return S_cym()[::-1]*.9
def braam(f):
    n = int(SR*3.4); t = np.arange(n)/SR; x = sum(((t*f*k*(1+d)) % 1 - .5) for k in (1, 2, .5) for d in (-.004, .003, .0)); c = 300 + 2600*np.exp(-t/.55); y = np.zeros(n); a = np.exp(-2*np.pi*c/SR); s = 0.; s2 = 0.
    for i in range(0, n, 64):
        k = a[i]; seg = x[i:i+64]; o = np.empty(len(seg))
        for j, q in enumerate(seg): s = q + (s - q)*k; s2 = s + (s2 - s)*k; o[j] = s2
        y[i:i+64] = o
    return np.tanh(y*1.2*np.minimum(t/.02, 1)*np.exp(-t/1.2))*.75
def drone(f, sec):
    n = int(SR*sec); t = np.arange(n)/SR; x = sum(np.sin(2*np.pi*f*k*t + .8*np.sin(2*np.pi*(.07*k)*t))/k for k in (1, 2, 3, 5)); return x*np.minimum(t/2, 1)*np.minimum((sec - t)/2, 1)*.22
FX = {}
def fx(name):
    if name not in FX: FX[name] = braam(float(name[5:])) if name.startswith('braam') else drone(float(name[5:].split('_')[0]), float(name.split('_')[1])) if name.startswith('drone') else (S_taiko(46) if name == 'taikoL' else globals()['S_' + name]())
    return FX[name]

def render(s, name, wet=.26, gain=1., lead=None):
    spb = 60/s.bpm; L = int(round(s.t0*spb*SR)); tail = int(SR*5); tot = L + tail; mf = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(s.bpm)))
    chs = [c for c in range(64) if c % 16 != 9]; ports = {}; E = []
    parts = {}
    for (prog, pan), i in s.ch.items(): parts.setdefault(i // 15, []).append((prog, pan, i))
    mix = np.zeros((tot, 2))
    for g, lst in parts.items():
        mf = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(s.bpm))); E = []; cm = {}
        for q, (prog, pan, i) in enumerate(lst): c = chs[q]; cm[i] = c; E += [(0, 0, mido.Message('program_change', channel=c, program=prog)), (0, 0, mido.Message('control_change', channel=c, control=10, value=pan)), (0, 0, mido.Message('control_change', channel=c, control=91, value=0)), (0, 0, mido.Message('control_change', channel=c, control=93, value=0))]
        for i, p, t, d, v in s.ev:
            if i in cm: E += [(int(t*480), 2, mido.Message('note_on', channel=cm[i], note=p, velocity=v)), (int((t + d)*480), 1, mido.Message('note_off', channel=cm[i], note=p))]
        E.sort(key=lambda e: (e[0], e[1])); last = 0
        for t, _, m in E: tr.append(m.copy(time=t - last)); last = t
        with tempfile.TemporaryDirectory() as td:
            mf.save(td + '/a.mid'); subprocess.run(['fluidsynth', '-ni', '-g', '.5', '-r', str(SR), '-R', '0', '-C', '0', '-o', 'synth.polyphony=512', '-T', 'raw', '-O', 'float', '-F', td + '/a.raw', SF, td + '/a.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            a = np.fromfile(td + '/a.raw', np.float32).reshape(-1, 2)[:tot]; mix[:len(a)] += a
    P = np.zeros((tot, 2))
    for nm, t, g, pan in s.fx:
        x = fx(nm)*g; i = int(t*spb*SR); x = x[:max(0, tot - i)]; P[i:i+len(x), 0] += x*np.sqrt(.5*(1 - pan)); P[i:i+len(x), 1] += x*np.sqrt(.5*(1 + pan))
    rms = np.sqrt((mix**2).mean()); mix *= .13/max(rms, 1e-6); dry = mix + P*.62
    n = int(SR*2.8); t = np.arange(n)/SR; r = np.random.default_rng(8); ir = np.stack([bp(r.standard_normal(n), 180, 5200)*np.exp(-t/.62)*np.minimum(t/.02, 1) for _ in range(2)], 1); ir /= np.sqrt((ir**2).sum(0))
    w = np.stack([fftconvolve(dry[:, k], ir[:, k])[:tot] for k in (0, 1)], 1); y = dry + w*wet; y[:tail] += y[L:L+tail]; y = y[:L]
    m = y.mean(1); g = np.sqrt(np.maximum(fftconvolve(m*m, np.ones(8820)/8820, 'same'), 1e-6)); y *= (np.minimum(1, (.17/g)**.42)*1.0)[:, None]; y = np.tanh(y*2.3*gain)*.86
    os.makedirs(OUT, exist_ok=True); pc = (np.clip(y, -1, 1)*32767).astype(np.int16).tobytes()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'bass=g=2:f=90,treble=g=1.5:f=6500,loudnorm=I=-15:TP=-1.2:LRA=11', '-ar', str(SR), '-c:a', 'libmp3lame', '-q:a', '4.5', '-map_metadata', '-1', f'{OUT}/{name}.mp3'], input=pc, check=True); return name, round(L/SR, 2)

# --- Besteler ---------------------------------------------------------------------
def launcher():
    s = Song(84, 62, 'minor', seed=2); q = THC
    s.one('drone73.4_24', 0, 1); s.pad(PAD, [0, 5], -1, 46); s.ost(HA, [0, 0, 5, 5], [0, 2, 4, 7, 9, 7, 4, 2], .5, 0, 58, 40); s.mel(EH, [(-3,1.5),(0,.5),(2,2),(1,1.5),(0,.5),(-2,2),(-3,3),(-1,1),(0,4)], 0, 74); s.one('rise', 12.6, .8); s.go(4)
    s.one('boom', 0, 1); s.one('cym', 0, .6); s.pad(ST, q, -1, 60, 50); s.ost(VC, q, [0, 4, 7, 4, 9, 7, 4, 2], .5, -1, 66, 80); s.bass(CB, q, (0, 2.5), -2, 74); s.mel(HN, THEME, 0, 88, pan=54); s.hit('taiko', 8, 'x.....x.', .5, .5); s.ost(HA, q, [0, 2, 4, 7, 9, 11, 9, 7], .5, 0, 48, 34); s.one('rise', 28.4, 1); s.go(8)
    for rep in range(2):
        s.one('boom', 0, 1.1); s.one('cym', 0, 1); s.pad(CH, q, 0, 74, 64); s.pad(ST, q, -1, 78, 44); s.ost(VC, q, [0, 0, 7, 0, 4, 0, 7, 4, 0, 0, 7, 0, 9, 7, 4, 2], .25, -1, 74, 84); s.ost(ST, q, [7, 7, 9, 7, 11, 9, 7, 4], .25, 0, 52, 30); s.bass(CB, q, (0, 1.5, 3), -2, 92); s.bass(TB, q, (0, 1.5, 3), -1, 84); s.pad(BR, q, -1, 70, 74, (0, 4)); s.mel((TP, HN), THEME, 0 if rep == 0 else 0, 104, pan=70)
        if rep: s.mel((ST, FL), THEME, 1, 92, pan=48); s.pad(BE, [0, 5, 2, 6, 0, 3, 4, 0], 0, 50, 90, (0,))
        s.hit('taiko', 8, 'X..x..X.x.X.xxXx', .25, .72, -.2); s.hit('taikoL', 8, 'X.....X.', .5, .8, .2); s.hit('snare', 8, '....X.......X.xx', .25, .26, .1); s.one('cym', 16, .8); s.one('rise', 28.4, .9); s.go(8)
    B = [5, 6, 0, 0, 3, 5, 4, 4]; s.one('boom', 0, .8); s.pad(CH, B, 0, 58); s.pad(PAD, B, -1, 60); s.ost(HA, B, [0, 4, 7, 9, 11, 9, 7, 4], .5, 0, 62, 40); s.ost(CE, B, [7, None, 11, None, 9, None, 4, None], .5, 1, 44, 92); s.mel(VN, [(5,3),(4,1),(6,3),(4,1),(7,4),(4,2),(2,2),(3,3),(2,1),(0,2),(2,2),(1,4),(1,3),(None,1)], 0, 84, pan=58); s.bass(VC, B, (0,), -1, 66); s.one('rise', 28.4, 1.1); s.go(8)
    s.one('boom', 0, 1.2); s.one('braam36.7', 0, .8); s.one('cym', 0, 1); s.pad(CH, q, 0, 88, 64); s.pad(CH, q, 1, 58, 84); s.pad(ST, q, 0, 82, 40); s.ost(VC, q, [0, 0, 7, 0, 4, 0, 7, 4, 0, 0, 7, 0, 9, 7, 4, 2], .25, -1, 80, 84); s.bass(TB, q, (0, .75, 1.5, 3), -1, 94); s.bass(CB, q, (0, .75, 1.5, 3), -2, 98); s.mel((TP, HN, ST), THEME, 0, 112, harm=2, pan=66); s.mel((ST, OB), THEME, 1, 90, pan=44); s.hit('taiko', 8, 'X.xXx.X.x.XxX.Xx', .25, .85, -.2); s.hit('taikoL', 8, 'X..X..X.', .5, .95, .2); s.hit('snare', 8, '....X..x....X.xx', .25, .32); s.one('cym', 16, .9); s.go(8); return render(s, 'launcher')
def gun():
    s = Song(76, 67, 'major', seed=4); A = [0, 4, 5, 3, 0, 4, 3, 4]; B = [5, 3, 0, 4, 5, 3, 1, 4]; m1 = [(4,2),(2,1),(1,1),(1,1.5),(2,.5),(4,2),(5,2),(4,1),(2,1),(3,3),(1,1),(2,2),(4,1),(7,1),(6,1.5),(5,.5),(4,2),(5,1),(4,1),(3,1),(2,1),(1,4)]; m2 = [(7,1.5),(6,.5),(5,2),(5,1.5),(4,.5),(3,2),(4,1),(2,1),(0,1),(2,1),(1,3),(None,1),(2,1.5),(4,.5),(7,2),(6,1),(5,1),(3,2),(3,1),(4,1),(5,1),(3,1),(4,4)]
    s.ost(HA, A[:4], [0, 4, 7, 9, 11, 9, 7, 4], .5, -1, 56, 44); s.pad(PAD, A[:4], -1, 44); s.go(4)
    s.ost(HA, A, [0, 4, 7, 9, 11, 9, 7, 4], .5, -1, 58, 44); s.pad(ST, A, -1, 44, 80); s.mel(FL, m1, 0, 76, pan=56); s.bass(VC, A, (0,), -2, 54); s.go(8)
    s.ost(HA, B, [0, 2, 4, 7, 9, 7, 4, 2], .5, -1, 60, 44); s.pad(ST, B, -1, 56, 80); s.mel(OB, m2, 0, 74, pan=72); s.mel(CE, [(None,2)] + [(7,1),(9,1),(11,2),(None,2)]*5, 0, 40, pan=96); s.bass(VC, B, (0, 2), -2, 62); s.hit('taiko', 8, 'x.......', .5, .16); s.go(8)
    s.pad(ST, A, -1, 68, 50); s.pad(CH, A, 0, 36); s.ost(HA, A, [0, 4, 7, 9, 11, 14, 11, 9], .5, -1, 62, 40); s.ost(PZ, A, [0, None, 4, None, 7, None, 4, None], .5, -1, 60, 84); s.mel((HN, FL), m1, 0, 82, pan=60); s.bass(CB, A, (0, 2), -2, 74); s.hit('taiko', 8, 'x...x.x.', .5, .22); s.hit('taikoL', 8, 'x.......', .5, .3); s.go(8)
    s.pad(ST, B, 0, 62, 50); s.ost(VC, B, [0, 4, 7, 4], .5, -1, 60, 84); s.mel((VN, ST), m2, 0, 86, harm=-2, pan=58); s.mel(HN, [(0,4),(-2,4),(0,4),(-1,4),(0,4),(-2,4),(-1,4),(-1,4)], 0, 64, pan=80); s.bass(CB, B, (0, 1.5, 3), -2, 76); s.hit('taiko', 8, 'x..x..x.', .5, .28); s.one('cym', 0, .35); s.go(8)
    s.ost(HA, [0, 5, 3, 4], [0, 4, 7, 9, 11, 9, 7, 4], .5, -1, 54, 44); s.pad(PAD, [0, 5, 3, 4], -1, 46); s.mel(EH, [(4,1.5),(7,.5),(9,1),(8,1),(7,2),(5,1),(6,1),(4,3),(3,1),(4,4)], -1, 64); s.go(4); return render(s, 'gun', .36, .85)
def gece():
    s = Song(62, 57, 'minor', seed=5); A = [0, 5, 3, 6, 0, 2, 5, 4]; m = [(4,3),(2,1),(5,2),(4,2),(3,3),(2,1),(1,4),(2,2),(4,1),(7,1),(6,2),(4,2),(5,1),(4,1),(2,2),(1,4)]
    s.one('drone55_62', 0, .5)
    for k in range(3):
        s.ost(PI, A, [0, 4, 7, 9, 7, 4, 11, 7], .5, 0, 42 + 4*k, 50); s.pad(PAD, A, 0, 40, 64); s.bass(CB, A, (0,), -1, 40)
        if k == 0: s.mel(CE, m, 1, 46, pan=84)
        if k == 1: s.mel(VC, m, 0, 72, pan=58); s.pad(ST, A, 0, 38, 90)
        if k == 2: s.mel(SH, m, 1, 52, pan=70); s.pad(CH, A, 0, 42); s.mel(CE, [(None,3),(11,.5),(9,.5)]*8, 1, 34, pan=100)
        s.go(8)
    return render(s, 'gece', .5, .75)
def verdanor():
    s = Song(96, 50, 'dorian', seed=6); q = [0, 0, 6, 0, 3, 3, 6, 4]; R = [0, None, 0, 2, 0, None, 4, None]; m = [(0,1.5),(2,.5),(4,2),(3,1),(2,1),(0,2),(-1,1.5),(1,.5),(3,2),(2,1),(1,1),(0,2),(3,1.5),(5,.5),(7,2),(6,1),(5,1),(3,2),(6,1),(5,1),(4,1),(1,1),(4,4)]
    s.one('drone36.7_20', 0, 1.2); s.hit('wood', 8, 'x..x..x.x.x..x..', .25, .4, .4); s.hit('taikoL', 8, 'X.......', .5, .9); s.ost(CB, q, R, .5, -1, 80); s.mel(SH, [(None,4),(4,3),(3,1),(2,2),(0,2),(None,4),(5,3),(4,1),(2,4),(1,2),(2,2),(0,4)], 1, 62, pan=40); s.go(8)
    for k in range(3):
        s.one('boom', 0, 1); s.one('cym', 0, .7); s.ost(VC, q, [0, 0, 4, 0, 0, 2, 0, 4], .5, 0, 86, 80); s.ost(CB, q, R, .5, -1, 92); s.bass(TB, q, (0, 1.5), -0, 84, .8); s.mel((HN, BR), m, 0, 98, pan=56); s.hit('taiko', 8, 'X..xX.x.X.xxX.x.', .25, .75, -.2); s.hit('taikoL', 8, 'X...X.X.', .5, .85, .2); s.hit('wood', 8, 'x.xx..x.x.x..xx.', .25, .34, .4)
        if k: s.pad(CH, q, 1, 70); s.ost(ST, q, [7, 9, 11, 9], .25, 0, 58, 36)
        if k == 2: s.mel((ST, TP), m, 1, 92, harm=2, pan=72); s.hit('snare', 8, '....X..x....X.xx', .25, .3)
        s.one('rise', 28.6, .8); s.go(8)
        if k == 1: s.pad(TR, [0, 1, 3, 1], 0, 78); s.bass(TI, [0, 1, 3, 1], (0, .5, 1, 2, 2.5, 3), -1, 88, .4); s.one('braam36.7', 0, .9); s.one('braam36.7', 8, .9); s.mel(BN, [(0,.5),(2,.5),(3,1),(2,.5),(0,.5),(-1,1)]*4, 0, 86, pan=80); s.one('rise', 12, 1); s.go(4)
    return render(s, 'verdanor')
def sahruk():
    s = Song(128, 50, 'hicaz', seed=7); q = [0, 0, 1, 0, 3, 3, 1, 0]; D = 'X.x.xX..X.x.x.x.'; m = [(4,1),(5,.5),(4,.5),(3,.5),(2,.5),(1,1),(2,1.5),(1,.5),(0,2),(4,1),(5,.5),(6,.5),(7,2),(6,.5),(5,.5),(4,1),(5,.5),(4,.5),(2,1),(3,1),(4,.5),(5,.5),(6,1),(5,1),(4,1),(3,.5),(2,.5),(3,1),(2,.5),(1,.5),(0,.5),(1,.5),(2,2),(0,4)]
    s.one('drone36.7_16', 0, 1.1); s.hit('dum', 8, 'X.....X.X.......', .25, .7); s.hit('tek', 8, '..x.x...x.x.x.xx', .25, .5, .3); s.mel(SHN, [(4,2),(5,1),(4,1),(3,1),(2,1),(1,2),(0,4),(None,4),(4,1.5),(6,.5),(7,2),(6,1),(5,1),(4,2),(2,2),(1,2),(0,4)], 1, 72, pan=50); s.ost(SI, q, [0, None, 0, 4, 0, None, 1, 2], .5, 0, 66, 84); s.go(8)
    for k in range(4):
        s.one('boom', 0, .9); s.ost(ST, q, [0, 0, 1, 0, 2, 0, 1, 0], .25, 0, 72, 84); s.ost(CB, q, [0, None, None, 0, None, 0, 0, None], .5, -1, 96); s.hit('dum', 8, D, .25, .9, -.1); s.hit('tek', 8, '..x...xx..x.x.xx', .25, .7, .35); s.hit('zil', 8, 'x...x...x...x...', .25, .7, -.4); s.hit('taikoL', 8, 'X.......X..X....', .25, .9)
        lead = [(SHN,), (ST, SAN), (SHN, TP), (ST, BR, SHN)][k]; s.mel(lead, m, 1 if k < 3 else 1, 90 + 5*k, pan=58)
        if k > 0: s.pad(BR, q, 0, 74, 40, (0, 4))
        if k > 1: s.pad(CH, q, 1, 72); s.hit('taiko', 8, 'X..x..x.X..x.xxx', .25, .7, .2)
        s.one('cym', 0, .7); s.one('rise', 27.5, .8); s.go(8)
        if k == 1: s.ost(SAN, [0, 1, 0, 1], [0, 1, 2, 3, 4, 3, 2, 1, 0, 2, 4, 7, 4, 2, 1, 0], .25, 1, 80, 90); s.bass(CB, [0, 1, 0, 1], (0, 1.5, 3), -1, 96); s.hit('dum', 4, 'X.X.X.X.X.X.X.X.', .25, .7); s.one('braam36.7', 0, .9); s.one('braam38.9', 8, .9); s.one('rise', 9, 1); s.go(4)
    return render(s, 'sahruk', .2)
def iskaryn():
    s = Song(150, 52, 'harm', bar=3, seed=8); q = [0, 0, 5, 5, 3, 3, 4, 4, 0, 0, 2, 2, 5, 3, 4, 4]; m = [(4,2),(7,1),(6,2),(4,1),(5,3),(None,1),(2,1),(5,1),(3,2),(7,1),(5,2),(3,1),(4,3),(1,3),(4,2),(7,1),(9,2),(8,1),(9,3),(4,3),(7,1),(6,1),(5,1),(5,1),(4,1),(3,1),(4,6)]
    s.one('drone41.2_18', 0, .8); s.ost(CE, q, [0, 2, 4, 7, 4, 2], .5, 1, 60, 90); s.pad(BOW, q, 0, 56); s.mel(MU, m, 1, 58, pan=44); s.go(16)
    for k in range(3):
        s.one('boom', 0, 1); s.one('cym', 0, .9); s.ost(ST, q, [0, 2, 4, 7, 9, 7, 4, 7, 4, 2, 0, 2], .25, 0, 70, 84, acc=6); s.ost(CE, q, [7, 9, 11, 14, 11, 9], .5, 1, 52, 96); s.bass(CB, q, (0, 1.5, 2), -1, 94, .5); s.pad(CH, q, 1, 74 + 6*k); s.hit('taiko', 16, 'X..x.xX.x.xx', .25, .72, -.2); s.hit('taikoL', 16, 'X..X.x', .5, .85, .2); s.pad(TR, q, 0, 60, 30)
        s.mel([(HN,), (VN, ST), (TP, HN, ST)][k], m, 1 if k == 1 else 0, 98, pan=60, harm=2 if k == 2 else None); s.pad(BE, q, 1, 44, 100, (0,)); s.one('rise', 41, .9); s.go(16)
        if k == 1: s.pad(BOW, [0, 5, 3, 4], 0, 70, L=2); s.mel(OO, [(7,3),(6,3),(5,3),(4,3),(3,3),(2,3),(1,6)], 1, 80); s.ost(MU, [0, 0, 5, 5, 3, 3, 4, 4], [0, 4, 7, 11, 7, 4], .5, 1, 56, 90); s.one('rise', 17, 1.1); s.go(8)
    return render(s, 'iskaryn', .34)
def ferrox():
    s = Song(144, 48, 'phryg', seed=9); q = [0, 0, 1, 0, 0, 5, 6, 1]; G = [0, 0, None, 0, 0, None, 0, 1]; m = [(0,1.5),(1,.5),(0,1),(-2,1),(0,2),(4,2),(5,1.5),(4,.5),(3,1),(1,1),(0,4),(4,1.5),(5,.5),(7,2),(5,1),(4,1),(2,2),(3,1),(4,1),(5,1),(1,1),(1,4)]
    s.hit('anvil', 4, 'X...x...X.x.x...', .25, .5, .4); s.hit('kick', 4, 'X...X...X...X...', .25, .7); s.one('braam32.7', 0, 1.1); s.one('braam34.6', 8, 1.1); s.go(4)
    for k in range(4):
        s.one('boom', 0, 1); s.ost(DST, q, G, .5, -1, 84, 38, .55); s.ost(DST, [c + 4 for c in q], G, .5, -1, 78, 92, .55); s.ost(CB, q, G, .5, -1, 100); s.hit('kick', 8, 'X.xX..X.X.xX..X.', .25, .85); s.hit('snare', 8, '....X.......X..x', .25, .6); s.hit('anvil', 8, 'x...X...x..xX.x.', .25, .42, .45); s.hit('taikoL', 8, 'X..X..X.X..X..X.', .25, .7, -.2); s.hit('hat', 8, 'x.x.x.x.x.x.x.x.', .25, .3, .3)
        if k: s.mel((BR, TB), m, 0, 104, pan=60)
        if k > 1: s.mel((TP, ST), m, 1, 98, harm=4, pan=70); s.pad(CH, q, 1, 76)
        s.one('cym', 0, .9); s.one('rise', 26.8, .7); s.go(8)
        if k == 1:
            s.pad(OR, [0, 1, 5, 4], 0, 70); s.hit('anvil', 4, 'X.......X.......', .25, .7); s.hit('taikoL', 4, 'X.X.X.X.X.X.XXXX', .25, .8); s.mel(BN, [(0,2),(1,2),(0,2),(4,2),(5,2),(4,2),(1,4)], 0, 90); s.one('braam32.7', 0, 1.1); s.one('braam34.6', 8, 1.2); s.one('rise', 8.6, 1.1); s.go(4)
    return render(s, 'ferrox', .16)
def mycella():
    s = Song(112, 54, 'locr', bar=5, seed=10); q = [0, 1, 0, 4, 0, 5, 1, 4]; m = [(0,1),(2,1),(4,1.5),(3,.5),(2,1),(1,2),(3,1),(5,2),(4,2.5),(2,.5),(0,2),(1,1),(2,1),(1,1),(-1,2),(0,1),(2,1),(4,1),(7,2),(6,2),(5,1),(4,2),(3,1),(4,1),(2,1),(1,2),(4,5)]
    s.ost(PZ, q, [0, None, 4, 2, None, 7, None, 4, 3, None], .5, 0, 72, 44); s.ost(MA, q, [None, 7, None, None, 9, None, 7, None, None, 4], .5, 0, 64, 92); s.mel(BN, m, 0, 70); s.hit('wood', 8, 'x..x..x.x.', .5, .3, .4); s.one('drone46.2_20', 0, .9); s.go(8)
    for k in range(3):
        s.one('boom', 0, .9); s.ost(PZ, q, [0, 2, 4, 2, 7, 4, 2, 4, 3, 1], .5, 0, 84, 44); s.ost(MA, q, [7, None, 9, 7, None, 11, 9, None, 7, 4], .5, 0, 76, 94); s.bass(CB, q, (0, 1.5, 3, 4), -1, 94, .6); s.mel([(OO,), (OO, EH), (ST, TP)][k], m, 1, 88 + 5*k, pan=56); s.hit('taiko', 8, 'X..x.xX.x.', .5, .7, -.2); s.hit('taikoL', 8, 'X..X..X...', .5, .85, .2); s.hit('wood', 8, 'x.x.xx.x.x.x.xx.x.x.', .25, .3, .45); s.pad(TR, q, 0, 60 + 8*k, 34)
        if k: s.pad(CH, q, 1, 66 + 8*k); s.pad(BR, q, 0, 70, 80, (0, 4))
        s.one('cym', 0, .7); s.one('rise', 35, .8); s.go(8)
    return render(s, 'mycella', .32)
def prizmark():
    s = Song(126, 57, 'minor', seed=11); q = [0, 5, 2, 6, 0, 3, 5, 4]; m = [(4,.5),(7,.5),(6,.5),(4,.5),(5,1),(4,1),(2,.5),(4,.5),(5,1),(4,1),(2,1),(4,1.5),(2,.5),(1,1),(2,1),(1,1.5),(0,.5),(-1,2),(4,.5),(7,.5),(9,.5),(7,.5),(8,1),(7,1),(5,.5),(7,.5),(8,1),(7,1),(5,1),(7,1.5),(5,.5),(4,1),(5,1),(6,2),(4,2)]
    def d2(): s.ost(SQ, q, [0, 4, 7, 9, 7, 4, 7, 4], .25, 0, 60, 34, .6); s.mel(SQ, m, 1, 82, leg=.8, pan=74); s.ost(SQ, q, [0, None, 0, None, 0, 0, None, 0], .5, -1, 78, 64, .6); s.hit('kick', 8, 'X...X...X...X...', .25, .5); s.hit('hat', 8, '..x...x...x...xx', .25, .7); s.hit('snare', 8, '....x.......x...', .25, .35)
    def d25(): s.ost(SW, q, [0, 7, 4, 7, 9, 7, 4, 7], .25, 0, 62, 90, .7); s.pad(PAD, q, 0, 74); s.mel((SW, VN), m, 1, 88, pan=52); s.ost(38, q, [0, 0, 7, 0], .5, -1, 98, 64, .8); s.hit('kick', 8, 'X...X...X...X.x.', .25, .85); s.hit('snare', 8, '....X.......X...', .25, .55); s.hit('hat', 8, 'x.x.x.x.x.x.x.xx', .25, .5, .3)
    def d3(h=None): s.one('boom', 0, 1); s.pad(CH, q, 1, 80); s.ost(ST, q, [0, 4, 7, 9, 11, 9, 7, 4], .25, 0, 74, 40); s.mel((TP, HN, ST), m, 0, 106, pan=66, harm=h); s.bass(CB, q, (0, 1.5, 3), -1, 100); s.bass(TB, q, (0, 1.5, 3), -1, 88); s.hit('taiko', 8, 'X..xX.x.X.xxX.xx', .25, .8, -.2); s.hit('taikoL', 8, 'X..X..X.', .5, .9, .2); s.one('cym', 0, .9)
    for i, f in enumerate((d2, d25, d3, d2, d3, d25)): f(); s.one('rev', 24.5, .9); s.one('braam55', 0, .55); s.go(8)
    d2(); d3(2); s.go(8); return render(s, 'prizmark', .24)
def kharzul():
    s = Song(138, 48, 'harm', seed=12); D = [(0,1),(-1,1),(0,1),(-2,1),(-1,1),(-3,1),(-2,2)]; q = [0, 0, 5, 5, 3, 3, 4, 4]; m = [(0,2),(-1,2),(0,2),(-3,2),(5,2),(4,2),(2,4),(3,2),(2,2),(3,1),(5,1),(7,2),(6,2),(4,2),(6,1),(5,1),(4,2)]
    s.one('drone32.7_28', 0, 1.6); s.one('braam32.7', 0, 1.2); s.one('braam30.9', 8, 1.2); s.one('braam32.7', 16, 1.3); s.one('braam38.9', 24, 1.3); s.pad(BE, [0, 0, 5, 4], 0, 74, 64, (0,), 2); s.pad(OO, [0, 0, 5, 4], 0, 60, 64, (0, 4), 2); s.hit('taikoL', 8, 'X.......', .5, .8); s.mel(CB, [(d, l*2) for d, l in D]*2, -1, 80); s.one('rise', 26, 1); s.go(8)
    for k in range(5):
        s.one('boom', 0, 1.1); s.one('cym', 0, 1); s.ost(CB, q, [0, 0, 0, 0, 4, 0, 1, 0], .5, -1, 100); s.ost(ST, q, [0, 2, 1, 0, 4, 2, 1, 0], .25, 0, 66 + 4*k, 84); s.hit('taikoL', 8, 'X..X..X.X..X.xXx', .25, .85, -.15); s.hit('kick', 8, 'X...X...X...X...', .25, .5)
        s.mel((BR, TB), m, 0, 98 + 3*k, pan=56); s.bass(OR, q, (0,), -1, 70 + 5*k)
        if k > 0: s.pad(CH, q, 1, 72 + 6*k); s.hit('taiko', 8, 'X.xxX.x.X.xxX.xx', .25, .7, .2)
        if k > 1: s.mel((TP, HN), m, 1, 102, pan=74, harm=4 if k > 3 else None); s.pad(OR, q, 0, 74)
        if k > 2: s.ost(DST, q, [0, 0, None, 0, 0, None, 0, 0], .5, -1, 84, 34, .6); s.ost(DST, q, [0, 0, None, 0, 0, None, 0, 0], .5, -1, 84, 96, .6); s.hit('snare', 8, '....X..x....X.xx', .25, .5)
        if k > 3: s.mel(CH, [(d, l) for d, l in D]*4, 2, 88); s.pad(BE, q, 1, 66, 100, (0,))
        s.one('braam32.7', 0, .8); s.one('rise', 27, .9); s.go(8)
        if k == 2: s.pad(CH, [0, 5, 3, 4], 0, 84); s.mel(OO, D + D, 1, 92); s.one('braam32.7', 0, 1.3); s.one('braam51.9', 4, 1.2); s.one('braam43.65', 8, 1.2); s.one('braam49', 12, 1.3); s.hit('taikoL', 4, 'X.....X.', .5, 1); s.one('rise', 9, 1.3); s.go(4)
    return render(s, 'kharzul', .28)
def diyar():
    s = Song(112, 60, 'dorian', seed=13); q = [0, 3, 6, 4, 0, 3, 5, 6]; m = [(4,.5),(5,.5),(7,1),(5,.5),(4,.5),(2,1),(3,1.5),(2,.5),(0,2),(1,.5),(3,.5),(6,1),(5,.5),(3,.5),(1,1),(2,1),(1,1),(4,2),(4,.5),(5,.5),(7,1),(9,.5),(7,.5),(5,1),(7,1.5),(5,.5),(3,2),(5,.5),(4,.5),(2,1),(0,1),(2,1),(1,2),(-1,2)]
    for k in range(4):
        s.ost(HA, q, [0, 4, 7, 9, 11, 9, 7, 4], .5, 0, 62, 40); s.ost(SQ, q, [0, 7, 4, 7], .25, 0, 34, 90, .5); s.bass(PZ, q, (0, 1.5, 2, 3.5), -1, 84, .4); s.hit('wood', 8, 'x..x..x...x.x...', .25, .3, .4); s.hit('dum', 8, 'X.....x.X.......', .25, .45)
        if k: s.mel([(SQ,), (FL,), (SQ, FL), (ST, FL)][k], m, 1, 72, pan=60, leg=.9)
        if k > 1: s.pad(ST, q, 0, 54); s.hit('tek', 8, '....x.......x.x.', .25, .4, .3)
        s.go(8)
    return render(s, 'diyar', .3, .9)
ALL = [launcher, kharzul, sahruk, ferrox, prizmark, verdanor, iskaryn, mycella, gun, gece, diyar]
def run(i): return ALL[i]()
if __name__ == '__main__':
    want = sys.argv[1:]; ids = [i for i, f in enumerate(ALL) if not want or f.__name__ in want]
    with Pool(4) as p:
        for r in p.imap_unordered(run, ids, 1): print(*r, flush=True)
