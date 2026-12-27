# The aircraft of the Kalshi flying club, modelled in Blender (scene AIR9): business jet, light plane, helicopter, and the three cockpits. Run inside Blender: exec(open(...).read()) with HERE set to this folder.
# Writes src/vehicles/air_shapes.js. Three grades each: 2 near on strong devices, 1 near on phones, 0 far off.
import math, sys, base64, struct, json, os, importlib
HERE = globals().get('HERE') or os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import kit; importlib.reload(kit); from kit import *
# colour, kind of paint (see KIND in air_models.js)
MAT = {'white': ('eef0f0', 'paint'), 'graph': ('2b3238', 'paint'), 'dgraph': ('1b2024', 'paint'), 'graph2': ('2b3238', 'paint'), 'petrol': ('0c6f86', 'paint'), 'orange': ('d9481c', 'paint'), 'silver': ('b9bec2', 'paint'), 'seam': ('8d9397', 'matt'), 'gseam': ('15191c', 'matt'),
  'glass': ('000000', 'glass'), 'clear': ('ffffff', 'clear'), 'chrome': ('d2d6d8', 'metal'), 'steel': ('8b9196', 'metal'), 'dsteel': ('4a4f54', 'metal'), 'dark': ('0c0e10', 'matt'), 'trim': ('23282c', 'matt'), 'liner': ('4a4f52', 'matt'), 'seat': ('6d5a48', 'cloth'), 'seatd': ('33383c', 'cloth'), 'tyre': ('17191b', 'rubber'),
  'nav': ('10ff50', 'white'), 'lamp': ('ffffff', 'white'), 'strobe': ('ffffff', 'red'), 'beacon': ('ff2a1a', 'red'), 'blade': ('23272a', 'blade'), 'tip': ('d8dadb', 'blade'), 'boot': ('3a4046', 'matt')}
def A(n, lo=-90, hi=90): return [lo+(hi-lo)*i/n for i in range(n+1)]
def Z(z0, z1, n, k=1.7, m=.3): return [z0+(z1-z0)*(m*t+(1-m)*t**k) for t in [i/n for i in range(n+1)]]
def smooth(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
# ------------------------------------------------------------------ the jet: 10.9 m, T-tail, two engines on the back
def jet(lv):
    s = Shape(); fine = lv == 2; far = lv == 0; k = (0, 1, 2)[lv]; r = [6, 10, 18][lv]
    B = Body([[-5.45, 0, 1.24, 1.24, 1.24, 2], [-5.36, .15, 1.11, 1.37, 1.24, 2], [-5.15, .285, 1.0, 1.485, 1.25, 2], [-4.8, .44, .885, 1.62, 1.275, 2.03], [-4.45, .56, .81, 1.745, 1.31, 2.06], [-4.2, .635, .77, 1.86, 1.34, 2.1], [-3.9, .71, .74, 2.08, 1.39, 2.1], [-3.55, .775, .71, 2.295, 1.44, 2.1], [-3.15, .825, .695, 2.42, 1.49, 2.06], [-2.6, .865, .68, 2.49, 1.54, 2.02], [-1.8, .88, .68, 2.5, 1.56, 2], [1.3, .88, .68, 2.5, 1.56, 2], [2.2, .81, .79, 2.485, 1.61, 2], [3.1, .65, 1.05, 2.44, 1.72, 2], [4.0, .43, 1.4, 2.36, 1.87, 2], [4.8, .22, 1.72, 2.26, 1.99, 2], [5.35, .07, 1.93, 2.12, 2.03, 2]])
    LETTERS['jet'] = (B, -1.62, -.1, -9, 1, 'jet')
    B.skin(s, Z(-5.45, 5.35, [11, 20, 35][lv]), A([6, 9, 17][lv]), 'white')
    # paint: graphite belly that sweeps up into the tail, a petrol line along it
    edge = lambda z: -34+6*smooth(-5.4, -3, z)+118*smooth(.9, 5.6, z)**1.25
    band = lambda z: (4+3*smooth(-4, 1, z)+9*smooth(1, 4, z))
    s.split(lambda v: edge(v.u[0])+band(v.u[0])-v.u[1], 'petrol', ('white',)); s.split(lambda v: edge(v.u[0])-v.u[1], 'graph', ('petrol',))
    # cockpit windows: two in front, one at the side, dark
    skin = ('white',); n = 0 if far else 1 if lv == 1 else 2
    front = [(-4.17, 87.6), (-3.62, 87.2), (-3.56, 55), (-3.74, 46), (-4.05, 45), (-4.2, 60)]; side = [(-3.98, 41), (-3.66, 41.5), (-3.36, 45), (-3.12, 34), (-3.12, 24), (-3.6, 17.5), (-3.9, 21)]
    if far: s.patch([(-4.2, 90.1), (-3.6, 90.1), (-3.15, 40), (-3.2, 22), (-3.9, 20), (-4.05, 45)], 'glass', skin)
    else:
        s.patch(soft(front, n-1), 'glass', skin); s.patch(soft(side, n-1), 'glass', skin)
    if fine:
        for P in (front, side): B.ribbon(s, soft(P, 2), .014, 'dark', .005, True, .3)
    for i in range(6):
        z = -2.18+i*.66
        if far:
            if i % 2 == 0: B.oval(s, z+.33, 21, .42, .13, 4, 'glass')
        else: B.oval(s, z, 21, .125, .18, 14 if fine else 8, 'glass', .004, 'silver' if fine else None, .022)
    if fine: # door, hatches, seams
        B.ribbon(s, [(-2.95, -30), (-2.95, 52), (-2.42, 52), (-2.42, -30)], .010, 'seam', .005, True); B.ribbon(s, [(-2.62, 6), (-2.5, 6)], .03, 'dsteel', .004)
        for z in (-4.62, -2.32, 1.75): B.ribbon(s, [(z, -88), (z, -60), (z, -25), (z, 10), (z, 45), (z, 70), (z, 89)], .006, 'seam', .005)
        B.ribbon(s, [(-1.5, 47), (-1.5, 66), (-.9, 66), (-.9, 47)], .006, 'seam', .005, True); B.ribbon(s, [(-5.02, -20), (-4.62, -15)], .012, 'dsteel', .003)
        s.tube([[.36, .98, -4.75], [.44, .93, -4.78], [.45, .93, -4.95]], [.012, .01, .008], 5, 'chrome')
        s.box(0, 2.5, -1.35, .012, 2.68, -1.12, 'graph'); s.box(0, .56, -1.9, .012, .69, -1.66, 'graph')
    s.lathe((0, 2.025, 0), 'z', [(.09, 5.352), (0, 5.352)], r, 'dark', -math.pi/2, math.pi/2)
    # the hump under the wing
    F = Body([[-2.0, 0, .75, .75, .75, 2], [-1.75, .38, .635, .9, .8, 2.2], [-1.2, .72, .585, 1.0, .82, 2.4], [0, .86, .565, 1.02, .84, 2.5], [1.0, .8, .58, 1.02, .84, 2.4], [1.7, .5, .66, 1.0, .85, 2.2], [2.1, .1, .84, .95, .88, 2]])
    if not far: F.skin(s, Z(-2.0, 2.1, 10 if fine else 7, 1.2, .5), A(8 if fine else 5, -90, 40), 'graph')
    # wings: thick at the root, swept, the ends bent up in one curve
    W = Wing([[.55, .89, -1.42, 2.95, .125], [1.05, .915, -1.0, 2.35, .125], [1.7, .95, -.52, 1.78, .12], [3.0, 1.02, .22, 1.3, .115], [4.02, 1.085, .8, .95, .105], [4.32, 1.16, .99, .82, .1], [4.5, 1.34, 1.18, .7, .095], [4.585, 1.62, 1.43, .55, .09], [4.64, 2.0, 1.76, .36, .085]], cam=.022)
    T = [0, .11, .3, .56, .76, .82, .865, .915, 1] if fine else [0, .11, .3, .76, .85, 1] if lv == 1 else [0, .25, .77, 1]
    def wm(l, x, top): return 'chrome' if x < .035 and l < .8 and not far else 'petrol' if l >= .81 else 'white' if top else 'silver'
    W.skin(s, 9 if fine else 6 if lv == 1 else 3, T, wm, not far)
    if fine:
        W.line(s, [(.17, .74), (.5, .73)], .012, 'seam'); W.line(s, [(.5, .73), (.5, .99)], .010, 'seam'); W.line(s, [(.52, .74), (.76, .72)], .012, 'seam'); W.line(s, [(.76, .72), (.76, .99)], .01, 'seam'); W.line(s, [(.17, .74), (.17, .99)], .01, 'seam'); W.line(s, [(.2, .6), (.48, .58), (.48, .5), (.2, .52), (.2, .6)], .01, 'seam')
        for t in (.24, .46, .66): # flap track covers
            p = W.at(t*W.L, .72, -.2); s.tube([[p[0], p[1]-.02, p[2]-.25], [p[0], p[1]-.055, p[2]], [p[0], p[1]-.03, p[2]+.42]], [.012, .045, .006], 7, 'silver')
        for z in (0, .12, .24): p = W.at(.72*W.L, .985, 0); s.tube([[p[0]+z, p[1], p[2]], [p[0]+z, p[1], p[2]+.14]], .004, 3, 'dark', False)
    # tail: fin with a long root, tailplane on top with a bullet
    N = Wing([[0, 2.22, 1.7, 3.3, .02], [0, 2.42, 2.55, 2.5, .045], [0, 2.7, 3.02, 2.08, .075], [0, 3.2, 3.52, 1.72, .09], [0, 4.0, 4.24, 1.28, .09]], True)
    N.skin(s, 9 if fine else 5 if lv == 1 else 2, [0, .11, .27, .55, .9, 1] if fine else [0, .27, 1] if lv == 1 else [0, .3, 1], lambda l, x, t: 'chrome' if x < .03 and l > .25 and not far else 'graph', False)
    if fine: N.line(s, [(.3, .7), (.93, .7)], .012, 'gseam')
    H = Wing([[0, 4.0, 4.24, 1.28, .09], [.35, 4.01, 4.36, 1.14, .09], [1.6, 4.05, 4.92, .72, .085], [1.95, 4.06, 5.1, .56, .08]], cam=-.01)
    H.skin(s, 8 if fine else 5 if lv == 1 else 2, [0, .18, .55, .82, 1] if fine else [0, .18, 1] if lv == 1 else [0, 1], lambda l, x, t: 'chrome' if x < .04 and not far else 'white', not far)
    if fine: H.line(s, [(.12, .7), (.95, .7)], .01, 'seam'); H.line(s, [(.95, .7), (.95, .99)], .008, 'seam')
    if not far: Body([[4.02, 0, 4.0, 4.0, 4.0, 2], [4.2, .06, 3.94, 4.07, 4.0, 2], [4.9, .085, 3.91, 4.1, 4.0, 2], [5.6, .05, 3.95, 4.06, 4.0, 2], [5.85, .008, 3.99, 4.01, 4.0, 2]]).skin(s, Z(4.02, 5.85, 7 if fine else 4, 1.3), A(6 if fine else 3), 'graph')
    # engines: round pods with a polished lip, the fan behind it, the exhaust
    o = (1.25, 2.1, 0); lip = [(.332, 1.95), (.33, 1.72), (.338, 1.6), (.358, 1.545), (.38, 1.55), (.402, 1.6), (.428, 1.75)]; pod = [(.428, 1.75), (.446, 2.0), (.45, 2.3), (.442, 2.7), (.415, 3.1), (.37, 3.5), (.335, 3.72)]
    if far: s.lathe(o, 'z', [(.33, 1.6), (.38, 1.55), (.45, 2.2), (.335, 3.72)], 8, 'white'); s.lathe(o, 'z', [(0, 1.62), (.36, 1.6)][::-1], 8, 'dark'); s.lathe(o, 'z', [(.32, 3.7), (0, 3.7)], 8, 'dark')
    else:
        if lv == 1: lip = [lip[0], lip[2], lip[3], lip[5], lip[6]]; pod = [pod[0], pod[2], pod[4], pod[6]]
        sg_ = 24 if fine else 14; s.lathe(o, 'z', lip, sg_, lambda i: 'dark' if i == 0 else 'chrome'); s.lathe(o, 'z', pod, sg_, 'white')
        s.lathe(o, 'z', [(.335, 3.72), (.30, 3.7), (.27, 3.5)] if fine else [(.335, 3.72), (.27, 3.6)], sg_, 'dsteel'); s.lathe(o, 'z', [(.29, 3.5), (.2, 3.5), (.17, 3.78), (.02, 4.02)] if fine else [(.29, 3.55), (.18, 3.6), (.02, 4.0)], sg_//2 if not fine else 18, lambda i: 'dark' if i == 0 else 'dsteel')
        s.lathe(o, 'z', [(.335, 1.96), (.09, 1.96)], sg_, 'dark'); s.lathe(o, 'z', [(.1, 1.94), (.075, 1.83), (.035, 1.75), (0, 1.73)] if fine else [(.1, 1.94), (0, 1.75)], 12 if fine else 6, 'steel')
        nb = 20 if fine else 9
        for i in range(nb): # fan blades, turned in themselves
            a = i/nb*TAU; q = lambda R, da, z: [o[0]+math.cos(a+da)*R, o[1]+math.sin(a+da)*R, z]; g = TAU/nb*.62; n1 = norm([-math.sin(a)*.6, math.cos(a)*.6, -.8]); c = [V(q(.095, -g*.7, 1.90), n1), V(q(.33, -g*.5, 1.885), n1), V(q(.33, g*.5, 1.945), n1), V(q(.095, g*.7, 1.945), n1)]; s.quad(*c, 'steel')
        if fine:
            for z, w in ((1.78, .007), (3.05, .007)): R = [(.4285+.002, z), (.4285+.002, z)]
            for z in (2.35, 3.08): 
                rr = pchip([p[1] for p in pod], [p[0] for p in pod]); s.lathe(o, 'z', [(rr(z)+.002, z), (rr(z+.008)+.002, z+.008)], sg_, 'seam')
            s.box(1.18, 1.655, 2.45, 1.32, 1.663, 2.75, 'seam')
        G = Wing([[.42, 2.06, 2.0, 1.75, .11], [.9, 2.08, 2.12, 1.45, .1]], cam=0); G.skin(s, 6 if fine else 4, [0, 1], 'graph', False)
    # wheels
    def leg(top, foot, w, main):
        s.tube([top, mix(top, foot, .55)], .055 if main else .045, r//2+2, 'silver'); s.tube([mix(top, foot, .5), foot], .036 if main else .03, r//2+2, 'chrome')
    R = .27
    if far: s.lathe((1.02, R, .8), 'x', [(0, -.1), (R, -.1), (R, .1), (0, .1)], 7, 'tyre'); s.tube([[.95, .95, .74], [1.02, R, .8]], .05, 3, 'silver'); s.lathe((.09, .2, -3.7), 'x', [(0, -.05), (.2, -.05), (.2, .05), (0, .05)], 6, 'tyre'); s.box(0, .2, -3.74, .04, .9, -3.66, 'silver')
    else:
        leg([.9, .95, .72], [.93, .3, .8], 0, True); s.tube([[.9, R, .8], [1.02, R, .8]], .03, 6, 'steel'); s.wheel(1.04, R, .8, R, .085, 18 if fine else 10, fine); s.tube([[.55, .86, .8], [.9, .6, .76]], .025, 6 if fine else 4, 'silver')
        s.wheel(.115, .2, -3.7, .2, .055, 14 if fine else 8, fine); s.tube([[0, .2, -3.7], [.115, .2, -3.7]], .022, 5, 'steel'); s.box(0, .42, -3.67, .045, .88, -3.59, 'silver', 'x'); s.box(0, .24, -3.69, .03, .5, -3.63, 'chrome', 'x')
        s.quad(*[V(p, [1, 0, 0]) for p in ([.17, .77, -4.05], [.2, .42, -4.0], [.2, .42, -3.45], [.17, .73, -3.4])], 'white'); s.quad(*[V(p, [-1, 0, 0]) for p in ([.165, .77, -4.05], [.195, .42, -4.0], [.195, .42, -3.45], [.165, .73, -3.4])], 'silver')
        s.quad(*[V(p, [1, 0, .0]) for p in ([1.12, .9, .58], [1.13, .5, .62], [1.13, .5, .98], [1.12, .9, 1.02])], 'white'); s.quad(*[V(p, [-1, 0, .0]) for p in ([1.115, .9, .58], [1.125, .5, .62], [1.125, .5, .98], [1.115, .9, 1.02])], 'silver')
        if fine: s.tube([[.95, .62, .84], [.96, .5, .93], [.95, .36, .86]], .014, 5, 'steel'); s.tube([[0, .55, -3.6], [.02, .42, -3.52], [0, .3, -3.62]], .012, 5, 'steel')
    # lights
    p = W.at(.93*W.L, 0, 0); s.box(p[0]-.02, p[1]-.05, p[2]-.02, p[0]+.025, p[1]+.05, p[2]+.05, 'nav'); q = W.at(W.L, 1, 0); s.box(q[0]-.012, q[1]-.1, q[2]-.02, q[0]+.012, q[1]-.03, q[2]+.02, 'strobe')
    if not far: s.lathe((.07, .56, -3.73), 'z', [(.045, .03), (.05, 0), (0, -.012)], 8, 'lamp'); p = W.at(.1*W.L, 0, 0); s.box(p[0]-.03, p[1]-.035, p[2]-.012, p[0]+.15, p[1]+.03, p[2]+.12, 'lamp')
    s.box(0, 4.09, 4.98, .02, 4.13, 5.07, 'beacon'); s.box(0, .54, .34, .02, .575, .42, 'beacon'); return {'body': s}
# ------------------------------------------------------------------ the light plane: closed cabin under a free wing, nose wheel, three blades
def plane(lv):
    s = Shape(); fine = lv == 2; far = lv == 0; r = [6, 10, 18][lv]
    B = Body([[-2.52, .27, .93, 1.43, 1.18, 2.1], [-2.4, .37, .85, 1.52, 1.18, 2.15], [-2.1, .465, .76, 1.6, 1.18, 2.2], [-1.6, .55, .68, 1.67, 1.19, 2.3], [-1.2, .592, .64, 1.735, 1.2, 2.4], [-.95, .61, .62, 1.86, 1.22, 2.4], [-.6, .628, .605, 2.12, 1.25, 2.4], [-.25, .64, .595, 2.31, 1.28, 2.45], [.1, .64, .59, 2.385, 1.3, 2.5], [.6, .62, .61, 2.38, 1.32, 2.45], [1.05, .565, .68, 2.27, 1.34, 2.35], [1.6, .455, .82, 2.03, 1.36, 2.2], [2.3, .31, .99, 1.8, 1.39, 2.05], [3.1, .185, 1.16, 1.65, 1.42, 2], [3.75, .095, 1.3, 1.55, 1.44, 2], [3.95, .03, 1.38, 1.49, 1.44, 2]], False)
    LETTERS['plane'] = (B, -2.22, -1.5, -14, 9, 'plane')
    zs = Z(-2.52, 3.95, [10, 17, 32][lv], 1.05, .4); B.skin(s, zs, A([6, 9, 17][lv]), 'white'); s.lathe((0, 1.18, 0), 'z', [(.27, -2.52), (.2, -2.55), (.0, -2.55)], r, 'dgraph', -math.pi/2, math.pi/2)
    edge = lambda z: -38+8*smooth(-2.5, .5, z)+100*smooth(.9, 4.4, z)**1.2; band = lambda z: 5+3*smooth(-2, 1, z)+10*smooth(1, 3.4, z)
    s.split(lambda v: edge(v.u[0])+band(v.u[0])-v.u[1], 'orange', ('white',)); s.split(lambda v: edge(v.u[0])-v.u[1], 'graph', ('orange',))
    s.split(lambda v: min(v.u[1]-(66+8*smooth(-2.5, -1.2, v.u[0])), -1.13-v.u[0]), 'dgraph', ('white',)) # dull panel before the windscreen
    # glass all round
    P = [[(-1.12, 90.5), (-.36, 90.5), (-.3, 62), (-.42, 38), (-.58, 28), (-.82, 25), (-.98, 38), (-1.09, 62)], [(-.5, 20), (-.29, 38), (-.2, 53), (.42, 53), (.46, 44), (.46, 15), (.3, 10), (-.4, 10)], [(.56, 15), (.56, 50), (.95, 50), (1.36, 40), (1.52, 30), (1.3, 20)]]
    for i, p in enumerate(P): s.patch(p if far or i == 0 else soft(p, 2 if fine else 1), 'clear' if not far else 'glass', ('white', 'dgraph'))
    if fine:
        for i, p in enumerate(P[1:]): B.ribbon(s, soft(p, 2), .016, 'trim', .006, True, .25)
        B.ribbon(s, [(-1.12, 89), (-1.09, 62), (-.98, 38), (-.82, 25), (-.58, 28), (-.42, 38), (-.3, 62), (-.36, 89)], .02, 'trim', .012)
        B.ribbon(s, [(-.56, 14), (-.33, 40), (-.24, 57), (.5, 57), (.52, 44), (.52, -30), (.4, -42), (-.5, -42), (-.6, -30)], .009, 'seam', .005, True); B.ribbon(s, [(.3, 2), (.44, 2)], .028, 'dsteel', .004); B.ribbon(s, [(-1.42, -88), (-1.42, -50), (-1.42, 0), (-1.42, 50), (-1.42, 88)], .007, 'seam', .005); B.ribbon(s, [(-2.45, 12), (-1.42, 14)], .007, 'seam', .005)
    # inside: lining, floor, two seats each, desk, yoke
    if not far:
        I = Shape(); B.skin(I, [z for z in zs if -1.15 < z < 1.62], A(12 if fine else 6), 'liner'); 
        for q in P: I.patch(q, None)
        for t in I.T: s.T.append((s.m('liner'), *[V(sub(v.p, mul(v.n, .025)), mul(v.n, -1)) for v in (t[1], t[2], t[3])]))
        s.box(0, .74, -1.1, .45, .78, .8, 'trim', 'xyz'); s.box(0, 1.02, -1.1, .54, 1.52, -.86, 'trim', 'xyz')
        for z in (0,):
            for x in (.05,): s.box(x, .78, z, x+.42, .98, z+.44, 'seat', 'y'); s.box(x+.02, .96, z+.36, x+.42, 1.56, z+.48, 'seat', 'y'); s.box(x+.12, 1.56, z+.38, x+.32, 1.76, z+.46, 'seatd', 'y')
        s.box(.13, 1.27, -.88, .16, 1.30, -.42, 'dsteel', 'z'); s.box(.0, 1.32, -.40, .19, 1.35, -.37, 'trim', 'x')
    # air intakes, exhaust
    if not far:
        s.lathe((.2, 1.35, 0), 'z', [(.075, -2.44), (.066, -2.545), (.052, -2.49)], r, 'chrome'); s.lathe((.2, 1.35, 0), 'z', [(.06, -2.53), (0, -2.53)], r, 'dark'); s.tube([[.22, .72, -1.7], [.24, .6, -1.62], [.24, .57, -1.42]], .035, 8, 'dsteel'); s.lathe((0, .9, 0), 'z', [(.1, -2.5), (.0, -2.5)], r, 'dark', -math.pi/2, math.pi/2)
    # one wing without struts, ends turned up
    W = Wing([[0, 2.36, -.5, 1.5, .135], [.6, 2.365, -.5, 1.48, .135], [2.2, 2.41, -.42, 1.3, .13], [3.7, 2.47, -.24, 1.0, .12], [4.02, 2.52, -.16, .88, .115], [4.2, 2.64, -.04, .74, .11], [4.28, 2.86, .16, .5, .1]], cam=.025)
    W.skin(s, 9 if fine else 6 if lv == 1 else 3, [0, .13, .48, .8, .87, .915, .95, 1] if fine else [0, .13, .8, .9, 1] if lv == 1 else [0, .82, 1], lambda l, x, top: 'orange' if l >= .86 else 'white' if top else 'silver', not far)
    if fine:
        W.line(s, [(.14, .73), (.48, .73), (.79, .73)], .011, 'seam'); W.line(s, [(.47, .73), (.47, .99)], .009, 'seam'); W.line(s, [(.79, .73), (.79, .99)], .009, 'seam'); W.line(s, [(.14, .73), (.14, .99)], .009, 'seam')
        for t in (.3, .62): p = W.at(t*W.L, .75, -.3); s.tube([[p[0], p[1]-.0, p[2]-.2], [p[0], p[1]-.05, p[2]], [p[0], p[1]-.02, p[2]+.28]], [.01, .035, .006], 6, 'silver')
    # where the wing grows out of the roof
    if not far: Body([[-.62, 0, 2.3, 2.3, 2.3, 2], [-.45, .3, 2.25, 2.4, 2.3, 2.3], [0, .5, 2.2, 2.47, 2.3, 2.6], [.7, .46, 2.15, 2.45, 2.28, 2.5], [1.2, .3, 2.0, 2.3, 2.18, 2.2], [1.9, .02, 1.85, 1.93, 1.89, 2]]).skin(s, Z(-.62, 1.9, 12 if fine else 6, 1.2, .5), A(9 if fine else 4, 0, 90), 'white')
    # tail
    N = Wing([[0, 1.62, 2.1, 1.75, .03], [0, 1.75, 2.62, 1.26, .07], [0, 2.05, 2.86, 1.08, .09], [0, 2.78, 3.3, .72, .09]], True); N.skin(s, 8 if fine else 5 if lv == 1 else 2, [0, .12, .35, .7, .95, 1] if fine else [0, .3, 1], 'graph', not far)
    if fine: N.line(s, [(.2, .64), (.97, .62)], .012, 'gseam')
    H = Wing([[0, 1.46, 2.98, .92, .09], [.3, 1.465, 3.02, .88, .09], [1.35, 1.49, 3.2, .62, .085], [1.6, 1.5, 3.28, .5, .08]], cam=-.01); H.skin(s, 8 if fine else 5 if lv == 1 else 2, [0, .2, .6, .84, 1] if fine else [0, 1], lambda l, x, t: 'orange' if l > .83 else 'white', not far)
    if fine: H.line(s, [(.12, .64), (.96, .62)], .01, 'seam')
    # legs of one piece, wheels in spats
    def spat(x, z, R, k=1, mid=False):
        S = Body([[z-.42*k, 0, R+.03, R+.03, R+.03, 2], [z-.36*k, .06, R-.07, R+.12, R+.03, 2.2], [z-.18*k, .105, R-.14, R+.2, R+.03, 2.4], [z+.06*k, .11, R-.13, R+.21, R+.04, 2.4], [z+.3*k, .07, R-.02, R+.16, R+.06, 2.2], [z+.55*k, .008, R+.07, R+.1, R+.08, 2]]); an = A(7 if fine else 3); T = Shape(); S.skin(T, Z(z-.42*k, z+.55*k, 11 if fine else 6, 1.25, .5), an, 'white'); T.split(lambda v: (R+.03+.25*(v.p[2]-z)) - v.p[1], 'orange', ('white',))
        for t in T.T:
            m = s.m(T.mats[t[0]])
            for e in ((1,) if mid else (1, -1)): vs = [V([x+e*v.p[0], v.p[1], v.p[2]], [e*v.n[0], v.n[1], v.n[2]]) for v in t[1:]]; s.T.append((m, *(vs if e > 0 else vs[::-1])))
        kw = 1 if fine else .6; s.lathe((x, R, z), 'x', [(R*.6, -.055*kw), (R*.92, -.055*kw), (R, -.02*kw), (R, .02*kw), (R*.92, .055*kw), (R*.6, .055*kw)], 18 if fine else 9, 'tyre')
    if far:
        for x, z in ((1.02, .5), (0, -1.75)): s.lathe((x, .22, z), 'x', [(0, -.09), (.22, -.09), (.22, .09), (0, .09)], 6, 'orange')
        s.tube([[.4, .72, .5], [1.0, .28, .5]], .04, 3, 'silver'); s.box(0, .3, -1.79, .03, .8, -1.71, 'silver')
    else:
        spat(1.02, .5, .2); spat(0, -1.75, .18, .9, True); s.tube([[.35, .7, .42], [.62, .62, .45], [.88, .44, .49], [1.0, .3, .5]] if fine else [[.35, .7, .42], [.75, .55, .47], [1.0, .3, .5]], [.055, .05, .042, .04] if fine else [.055, .05, .04], 9 if fine else 5, 'silver'); s.tube([[0, .8, -1.68], [0, .34, -1.75]], .04, 8 if fine else 5, 'silver')
        if fine: s.box(.28, .55, -.3, .52, .565, -.12, 'dsteel')
    p = W.at(.955*W.L, 0, 0); s.box(p[0]-.02, p[1]-.05, p[2]-.02, p[0]+.02, p[1]+.05, p[2]+.05, 'nav'); q = W.at(W.L, 1, 0); s.box(q[0]-.012, q[1]-.09, q[2]-.02, q[0]+.012, q[1]-.03, q[2]+.02, 'strobe'); s.box(0, 2.8, 3.74, .018, 2.845, 3.82, 'beacon')
    if not far: p = W.at(.56*W.L, 0, 0); s.box(p[0]-.13, p[1]-.03, p[2]-.012, p[0]+.13, p[1]+.035, p[2]+.12, 'lamp')
    # spinner and blades, round the origin
    t = Shape(); t.half = False; t.lathe((0, 0, 0), 'z', [(.2, .17), (.2, .02), (.17, -.12), (.11, -.24), (.045, -.31), (0, -.33)] if not far else [(.2, .15), (.17, -.12), (0, -.32)], r, lambda i: 'orange' if i > 0 else 'dsteel')
    for i in range(3):
        a = i/3*TAU; c, e = math.cos(a), math.sin(a); st = [(.14, .05, 1.1), (.3, .09, .85), (.6, .105, .55), (.9, .09, .38), (1.0, .08, .33), (1.1, .035, .3)] if fine else [(.14, .06, 1), (.5, .1, .6), (1.0, .08, .33), (1.1, .035, .3)] if not far else [(.14, .09, .7), (1.1, .06, .35)]
        for u in (1, -1):
            G = []
            for R, w, tw in st:
                g = []; nx = [math.sin(tw)*u, 0, 0]
                for q in (-1, -.3, 1): # across: turned by tw against the disc
                    v = q*w*math.cos(tw); h = q*w*math.sin(tw); b = .014*u*(1 if q == -.3 else 0)*(1.6-R); y = v-b*math.sin(tw); zz = h+b*math.cos(tw)-.05; n = [-math.sin(tw)*u, math.cos(tw)*u]; g.append(V([c*R-e*y, e*R+c*y, zz], norm([-e*n[0], c*n[0], n[1]])))
                G.append(g)
            t.grid(G, lambda i, j: 'tip' if st[i][0] > .95 else 'blade')
    return {'body': s, 'spin0': t}
# ------------------------------------------------------------------ the helicopter: a glass drop, a slim boom, the small rotor in a ring, slim skids
def heli(lv):
    s = Shape(); fine = lv == 2; far = lv == 0; r = [6, 10, 18][lv]
    B = Body([[-2.12, 0, 1.12, 1.12, 1.12, 2], [-2.02, .24, .9, 1.32, 1.11, 2], [-1.8, .47, .72, 1.52, 1.1, 2.05], [-1.45, .7, .58, 1.8, 1.12, 2.15], [-1.0, .86, .49, 2.09, 1.16, 2.25], [-.5, .94, .455, 2.27, 1.2, 2.35], [0, .955, .45, 2.33, 1.22, 2.4], [.5, .92, .47, 2.33, 1.25, 2.35], [1.0, .79, .58, 2.27, 1.32, 2.25], [1.5, .57, .8, 2.16, 1.43, 2.1], [2.0, .36, 1.05, 2.02, 1.53, 2.05], [2.6, .235, 1.27, 1.92, 1.59, 2], [3.6, .175, 1.43, 1.86, 1.64, 2], [4.8, .135, 1.54, 1.82, 1.68, 2], [5.75, .11, 1.6, 1.82, 1.71, 2]])
    LETTERS['heli'] = (B, 2.72, 3.86, 2, 29, 'heli')
    zs = Z(-2.12, 5.75, [12, 19, 34][lv], 1.75, .34); B.skin(s, zs, A([7, 10, 18][lv]), 'graph')
    # white shoulder that runs back along the boom, orange line under it
    top = lambda z: 4-22*smooth(.3, 2.6, z); s.split(lambda v: v.u[1]-top(v.u[0])+0, 'orange', ('graph',)); s.split(lambda v: v.u[1]-top(v.u[0])-(3+9*smooth(1, 3.5, v.u[0])), 'white', ('orange',))
    P = [[(-2.2, 90.5), (-.72, 90.5), (-.6, 60), (-.72, 34), (-.98, 12), (-1.3, 5), (-2.2, 5)], [(-.86, 9), (-.6, 34), (-.5, 57), (.28, 57), (.36, 47), (.36, 8), (.24, 4), (-.76, 4)], [(.47, 9), (.47, 50), (.85, 50), (1.18, 37), (1.22, 24), (1.02, 10)], [(-1.98, -24), (-1.86, -4), (-1.38, -4), (-1.06, -8), (-1.2, -34), (-1.55, -42)]]
    for i, p in enumerate(P[:3] if far else P): s.patch(p if far or i == 0 else soft(p, 2 if fine else 1), 'glass' if far else 'clear', ('graph', 'white', 'orange'))
    if not far:
        w = 1 if fine else 1.6; B.ribbon(s, [(-2.11, 90)] + [(z, 90) for z in (-2.0, -1.8, -1.5, -1.2, -.9, -.72)], .03*w, 'trim', .004); B.ribbon(s, [(-.72, 89), (-.6, 60), (-.72, 34), (-.98, 12), (-1.3, 5), (-1.8, 5), (-2.1, 5)], .03, 'trim', .006)
    if fine:
        for p in P[1:]: B.ribbon(s, soft(p, 2), .016, 'trim', .006, True, .25)
        B.ribbon(s, [(-.93, 6), (-.66, 34), (-.55, 62), (.33, 62), (.42, 48), (.42, -40), (.3, -52), (-.8, -52), (-.92, -40)], .009, 'gseam', .005, True); B.ribbon(s, [(.16, -4), (.31, -4)], .03, 'chrome', .004)
        for z in (2.75, 4.2): B.ribbon(s, [(z, -88), (z, -40), (z, 0), (z, 40), (z, 88)], .007, 'seam', .005)
    if not far:
        I = Shape(); B.skin(I, [z for z in zs if -1.95 < z < 1.45], A(12 if fine else 7), 'liner')
        for q in P: I.patch(q, None)
        for t in I.T: s.T.append((s.m('liner'), *[V(sub(v.p, mul(v.n, .025)), mul(v.n, -1)) for v in t[1:]]))
        s.box(0, .68, -1.3, .62, .72, .9, 'trim', 'xyz')
        for z in (-.06,): s.box(.06, .7, z, .62, .98, z+.48, 'seat', 'y'); s.box(.08, .96, z+.38, .6, 1.56, z+.52, 'seat', 'y'); s.box(.2, 1.56, z+.4, .46, 1.78, z+.5, 'seatd', 'y')
        # slim desk in the middle, so that one sees the ground
        s.box(0, .7, -1.5, .16, 1.0, -.9, 'trim', 'xyz'); s.box(0, 1.0, -1.42, .34, 1.3, -1.28, 'trim', 'xy'); s.box(0, 1.02, -1.279, .30, 1.28, -1.274, 'dark', 'xyz'); s.tube([[.0, .7, -.62], [.0, 1.3, -.43]], .018, 6 if fine else 4, 'steel'); s.box(0, 1.325, -.44, .19, 1.355, -.41, 'trim', 'x')
    # engine deck and mast in one smooth cover
    E_ = Body([[-.62, 0, 2.2, 2.2, 2.2, 2], [-.45, .2, 2.12, 2.36, 2.22, 2.1], [-.1, .36, 2.1, 2.58, 2.22, 2.2], [.35, .43, 2.05, 2.7, 2.22, 2.3], [.9, .45, 2.0, 2.68, 2.2, 2.35], [1.5, .38, 1.85, 2.55, 2.12, 2.2], [2.1, .25, 1.75, 2.28, 1.98, 2.1], [2.8, .04, 1.78, 1.96, 1.86, 2]]); E_.skin(s, Z(-.62, 2.8, 18 if fine else 8 if lv else 4, 1.25, .45), A(12 if fine else 5 if lv else 3, -20, 90), 'white')
    if not far:
        E_.oval(s, .28, 30, .2, .085, 12 if fine else 8, 'dark', .004, 'dsteel' if fine else None, .015); s.tube([[.2, 2.32, 1.6], [.27, 2.36, 1.95], [.33, 2.38, 2.14]], [.085, .085, .09], 12 if fine else 7, 'dsteel', False); s.lathe((.32, 2.375, 0), 'z', [(.082, 2.1), (0, 2.02)], 8, 'dark')
        if fine: E_.ribbon(s, [(.62, -10), (.62, 30), (.62, 70), (.62, 89)], .007, 'seam', .005); E_.ribbon(s, [(1.35, -10), (1.35, 30), (1.35, 70), (1.35, 89)], .007, 'seam', .005)
    s.tube([[0, 2.6, .35], [0, 3.02, .35]], .055, 10 if fine else 5, 'steel', False) if lv else None
    # ring round the small rotor, growing into the fin
    C = (0, 1.72, 6.35); n = [12, 20, 34][lv]; R0 = .585
    def out(a): # outline of the fin round the ring; a from the back upwards
        c, e = math.cos(a), math.sin(a); base = .78; R = base
        up = math.radians(66); d = abs(wrap(a-up)); R += 0.78*max(0, 1-(d/.62))**1.5 if d < .62 else 0
        dn = math.radians(-82); d = abs(wrap(a-dn)); R += .2*max(0, 1-(d/.55))**1.5 if d < .55 else 0
        fr = math.pi; d = abs(wrap(a-fr)); R += .1*max(0, 1-(d/.6)) if d < .6 else 0; return R
    G = []
    for i in range(n+1):
        a = i/n*TAU; c, e = math.cos(a), math.sin(a); R1 = out(a); row = []
        for q, h, nx in (((0, .12, .15), (.05, .135, .75), (.35, .115, 1), (.75, .07, .97), (1, .012, .6)) if fine else ((0, .13, .4), (.4, .11, 1), (1, .012, .7))):
            R = R0+(R1-R0)*q; k = -1 if q < .2 else 1; row.append(V([h, C[1]+e*R, C[2]+c*R], norm([nx, k*e*(1-nx), k*c*(1-nx)])))
        G.append(row)
    
    for g in G:
        for v in g: v.u = [v.p[2], v.p[1]+500]
    s.grid(G, 'graph2'); f = lambda v: v.u[1]-502.36-.35*(v.u[0]-6.6); s.split(f, 'orange', ('graph2',)); s.split(lambda v: f(v)-.06, 'white', ('orange',))
    D = [[V([x, C[1]+math.sin(i/n*TAU)*R0, C[2]+math.cos(i/n*TAU)*R0], [0, -math.sin(i/n*TAU), -math.cos(i/n*TAU)]) for x in (0, .12)] for i in range(n+1)]; s.grid(D, 'dsteel')
    if not far:
        for a in (90, 210, 330): a = math.radians(a+20); s.tube([[0, C[1], C[2]], [0, C[1]+math.sin(a)*R0, C[2]+math.cos(a)*R0]], .022, 5 if fine else 3, 'dsteel', False)
        s.lathe(C, 'x', [(.1, 0), (.1, .05), (.04, .08), (0, .08)], 12 if fine else 7, 'dsteel')
    H = Wing([[0, 1.74, 4.25, .52, .1], [.95, 1.74, 4.34, .4, .1]], cam=-.02); H.skin(s, 7 if fine else 4 if lv else 2, [0, 1], 'white', False)
    if not far: E = [[(.95, y, z) for z in (z0, z0+.25, z1)] for y, z0, z1 in ((1.4, 4.46, 4.86), (1.62, 4.22, 4.8), (1.86, 4.3, 4.84), (2.12, 4.52, 4.92))]; s.grid([[V([p[0]+(.018 if k == 1 else .0), p[1], p[2]], [1, 0, 0]) for k, p in enumerate(q)] for q in E], 'orange'); s.grid([[V([p[0]-.004, p[1], p[2]], [-1, 0, 0]) for p in q] for q in E], 'orange')
    # skids
    k = 9 if fine else 5 if lv else 3
    s.tube([[.98, .32, -1.98], [.98, .19, -1.86], [.98, .1, -1.68], [.98, .055, -1.45], [.98, .055, 0], [.98, .055, 1.45]] if fine else [[.98, .3, -1.95], [.98, .08, -1.6], [.98, .055, 1.45]], [.03, .042, .045, .045, .045, .042] if fine else [.035, .045, .045], k, 'dgraph')
    for z in (-.82, .72): s.tube([[0, .5, z], [.4, .48, z], [.72, .36, z], [.93, .16, z], [.98, .07, z]] if fine else [[0, .5, z], [.6, .44, z], [.98, .07, z]], .036, k, 'dgraph', False)
    if fine: s.box(.9, .3, -.55, 1.12, .325, .2, 'dsteel'); s.tube([[.75, .36, -.45], [.95, .31, -.45]], .015, 5, 'dgraph', False); s.tube([[.75, .36, .1], [.95, .31, .1]], .015, 5, 'dgraph', False)
    if not far: s.lathe((.0, .56, 0), 'z', [(.085, -1.5), (.09, -1.58), (0, -1.6)], 10, 'lamp', -math.pi/2, math.pi/2)
    s.box(.95, 1.72, 4.3, .985, 1.77, 4.4, 'nav'); s.box(0, 3.1, 6.96, .018, 3.14, 7.03, 'beacon'); s.box(0, .425, .34, .02, .455, .42, 'beacon'); s.box(0, 1.7, 7.12, .015, 1.76, 7.2, 'strobe')
    # rotor and small rotor, round the origin
    t = Shape(); t.half = False; w = .13
    t.tube([[0, -.1, 0], [0, .1, 0]], .1, 10 if fine else 5, 'dsteel')
    if fine: t.tube([[0, .1, 0], [0, .15, 0]], [.13, .06], 10, 'silver')
    for i in range(3):
        a = i/3*TAU; c, e = math.cos(a), math.sin(a); W2 = lambda u, v, y: [c*u-e*v, y, e*u+c*v]
        t.tube([W2(.06, 0, .02), W2(.45, 0, .02)], [.055, .035], 7 if fine else 4, 'dsteel'); 
        if fine: t.tube([W2(.26, -.11, .02), W2(.26, .11, .02)], .022, 5, 'steel'); t.tube([W2(.24, .1, .02), W2(.12, .12, -.22)], .012, 4, 'steel', False)
        st = [(.4, .5), (.62, 1), (2.2, 1), (4.2, 1), (4.55, .9), (4.7, .45)] if fine else [(.4, .6), (.7, 1), (4.2, 1), (4.7, .7)] if not far else [(.3, 1), (4.7, 1)]
        for u in (1, -1):
            G = []
            for R, q in st:
                y = .02-.012*R*R*.35; th = .02 if u > 0 else -.012; G.append([V(W2(R, -w*q, y), norm(add([0, u, 0], mul(W2(0, -1, 0), .35)))), V(W2(R, -w*q*.4, y+th), [0, u, 0]), V(W2(R, w*q, y), norm(add([0, u, 0], mul(W2(0, 1, 0), .1))))])
            t.grid(G, lambda i, j: 'tip' if st[i][0] > 4.1 else 'blade')
    q = Shape(); q.half = False; nb = 9 if not far else 5; q.tube([[-.04, 0, 0], [.05, 0, 0]], .1, 10 if fine else 5, 'dsteel')
    for i in range(nb):
        a = i/nb*TAU; c, e = math.cos(a), math.sin(a)
        for u in (1, -1): q.quad(*[V([x*u*0+x, c*R-e*v, e*R+c*v], [u, -.5*u*-e, -.5*u*c]) for R, v, x in ((.08, -.04, .025), (.56, -.045, .02), (.56, .045, -.02), (.08, .04, -.025))], 'blade')
    return {'body': s, 'spin0': t, 'spin1': q}
def wrap(a): return a-TAU*round(a/TAU)
# ------------------------------------------------------------------ what the pilot sees, 0 is his eye. Screens: (x, y, half width, half height, cell of the sheet), drawn by the game
SCREENS = {'jet': [(0, -.515, .185, .115, 'map'), (.41, -.515, .185, .115, 'eng'), (-.41, -.515, .185, .115, 'pfd')], 'plane': [(-.21, -.51, .19, .12, 'pfd'), (.21, -.51, .19, .12, 'map')], 'heli': [(0, -.44, .17, .105, 'pfd'), (0, -.68, .17, .105, 'map')]}
# lettering: (body section, z from, z to, angle below, angle above, cell)
LETTERS = {}
def cockpit(kind):
    s = Shape(); jet, hel = kind == 'jet', kind == 'heli'; X = .8; ZP = -.86 # face of the panel
    if not hel:
        w = lambda t: X*t; top = lambda t: -.315-.10*max(0, abs(t)-.35)**1.6*1.7; T = [i/12 for i in range(13)]
        E = [(-.16, -.42), (-.055, -.3), (0, -.12), (0, -.02), (-.012, .02), (-.034, .035), (-.06, .02)]; G = [[V([w(t), top(t)+y, ZP+z], [0, 1, 0]) for y, z in E] for t in T] # cover over the panel
        for g in G:
            for j, v in enumerate(g): a, b = g[max(0, j-1)].p, g[min(len(g)-1, j+1)].p; v.n = norm([0, b[2]-a[2], -(b[1]-a[1])])
        s.grid(G, 'trim'); F = lambda y, t: ZP-.02+(y+.66)*-.10
        s.grid([[V([w(t), y if y < -.4 else top(t)-.05, F(y, t)], norm([0, .12, 1])) for y in (-.66, -.38)] for t in T], 'pan'); s.grid([[V([w(t), y, z], norm([0, .5, 1])) for y, z in ((-1.1, ZP+.2), (-.66, ZP-.02))] for t in T], 'pand')
        for x, y, a, b, c in SCREENS[kind]:
            if x < 0: continue
            q = b+.016; e = a+.014; s.box(max(0, x-e), y-q, ZP-.05, x+e, y+q, ZP+.012, 'bez', 'z')
        for i in range(5): s.box(.02+i*.075, -.345-.0, ZP-.02, .06+i*.075, -.33, ZP+.004, 'knob') if jet else None # row of keys above the screens
        for x in ((.16, .26, .36, .5, .62) if jet else (.08, .16, .24, .4, .52, .64)): s.lathe((x, -.672, 0), 'z', [(.016, ZP), (.014, ZP+.03), (0, ZP+.03)], 9, 'knob')
        # middle desk with the levers
        s.box(0, -1.1, ZP+.05, .13, -.72, .1, 'pand', 'xy'); s.box(0, -.725, ZP+.05, .125, -.715, .1, 'pan', 'xy')
        for x in ((.035,) if jet else (.03, .085)): s.tube([[x, -.72, -.5], [x, -.6, -.56]], .01, 6, 'steel'); s.box(x-.022, -.61, -.6, x+.022, -.565, -.54, 'knob')
        # side walls and window sill
        s.grid([[V([x, y, z], norm([-1, .25, 0])) for x, y in ((.86, -1.1), (.85, -.6), (.82, -.47))] for z in (ZP-.1, -.4, 0, .5)], 'wall'); s.grid([[V([x, y, z], [0, 1, 0]) for x, y in ((.82, -.47), (.98, -.45))] for z in (ZP-.1, -.4, 0, .5)], 'trim')
        # window posts: flat strips with rounded edges, leaning back
        def post(P, w0, w1):
            G = []; n = len(P)-1 # one strip through all points, always broadside to the eye
            for i, p in enumerate(P): d = norm(sub(P[min(i+1, n)], P[max(i-1, 0)])); e = norm(cross(d, p)); e = norm([0, e[1], e[2]]) if abs(p[0]) < 1e-6 and abs(d[0]) > .5 else e; w = w0+(w1-w0)*i/n; G.append([V(add(p, mul(e, k*w)), norm(add(mul(norm(p), -1), mul(e, k*.8)))) for k in (-1, -.6, .6, 1)])
            s.grid(G, 'post')
        if jet: post([[0, -.40, -1.32], [0, .08, -1.12], [0, .42, -.86]], .014, .018); post([[.66, -.40, -1.02], [.61, .1, -.83], [.5, .47, -.62]], .042, .042); post([[.83, -.36, -.3], [.78, .12, -.26], [.6, .47, -.2]], .05, .05); post([[0, .425, -.86], [.26, .455, -.77], [.5, .47, -.62], [.6, .47, -.2], [.62, .46, .3]], .05, .05)
        else: post([[.70, -.40, -.98], [.645, .06, -.72], [.55, .36, -.48]], .036, .036); post([[.82, -.36, .1], [.76, .1, .12], [.6, .38, .14]], .04, .04); post([[0, .37, -.62], [.3, .37, -.57], [.55, .36, -.48], [.6, .38, .14], [.6, .38, .5]], .045, .045)
        # yoke (jet, plane): column out of the panel, horns
        if 1:
            s.tube([[0, -.62, ZP], [0, -.6, -.55]], .02, 8, 'dsteel'); s.tube([[0, -.6, -.55], [.1, -.605, -.55], [.155, -.58, -.55], [.17, -.5, -.555]], [.02, .018, .018, .016], 8, 'knob'); s.box(0, -.635, -.565, .05, -.57, -.535, 'knob', 'x')
        # the nose, seen over the panel
        if jet: B = Body([[-3.4, 0, -1.1, -.78, -.86, 2], [-3.1, .2, -1.1, -.71, -.86, 2], [-2.5, .42, -1.1, -.585, -.86, 2.1], [-1.8, .62, -1.1, -.47, -.86, 2.1], [-1.25, .72, -1.1, -.41, -.86, 2.1]])
        else: B = Body([[-2.62, 0, -.9, -.62, -.8, 2.1], [-2.5, .3, -.9, -.54, -.8, 2.1], [-2.0, .47, -.9, -.45, -.8, 2.3], [-1.1, .62, -.9, -.375, -.8, 2.4]])
        B.skin(s, Z(B.z0, B.z1, 10, 1.3), A(10, 5, 90), 'white' if jet else 'dgraph')
    else: # helicopter: a slim pillar with two screens, glass down to the feet
        s.box(0, -1.1, ZP-.2, .13, -.82, ZP+.1, 'pand', 'xy')
        G = [[V([x, y, z], [0, 0, 1]) for x in (0, .185, .2)] for y, z in ((-.83, ZP+.03), (-.56, ZP-.01), (-.32, ZP-.05))]; s.grid(G, 'pan'); s.grid([[V([x, y, z], [1, 0, 0]) for z in (ZP-.22, ZP+zz)] for x, y, zz in ((.2, -.83, .03), (.2, -.56, -.01), (.2, -.32, -.05))], 'trim')
        s.grid([[V([x, -.32+y, z], n) for y, z, n in ((-.05, ZP-.26, [0, 1, 0]), (0, ZP-.1, [0, 1, 0]), (0, ZP-.0, [0, 1, .3]), (-.025, ZP+.01, [0, 0, 1]))] for x in (0, .215)], 'trim')
        for x, y, a, b, c in SCREENS[kind]: s.box(0, y-b-.014, ZP-.06, a+.014, y+b+.014, ZP+.022+(-.44-y)*.12, 'bez', 'xz')
        for i in range(3): s.lathe((.05+i*.05, -.815, 0), 'z', [(.014, ZP), (.012, ZP+.05), (0, ZP+.05)], 8, 'knob')
        def post(P, w0, w1):
            G = []; n = len(P)-1 # one strip through all points, always broadside to the eye
            for i, p in enumerate(P): d = norm(sub(P[min(i+1, n)], P[max(i-1, 0)])); e = norm(cross(d, p)); e = norm([0, e[1], e[2]]) if abs(p[0]) < 1e-6 and abs(d[0]) > .5 else e; w = w0+(w1-w0)*i/n; G.append([V(add(p, mul(e, k*w)), norm(add(mul(norm(p), -1), mul(e, k*.8)))) for k in (-1, -.6, .6, 1)])
            s.grid(G, 'post')
        post([[0, -.62, -1.98], [0, -.3, -1.75], [0, .1, -1.35], [0, .38, -.85], [0, .5, -.4]], .011, .014); post([[.86, -.55, -.75], [.82, .0, -.6], [.66, .4, -.42], [.45, .5, -.36]], .034, .034); post([[0, .5, -.4], [.45, .5, -.36], [.55, .5, .3]], .06, .06); post([[0, -.66, -1.95], [.4, -.66, -1.72], [.7, -.62, -1.25], [.86, -.55, -.75], [.9, -.52, .3]], .03, .034)
        s.grid([[V([x, -1.16, z], [0, 1, 0]) for x in (0, .75)] for z in (-1.15, .5)], 'pand'); s.tube([[0, -1.1, -.5], [0, -.62, -.42], [0, -.5, -.43]], [.014, .014, .02], 8, 'knob')
    return s
CMAT = {'pan': ('2a2f34', 'matt'), 'pand': ('1a1d20', 'matt'), 'bez': ('0b0c0e', 'matt'), 'knob': ('101214', 'matt'), 'post': ('565c61', 'matt'), 'wall': ('80807a', 'matt')}
MAT.update(CMAT)
# ------------------------------------------------------------------ shade in corners, packing
def shade(s, half, rays=40, far=1.6):
    """How much sky a corner sees: 255 free, less in corners."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    P, F = [], []
    for t in s.T:
        if s.mats[t[0]] in ('clear', 'lamp', 'nav'): continue
        for e in ((1, -1) if half else (1,)): F.append([len(P), len(P)+1, len(P)+2]); P += [(v.p[0]*e, v.p[1], v.p[2]) for v in t[1:]]
    T = BVHTree.FromPolygons(P, F); D = []
    for i in range(rays): z = 1-(i+.5)/rays; q = math.sqrt(1-z*z); a = i*2.39996; D.append((q*math.cos(a), q*math.sin(a), z))
    memo = {}
    for t in s.T:
        for v in t[1:]:
            k = (round(v.p[0], 3), round(v.p[1], 3), round(v.p[2], 3), round(v.n[0], 1), round(v.n[1], 1), round(v.n[2], 1))
            if k in memo: continue
            n = Vector(v.n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); o = Vector(v.p)+n*.012; hit = 0
            for x, y, z in D:
                d = u*x+w*y+n*z; h = T.ray_cast(o, d, far)
                if h[0] is not None: hit += (1-h[3]/far)**.7*z*2/1.0*.5+.0
            memo[k] = max(.3, 1-hit/rays*1.35)
    return lambda v: memo[(round(v.p[0], 3), round(v.p[1], 3), round(v.p[2], 3), round(v.n[0], 1), round(v.n[1], 1), round(v.n[2], 1))]
def pack(s, ao):
    idx, vb, tr = {}, [], []
    for t in s.T:
        q = []
        for v in t[1:]:
            k = (*[max(-32000, min(32000, round(c*2500))) for c in v.p], *[max(-127, min(127, round(c*127))) for c in v.n], t[0], min(255, round((ao(v) if ao else 1)*255)))
            if k not in idx: idx[k] = len(vb); vb.append(k)
            q.append(idx[k])
        if len(set(q)) == 3: tr.append(q)
    n = len(vb); assert n < 65536
    b = struct.pack('<%dh' % (n*3), *[c for k in vb for c in k[:3]]) + struct.pack('<%db' % (n*3), *[c for k in vb for c in k[3:6]]) + struct.pack('<%dB' % (n*2), *[c for k in vb for c in k[6:8]])
    b += b'\0' * (len(b) & 1); b += struct.pack('<%dH' % (len(tr)*3), *[c for t in tr for c in t]); return '{n:%d,t:%d,h:%d,m:%s,b:"%s"}' % (n, len(tr), 1 if s.half else 0, json.dumps(['|'.join(MAT[m]) for m in s.mats]).replace(' ', ''), base64.b64encode(b).decode())
def build(out=None):
    R = {}; txt = ['// Made by tools/air/aircraft.py in Blender (scene AIR9): skins of the aircraft and their cockpits. Right half only (h: 1), see shape() in air_models.js. n corners, t triangles, m paints, b numbers. Do not edit by hand.']
    for name, f in (('jet', jet), ('plane', plane), ('heli', heli)):
        L = []
        for lv in (2, 1, 0):
            q = f(lv); R[name, lv] = q; print(name, lv, {k: len(v.T)*(2 if v.half else 1) for k, v in q.items()}); L.append('{' + ','.join(k+':'+pack(v, shade(v, v.half) if k == 'body' else None) for k, v in q.items()) + '}')
        txt.append('export const %s = [%s];' % (name.upper(), ',\n'.join(L)))
    C = []
    for k in ('jet', 'plane', 'heli'): q = cockpit(k); R['seat', k] = q; print('seat', k, len(q.T)*2); C.append(k+':'+pack(q, shade(q, True, 40, .5)))
    txt.append('export const SEATS = {%s};' % ',\n'.join(C)); txt.append('export const SCREENS = %s;' % json.dumps(SCREENS).replace(' ', ''))
    L = {}
    for k, (b, z0, z1, a0, a1, cell) in LETTERS.items(): # points of a strip on the right side, front to back, [below, above]; as high at the back as in front
        y0, y1 = b.at(z0, a0)[1], b.at(z0, a1)[1]; row = []
        def ang(z, y):
            lo, hi = -20, 89
            for _ in range(20):
                m = (lo+hi)/2
                if b.at(z, m)[1] < y: lo = m
                else: hi = m
            return lo
        for i in range(7): z = z0+(z1-z0)*i/6; rise = (b.mid(b.f(z))-b.mid(b.f(z0)))*.7; row.append([[round(c, 3) for c in b.at(z, ang(z, y+rise), .009)] for y in (y0, (y0+y1)/2, y1)])
        L[k] = row
    txt.append('export const LETTERS = %s;' % json.dumps(L).replace(' ', ''))
    if out: open(out, 'w', encoding='utf8', newline='\n').write('\n'.join(txt)+'\n'); print(os.path.getsize(out)//1024, 'KB')
    return R
