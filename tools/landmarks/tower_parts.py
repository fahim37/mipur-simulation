# The house itself, part by part. Runs inside tower.py.
ZF = [3.2 + FL * i for i in range(5)]
CP = corner_path(); CPL = corner_path(0.5)
def both(fn, hi, lo):
    """The same thing with a fine outline on high and a coarse one on low."""
    a = St.lv
    if a != BOTH: fn(lo); return
    St.lv = HI; fn(hi); St.lv = LO; fn(lo); St.lv = a
# ------------------------------------------------------------ inner walls: what closes the house behind panels, windows and balconies
part('core'); look(BLACK, PLAIN, 0, 0, 0.6, 0.3)
rect(W_, 0, LEN, 0, ROOF); rect(S_, 0, W, 0, ROOF); rect(N_, 4.44, W, 0, ROOF); rect(E, 4.44, 9.4, 3.2, ROOF, -0.2); rect(E, 14.45, LEN, 0, ROOF)
face([(-W, -LEN, ROOF), (0, -LEN, ROOF), (0, -R0, ROOF), (-R0, 0, ROOF), (-W, 0, ROOF)], (0, 0, 1))
# ------------------------------------------------------------ the corner: five round balconies in front of a stack of server racks
part('rack column')
def racks(P, z, h=2.86, rows=9):
    hi = St.lv == HI; r = 1 if not hi else rows; rh = h / r
    for i in range(len(P) - 1):
        for j in range(r):
            a, b = P[i], P[i + 1]; look(BLACK if (i + j) % 3 else (18, 34, 40), RACK, 150 + (i * 37 + j * 53) % 90, ((i * 7 + j * 13 + int(z * 5)) % 32) / 32, 0.35, 0.7); y0, y1 = z + rh * j, z + rh * (j + 1); g = 0.018 if hi else 0; d = -0.40 + (0.05 if hi and (i * 5 + j * 3) % 4 == 0 else 0); A = shift([a, b], d); B = shift([a, b], d - 0.05); n = norm((a[2] + b[2], a[3] + b[3], 0)); t = norm((b[0] - a[0], b[1] - a[1], 0)); u0, u1 = a[4], b[4]; v0, v1 = j * 9 / r, (j + 1) * 9 / r
            q = lambda p, s, y: (p[0] + t[0] * s, p[1] + t[1] * s, y)
            face([q(A[0], g, y0 + g), q(A[1], -g, y0 + g), q(A[1], -g, y1 - g), q(A[0], g, y1 - g)], n, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            if hi: look(BLACK, PLAIN, 0, 0, 0.6, 0.4); face([q(A[0], g, y0 + g), q(A[1], -g, y0 + g), (B[1][0], B[1][1], y0), (B[0][0], B[0][1], y0)], (n[0], n[1], -1))
def tubes(P, z0, z1, idx, d=-0.3, r=0.035, c=CY):
    for i in idx:
        p = shift(P, d)[i]; look(c, CORE, 210, i / 9 % 1, 0.3, 0)
        for a in range(4): t = pi / 2 * a + pi / 4; q = lambda s, z: (p[0] + r * 1.4 * cos(s), p[1] + r * 1.4 * sin(s), z); m = t + pi / 4; face([q(t, z0), q(t + pi / 2, z0), q(t + pi / 2, z1), q(t, z1)], (cos(m), sin(m), 0), [(0, z0), (0.1, z0), (0.1, z1), (0, z1)])
def slab(P, z, inner=-0.5, c=TRIM, glow=CY, s=215, t0=0.2, t1=0.14):
    look(c, PLAIN, 0, 0, 0.32, 0.8); band(P, z - t0, z - 0.05, -0.10, 0.0); band(P, z + 0.03, z + t1, 0.0, -0.05); look(glow, LINE, s, (z * 0.31) % 1, 0.3, 0); band(P, z - 0.05, z + 0.03, 0.012); look(B2, PLAIN, 0, 0, 0.5, 0.6); deck(P, z + t1, -0.05, inner); deck(P, z - t0, -0.10, inner, -1)
def rail(P, z, d=-0.1, step=2, c=STEEL):
    look(c, PLAIN, 0, 0, 0.25, 0.9); tube(atz(P, z + 1.06, d), 0.032, 6, lown=3)
    for y in (0.36, 0.60, 0.83): tube(atz(P, z + y, d), 0.012, 4)
    Q = shift(P, d); lv = St.lv
    if lv == BOTH: St.lv = HI
    for i in range(0, len(Q), step): p = Q[i]; tube([(p[0], p[1], z + 0.12), (p[0], p[1], z + 1.06)], 0.018, 4)
    St.lv = lv
for i, z in enumerate(ZF):
    both(lambda P: racks(P, z + 0.14), CP, CPL); both(lambda P: slab(P, z, -0.46), CP, CPL); rail(CP, z)
    look(CY if i % 2 else GR, LINE, 120, 0.3, 0.3, 0); both(lambda P: band(P, z + 2.72, z + 2.76, -0.345), CP, CPL)
    tubes(CP, z + 0.14, z + 3.0, (3, 6, 9, 13, 16, 19), -0.31, 0.03, CY)
for u, f in ((4.44, E), (4.44, N_)):       # the ends of the column: jambs with a light in them
    look(B3, PLAIN, 0, 0, 0.35, 0.8); box(f, u, u + 0.14, 3.0, ROOF, -0.45, 0.09, 0.03, 'bd'); look(CY, LINE, 200, 0.5); rect(f, u + 0.05, u + 0.09, 3.1, ROOF + 0.4, 0.098, None, [(0, 0), (0, 1), (16, 1), (16, 0)])
# ------------------------------------------------------------ north front beside the column, and the narrow lit sign on it
part('north'); fill(N_, 4.58, W, 3.2, ROOF)
# ------------------------------------------------------------ east front between the balconies: panels, windows, the big screen, two fans, the circuit
part('east'); SCR = (4.95, 8.85, 9.95, 15.4); WIN = [(4.85, 6.55, ZF[i] + 0.85, ZF[i] + 2.45) for i in (0, 1)] + [(7.25, 8.95, ZF[i] + 0.85, ZF[i] + 2.45) for i in (0, 1)]; FANS = ((5.82, 17.55), (8.02, 17.55))
fill(E, 4.58, 9.4, 3.2, ROOF, [SCR, *WIN, *((u - 1, u + 1, z - 1, z + 1) for u, z in FANS)], 1.3)
def window(f, u0, u1, z0, z1, d=-0.12, ph=0.0, mull=2, hood=True):
    look(BLACK, GLASS, 200, ph, 0.08, 0.2); rect(f, u0, u1, z0, z1, d, None, [(0, 0), (u1 - u0, 0), (u1 - u0, z1 - z0), (0, z1 - z0)])
    look(TRIM, PLAIN, 0, 0, 0.3, 0.8); w = 0.07
    for a, b, c, e in ((u0 - w, u1 + w, z1, z1 + w), (u0 - w, u1 + w, z0 - w, z0), (u0 - w, u0, z0, z1), (u1, u1 + w, z0, z1)): box(f, a, b, c, e, d, 0.1, 0.02, 'b')
    for i in range(1, mull + 1): u = u0 + (u1 - u0) * i / (mull + 1); box(f, u - 0.02, u + 0.02, z0, z1, d, d + 0.05, 0, 'btd')
    if hood: look(B3, PLAIN, 0, 0, 0.35, 0.8); P = [(z1 + 0.42, 0.05), (z1 + 0.22, 0.62), (z1 + 0.15, 0.60), (z1 + 0.33, 0.05)]; [face([f(u0 - 0.12, P[i][0], P[i][1]), f(u1 + 0.12, P[i][0], P[i][1]), f(u1 + 0.12, P[(i + 1) % 4][0], P[(i + 1) % 4][1]), f(u0 - 0.12, P[(i + 1) % 4][0], P[(i + 1) % 4][1])], ((OUTW[f][0], OUTW[f][1], 1) if i == 0 else OUTW[f] if i == 1 else (0, 0, -1))) for i in range(3)]; [face([f(u, *q) for q in P], tuple(s * q for q in along(f, 0))) for u, s in ((u0 - 0.12, -1), (u1 + 0.12, 1))]; look(CY, LINE, 190, ph); rect(f, u0 - 0.1, u1 + 0.1, z1 + 0.165, z1 + 0.205, 0.622, None, [(0, 0), (1.9, 0), (1.9, 1), (0, 1)])
for i, w in enumerate(WIN): window(E, *w, ph=(i * 0.37 + 0.2) % 1)
def ac(f, u, z, ph):
    look((150, 160, 162), PLAIN, 0, 0, 0.5, 0.2); box(f, u - 0.42, u + 0.42, z, z + 0.56, 0.1, 0.42, 0.03, 'b'); fan(f, u - 0.12, z + 0.28, 0.21, 0.43, False); look(GR, LINE, 230, ph); rect(f, u + 0.2, u + 0.34, z + 0.4, z + 0.43, 0.425)
ac(E, 5.4, ZF[0] + 0.12, 0.1); ac(E, 8.2, ZF[1] + 0.12, 0.6)
part('screen'); u0, u1, z0, z1 = SCR; look(TRIM, PLAIN, 0, 0, 0.28, 0.85); w = 0.16
for a, b, c, e in ((u0 - w, u1 + w, z1, z1 + w), (u0 - w, u1 + w, z0 - w * 1.8, z0), (u0 - w, u0, z0, z1), (u1, u1 + w, z0, z1)): box(E, a, b, c, e, -0.05, 0.24, 0.04, 'b')
look(BLACK, SCREEN, 230, 0.5, 0.25, 0); rect(E, u0, u1, z0, z1, 0.15, 'term'); look(GR, LINE, 230, 0.1); rect(E, u0 - 0.06, u1 + 0.06, z0 - 0.2, z0 - 0.15, 0.245, None, [(0, 0), (4, 0), (4, 1), (0, 1)])
part('fans'); [fan(E, u, z, 0.82, 0.02) for u, z in FANS]
part('circuit')
for u, c, z1, zz in ((4.70, CY, 20.2, 4), (6.90, GR, 9.55, 0), (9.24, CY, 20.4, 7), (9.10, GR, 16.2, 0)):
    P = [(u, 3.25)]
    if zz: P += [(u, 5.2 + zz * 0.2), (u + (0.12 if u < 9 else -0.0), 5.35 + zz * 0.2), (u + (0.12 if u < 9 else 0), 9.4), (u, 9.55)]
    trace(E, P + [(u, z1)], 0.055, c, 215, pads='ab' if z1 < 18 else 'a')
for i in range(5):    # five lines leave the screen, bend and run into the crown
    u = 5.35 + i * 0.78; e = 6.9 + (i - 2) * 0.10; trace(E, [(u, 15.62), (u, 15.95 + abs(i - 2) * 0.12), (e + (0.0 if i == 2 else (u - e) * 0.12), 16.35 + abs(i - 2) * 0.1), (e, 16.6 + abs(i - 2) * 0.05), (e, 20.4)], 0.038, (GR, CY)[i % 2], 220, 0.075, 'a')
for i in range(4): trace(E, [(4.95 + i * 0.16, 9.6), (4.95 + i * 0.16, 9.25 - i * 0.12), (5.15 + i * 0.36, 9.05 - i * 0.12), (5.15 + i * 0.36, 8.95 - i * 0.1)], 0.032, GR, 190, 0.075, 'b')
# ------------------------------------------------------------ the second belly of the front: balconies with glass behind
part('south balconies'); BP, BPL = belly_path(9.4, 14.45, 0.64, 14), belly_path(9.4, 14.45, 0.64, 6)
for i, z in enumerate(ZF):
    both(lambda P: slab(P, z, -0.75, TRIM, GR if i % 2 else CY, 200), BP, BPL); rail(BP, z, -0.09, 2)
    look(B2, PLAIN, 0, 0, 0.5, 0.6); rect(E, 9.4, 14.45, z + 0.14, z + 3.0, -0.62)
    for k in range(3): u = 9.62 + k * 1.6; window(E, u + 0.1, u + 1.35, z + (0.2 if k == 1 else 0.75), z + 2.5, -0.58, (i * 0.31 + k * 0.23) % 1, 1, False)
    for u in (9.4, 14.33): look(B3, PLAIN, 0, 0, 0.35, 0.8); box(E, u, u + 0.12, z - 0.2, z + 3.0, -0.65, 0.07, 0.025, 'btd')
    look(CY, LINE, 170, i / 5); rect(E, 9.6, 14.3, z + 2.80, z + 2.835, -0.6)
look(B1); part('laundry')
def cloth(u, z, w, h, c, P=BP):       # it is still Dhaka: washing on the line, in the year 2077 too
    look(c, CLOTH, 60, random.random(), 0.9, 0); d = 0.70 * sin(pi * (u + w / 2 - 9.4) / 5.05) ** 0.75
    for j in range(3): a, b = z - h * j / 3, z - h * (j + 1) / 3; e, g = d + 0.03 * sin(j * 2.1), d + 0.03 * sin(j * 2.1 + 2.1); face([E(u, a, e), E(u + w, a, e), E(u + w, b, g), E(u, b, g)], (1, 0, 0.1), [(0, j / 3), (1, j / 3), (1, (j + 1) / 3), (0, (j + 1) / 3)])
cloth(10.7, ZF[1] + 1.08, 0.75, 0.95, (196, 66, 34)); cloth(11.55, ZF[1] + 1.08, 0.5, 0.6, (226, 196, 60)); cloth(12.3, ZF[3] + 1.08, 0.8, 1.0, (52, 96, 190)); cloth(11.2, ZF[3] + 1.08, 0.55, 0.62, (235, 235, 225))
def tuft(x, y, z, r=0.45, n=9, c=(52, 150, 84), low=3):
    for k in range(n):
        a = 2 * pi * k / n + random.random(); l = r * random.uniform(0.7, 1.25); e = random.uniform(0.6, 1.25); w = 0.07 * r / 0.45; lv = St.lv; St.lv = lv if lv != BOTH else (BOTH if k < low else HI); look(tuple(int(q * random.uniform(0.75, 1.2)) for q in c), LEAF, 40, random.random(), 0.7, 0); t = (-sin(a) * w, cos(a) * w); m = (x + cos(a) * l * 0.5 * cos(e), y + sin(a) * l * 0.5 * cos(e), z + l * 0.62 * sin(e)); p = (x + cos(a) * l * cos(e * 0.55), y + sin(a) * l * cos(e * 0.55), z + l * 0.78 * sin(e)); b = (x, y, z); up = (cos(a) * 0.3, sin(a) * 0.3, 1)
        face([b, (m[0] + t[0], m[1] + t[1], m[2]), p, (m[0] - t[0], m[1] - t[1], m[2])], up, [(0, 0), (0.5, 1), (1, 0.5), (0.5, 0)]); St.lv = lv
part('plants')
for i, us in ((0, (10.2, 13.6)), (2, (10.4, 11.6, 12.9)), (4, (10.6, 13.2))):
    for u in us: tuft(0.22, -u, ZF[i] + 0.5, 0.5, 8); look((60, 40, 32), PLAIN, 0, 0, 0.8, 0); box(E, u - 0.16, u + 0.16, ZF[i] + 0.14, ZF[i] + 0.48, 0.06, 0.38, 0, 'bd')
# ------------------------------------------------------------ the wavy crown
part('crown')
def crown(P, n_f, fins):
    T = P[-1][4]; top = lambda p: ROOF + 1.55 + 0.62 * sin(2 * pi * (p[4] - 1.4) / 7.4) + 0.75 * math.exp(-((p[4] - 5.2) / 2.6) ** 2); b0 = lambda p: ROOF - 0.12
    look(B1, PLAIN, 0, 0, 0.32, 0.8); band(P, ROOF, ROOF + 1, 0.0, 0.16, b0, lambda p: top(p) - 0.42); look(GR, LINE, 190, 0.6); band(P, 0, 0.05, 0.17, 0.17, lambda p: top(p) - 0.42, lambda p: top(p) - 0.36); look(TRIM, PLAIN, 0, 0, 0.3, 0.85); band(P, 0, 0.2, 0.16, 0.22, lambda p: top(p) - 0.36, lambda p: top(p) - 0.12); look(CY, LINE, 250, 0.2); band(P, 0, 0.1, 0.225, 0.225, lambda p: top(p) - 0.12, lambda p: top(p) - 0.01); look(B2, PLAIN, 0, 0, 0.4, 0.7)
    A, B = shift(P, 0.22), shift(P, -0.12)
    for i in range(len(P) - 1): a, b, c, d = A[i], A[i + 1], B[i + 1], B[i]; face([(a[0], a[1], top(P[i])), (b[0], b[1], top(P[i + 1])), (c[0], c[1], top(P[i + 1])), (d[0], d[1], top(P[i]))], (0, 0, 1)); face([(d[0], d[1], ROOF), (c[0], c[1], ROOF), (c[0], c[1], top(P[i + 1])), (d[0], d[1], top(P[i]))], (-P[i][2], -P[i][3], 0))
    if fins:
        for i in range(1, len(P) - 1): p = P[i]; t = (-p[3], p[2]); w = 0.02; h = top(p) - 0.42; look(TRIM if i % 4 else CY, PLAIN if i % 4 else LINE, 0 if i % 4 else 170, i / 9 % 1, 0.3, 0.85); q = lambda d, s, z: (p[0] + p[2] * d + t[0] * s, p[1] + p[3] * d + t[1] * s, z); face([q(0.09, -w, ROOF), q(0.09, w, ROOF), q(0.24, w, h), q(0.24, -w, h)], (p[2], p[3], 0), [(0, 0), (0, 1), (h - ROOF, 1), (h - ROOF, 0)]); look(TRIM, PLAIN, 0, 0, 0.3, 0.85); face([q(0.0, -w, ROOF), q(0.09, -w, ROOF), q(0.24, -w, h), q(0.1, -w, h)], (-t[0], -t[1], 0)); face([q(0.0, w, ROOF), q(0.09, w, ROOF), q(0.24, w, h), q(0.1, w, h)], (t[0], t[1], 0))
    return top
def crown_path(ne, na, ns):
    L = [(-W + (W - R0) * i / ns, 0.0) for i in range(ns)] + [(-R0 + R0 * cos(pi / 2 * (1 - i / na)), -R0 + R0 * sin(pi / 2 * (1 - i / na))) for i in range(na + 1)] + [(0.0, -R0 - (LEN - R0) * i / ne) for i in range(1, ne + 1)]; P = finish(L); return finish([(p[0] + p[2] * d, p[1] + p[3] * d) for p in P for d in [0.12 + 0.36 * math.exp(-((p[4] - 4.5) / 2.2) ** 2) + 0.3 * math.exp(-((p[4] - 15.0) / 1.7) ** 2)]])
KP, KPL = crown_path(42, 10, 10), crown_path(15, 4, 3); St.lv = HI; TOP = crown(KP, 0, True); St.lv = LO; crown(KPL, 0, False); St.lv = BOTH
look(B2, PLAIN, 0, 0, 0.45, 0.6); box(W_, 0, LEN, ROOF, ROOF + 1.0, -0.15, 0.0, 0, 'd'); box(S_, 0.0, W, ROOF, ROOF + 1.0, -0.15, 0.0, 0, 'd')
part('crown plants')
for i in range(3, len(KP) - 1, 4):
    p = KP[i]
    if p[4] < 2.2 or 3.4 < p[4] < 6.6: continue
    tuft(p[0] - p[2] * 0.4, p[1] - p[3] * 0.4, TOP(p) - 0.12, random.uniform(0.5, 0.85), 10, low=4)
# ------------------------------------------------------------ the core over the corner
part('core tower'); C0 = (-R0, -R0, 0)
def drum(n, hi):
    look(BLACK, RACK, 210, 0.4, 0.35, 0.7); lathe(C0, [(1.12, ROOF), (1.12, 22.4)], n, uvs=lambda a, z: (a * 1.12, (z - ROOF) * 3))
    for z, r in ((20.3, 1.3), (21.45, 1.3), (22.5, 1.42)):
        look(TRIM, PLAIN, 0, 0, 0.3, 0.85); lathe(C0, [(1.1, z - 0.16), (r, z - 0.1), (r, z - 0.03)], n); lathe(C0, [(r, z + 0.05), (r - 0.05, z + 0.12), (1.0, z + 0.14)], n); look(CY, LINE, 235, z % 1, 0.3, 0); lathe(C0, [(r + 0.01, z - 0.03), (r + 0.01, z + 0.05)], n)
    look(B1, PLAIN, 0, 0, 0.3, 0.85); lathe(C0, [(1.3, 22.62), (0.62, 23.0), (0.5, 23.3), (0.0, 23.3)], n); look(CY, CORE, 230, 0.3); lathe(C0, [(0.46, 23.31), (0.0, 23.33)], n)
both(lambda k: drum(k, k > 12), 24, 10)
for i in range(6): a = 2 * pi * i / 6; look(STEEL, PLAIN, 0, 0, 0.25, 0.9); tube([(C0[0] + 1.32 * cos(a), C0[1] + 1.32 * sin(a), 22.5), (C0[0] + 1.75 * cos(a), C0[1] + 1.75 * sin(a), 23.1), (C0[0] + 1.68 * cos(a), C0[1] + 1.68 * sin(a), 23.75)], 0.05, 6, lown=3); look(GR, LINE, 240, i / 6); lathe((C0[0] + 1.68 * cos(a), C0[1] + 1.68 * sin(a), 23.75), [(0.07, 0), (0.07, 0.12), (0, 0.2)], 6)
CC = (C0[0], C0[1], 24.75)
def ring(R, r, tilt, ti, kind, c, n, k=4, blocks=0):
    def T(p): x, y, z = p[0] - CC[0], p[1] - CC[1], p[2] - CC[2]; a, b = cos(tilt), sin(tilt); y, z = y * a - z * b, y * b + z * a; a, b = cos(ti), sin(ti); x, z = x * a + z * b, -x * b + z * a; return (CC[0] + x, CC[1] + y, CC[2] + z)
    look(TRIM if kind == PLAIN else c, kind, 235, 0.5, 0.3, 0.8); lathe(CC, [(R - r, -r * 1.6), (R + r, -r * 1.6), (R + r, r * 1.6), (R - r, r * 1.6), (R - r, -r * 1.6)], n, tilt=T, uvs=lambda a, z: (a * R, z))
    for i in range(blocks): a = 2 * pi * i / blocks; look(WH, kind, 255, i / blocks); lathe(CC, [(R - r * 2, -r * 3), (R + r * 2, -r * 3), (R + r * 2, r * 3), (R - r * 2, r * 3), (R - r * 2, -r * 3)], 1, a, a + 0.09, T, uvs=lambda a, z: (a * R, z))
both(lambda n: ring(1.55, 0.045, 0.42, 0.0, SPIN, CY, n, blocks=8), 48, 20); both(lambda n: ring(1.2, 0.035, -0.5, 0.35, SPUN, GR, n, blocks=5), 40, 16)
look(WH, SPIN, 200, 0.7, 0.2, 0)
def crystal(R, H):
    V = [(cos(2 * pi * i / 6) * R, sin(2 * pi * i / 6) * R, 0) for i in range(6)]
    for i in range(6):
        for h in (H, -H): a, b = V[i], V[(i + 1) % 6]; look((CY, WH, GR)[i % 3], SPIN, 210 + (i % 2) * 40, i / 6); face([tuple(CC[q] + v[q] for q in range(3)) for v in (a, b, (0, 0, h))], (a[0] + b[0], a[1] + b[1], h * 0.4), [(0, 0), (0.3, 0), (0.15, 0.5)])
crystal(0.36, 0.62)
# ------------------------------------------------------------ things on the roof
part('roof things')
look(B2, PLAIN, 0, 0, 0.4, 0.7); hx, hy, hz = (-4.6, -2.3), (-10.2, -7.2), (ROOF, 22.0)
def block(x0, x1, y0, y1, z0, z1, c=0.05): f = lambda u, z, d=0: (d, -u, z); OUTW[f] = (1, 0, 0); MIRR[f] = 1; box(f, -y1, -y0, z0, z1, x0, x1, c, 'd')
block(*hx, *hy, *hz); look(GR, LINE, 200, 0.4); block(-4.62, -2.28, -10.22, -7.18, 21.6, 21.66, 0)
look((20, 24, 26), PLAIN, 0, 0, 0.45, 0.1); T0 = (-3.45, -8.7, 22.0); both(lambda n: lathe(T0, [(0.86, 0.35), (0.86, 1.65), (0.6, 1.95), (0.22, 2.0), (0.22, 2.12), (0, 2.12)], n), 18, 8); look(GR, CORE, 180, 0.2); both(lambda n: lathe(T0, [(0.875, 0.72), (0.875, 0.98)], n), 18, 8); look(STEEL, PLAIN, 0, 0, 0.3, 0.9)
for a in range(4): tube([(T0[0] + 0.7 * cos(a * pi / 2 + 0.8), T0[1] + 0.7 * sin(a * pi / 2 + 0.8), 22.0), (T0[0] + 0.7 * cos(a * pi / 2 + 0.8), T0[1] + 0.7 * sin(a * pi / 2 + 0.8), 22.4)], 0.05, 4, lown=3)
def dish(x, y, z, R, yaw, el, h):
    f = (cos(yaw) * cos(el), sin(yaw) * cos(el), sin(el)); s = norm(cross(f, (0, 0, 1))); u = cross(s, f); o = (x, y, z + h)
    T = lambda p: tuple(o[q] + s[q] * (p[0] - x) + u[q] * (p[1] - y) + f[q] * (p[2] - z) for q in range(3)); look(STEEL, PLAIN, 0, 0, 0.3, 0.9); tube([(x, y, z), o], 0.05, 6, lown=3); prof = [(R * k / 4, R * 0.32 * (k / 4) ** 2) for k in range(5)]
    look((168, 182, 186), PLAIN, 0, 0, 0.4, 0.4); both(lambda n: (lathe((x, y, z), prof, n, tilt=T, hintout=-1), lathe((x, y, z - 0.03), prof, n, tilt=T)), 18, 8); look(CY, LINE, 200, 0.4); both(lambda n: lathe((x, y, z), [(R, R * 0.32), (R + 0.035, R * 0.32)], n, tilt=T, hintout=-1), 18, 8); look(STEEL, PLAIN, 0, 0, 0.3, 0.9)
    for a in (0.4, 2.5, 4.6): tube([T((x + R * 0.9 * cos(a), y + R * 0.9 * sin(a), z + R * 0.28)), T((x, y, z + R * 0.95))], 0.018, 4)
    look(AM, LINE, 230, 0.5); tube([T((x, y, z + R * 0.85)), T((x, y, z + R * 1.05))], 0.06, 6, lown=4, cap=True)
dish(-1.5, -13.2, ROOF, 1.05, 0.5, 0.6, 2.7); dish(-3.9, -12.6, ROOF, 0.7, 2.4, 0.7, 2.3); dish(-0.9, -9.9, ROOF, 0.5, 0.2, 0.5, 2.6)
look(STEEL, PLAIN, 0, 0, 0.3, 0.9); M0 = (-2.5, -7.0); tube([(*M0, ROOF), (*M0, 26.2)], 0.045, 6, lown=3); [tube([(M0[0] - 0.5 + k * 0.1, M0[1], 23.4 + k * 0.6), (M0[0] + 0.5 - k * 0.1, M0[1], 23.4 + k * 0.6)], 0.018, 4) for k in range(4)]; look(AM, LINE, 255, 0.9); lathe((*M0, 26.2), [(0.09, 0), (0.09, 0.16), (0, 0.22)], 6)
for k in range(2):
    y = -4.6 - k * 1.35; look((120, 134, 138), PLAIN, 0, 0, 0.4, 0.5); block(-4.5, -3.1, y - 0.6, y + 0.6, ROOF, ROOF + 1.15, 0.04); look(BLACK, FAN, 120, 0.3 * k); n = 12; face([(-3.8 + 0.5 * cos(2 * pi * i / n), y + 0.5 * sin(2 * pi * i / n), ROOF + 1.16) for i in range(n)], (0, 0, 1), [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)])
# ------------------------------------------------------------ pipes and cables on the front
part('pipes'); look(STEEL, PLAIN, 0, 0, 0.35, 0.85)
for u, r in ((9.02, 0.05), (4.86, 0.0)):
    if r: tube([E(u, 3.1, 0.14), E(u, 9.3, 0.14), E(u, 9.6, 0.14), E(u, 16.0, 0.14)], r, 8, lown=4); [box(E, u - 0.09, u + 0.09, z, z + 0.07, 0.03, 0.21, 0, 'b') for z in (3.5, 6.0, 8.4, 11, 13.4, 15.6)]
part('cables')
def sag(a, b, s, n=9): return [tuple(a[q] + (b[q] - a[q]) * i / n - (s * 4 * (i / n) * (1 - i / n) if q == 2 else 0) for q in range(3)) for i in range(n + 1)]
for k in range(6):
    look((14, 16, 18) if k % 3 else (24, 70, 80), PLAIN, 0, 0, 0.6, 0); tube(sag(E(4.5, 6.05 + k * 0.05, 0.16 + k * 0.02), E(9.45, 6.2 - k * 0.07, 0.16 + (k % 3) * 0.05), 0.12 + k * 0.07), 0.014 + 0.005 * (k % 2), 4, lown=3 if k % 3 == 0 else 0)
for k in range(3): look((14, 16, 18), PLAIN, 0, 0, 0.6, 0); R = 0.24 - k * 0.03; tube([E(9.15 + R * cos(t) * 0.8, 5.75 + R * sin(t), 0.2 + k * 0.03) for t in (2 * pi * q / 12 for q in range(12))], 0.016, 4, True)
# ------------------------------------------------------------ ground floor: the shops
part('ground')
look((20, 118, 130), PLAIN, 0, 0, 0.35, 0.5); f = lambda u, z, d=0: (d, -u, z); OUTW[f] = (1, 0, 0); MIRR[f] = 1; box(f, 0.0, 0.42, 0, 3.02, -0.42, 0.0, 0.05, 'td')
look(CY, LINE, 220, 0.7); [rect(q, 0.19, 0.23, 0.35, 2.95, 0.006, None, [(0, 0), (0, 1), (2.6, 1), (2.6, 0)]) for q in (E, N_)]
def wall(f, u0, u1, z0, z1, c=B2, d=-0.03): look(c, PLAIN, 0, 0, 0.5, 0.5); rect(f, u0, u1, z0, z1, d)
def shutter(f, u0, u1, z1, tex, c):
    """Slats on high; the picture runs over all of them."""
    z0 = 0.18; look(TRIM, PLAIN, 0, 0, 0.35, 0.8); box(f, u0 - 0.08, u0, 0.0, z1 + 0.05, -0.1, 0.045, 0.015, 'b'); box(f, u1, u1 + 0.08, 0.0, z1 + 0.05, -0.1, 0.045, 0.015, 'b'); box(f, u0 - 0.08, u1 + 0.08, z1, z1 + 0.32, -0.1, 0.07, 0.03, 'b'); look((60, 60, 58), PLAIN, 0, 0, 0.8, 0); box(f, u0 - 0.08, u1 + 0.08, 0.0, z0, -0.1, 0.02, 0, 'b')
    x, y, w, h = ATLAS[tex]; e = 2; a, b = (x + e) / 1024, (x + w - e) / 1024; q0, q1 = 1 - (y + h - e) / 1024, 1 - (y + e) / 1024
    if MIRR[f]: a, b = b, a
    n = 18; look(c, SIGN, 60, 0.0, 0.45, 0.4); lv = St.lv; St.lv = LO; rect(f, u0, u1, z0, z1, 0.0, tex); St.lv = HI
    for i in range(n):
        for k in range(2): y0, y1 = z0 + (z1 - z0) * (i + k * 0.7) / n, z0 + (z1 - z0) * (i + (0.7 if not k else 1)) / n; d0, d1 = ((0.0, 0.012) if not k else (0.012, 0.0)); t = lambda z: q0 + (q1 - q0) * (z - z0) / (z1 - z0); face([f(u0, y0, d0), f(u1, y0, d0), f(u1, y1, d1), f(u0, y1, d1)], OUTW[f], [(a, t(y0)), (b, t(y0)), (b, t(y1)), (a, t(y1))])
    St.lv = lv
wall(N_, 0.42, W, 0, 3.02); wall(E, 0.42, 9.75, 0, 3.02); wall(E, 12.75, LEN, 0, 3.02)
shutter(N_, 0.62, 2.72, 2.3, 'shutA', (40, 90, 96)); shutter(E, 0.62, 2.72, 2.3, 'shutB', (40, 90, 96)); shutter(E, 12.95, 14.5, 2.3, 'shutA', (90, 80, 40))
window(N_, 2.95, 4.05, 0.75, 2.35, 0.0, 0.13, 1, False); look(B3, PLAIN, 0, 0, 0.4, 0.8); plate(N_, 4.15, W - 0.03, 0.05, 2.4, -0.02, 0.05)
part('wave wall'); u0, u1 = 2.92, 9.0
for a in range(4): wd = (u1 - u0) / 4; look((B1, B2)[a % 2], PLAIN, 0, 0, 0.4, 0.7); plate(E, u0 + a * wd + 0.01, u0 + (a + 1) * wd - 0.01, 0.12, 2.95, -0.03, 0.035)
def wave(z, am, wl, ph, c, w, s, n=34, a=2.95, b=8.95, d=0.02):
    look(c, LINE, s, ph, 0.4, 0); q = lambda u: z + am * sin(2 * pi * (u / wl + ph)) + am * 0.35 * sin(2 * pi * (u / wl * 2.3 + ph)); lv = St.lv
    for l, m in ((HI, n), (LO, n // 2)):
        St.lv = l
        for i in range(m): p, r = a + (b - a) * i / m, a + (b - a) * (i + 1) / m; face([E(p, q(p) - w / 2, d), E(r, q(r) - w / 2, d), E(r, q(r) + w / 2, d), E(p, q(p) + w / 2, d)], (1, 0, 0), [(p, 0), (r, 0), (r, 1), (p, 1)])
    St.lv = lv
wave(0.62, 0.13, 2.4, 0.0, CY, 0.075, 225); wave(0.82, 0.15, 2.4, 0.12, GR, 0.05, 210); wave(1.02, 0.17, 2.4, 0.24, AM, 0.035, 190)
window(E, 3.35, 4.35, 1.55, 2.3, 0.01, 0.6, 1, False); window(E, 4.75, 5.55, 1.55, 2.3, 0.01, 0.33, 1, False)
look(TRIM, PLAIN, 0, 0, 0.3, 0.85); box(E, 6.0, 6.08, 0.1, 2.5, -0.03, 0.05, 0.01, 'b'); box(E, 7.12, 7.2, 0.1, 2.5, -0.03, 0.05, 0.01, 'b'); box(E, 6.0, 7.2, 2.5, 2.62, -0.03, 0.05, 0.01, 'b'); look((26, 44, 50), PLAIN, 0, 0, 0.3, 0.9); plate(E, 6.08, 6.59, 0.1, 2.5, 0.0, 0.04); plate(E, 6.61, 7.12, 0.1, 2.5, 0.0, 0.04); look(GR, LINE, 230, 0.2); rect(E, 6.592, 6.608, 0.1, 2.5, 0.035, None, [(0, 0), (0, 1), (2.4, 1), (2.4, 0)])
look(BLACK, SCREEN, 215, 0.1, 0.25, 0); rect(E, 7.36, 7.94, 1.05, 2.08, 0.045, 'door'); look(TRIM, PLAIN, 0, 0, 0.3, 0.8); [box(E, a, b, c, e, 0.0, 0.07, 0.01, 'b') for a, b, c, e in ((7.31, 7.36, 1.0, 2.13), (7.94, 7.99, 1.0, 2.13), (7.31, 7.99, 2.08, 2.13), (7.31, 7.99, 1.0, 1.05))]
look(WH, SIGN, 40, 0, 0.6, 0); rect(E, 8.2, 8.72, 1.2, 2.35, 0.03, 'note')
part('tea stall'); a, b, dp = 9.75, 12.75, 0.95
look((38, 58, 60), PLAIN, 0, 0, 0.6, 0.3); rect(E, a, b, 0, 3.0, -dp); face([E(a, 0, -dp), E(a, 3, -dp), E(a, 3, 0), E(a, 0, 0)], (0, -1, 0)); face([E(b, 0, -dp), E(b, 3, -dp), E(b, 3, 0), E(b, 0, 0)], (0, 1, 0)); face([E(a, 2.5, -dp), E(b, 2.5, -dp), E(b, 2.5, 0), E(a, 2.5, 0)], (0, 0, -1)); face([E(a, 0.1, -dp), E(b, 0.1, -dp), E(b, 0.1, 0), E(a, 0.1, 0)], (0, 0, 1)); rect(E, a, b, 0, 0.1, 0)
look(AM, LINE, 235, 0.1); box(E, a + 0.3, b - 0.3, 2.43, 2.48, -0.5, -0.44, 0, ''); look((92, 60, 34), PLAIN, 0, 0, 0.7, 0); box(E, a + 0.05, b - 0.9, 0.1, 0.92, -0.5, -0.06, 0.03, 'bd'); look(STEEL, PLAIN, 0, 0, 0.25, 0.9); box(E, a + 0.02, b - 0.87, 0.92, 0.97, -0.54, -0.02, 0.012, ''); box(E, a + 0.2, b - 0.2, 1.62, 1.66, -dp, -0.68, 0, '')
look(GR, LINE, 200, 0.4); rect(E, a + 0.08, b - 0.93, 0.84, 0.87, -0.055, None, [(0, 0), (2, 0), (2, 1), (0, 1)])
look((190, 196, 196), PLAIN, 0, 0, 0.2, 0.9); K = E(a + 0.5, 0.97, -0.28); both(lambda n: lathe(K, [(0.15, 0), (0.17, 0.1), (0.13, 0.24), (0.05, 0.28), (0.0, 0.31)], n), 14, 7); tube([(K[0], K[1] - 0.12, K[2] + 0.1), (K[0], K[1] - 0.25, K[2] + 0.22), (K[0], K[1] - 0.30, K[2] + 0.23)], 0.022, 5); tube([(K[0], K[1] + 0.1, K[2] + 0.22), (K[0], K[1] + 0.05, K[2] + 0.38), (K[0], K[1] - 0.06, K[2] + 0.38), (K[0], K[1] - 0.1, K[2] + 0.24)], 0.012, 4)
St.lv = HI
for i in range(6): look((198, 110, 48), PLAIN, 0, 0, 0.15, 0); lathe(E(a + 0.95 + i * 0.11, 0.97, -0.2 - 0.1 * (i % 2)), [(0.028, 0), (0.036, 0.09), (0, 0.085)], 7)
for i in range(9): look(((200, 60, 40), (230, 180, 60), (60, 140, 190), (90, 170, 90))[i % 4], PLAIN, 0, 0, 0.4, 0); c = E(a + 0.45 + i * 0.26, 1.66, -0.8); lathe(c, [(0.07, 0), (0.07, 0.2), (0.045, 0.23), (0.045, 0.27), (0, 0.27)], 8)
St.lv = BOTH; look(BLACK, SCREEN, 225, 0.2, 0.25, 0); rect(E, b - 0.80, b - 0.12, 1.0, 1.9, -0.6, 'menu'); look(TRIM, PLAIN, 0, 0, 0.3, 0.8); box(E, b - 0.86, b - 0.06, 0.1, 1.96, -0.8, -0.61, 0.02, 'bd'); look(BLACK, SCREEN, 225, 0.0, 0.25, 0); rect(E, a + 0.02, b - 0.02, 2.5, 3.0, 0.045, 'tea'); look(TRIM, PLAIN, 0, 0, 0.3, 0.8); box(E, a - 0.02, b + 0.02, 2.46, 3.03, -0.02, 0.04, 0, 'b')
# ------------------------------------------------------------ the boards at the crossing
part('boards')
def ticker(P):
    look(TRIM, PLAIN, 0, 0, 0.3, 0.8); band(P, 2.60, 2.64, -0.05, -0.02); band(P, 2.96, 3.0, -0.02, -0.08); deck(P, 2.60, -0.05, -0.5, -1); look(BLACK, SCREEN, 235, 0.9, 0.25, 0); x, y, w, h = ATLAS['tick']; q0, q1 = 1 - (y + h - 6) / 1024, 1 - (y + 6) / 1024
    band(P, 2.64, 2.96, -0.02, uv=lambda a, b: [(-a / 5.6, q0), (-b / 5.6, q0), (-b / 5.6, q1), (-a / 5.6, q1)])
both(ticker, CP, CPL)
u0, u1, z0, z1, d = 0.25, 4.65, 3.32, 4.32, 0.80
look(TRIM, PLAIN, 0, 0, 0.28, 0.85); box(N_, u0 - 0.06, u1 + 0.06, z0 - 0.06, z1 + 0.06, d - 0.14, d - 0.02, 0.03); look(BLACK, SCREEN, 235, 0.0, 0.25, 0); rect(N_, u0, u1, z0, z1, d - 0.012, 'board'); look(CY, LINE, 240, 0.0)
for a, b, c, e in ((u0 - 0.05, u1 + 0.05, z1 + 0.005, z1 + 0.035), (u0 - 0.05, u1 + 0.05, z0 - 0.035, z0 - 0.005)): rect(N_, a, b, c, e, d - 0.01, None, [(0, 0), (4.5, 0), (4.5, 1), (0, 1)])
part('blade')
def blade(x, z0, z1, y0, y1):    # a narrow sign that stands out from the north front, to be read from both ends of Road 8
    for s in (1, -1):
        g = lambda u, z, d=0, s=s: (x + s * 0.05, u, z); OUTW[g] = (s, 0, 0); MIRR[g] = 0 if s > 0 else 1; look(BLACK, SCREEN, 235, 0.0, 0.25, 0); rect(g, y0, y1, z0, z1, 0, 'blade')
    look(CY, LINE, 230, 0.4); [face(p, h) for p, h in (([(x - 0.05, y1, z0), (x + 0.05, y1, z0), (x + 0.05, y1, z1), (x - 0.05, y1, z1)], (0, 1, 0)), ([(x - 0.05, y0, z1), (x + 0.05, y0, z1), (x + 0.05, y1, z1), (x - 0.05, y1, z1)], (0, 0, 1)), ([(x - 0.05, y0, z0), (x + 0.05, y0, z0), (x + 0.05, y1, z0), (x - 0.05, y1, z0)], (0, 0, -1)))]
blade(-4.70, 11.2, 13.65, 0.05, 0.79)
# ------------------------------------------------------------ the sides nobody passes: big panels, lights above the neighbours
part('back'); fill(W_, 0.05, LEN - 0.05, 16.0, ROOF - 0.05, (), 2.6); fill(S_, 0.05, W - 0.05, 3.2, ROOF - 0.05, (), 2.6)
for u in (1.2, 5.4, 9.6, 13.2): trace(W_, [(u, 16.1), (u, 17.3), (u + 0.5, 17.8), (u + 0.5, 20.1)], 0.06, (CY, GR)[int(u) % 2], 210, pads='a')
for u in (0.8, 2.4, 4.0): trace(S_, [(u, 3.3), (u, 9.0 + u), (u + 0.3, 9.3 + u), (u + 0.3, 20.1)], 0.06, (CY, GR)[int(u) % 2], 210, pads='a')
# ------------------------------------------------------------ hologram: seen through, a mesh of its own
part('hologram'); St.lv = HOLO; look(CY, BEAM, 90, 0.2); lathe(C0, [(0.42, 23.33), (0.95, 25.0), (1.15, 26.2)], 20, uvs=lambda a, z: (a, (z - 23.33) / 2.87))
x, y, w, h = ATLAS['ring']; q0, q1 = 1 - (y + h - 2) / 1024, 1 - (y + 2) / 1024; look(CY, HRING, 230, 0.5); lathe((C0[0], C0[1], 0), [(2.05, 23.75), (2.12, 24.27)], 40, uvs=lambda a, z: (-a / pi, q0 if z < 24 else q1))
look(GR, GLOBE, 120, 0.3); lathe(CC, [(0.92 * cos(t), 0.92 * sin(t)) for t in [-pi / 2 + pi * i / 8 for i in range(9)]], 18, uvs=lambda a, z: (a / pi * 9, math.asin(max(-1, min(1, z / 0.92))) / pi * 9))
# ------------------------------------------------------------ from far away: the same shape with few surfaces and broader lines
part('far'); St.lv = FAR; look(B1, PLAIN, 0, 0, 0.4, 0.7); P = corner_path(0.34); LL = [(p[0] - p[2] * 0.4, p[1] - p[3] * 0.4) for p in P]
rect(E, 4.44, LEN, 0, ROOF); rect(N_, 4.44, W, 0, ROOF); rect(W_, 0, LEN, 0, ROOF); rect(S_, 0, W, 0, ROOF); face([(-W, -LEN, ROOF), (0, -LEN, ROOF), (0, -R0, ROOF), (-R0, 0, ROOF), (-W, 0, ROOF)], (0, 0, 1)); rect(E, 0, 4.44, 0, 3.0, 0.0); rect(N_, 0, 4.44, 0, 3.0, 0.0)
for i, z in enumerate(ZF):
    look(BLACK, RACK, 190, i / 5, 0.4, 0.6); band(P, z + 0.1, z + 3.05, -0.3, uv=lambda a, b: [(a, 0), (b, 0), (b, 9), (a, 9)]); look(TRIM, PLAIN, 0, 0, 0.3, 0.8); band(P, z - 0.2, z + 1.0, -0.03); look(CY, LINE, 200, i / 5); band(P, z - 0.08, z + 0.08, 0.0); Q = belly_path(9.4, 14.45, 0.6, 4); look(TRIM, PLAIN, 0, 0, 0.3, 0.8); band(Q, z - 0.2, z + 1.0, 0.0); look(GR if i % 2 else CY, LINE, 190, i / 5); band(Q, z - 0.08, z + 0.08, 0.02); look(BLACK, GLASS, 200, i * 0.3 % 1, 0.1, 0.2); rect(E, 9.5, 14.3, z + 1.0, z + 2.6, 0.02)
for w in WIN: look(BLACK, GLASS, 200, 0.4, 0.1, 0.2); rect(E, *w, 0.03)
look(BLACK, SCREEN, 230, 0.5, 0.3, 0); rect(E, *SCR, 0.1, 'term'); rect(N_, 0.25, 4.65, 3.32, 4.32, 0.8, 'board'); rect(E, 9.75, 12.75, 2.5, 3.0, 0.05, 'tea'); crown(crown_path(9, 3, 2), 0, False)
for u, c in ((4.7, CY), (9.24, CY), (6.9, GR)): look(c, LINE, 200, 0.3); rect(E, u - 0.06, u + 0.06, 3.2 if u != 6.9 else 15.6, 20, 0.05, None, [(0, 0), (0, 1), (17, 1), (17, 0)])
drum(8, False); ring(1.55, 0.07, 0.42, 0.0, SPIN, CY, 14); ring(1.2, 0.05, -0.5, 0.35, SPUN, GR, 10); crystal(0.45, 0.7); look(B2, PLAIN, 0, 0, 0.4, 0.7); block(*hx, *hy, *hz, 0); look((20, 24, 26), PLAIN, 0, 0, 0.45, 0.1); lathe(T0, [(0.86, 0.35), (0.86, 1.65), (0.4, 2.0), (0, 2.0)], 6)
