"""python build.py [type ...] : models every vehicle at three LODs, bakes AO and writes assets/models/vehicles.dhk.
Finished types are cached in the scratch folder, so naming one rebuilds only that one."""
import sys, os, time, pickle, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE, os.path.join(ROOT, 'tools')]
import numpy as np
from kit import *; from dhk import write_dhk
CACHE = os.environ.get('VEH_CACHE') or os.path.join(HERE, '__pycache__', 'parts'); os.makedirs(CACHE, exist_ok=True)
import cars, light, heavy
TYPES = {**getattr(cars, 'TYPES', {}), **getattr(light, 'TYPES', {}), **getattr(heavy, 'TYPES', {})}; ORDER = ['rickshaw', 'cng', 'sedan', 'bus', 'motorbike', 'police', 'doubledecker', 'easybike', 'leguna', 'micro', 'suv', 'pickup', 'truck', 'van', 'ambulance', 'bicycle', 'sports']


def finish(name, m):
    """Meta worked out from the rest: open sides, and where the driver's hands go, measured from his seat (the format of hero.hold())."""
    s = m['seats'][0]; r = lambda p: [round(float(p[0] - s['x']), 3), round(float(p[1] - s['y']), 3), round(float(p[2] - s['z']), 3)]
    if 'hub' in m: h = m['hub']; q = r((h['x'], h['y'], h['z'])); s['grip'] = dict(type='wheel', x=q[0], y=q[1], z=q[2], r=h['r'], tilt=round(float(np.degrees(h['tilt'])), 1))
    elif 'grips' in m: s['grip'] = dict(type='bar', R=r(m['grips'][0]), L=r(m['grips'][1]))
    if 'pegs' in m: s['pegs'] = [r(p) for p in m['pegs']]
    if name in ('rickshaw', 'cng', 'motorbike', 'bicycle', 'van', 'easybike'): m['open'] = True


def make(name):
    t0 = time.time(); lods = []; meta = None; wheels = None; fn = TYPES[name]
    for lod in range(3):
        k = Kit(name, lod); m = fn(k); meta = meta or m; meta.update(leaves=k.doors) if lod == 0 and getattr(k, 'doors', None) else None; wheels = wheels or k.wheels; big = m['len'] > 6; out = pack(k, ao_h=.05 if big else .02 if m['wid'] < .9 else .03, rays=[40, 28, 20][lod], reach=1.1 if big else .7); lods.append(out)
        cnt = lambda c: sum(1 for w in k.wheels if 'w:' + w['geo'] == c['kind']) if c['kind'][:2] == 'w:' else 2 if c['kind'] == 'half' else 1
        tr = sum(len(c['T']) * cnt(c) for c in out); lo = np.min([c['P'].min(0) for c in out if c['kind'][:2] != 'w:'], 0); hi = np.max([c['P'].max(0) for c in out if c['kind'][:2] != 'w:'], 0); print(f"  {name} LOD{lod}: {tr} tris, stored {sum(len(c['T']) for c in out)} tris {sum(len(c['P']) for c in out)} verts, box {np.round(lo, 2)} {np.round(hi, 2)}  {time.time() - t0:.1f}s", flush=True)
        if os.environ.get('STATS') == str(lod):
            from collections import Counter; ct = Counter()
            for c in k.chunks: ct[c['src']] += len(c['T']) * (2 if c['sym'] and c['to'] is None else sum(1 for w in k.wheels if w['geo'] == c['to']) if c['to'] else 1)
            for a, n in ct.most_common(28): print('    ', n, a)
        if lod == 0: meta['tris'] = []; meta['box'] = [round(float(-max(abs(lo[0]), hi[0])), 3), round(float(lo[1]), 3), round(float(lo[2]), 3), round(float(max(abs(lo[0]), hi[0])), 3), round(float(hi[1]), 3), round(float(hi[2]), 3)]
        meta['tris'].append(tr)
    finish(name, meta)
    pickle.dump((lods, meta, wheels), open(os.path.join(CACHE, name + '.pkl'), 'wb'))


def write():
    """Arrays: p u16x3 (per chunk box), n i8x3, c u8x2 (palette index, baked occlusion), m u8x2 (material + 16 * variant group, moving part),
    t u16x2 only for the first `nt` vertices of a chunk (the textured ones), i u16 local to the chunk."""
    P, N_, C_, M_, T_, I_ = [], [], [], [], [], []; v0 = i0 = t0 = 0; types = {}; pal = {}
    for name in ORDER:
        f = os.path.join(CACHE, name + '.pkl')
        if not os.path.exists(f): continue
        lods, meta, wheels = pickle.load(open(f, 'rb')); tl = []; b0 = (v0, i0, t0)
        for out in lods:
            tc = []
            for c in out:
                lo, hi = c['P'].min(0), c['P'].max(0); hi = np.maximum(hi, lo + 1e-4); p = np.round((c['P'] - lo) / (hi - lo) * 65535).astype(np.int32); n = np.round(np.clip(nz(c['N']), -1, 1) * 127).astype(np.int32); q = np.round(np.sqrt(np.clip(c['C'], 0, 1)) * 85).astype(int) * 3; ci = np.array([pal.setdefault(tuple(int(v) for v in r), len(pal)) for r in q]); ao = np.round(c['ao'] * 255).astype(int); uv = np.round(np.clip(c['UV'], 0, 1) * 65535).astype(np.int32); un = c['UV'][:, 0] < 0; uv[un] = 0
                rec = np.concatenate([un[:, None].astype(np.int32), p, n, ci[:, None], ao[:, None], (c['M'] + 16 * c['var'])[:, None], c['part'][:, None], uv], 1); u, inv = np.unique(rec, axis=0, return_inverse=True); inv = inv.ravel(); T = inv[c['T']]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
                seen = np.full(len(u), -1); fl = T.ravel(); _, first = np.unique(fl, return_index=True); order = fl[np.sort(first)]; order = np.concatenate([order[u[order, 0] == 0], order[u[order, 0] == 1]]); nt = int((u[order, 0] == 0).sum()); seen[order] = np.arange(len(order)); T = seen[T]; u = u[order]; nv = len(u); assert nv < 65536
                P.append(u[:, 1:4].astype(np.uint16)); N_.append(u[:, 4:7].astype(np.int8)); C_.append(u[:, 7:9].astype(np.uint8)); M_.append(u[:, 9:11].astype(np.uint8)); T_.append(u[:nt, 11:13].astype(np.uint16)); I_.append(T.astype(np.uint16).ravel()); tc.append(dict(k=c['kind'], g=int(c['glass']), v0=v0, nv=nv, t0=t0, nt=nt, i0=i0, ni=T.size, lo=[round(float(x), 5) for x in lo], hi=[round(float(x), 5) for x in hi])); v0 += nv; i0 += T.size; t0 += nt
            tl.append(tc)
        types[name] = dict(lods=tl, wheels=wheels, meta=meta); print(f'{name:10s} tris {meta["tris"]}  {((v0 - b0[0]) * 13 + (i0 - b0[1]) * 2 + (t0 - b0[2]) * 4) / 1024:.0f} KB')
    assert len(pal) <= 256, len(pal)
    path = os.path.join(os.environ.get('VEH_OUT') or os.path.join(ROOT, 'assets', 'models'), 'vehicles.dhk'); n = write_dhk(path, dict(p=np.concatenate(P), n=np.concatenate(N_), c=np.concatenate(C_), m=np.concatenate(M_), t=np.concatenate(T_), i=np.concatenate(I_)), dict(types=types, pal=[v for k in pal for v in k], none=[round(float(v), 6) for v in (np.array(ATLAS['none'][:2]) + 16) / ASZ])); import gzip; print(f'{len(pal)} colours, vehicles.dhk {n / 1024:.0f} KB, gzip {len(gzip.compress(open(path, "rb").read(), 6)) / 1024:.0f} KB')


if __name__ == '__main__':
    a = sys.argv[1:]
    for n in (ORDER if a == ['all'] else a): make(n)
    write()
