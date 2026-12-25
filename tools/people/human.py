"""Fits people made by mh.py to the game's skeleton (skel.py): same joints, same bind pose, same relaxed fingers, whoever it is.
Every person has the same vertices and triangles, so faces can be mixed and swapped in the game."""
import numpy as np
from meshkit import *
from skel import *
import mh
FLIP = V(-1, 1, -1); CURL_ = norm(np.cross(HD, PALM)); EXA = norm(np.cross(AD, V(0, 0, -1)))
def axr(a, deg): t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def frame(a, b): a = norm(a); b = norm(b - a * (a @ b)); return np.stack([a, b, np.cross(a, b)], 1) # columns: along, second, third
_G = None
def groups():
    """Skin weights of the base mesh gathered into the limbs that are moved."""
    global _G
    if _G is None:
        B = mh.base(); _G = {}
        for b, (i, w) in B.W.items():
            s = b[-1] if b[-2] == '.' else ''; n = b[:-2] if s else b
            if n.startswith('upperarm'): g = 'ua'
            elif n.startswith('lowerarm'): g = 'l' + n[-1]
            elif n == 'wrist' or n.startswith('metacarpal'): g = 'ha'
            elif n.startswith('finger'): g = 'f' + n[6] + n[8]
            elif n.startswith('upperleg'): g = 'ul'
            elif n.startswith('lowerleg'): g = 'll'
            elif n == 'foot' or n.startswith('toe'): g = 'fo'
            elif n.startswith(('root', 'pelvis', 'spine', 'breast', 'clavicle', 'shoulder', 'neck')): g = 't'; s = ''
            else: g = 'he'; s = ''
            a = _G.setdefault(g + s, np.zeros(len(B.P))); np.add.at(a, i, w)
        tot = sum(_G.values()); un = tot < 1e-6; _G['t'][un] = 1; tot[un] = 1
        for k in _G: _G[k] = _G[k] / tot
    return _G
def fit(P, dx=-.006, head=1., crown=1.728, curl=(22, 45, 60)):
    """Raw shape -> bind pose of the game. dx: how much nearer to the middle than the skeleton's the arms sit."""
    B = mh.base(); P = P * FLIP; P = P - V(0, P[:mh.NBODY, 1].min(), 0); P = P * (1.735 / P[:mh.NBODY, 1].max()); J = lambda b, e='head': B.joint(P, b, e); G = groups(); nw = lambda v: v[None]
    hip, sh, hd = J('upperleg01.R'), J('upperarm01.R'), J('head'); cr = P[:mh.NBODY, 1].max(); Q = np.zeros_like(P); SH2 = SH - V(dx, 0, 0)
    ys, yt = [0, hip[1], sh[1], hd[1]], [0, HIP[1], SH[1] - .004, crown - (cr - hd[1]) * head]; zs = [hip[2], hip[2], sh[2], hd[2]]; zt = [HIP[2] + .002, HIP[2] + .002, SH[2], -.010]; xs = sh[0]; kx = SH2[0] / xs
    def torso(p): y = p[:, 1]; k = np.interp(y, [ys[1] + .1, ys[2] - .12], [1, kx]) if kx < 1 else 1.; return np.stack([p[:, 0] * k, np.interp(y, ys + [9], yt + [yt[-1] + 9 - ys[-1]]), p[:, 2] + np.interp(y, ys, np.array(zt) - zs)], 1)
    hs = head; H = V(0, yt[3], zt[3]); Q += G['he'][:, None] * ((P - V(0, hd[1], hd[2])) * hs + H); Q += G['t'][:, None] * torso(P)
    for s, g in (('R', 1), ('L', -1)):
        m = V(g, 1, 1); j = lambda b, e='head': J(f'{b}.{s}', e) * m; p = P * m; a, e, w = j('upperarm01'), j('lowerarm01'), j('wrist'); k2, k5, k3 = j('finger2-1'), j('finger5-1'), j('finger3-1'); SHx, ELx, WRx = SH2, EL - V(dx, 0, 0), WR - V(dx, 0, 0)
        hin = np.cross(e - a, w - e); R1 = frame(AD, EXA) @ frame(e - a, hin).T; R2 = frame(HD, EXA) @ frame(w - e, hin).T; ax = norm(k3 - w); Rh = frame(HD, RADIAL) @ frame(ax, k2 - k5).T; kh = .092 / np.linalg.norm(k3 - w); kh = 1 + (kh - 1) * .8
        def bone(R, o, d, l1, t, l0): q = p - o; ax_ = q @ d; q = q + (ax_ * (l1 / l0 - 1))[:, None] * d; return q @ R.T + t
        X = {}; X['ua'] = bone(R1, a, norm(e - a), np.linalg.norm(EL - SH), SHx, np.linalg.norm(e - a)); X['l1'] = bone(R2, e, norm(w - e), np.linalg.norm(WR - EL), ELx, np.linalg.norm(w - e))
        tw = Rh @ R2.T; ang = np.degrees(np.arctan2(((tw - tw.T)[[2, 0, 1], [1, 2, 0]] / 2) @ HD, (np.trace(tw) - 1) / 2)); X['l2'] = (X['l1'] - ELx) @ axr(HD, ang * .55).T + ELx; hand = lambda q: (q - w) @ Rh.T * kh + WRx; X['ha'] = hand(p)
        for f in range(1, 6):
            jt = [hand(nw(j(f'finger{f}-{i}')))[0] for i in (1, 2, 3)] + [hand(nw(j(f'finger{f}-3', 'tail')))[0]]; pos = hand(p); Rc = np.eye(3); o = jt[0].copy(); prev = 0.
            for i in range(3):
                d = norm(jt[i + 1] - jt[i]); cur = np.degrees(np.arctan2(d @ PALM, d @ HD)); want = curl[i] + (f - 3) * 3.2 if f > 1 else cur + (4, 8, 10)[i]; R = axr(CURL_, (want - cur)) if f > 1 else axr(norm(np.cross(RADIAL, PALM)), -(want - cur)); sp = norm(jt[i + 1] - jt[i]) @ RADIAL
                if f > 1: R = R @ axr(norm(np.cross(HD, RADIAL)), -np.degrees(np.arcsin(np.clip(sp, -1, 1))) * .45)
                X[f'f{f}{i + 1}'] = (pos - jt[i]) @ R.T + o; o = (jt[i + 1] - jt[i]) @ R.T + o
        h, k, n, b = j('upperleg01'), j('lowerleg01'), j('foot'), j('toe2-1'); fr = norm((b - n) * V(1, 0, 1)); FRO = norm(V(.03, 0, -1)); AN2 = V(AN[0], n[1], AN[2] - .004); R1 = frame(KN - HIP, FRO) @ frame(k - h, fr).T; R2 = frame(AN2 - KN, FRO) @ frame(n - k, fr).T; Rf = frame(V(0, 1, 0), FRO) @ frame(V(0, 1, 0), fr).T
        X['ul'] = bone(R1, h, norm(k - h), np.linalg.norm(KN - HIP), HIP + V(.006, 0, 0), np.linalg.norm(k - h)); X['ll'] = bone(R2, k, norm(n - k), np.linalg.norm(AN2 - KN), KN, np.linalg.norm(n - k)); X['fo'] = (p - n) @ Rf.T + AN2
        for q, x in X.items(): Q += (G[q + s][:, None] * x) * m
    return Q
def rig(Q, dx=-.006):
    """Joints and weights of the skin (head, arms, hands, feet), from the base mesh's own weights."""
    G = groups(); n = len(Q); W = np.zeros((n, NB)); y = Q[:, 1]; j, w = weights(Q, 'torso')
    base = np.zeros((n, NB)); np.put_along_axis(base, j.astype(int), w, 1); B = mh.base()
    nk = np.zeros(n)
    for b in ('neck01', 'neck02', 'neck03'): np.add.at(nk, B.W[b][0], B.W[b][1])
    he = G['he']; W += base * np.clip(1 - he - nk, 0, 1)[:, None] * 0; tor = np.clip(1 - he - nk, 0, 1); W[:, 4] += he; W[:, 3] += nk; W += base * tor[:, None]
    for s, off in (('R', 0), ('L', 12)):
        g = 1 if s == 'R' else -1; m = np.stack([Q[:, 0] * g + dx, Q[:, 1], Q[:, 2]], 1); arm = sum(G[k + s] for k in ('ua', 'l1', 'l2', 'ha')) + sum(G[f'f{f}{i}{s}'] for f in range(1, 6) for i in (1, 2, 3)); on = arm > .5
        f1 = sum(G[f'f{f}1{s}'] for f in range(2, 6)); f2 = sum(G[f'f{f}{i}{s}'] for f in range(2, 6) for i in (2, 3)); th = sum(G[f'f1{i}{s}'] for i in (1, 2, 3)); r = (m - WR) @ HD; a = np.maximum(sst(-.016, .020, r), np.clip(f1 + f2 + th, 0, 1)); f = ((m - EL) @ HD) / .2577; tw = sst(.25, .72, f); e = sst(-.042, .042, (m - EL) @ norm(AD + HD)); w0 = np.clip(arm, 0, 1); w0 = np.where(on, np.maximum(w0, sst(-.02, .05, (m - SH) @ AD)), w0) * on
        A = np.zeros((n, NB)); put = lambda nm, v: A.__setitem__((slice(None), BI[nm + s]), v); put('arm', 1 - e); put('fore', e * (1 - tw)); put('twist', e * tw * (1 - a)); put('hand', a * np.clip(1 - f1 - f2 - th, 0, 1)); put('thumb', a * th); put('fing', a * f1); put('fin2', a * f2); W = np.where(on[:, None], base * (1 - w0)[:, None] + A * w0[:, None], W)
        leg = G['ul' + s] + G['ll' + s] + G['fo' + s]; o2 = leg > .5; jj, ww = weights(Q, 'legs'); L = np.zeros((n, NB)); np.put_along_axis(L, jj.astype(int), ww, 1); W = np.where(o2[:, None], L, W)
    return top4(W)

# ---------------------------------------------------------------- posing: clothes hang while the arms hang, then everything goes back to the bind pose
def skin_mats(j, w, pal): return np.einsum('ij,ijk->ik', w, pal[j.astype(int)]).reshape(-1, 3, 4) # one 3 x 4 matrix per vertex
def pose(p, j, w, pal): M = skin_mats(j, w, pal); return np.einsum('ijk,ik->ij', M[:, :, :3], p) + M[:, :, 3]
def unpose(p, j, w, pal): M = skin_mats(j, w, pal); return np.linalg.solve(M[:, :, :3], (p - M[:, :, 3])[..., None])[..., 0]
def subdiv(p, t):
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); m = len(p) + inv.reshape(3, -1).T; q = np.concatenate([p, (p[u[:, 0]] + p[u[:, 1]]) / 2]); a, b, c = t.T; return q, np.concatenate([np.stack([a, m[:, 0], m[:, 2]], 1), np.stack([m[:, 0], b, m[:, 1]], 1), np.stack([m[:, 2], m[:, 1], c], 1), m])
def mesh_sdf(p, t, G, far=.12):
    """Signed distance of a closed mesh on a grid."""
    from scipy.spatial import cKDTree
    q, u = subdiv(p, t); n = vnormals(q, u); X = np.stack([np.broadcast_to(a, tuple(G.n)).ravel() for a in G.P], 1); lo, hi = q.min(0) - far, q.max(0) + far; m = ((X > lo) & (X < hi)).all(1); d, i = cKDTree(q).query(X[m], workers=-1); v = ((X[m] - q[i]) * n[i]).sum(1); near = d < .012; o = np.full(len(X), far, f32); o[m] = np.where(near, v, np.sign(v) * d); return ndimage.gaussian_filter(o.reshape(tuple(G.n)), .75)
LINE = ([.050, .070, .100, .135, .165, .190, .208, .220, .228], [1.500, 1.478, 1.458, 1.441, 1.424, 1.402, 1.376, 1.346, 1.310]) # how a shoulder falls when the arm hangs: distance from the middle, height
def shoulders(p, dx):
    ax = np.abs(p[:, 0]) + dx * .6; y = p[:, 1]; b = np.linspace(.04, .25, 43); top = np.array([y[(np.abs(ax - v) < .008) & (y < 1.52) & (y > 1.2)].max(initial=1.2) for v in b]); top = ndimage.gaussian_filter1d(top, 1.5); t = np.interp(ax, b, top); want = np.interp(ax, *LINE); k = sst(.045, .070, ax) * sst(.262, .232, ax) * sst(.150, .010, t - y); q = p.copy(); q[:, 1] += np.clip(want - t, -.05, .012) * k * (y > 1.2) * (1 - np.clip(groups()['he'][:len(p)] * 2, 0, 1)); return q
def calm(p, t):
    """Smooth chest, so that nothing shows through cloth."""
    p = p.copy(); e = edges(t); deg = np.bincount(e.ravel(), minlength=len(p))[:, None] + 1e-9
    for g in (1, -1):
        m = (np.abs(p[:, 1] - 1.265) < .07) & (np.abs(p[:, 0] * g - .085) < .055) & (p[:, 2] < -.04); i = np.flatnonzero(m)[np.argmin(p[m, 2])]; c = p[i].copy(); w = sst(.045, .012, np.linalg.norm(p - c, axis=1))[:, None]
        for _ in range(40): q = np.zeros_like(p); np.add.at(q, e[:, 0], p[e[:, 1]]); np.add.at(q, e[:, 1], p[e[:, 0]]); p += (q / deg - p) * w * .6
    return p
class Body:
    """A fitted person: skin mesh, weights, distance fields in the bind pose (A) and in the draping pose (H)."""
    def __init__(s, spec, pal, dx=-.006, h=.0075, **k):
        B = mh.base(); s.dx = dx; s.raw = fit(mh.shape(**spec), dx=dx, **k); s.Q = s.raw[:mh.NBODY]; s.T = skin_tris(); s.j, s.w = rig(s.raw, dx); s.j, s.w = s.j[:mh.NBODY], s.w[:mh.NBODY]; s.pal = pal; s.G =  Grid((-.66, -.02, -.30), (.66, 1.78, .30), h); s.Q = calm(s.Q, s.T); s.HQ = shoulders(pose(s.Q, s.j, s.w, pal), dx); s.Q = unpose(s.HQ, s.j, s.w, pal); s.raw[:mh.NBODY] = s.Q; s.A = mesh_sdf(s.Q, s.T, s.G); s.H = mesh_sdf(s.HQ, s.T, s.G) 
    def f(s, P, H=False):
        sh = np.broadcast_shapes(*[np.shape(a) for a in P]); X = np.stack([np.broadcast_to(a, sh).ravel() for a in P], 1); return sample(s.H if H else s.A, s.G, X).reshape(sh)
    def trunk(s, P): return np.maximum(s.f(P), np.abs(P[0]) - .235 - .2 * np.maximum(P[1] - 1.24, 0) * 5)
    def width(s, y): # half width, front and back of the trunk at some heights
        o = []
        for v in np.atleast_1d(y): k = (np.abs(s.Q[:, 1] - v) < .02) & (np.abs(s.Q[:, 0]) < .22) & (s.w[np.arange(len(s.Q)), 0] * np.isin(s.j[:, 0], ARMB) < .3); o.append((np.abs(s.Q[k, 0]).max(), s.Q[k, 2].min(), s.Q[k, 2].max()))
        return np.array(o)
ARMB = [BI[n + s] for n in ('arm', 'fore', 'twist', 'hand', 'fing', 'fin2', 'thumb') for s in 'RL']
def skin_tris():
    """Triangles of the outer skin: without the inside of the mouth."""
    q = mh.base().quads['body']; m = mouth_in(); q = q[~m[q].all(1)]; return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
_M = None
def mouth_in():
    """Vertices that sit inside the mouth: the island of their own in the texture layout."""
    global _M
    if _M is None:
        _M = np.zeros(len(mh.base().P), bool); uv, fu = mh.base().uv, mh.base().fuv; quv = uv[fu].mean(1); k = (quv[:, 0] > .755) & (quv[:, 0] < .926) & (quv[:, 1] < .14); _M[np.unique(mh.base().quads['body'][k])] = True
    return _M
