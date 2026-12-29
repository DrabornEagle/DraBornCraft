"""python3 build.py [ad...]  Değişen modelleri paralel üretir, hepsini tek pakete yazar."""
import sys, os, hashlib, importlib, time, inspect
from multiprocessing import Pool
os.environ.setdefault('OMP_NUM_THREADS', '1')
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import sdf
CACHE = os.path.join(here, '..', 'cache', 'models'); os.makedirs(CACHE, exist_ok=True)
OUT = os.path.join(here, '..', '..', 'client', 'public', 'assets', 'models.bin')
MODS = [m for m in ('humans', 'nature', 'items', 'creatures', 'bosses', 'builds', 'logo') if os.path.exists(os.path.join(here, m+'.py'))]

def registry():
    R = {}
    for m in MODS:
        mod = importlib.import_module(m); src = open(os.path.join(here, m+'.py')).read()
        for n, t in mod.MODELS.items():
            try: body = inspect.getsource(t[0])
            except Exception: body = src
            head = src.split('MODELS =')[0] if getattr(mod, 'STRICT', False) else src.split('\ndef ')[0]
            R[n] = (m, hashlib.md5((body+head+repr(t[1:])+open(os.path.join(here, 'sdf.py')).read()).encode()).hexdigest()[:12])
    return R

def one(a):
    n, m, h = a; t = time.time(); mod = importlib.import_module(m); f, *args = mod.MODELS[n]
    d = f(*args); sdf.save(d, os.path.join(CACHE, f'{n}.{h}.npz')); return n, len(d['pos']), len(d['idx']), time.time()-t

if __name__ == '__main__':
    R = registry(); only = sys.argv[1:]
    todo = [(n, m, h) for n, (m, h) in R.items() if not os.path.exists(os.path.join(CACHE, f'{n}.{h}.npz')) and (not only or any(n.startswith(o) for o in only))]
    with Pool(4) as p:
        for n, v, t, s in p.imap_unordered(one, todo): print(f'{n:16s} v{v:6d} t{t:6d} {s:5.1f}s', flush=True)
    M = {}; tri = 0
    for n, (m, h) in R.items():
        f = os.path.join(CACHE, f'{n}.{h}.npz')
        if os.path.exists(f):
            M[n] = sdf.load(f); tri += len(M[n]['idx'])
        elif not only: raise SystemExit('eksik '+n)
    for f in os.listdir(CACHE):
        n, h, _ = f.split('.')
        if n in R and R[n][1] != h: os.remove(os.path.join(CACHE, f))
    r, z = sdf.pack(M, OUT); print(len(M), 'model', tri, 'üçgen', r//1024, 'KB ->', z//1024, 'KB')
