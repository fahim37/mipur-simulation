"""Distance fields of the human body: head with face, hair, beard, hands, feet, torso and legs. All take P = (x, y, z) arrays."""
from meshkit import *
from skel import *

# ---------------------------------------------------------------- head. Eye line y 1.622, chin 1.513, crown 1.735
EYE = V(.0315, 1.6215, -.0735); ER = .0122
class Face:
    """Numbers that make one face differ from another."""
    def __init__(s, **k):
        s.fem = 0.; s.old = 0.; s.wide = 1.; s.nose = 1.; s.jaw = 1.; s.lips = 1.; s.brow = 1.; s.cheek = 1.; s.beard = 0.; s.mous = 0.; s.stub = .5; s.neck = 1.; s.seed = 1; s.open = 1.; s.__dict__.update(k)
def lids(x, F):
    """Upper and lower edge of the eye opening."""
    u = (x - EYE[0]) / .0150; k = np.maximum(1 - np.abs(u) ** 2.2, 0); tilt = .0010 * u; return EYE[1] + tilt + .0053 * F.open * k * (1 - .12 * u) - .0004, EYE[1] + tilt * .9 - .0041 * F.open * k * (1 + .10 * u) - .0002
def lip_up(M, l=1.): return smin(ell(M, (.0066, 1.5656, -.0940), (.0100, .0046 * l, .0066)), ell(M, (.0140, 1.5632, -.0895), (.0092, .0034 * l, .0062)), .003)
def lip_lo(P, l=1.): return ell(P, (0, 1.5550, -.0915), (.0150, .0064 * l, .0080))
def f_head(P, F, fine=False):
    M = mir(P); x, y, z = M; q = (P[0] / F.wide, P[1], P[2]); m = mir(q); j = F.jaw; fe = F.fem
    d = ell(q, (0, 1.654, .016), (.0730, .0820, .0880)); d = smin(d, ell(q, (0, 1.6500, -.0330), (.0560, .0520, .0550)), .030); d = smin(d, ell(q, (0, 1.5840, -.0340), (.0470 * j, .0640, .0520)), .028)
    d = smin(d, limb(m, (.0480 * j, 1.5760, .012), (.0250 * j, 1.5275, -.0560), [.0130, .0125 - .002 * fe, .0125 - .001 * fe]), .024); d = smin(d, ell(q, (0, 1.5265, -.0690), (.0180 - .003 * fe, .0135, .0195)), .020)
    d = smin(d, ell(m, (.0430, 1.6000, -.0485), (.0185, .0120 * F.cheek, .0185)), .034); d = smin(d, ell(m, (.0290, 1.5740, -.0590), (.0190, .0210, .0185 - .004 * F.old)), .020) # cheekbone, cheek
    d = smin(d, limb(m, (.0070, 1.6400, -.0815), (.0420, 1.6445, -.0640), [.0075, .0085 * F.brow, .0035]), .018) # brow ridge
    d = smin(d, ell(q, (0, 1.6300, -.0715), (.0120, .0220, .0150)), .012)
    d = smax(d, -ell(M, (.0318, 1.6222, -.0955), (.0190, .0116, .0165)), .011) # socket
    n = F.nose; nl = limb(P, (0, 1.6290, -.0840), (0, 1.5935, -.1035 - .003 * (n - 1)), [.0050, .0056, .0066, .0082 * n]); nl = smin(nl, sphere(P, (0, 1.5895, -.1060 - .003 * (n - 1)), .0088 * n), .007); d = smin(d, nl, .0095)
    d = smin(d, ell(M, (.0110 * n, 1.5868, -.0965), (.0060, .0064, .0088)), .0055); d = smax(d, -ell(M, (.0060 * n, 1.5795, -.1015), (.0032, .0034, .0052), rot('y', 18)), .0020)
    d = smin(d, ell(P, (0, 1.5630, -.0745), (.0245, .0210, .0225)), .015) # muzzle
    d = smax(d, -limb(P, (0, 1.5790, -.1030), (0, 1.5705, -.1025), [.0028, .0030]), .0050)
    l = F.lips; d = smin(d, lip_up(M, l), .0050); d = smin(d, lip_lo(P, l), .0050); d = smax(d, -limb(M, (0, 1.5607, -.1032), (.0232, 1.5602, -.0830), [.0013, .0010, .0010]), .0024)
    d = smax(d, -ell(P, (0, 1.5455, -.0990), (.0150, .0036, .0070)), .009) # below the lower lip
    if F.old > 0:
        o = F.old; d = smax(d, -limb(M, (.0145, 1.5860, -.0950), (.0280, 1.5560, -.0790), [.0022 * o + 1e-4, .0024 * o + 1e-4, .0014 * o + 1e-4]), .006); d = smin(d, ell(M, (.0315, 1.6090, -.0780), (.0115, .0035, .0050)), .004)
    # eyeball and lids
    ball = sphere(M, EYE, ER); a, b = lids(M[0], F); lid = sphere(M, EYE + V(0, 0, -.0002), ER + .0016); op = np.maximum(y - a, b - y); op = np.where(np.abs(M[0] - EYE[0]) > .0149, 1, op); lid = smax(lid, -op, .0007); d = smin(d, np.maximum(lid, z + .0600), .0024); d = np.minimum(d, np.maximum(ball, z + .062))
    if fine: d = smax(d, -np.maximum(np.abs(y - a - .0040) - .00020, np.abs(M[0] - EYE[0]) - .0140), .0009)
    ez = rot('y', -24) @ rot('x', 10); e = ell(M, (.0758 * F.wide, 1.6120, .0130), (.0060, .0300, .0180), ez); e = smax(e, -ell(M, (.0818 * F.wide, 1.6120, .0105), (.0052, .0215, .0118), ez), .0035); e = smin(e, ell(M, (.0773 * F.wide, 1.6110, .0170), (.0034, .0150, .0052), ez), .0030); e = smax(e, -ell(M, (.0828 * F.wide, 1.6070, .0060), (.0062, .0085, .0062), ez), .0030); e = smin(e, ell(M, (.0728 * F.wide, 1.6060, -.0010), (.0042, .0062, .0040)), .0030); d = smin(d, e, .0085)
    r = F.neck; nk = limb(P, (0, 1.400, .038), (0, 1.560, .012), [.0600 * r, .0560 * r, .0545 * r, .0550 * r]); nk = smin(nk, limb(M, (.022, 1.425, -.012), (.054, 1.580, .018), [.0130 * r, .0120 * r, .0140]), .015); nk = smin(nk, sphere(P, (0, 1.4870, -.0245), .0120 * (1 - .8 * fe)), .012); nk = smin(nk, limb(M, (.022, 1.515, .036), (.046, 1.440, .034), [.028, .030, .028]), .040)
    return smin(d, nk, .017)

def hairline(P, F):
    """Positive where head hair grows (metres above the hairline)."""
    th = np.arctan2(np.abs(P[0]), -(P[2] - .010)); H = [1.6930, 1.6945, 1.6990, 1.6900, 1.6560, 1.6120, 1.5975, 1.6420, 1.6440, 1.6000, 1.5680, 1.5600] if not F.fem else [1.6940, 1.6945, 1.6940, 1.6850, 1.6620, 1.6350, 1.6300, 1.6450, 1.6400, 1.5900, 1.5620, 1.5560]
    return P[1] - cint(th, [0, .30, .55, .78, 1.02, 1.18, 1.32, 1.46, 1.85, 2.10, 2.45, 3.15], H) + .0022 * vnoise(P[0] * 170, P[1] * 60, P[2] * 170, F.seed)
def flow(P, s=0, k=420.):
    """Fine strands: noise stretched along the way the hair lies."""
    x, y, z = np.broadcast_arrays(*P); t = np.clip((y - 1.672) / .035, 0, 1); a = np.clip(np.abs(x) / .072, 0, 1) ** 2 * (1 - t); w = vnoise(x * 24, y * 24, z * 24, s + 3) * 3.; top = vnoise(x * k + z * 90 + w, y * 12, z * 34, s); sd = vnoise(x * 12, y * 30, z * k + y * 120 + w, s + 1); bk = vnoise(x * k + w, y * 30, z * 12, s + 2); c = np.where(z > .03, bk, top); return c * (1 - a) + sd * a
def hair_thick(P, F):
    x, y, z = np.broadcast_arrays(*P); hl = hairline(P, F); t = sst(1.668, 1.722, y); fr = sst(.02, -.075, z)
    if F.fem: T = .0100 + .006 * t; part = np.exp(-(x / .0035) ** 2) * sst(.05, -.02, z) * t; T = T * (1 - .75 * part) + .0015 * flow(P, F.seed, 130.); return T * sst(0, .012, hl), hl
    cl = 1 - np.abs(vnoise(x * 58 + z * 26 + 3, y * 16, z * 26, F.seed + 20)); cl2 = 1 - np.abs(vnoise(x * 120 + z * 40, y * 20, z * 44, F.seed + 21))
    T = .0022 + .0045 * sst(1.600, 1.665, y) + t * (.0055 + .0060 * (cl - .5) + .0040 * (cl2 - .5)); T = T * (1 - .45 * F.old); return T * sst(-.001, .012 + .008 * t, hl), hl
def f_hair(P, F, skull=None):
    """The head with hair on. The crown is lifted, so that short hair stands up instead of growing forwards."""
    x, y, z = P; T, hl = hair_thick(P, F); up = 0 if F.fem else (.0200 + .0075 * sst(.02, -.06, z) + .0035 * np.clip(x / .04, -1, 1) * sst(.02, -.05, z)) * sst(1.668, 1.735, y) * sst(.0800, .0480, np.abs(x)) * sst(-.004, .030, hl) * (1 - .5 * F.old); return np.where(hl > -.004, f_skull((x, y - up, z + .10 * up), F) - T, .01)
def f_skull(P, F): q = (P[0] / F.wide, P[1], P[2]); d = ell(q, (0, 1.654, .016), (.0730, .0820, .0880)); d = smin(d, ell(q, (0, 1.6500, -.0330), (.0560, .0520, .0550)), .030); return smin(smin(d, ell(q, (0, 1.5840, -.0340), (.0470 * F.jaw, .0640, .0520)), .028), limb(P, (0, 1.400, .032), (0, 1.565, .016), [.0650 * F.neck, .0560 * F.neck, .0535 * F.neck, .0545 * F.neck]), .017)
def f_beard(P, F, skull, long=.0):
    """Beard and moustache as a skin that swells out of the jaw."""
    x, y, z = np.broadcast_arrays(*P); ax = np.abs(x); jawl = 1.5800 + .30 * np.maximum(ax - .030, 0) - .9 * np.maximum(.030 - ax, 0) * (ax < .030); m = np.minimum(jawl - y, .022 - z); m = np.minimum(m, y - 1.490); must = np.minimum(np.minimum(y - 1.5665, 1.5790 - y - .10 * ax), .0270 - ax); mouth = np.maximum(np.abs(y - 1.5610) - .0060, ax - .0230); m = np.minimum(m, np.where(z < -.07, mouth, 1)); m = np.where(z < -.07, np.maximum(m, must), m); st = vnoise(x * 330, y * 26, z * 330, 4)
    T = (.0065 + .0020 * st) * sst(0, .009, m); return np.where(m > -.003, skull - T, .01), m

# ---------------------------------------------------------------- arms and hands (right side; mirrored by |x|)
OUTA = norm(np.cross(AD, V(0, 0, 1))); OUTA = OUTA if OUTA[1] > 0 else -OUTA; DIRA = np.stack([OUTA, V(0, 0, 1), AD], 1); EX = norm(np.cross(AD, V(0, 0, -1)))
def AXR(a, deg): t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def hand_parts(M, pinch=0.):
    """Palm, four fingers, thumb in a relaxed curl."""
    R = np.stack([PALM, HD, RADIAL], 1); d = rbox(M, WR + HD * .050 + PALM * .002, (.0125, .0480, .0370), .0125, R); d = smin(d, ell(M, WR + HD * .040 + RADIAL * .024 + PALM * .009, (.0125, .0290, .0150), R), .012); d = smin(d, ell(M, WR + HD * .045 - RADIAL * .026 + PALM * .007, (.0110, .0330, .0120), R), .010)
    F = []
    for i, (o, ln, r, sp) in enumerate(((.0290, .92, .0087, .06), (.0098, 1.0, .0090, .015), (-.0098, .94, .0086, -.03), (-.0282, .76, .0076, -.09))):
        a = WR + HD * (.090 - .004 * (i == 3) - .002 * (i == 0)) + RADIAL * o; u = norm(HD * .90 + PALM * (.36 + .05 * i) + RADIAL * sp); v = norm(HD * .70 + PALM * (.70 + .05 * i) + RADIAL * sp * .6); w = norm(HD * .50 + PALM * (.86 + .04 * i)); b = a + u * .0425 * ln; c = b + v * .0265 * ln; e = c + w * .0200 * ln
        f = np.minimum(limb(M, a - u * .012, b, [r * 1.08, r * .96, r * 1.03]), np.minimum(limb(M, b, c, [r * 1.03, r * .90, r * .95]), limb(M, c, e, [r * .95, r * .90, r * .76]))); F.append(f)
    d = smin(d, np.minimum(np.minimum(F[0], F[2]), np.minimum(F[1], F[3])), .0055)
    a = THUMB - HD * .010 - RADIAL * .006; b = a + norm(HD * .78 + RADIAL * .56 + PALM * .26) * .040; c = b + norm(HD * .90 + RADIAL * .22 + PALM * .30) * .030; e = c + norm(HD * .95 + RADIAL * .02 + PALM * .32) * .021; return smin(d, np.minimum(limb(M, a, b, [.0135, .0118, .0100]), np.minimum(limb(M, b, c, [.0102, .0092, .0098]), limb(M, c, e, [.0098, .0096, .0076]))), .010)
def f_arm(P, k=1.0, bend=0., dx=0.):
    """Right arm (mirrored by |x|). bend: elbow flexion in degrees, dx: the whole arm this much nearer to the body."""
    M = mir(P); M = (M[0] + dx, M[1], M[2]) if dx else M; F = M
    if bend: R = AXR(EX, bend); q = [M[i] - EL[i] for i in range(3)]; F = tuple(R[0][i] * q[0] + R[1][i] * q[1] + R[2][i] * q[2] + EL[i] for i in range(3))
    u = limb(M, SH + AD * .004, EL, [.0420 * k, .0445 * k, .0440 * k, .0410 * k, .0380 * k, .0360 * k]); u = smin(u, ell(M, SH + AD * .060 + OUTA * .010, (.034 * k, .034 * k, .062 * k), DIRA), .020) # upper arm, deltoid
    u = smin(u, limb(M, SH + AD * .10 + V(0, 0, -.014), SH + AD * .25 + V(0, 0, -.011), [.024 * k, .031 * k, .025 * k]), .016); u = smin(u, limb(M, SH + AD * .08 + V(0, 0, .014), SH + AD * .22 + V(0, 0, .012), [.026 * k, .030 * k, .024 * k]), .016) # biceps, triceps
    f = limb(F, EL, WR, [.0365 * k, .0400 * k, .0385 * k, .0320 * k, .0262 * k, .0235 * k], bow=(0, 0, .003)); f = smin(f, limb(F, EL + HD * .02 + RADIAL * .010, EL + HD * .12 + RADIAL * .006, [.026 * k, .031 * k, .022 * k]), .014); f = smin(f, limb(F, EL + (WR - EL) * .64, WR + HD * .012, [.0260 * k, .0255 * k, .0250 * k], side=PALM, flat=.74), .012); d = smin(u, f, .020); return smin(d, hand_parts(F), .013)
# ---------------------------------------------------------------- torso, legs, feet
class Shape:
    def __init__(s, **k): s.sh = 1.; s.fem = 0; s.armx = 0.; s.chest = 1.; s.waist = 1.; s.hip = 1.; s.depth = 1.; s.belly = 0.; s.bust = 0.; s.leg = 1.; s.arm = 1.; s.butt = 1.; s.__dict__.update(k)
# cross-sections of the trunk: height, half width, front, back (metres, lean adult of 1.74 m)
MAN = np.array([[.840, .146, -.074, .080], [.880, .158, -.086, .092], [.920, .163, -.092, .095], [.960, .159, -.094, .088], [1.00, .150, -.093, .077], [1.04, .142, -.092, .069], [1.08, .138, -.092, .068], [1.12, .138, -.093, .073], [1.17, .142, -.096, .083], [1.22, .149, -.100, .095], [1.27, .156, -.102, .104], [1.32, .160, -.098, .109], [1.36, .157, -.086, .108], [1.40, .138, -.067, .101], [1.44, .096, -.044, .088], [1.475, .060, -.030, .074]])
FEM = np.array([[.840, .152, -.074, .084], [.880, .168, -.086, .098], [.920, .172, -.090, .100], [.960, .164, -.090, .090], [1.00, .149, -.087, .076], [1.04, .134, -.083, .066], [1.08, .124, -.080, .063], [1.12, .121, -.080, .066], [1.17, .126, -.083, .076], [1.22, .134, -.086, .086], [1.27, .140, -.088, .093], [1.32, .142, -.085, .097], [1.36, .138, -.076, .096], [1.40, .121, -.060, .090], [1.44, .083, -.040, .080], [1.475, .053, -.027, .068]])
def f_torso(P, S):
    T = FEM if S.fem else MAN; y = P[1]; ys = T[:, 0]; k = np.interp(ys, [.84, .95, 1.03, 1.12, 1.25, 1.45], [S.hip, S.hip, S.waist, S.waist, S.chest, S.chest]); M = mir(P); zf, zb = cint(y, ys, T[:, 2] * k * S.depth), cint(y, ys, T[:, 3] * k * S.depth); cz = (zf + zb) * .5; rx = cint(y, ys, T[:, 1] * k); rz = (zb - zf) * .5; n = 2.35
    q = (np.abs(P[0] / rx) ** n + np.abs((P[2] - cz) / rz) ** n) ** (1 / n); d = (q - 1) * np.minimum(rx, rz) * .92; d = np.maximum(d, np.maximum(ys[0] - y, y - ys[-1])); w = S.sh
    d = smin(d, ell(P, (0, .846, .006), (.108, .064, .080)), .035) # floor of the pelvis
    d = smin(d, ell(M, (.076 * S.hip, .892, .048), (.080 * S.hip, .092, .076 * S.butt)), .032) # seat
    d = smin(d, limb(M, (.020, 1.488, .036), (.150 * w, 1.424, .018), [.028, .036, .030]), .034) # trapezius, slopes from the neck to the shoulder
    d = smin(d, limb(M, (.090, 1.390, .016), (.160 * w, 1.388, .012), [.046, .046]), .034); d = smin(d, limb(M, (.018, 1.430, -.036), (.150 * w, 1.440, -.004), [.007, .007]), .016) # shoulder girdle, collar bone
    d = smin(d, ell(M, (.088, 1.325, .078), (.052, .080, .032)), .030) # shoulder blade
    if S.belly: d = smin(d, ell(P, (0, 1.050, -.040), (.118, .120, .080 * S.belly + .030)), .05)
    if S.fem: d = smin(d, ell(M, (.066, 1.262, -.066), (.056, .056, .050 * S.bust)), .032)
    else: d = smin(d, ell(M, (.066, 1.305, -.072), (.066, .050, .028)), .034)
    return d
def f_legs(P, S):
    M = mir(P); k = S.leg; g = np.minimum(M[0] * 0 + 1, 1); t = limb(M, (.090, .890, .004), KN, [.0840 * k, .0800 * k, .0715 * k, .0610 * k, .0520 * k]); t = smin(t, ell(M, (.058, .755, .008), (.052 * k, .110, .064 * k)), .030) # thigh, inner thigh
    t = smin(t, ell(M, (.098, .690, -.026), (.054 * k, .170, .050 * k)), .030); t = smin(t, ell(M, (.090, .690, .036), (.050 * k, .150, .046 * k)), .030) # front and back of the thigh
    s = limb(M, KN, AN + V(0, .01, 0), [.0510 * k, .0490 * k, .0470 * k, .0410 * k, .0335 * k, .0315 * k]); s = smin(s, ell(M, (.088, .385, .030), (.038 * k, .092, .036 * k)), .020); s = smin(s, ell(M, (.106, .392, .024), (.032 * k, .090, .032 * k)), .020); d = smin(t, s, .020); return smin(d, ell(M, (.094, .500, -.036), (.026, .036, .020)), .016)
def f_neck(P, S=None): return limb(P, (0, 1.400, .038), (0, 1.560, .012), [.0600, .0560, .0545, .0550])
def f_body(P, S): return smin(smin(f_torso(P, S), f_legs(P, S), .022), f_neck(P), .024)
# the pose clothes are draped in: arms hanging, elbows a little bent. Shoulder rotation about z, then the elbow
HANG, FLEX = 28., 12.
def _unhang(M, S):
    """Points of the hanging arm (|x| side) back into the bind pose of the arm, and which part they belong to."""
    dx = 0.; c, s = np.cos(np.radians(HANG)), np.sin(np.radians(HANG)); x, y = M[0] - SH[0], M[1] - SH[1]; A = (SH[0] + c * x - s * y, SH[1] + s * x + c * y, M[2]); return A
def f_arm_hang(P, S):
    """The arm as it hangs: turned down about the shoulder, elbow bent."""
    M = _unhang(mir(P), S); return f_arm(M, S.arm, bend=FLEX, dx=S.armx)
def f_collide(P, S, hang=False):
    a = f_arm_hang(P, S) if hang else f_arm(P, S.arm, dx=S.armx); return smin(f_body(P, S), a, .016 if hang else .020)
def f_foot(P):
    M = mir(P); z = M[2]; zz = [-.170, -.150, -.110, -.06, 0, .045, .070, .080]; w = cint(z, zz, [.022, .040, .0440, .0390, .0290, .0300, .0230, .010]); cx = cint(z, zz, [.103, .102, .1005, .0985, .0955, .095, .095, .095]); top = cint(z, zz, [.018, .024, .034, .052, .075, .078, .060, .045])
    d = smax(np.sqrt((np.abs(M[0] - cx) / w) ** 2 + (np.maximum(M[1] - .012, 0) / top) ** 2) * .03 - .03, .008 - M[1], .006); d = np.maximum(d, np.maximum(-.168 - z, z - .082)); d = smin(d, limb(M, AN + V(0, -.01, .0), AN + V(0, .12, -.004), [.0360, .0330, .0350]), .022)
    for i, (x, l, r) in enumerate(((.079, -.178, .0125), (.0965, -.176, .0088), (.1110, -.168, .0082), (.1235, -.157, .0078), (.1345, -.145, .0076))): d = smin(d, limb(M, (x * .5 + .05, .020, -.120), (x, .0165, l), [r, r * .95, r]), .004)
    return d
def f_sandal(P):
    M = mir(P); z = M[2]; zz = [-.192, -.170, -.12, -.07, -.01, .045, .080, .090]; w = cint(z, zz, [.012, .034, .0470, .0445, .0350, .0360, .0300, .012]); cx = cint(z, zz, [.103, .103, .1020, .1000, .0960, .0950, .0950, .0950]); s = np.maximum(np.abs(M[0] - cx) - w, np.abs(M[1] - .0065) - .0065); s = np.maximum(s, np.maximum(-.190 - z, z - .090))
    foot = f_foot(P); st = np.maximum(np.abs(foot - .0022) - .0022, np.minimum(np.abs(z + .085 + (M[0] - .1) * .25) - .017, np.abs(z + .030 - (M[1] - .05) * .9) - .009)); st = np.maximum(st, .010 - M[1]); st = np.maximum(st, M[1] - .085); return np.minimum(s, st)
