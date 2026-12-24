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
    r = F.neck; nk = limb(P, (0, 1.400, .032), (0, 1.565, .016), [.0650 * r, .0560 * r, .0535 * r, .0545 * r]); nk = smin(nk, limb(M, (.022, 1.425, -.012), (.054, 1.580, .018), [.0130 * r, .0120 * r, .0140]), .015); nk = smin(nk, sphere(P, (0, 1.4870, -.0245), .0120 * (1 - .8 * fe)), .012); nk = smin(nk, limb(M, (.026, 1.520, .040), (.080, 1.425, .034), [.030, .032, .030]), .040)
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
def hand_parts(M, pinch=0.):
    """Palm, four fingers, thumb in a relaxed curl."""
    R = np.stack([PALM, HD, RADIAL], 1); d = rbox(M, WR + HD * .050 + PALM * .002, (.0125, .0480, .0370), .0125, R); d = smin(d, ell(M, WR + HD * .040 + RADIAL * .024 + PALM * .009, (.0125, .0290, .0150), R), .012); d = smin(d, ell(M, WR + HD * .045 - RADIAL * .026 + PALM * .007, (.0110, .0330, .0120), R), .010)
    F = []
    for i, (o, ln, r, sp) in enumerate(((.0290, .92, .0087, .06), (.0098, 1.0, .0090, .015), (-.0098, .94, .0086, -.03), (-.0282, .76, .0076, -.09))):
        a = WR + HD * (.090 - .004 * (i == 3) - .002 * (i == 0)) + RADIAL * o; u = norm(HD * .90 + PALM * (.36 + .05 * i) + RADIAL * sp); v = norm(HD * .70 + PALM * (.70 + .05 * i) + RADIAL * sp * .6); w = norm(HD * .50 + PALM * (.86 + .04 * i)); b = a + u * .0425 * ln; c = b + v * .0265 * ln; e = c + w * .0200 * ln
        f = np.minimum(limb(M, a - u * .012, b, [r * 1.08, r * .96, r * 1.03]), np.minimum(limb(M, b, c, [r * 1.03, r * .90, r * .95]), limb(M, c, e, [r * .95, r * .90, r * .76]))); F.append(f)
    d = smin(d, np.minimum(np.minimum(F[0], F[2]), np.minimum(F[1], F[3])), .0055)
    a = THUMB - HD * .010 - RADIAL * .006; b = a + norm(HD * .78 + RADIAL * .56 + PALM * .26) * .040; c = b + norm(HD * .90 + RADIAL * .22 + PALM * .30) * .030; e = c + norm(HD * .95 + RADIAL * .02 + PALM * .32) * .021; return smin(d, np.minimum(limb(M, a, b, [.0135, .0118, .0100]), np.minimum(limb(M, b, c, [.0102, .0092, .0098]), limb(M, c, e, [.0098, .0096, .0076]))), .010)
def f_arm(P, k=1.0):
    M = mir(P); u = limb(M, SH + AD * .015 + V(-.004, -.006, 0), EL, [.0430 * k, .0490 * k, .0480 * k, .0430 * k, .0395 * k]); u = smin(u, ell(M, SH + AD * .055 + V(.004, .004, 0), (.040 * k, .058 * k, .050 * k)), .02); u = smin(u, limb(M, SH + (EL - SH) * .30 + V(0, 0, -.012), SH + (EL - SH) * .85 + V(0, 0, -.010), [.028 * k, .034 * k, .028 * k]), .016)
    f = limb(M, EL, WR, [.0400 * k, .0425 * k, .0385 * k, .0315 * k, .0265 * k, .0245 * k], bow=(0, 0, .004)); f = smin(f, limb(M, EL + (WR - EL) * .62, WR + HD * .012, [.0260 * k, .0250 * k, .0245 * k], side=PALM, flat=.80), .012); d = smin(u, f, .020); return smin(d, hand_parts(M), .013)

# ---------------------------------------------------------------- torso, legs, feet
class Shape:
    def __init__(s, **k): s.sh = 1.; s.chest = 1.; s.waist = 1.; s.hip = 1.; s.depth = 1.; s.belly = 0.; s.bust = 0.; s.leg = 1.; s.arm = 1.; s.butt = 1.; s.__dict__.update(k)
BY = [.780, .84, .90, .96, 1.02, 1.08, 1.15, 1.22, 1.29, 1.35, 1.40, 1.44]
def f_torso(P, S):
    a, w, h = S.chest, S.waist, S.hip; x = [.150 * h, .165 * h, .168 * h, .157 * h, .144 * w, .139 * w, .146 * (a + w) / 2, .157 * a, .163 * a, .160 * a, .128 * a, .080]; dz = [.088, .104, .108, .100, .094 * w, .094 * w, .101, .110, .113, .104, .085, .066]; dz = [v * S.depth for v in dz]; M = mir(P)
    d = loft(P, BY, x, dz, cz=[.010, .012, .012, .008, .006, .006, .008, .010, .012, .016, .020, .022], n=2.25); d = smin(d, limb(M, (.045, 1.416, .020), SH + V(-.004, -.020, 0), [.040, .040, .042]), .045); d = smin(d, ell(M, (.074 * h, .900, .052), (.078 * h, .085, .070 * S.butt)), .035)
    if S.belly: d = smin(d, ell(P, (0, 1.06, -.045), (.115, .115, .078 * S.belly)), .05)
    if S.bust: d = smin(d, ell(M, (.070, 1.255, -.075), (.060, .058, .056 * S.bust)), .030)
    else: d = smin(d, ell(M, (.068, 1.290, -.072), (.070, .045, .040)), .035)
    return d
def f_legs(P, S):
    M = mir(P); k = S.leg; t = limb(M, HIP + V(-.004, -.01, .004), KN, [.0900 * k, .0880 * k, .0790 * k, .0680 * k, .0590 * k]); s = limb(M, KN, AN + V(0, .01, 0), [.0580 * k, .0560 * k, .0560 * k, .0490 * k, .0390 * k, .0350 * k]); s = smin(s, ell(M, (.096, .375, .030), (.044 * k, .105, .042 * k)), .020); return smin(t, s, .024)
def f_body(P, S): return smin(smin(f_torso(P, S), f_legs(P, S), .030), limb(P, (0, 1.40, .030), (0, 1.56, .016), [.0650, .0560, .0550]), .020)
def f_collide(P, S): return smin(f_body(P, S), f_arm(P, S.arm), .020)
def f_foot(P):
    M = mir(P); z = M[2]; zz = [-.170, -.150, -.110, -.06, 0, .045, .070, .080]; w = cint(z, zz, [.022, .040, .0440, .0390, .0290, .0300, .0230, .010]); cx = cint(z, zz, [.103, .102, .1005, .0985, .0955, .095, .095, .095]); top = cint(z, zz, [.018, .024, .034, .052, .075, .078, .060, .045])
    d = smax(np.sqrt((np.abs(M[0] - cx) / w) ** 2 + (np.maximum(M[1] - .012, 0) / top) ** 2) * .03 - .03, .008 - M[1], .006); d = np.maximum(d, np.maximum(-.168 - z, z - .082)); d = smin(d, limb(M, AN + V(0, -.01, .0), AN + V(0, .12, -.004), [.0360, .0330, .0350]), .022)
    for i, (x, l, r) in enumerate(((.079, -.178, .0125), (.0965, -.176, .0088), (.1110, -.168, .0082), (.1235, -.157, .0078), (.1345, -.145, .0076))): d = smin(d, limb(M, (x * .5 + .05, .020, -.120), (x, .0165, l), [r, r * .95, r]), .004)
    return d
def f_sandal(P):
    M = mir(P); z = M[2]; zz = [-.192, -.170, -.12, -.07, -.01, .045, .080, .090]; w = cint(z, zz, [.012, .034, .0470, .0445, .0350, .0360, .0300, .012]); cx = cint(z, zz, [.103, .103, .1020, .1000, .0960, .0950, .0950, .0950]); s = np.maximum(np.abs(M[0] - cx) - w, np.abs(M[1] - .0065) - .0065); s = np.maximum(s, np.maximum(-.190 - z, z - .090))
    foot = f_foot(P); st = np.maximum(np.abs(foot - .0022) - .0022, np.minimum(np.abs(z + .085 + (M[0] - .1) * .25) - .017, np.abs(z + .030 - (M[1] - .05) * .9) - .009)); st = np.maximum(st, .010 - M[1]); st = np.maximum(st, M[1] - .085); return np.minimum(s, st)
def f_sneaker(P, laces=True):
    M = mir(P); z = M[2]; zz = [-.190, -.168, -.12, -.07, -.01, .045, .080, .092]; w = cint(z, zz, [.012, .033, .0470, .0450, .0365, .0375, .0310, .012]); cx = cint(z, zz, [.102, .102, .1020, .1000, .0960, .0950, .0950, .0950]); toe = np.maximum(-z - .12, 0) * .16; y = M[1] - toe; hs = cint(z, [-.19, -.10, 0, .088], [.022, .025, .030, .036])
    s = np.sqrt(np.maximum(np.abs(M[0] - cx) - w + .010, 0) ** 2 + np.maximum(np.abs(y - hs / 2) - hs / 2 + .008, 0) ** 2) - .009; s = np.maximum(s, np.maximum(-.190 - z, z - .094)); u = limb(M, (.096, .058, .046), (.1005, .041, -.140), [.0390, .0430, .0445, .0430, .0370, .0270]); u = np.maximum(u, .012 - M[1]); c = limb(M, (.095, .055, .034), (.095, .118, .034), [.0430, .0415, .0420]); up = smin(u, c, .022); up = smax(up, -limb(M, (.095, .098, .030), (.095, .150, .030), [.0330, .0360]), .004); up = smin(up, limb(M, (.096, .098, -.010), (.0965, .130, -.016), [.0130, .0150], side=(1, 0, 0), flat=1.6), .006)
    if laces:
        for i in range(4): q = -.030 - i * .021; up = np.minimum(up, limb(M, (.076, .084 - i * .009, q), (.117, .084 - i * .009, q), [.0036, .0036]))
    return smin(s, up, .003)
def f_loafer(P):
    M = mir(P); z = M[2]; zz = [-.200, -.178, -.13, -.07, -.01, .045, .078, .088]; w = cint(z, zz, [.010, .025, .0400, .0415, .0340, .0350, .0290, .012]); cx = cint(z, zz, [.102, .102, .1015, .1000, .0960, .0950, .0950, .0950]); h = np.where(z > .012, .022, .011); s = np.maximum(np.abs(M[0] - cx) - w, np.abs(M[1] - h / 2 - .001) - h / 2); s = np.maximum(s, np.maximum(-.199 - z, z - .086)); u = limb(M, (.096, .052, .042), (.1010, .030, -.158), [.0360, .0400, .0410, .0390, .0330, .0200]); u = np.maximum(u, .010 - M[1]); c = limb(M, (.095, .055, .034), (.095, .092, .034), [.0400, .0370, .0370]); return smin(s, smin(u, c, .022), .003)
