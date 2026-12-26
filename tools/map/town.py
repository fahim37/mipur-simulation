"""How the houses of the joined region look, by district, and the buildings that were looked at one by one (docs/work/map/stage1_buildings.md).
dress() runs after classify(): it gives floors, types and sometimes a better outline. A type may carry its front and its colour: 'tower:2:c9b6ae' = type tower, second row of its fronts, paint c9b6ae (src/world/build.js reads it).
plots() draws the walls of the plots along the side roads and the trees behind them."""
import json, math, os, numpy as np, shapely
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
P_ = lambda *v: Polygon(v)
GULSHAN = P_((4400, 640), (5060, 700), (5260, 1300), (5130, 2000), (5085, 2900), (5070, 3560), (4230, 3560), (4230, 3000), (4335, 2300), (4372, 1850), (4395, 1300))
BARIDHARA = P_((5010, 60), (5385, 60), (5470, 420), (5560, 930), (5420, 1080), (5060, 880))
BANANI = P_((3290, 720), (4385, 640), (4380, 1300), (4355, 1850), (4320, 2280), (3290, 2280))
MOHAKHALI = P_((2960, 2300), (4235, 2300), (4228, 3000), (4228, 3300), (2960, 3300))
# floors, front, colour of single houses: x, z, floors, type (None = leave)
G = 'tower:0:'; R = 'tower:1:'; A = 'tower:2:'; M = 'tower:3:'   # glass all over, ribbons of windows, panels, mixed
HOUSES = [
 # Gulshan 1
 (4791, 2848, 16, G + '3f5f62'), (4859, 2840, 18, G + '8fb4cc'), (4854, 2880, 17, G + '8fb4cc'), (4855, 2864, 17, G + '8fb4cc'), (4842, 2918, 6, R + 'dedcd6'), (4909, 2892, 6, M + 'b9c0c2'), (4853, 2990, 4, 'comm:-1:8b8780'), (4778, 3008, 5, 'comm:-1:7f7b75'), (4937, 2949, 7, R + 'd8d2c6'),
 # Gulshan Avenue, west
 (4856, 2732, 6, R + 'e8e8e4'), (4855, 2703, 6, R + 'e8e8e4'), (4866, 2675, 13, M + '6d7376'), (4860, 2641, 7, A + 'd9d6cf'), (4870, 2596, 5, R + 'e4e2dc'), (4871, 2568, 8, A + 'e6e4de'), (4890, 2529, 2, 'flat:0:d8cfc0'), (4897, 2496, 3, 'flat:1:c9a58c'), (4890, 2464, 2, 'flat:0:ded8cc'), (4884, 2426, 12, A + 'e9e8e4'), (4880, 2396, 6, R + 'd4d5d3'),
 (4889, 2308, 2, 'flat:0:d9d4c8'), (4888, 2264, 2, 'flat:1:d6cfc0'), (4882, 2238, 3, 'flat:0:e2ded4'), (4850, 2217, 11, M + 'dfe5e2'), (4866, 2180, 15, G + '9cc0d6'), (4842, 2155, 5, R + 'c9c1b4'), (4829, 2118, 15, M + '6a6672'), (4828, 2054, 8, M + '9a9c9c'), (4833, 2015, 5, M + 'd6d9d6'), (4824, 1981, 8, R + 'b8683f'), (4828, 1945, 6, G + '3a4a4a'), (4813, 1920, 6, G + '4d8c80'),
 (4753, 1766, 3, 'flat:0:e0dccf'), (4705, 1660, 6, 'comm:-1:ddd0b4'), (4702, 1623, 3, 'comm:-1:8e4c3c'), (4679, 1592, 5, 'flat:1:d8d2c6'), (4704, 1588, 6, R + 'd2d0c8'), (4664, 1449, 9, R + '9c4a36'), (4646, 1405, 18, G + 'a9b9be'),
 # east
 (4942, 2665, 12, R + 'dfe6e6'), (4940, 2701, 11, R + 'dfe6e6'), (4942, 2621, 7, 'flat:1:d2a592'), (4965, 2573, 13, M + '8f9694'), (4947, 2514, 8, A + '8d8a84'), (4951, 2481, 19, G + 'b7d0dc'), (4960, 2453, 12, A + 'd9d6d0'), (4948, 2350, 3, 'flat:1:a8604a'), (4946, 2324, 14, G + '4a5a66'), (4948, 2294, 10, A + 'e2e2de'), (4931, 2188, 15, R + 'e6e9e8'), (4924, 2098, 7, M + 'd6d2c8'), (4910, 2072, 7, G + '6fa89c'), (4902, 1994, 8, R + 'a07a66'), (4888, 1972, 11, M + 'c9ced0'), (4871, 1882, 9, G + 'bcd2da'), (4877, 1847, 9, G + '7fa3bf'), (4854, 1826, 10, G + '7fa3bf'),
 (4845, 1791, 24, G + 'c9b98a'), (4792, 1614, 7, R + 'd3b3ab'), (4770, 1557, 7, R + 'd8d4cc'), (4760, 1534, 28, 'site'), (4757, 1512, 6, 'site'), (4749, 1449, 2, 'comm:-1:d6d8d2'),
 # Gulshan 2
 (4584, 1309, 15, R + 'cfd9c9'), (4577, 1338, 15, A + 'b4b6b4'), (4624, 1279, 8, R + 'c07a4c'), (4658, 1282, 3, 'comm:-1:cfc8b0'), (4702, 1327, 9, 'flat:1:ecebe6'), (4693, 1373, 14, M + '8f5a48'), (4697, 1346, 15, M + '9a6250'), (4748, 1353, 15, R + 'c7a8a0'), (4744, 1323, 13, G + '9fc0cc'),
 # Banani and Mohakhali
 (3330, 1690, 17, G + 'a9c0c4'), (3300, 1640, 15, 'flat:1:eceae4'), (3920, 2890, 11, R + 'e8e6de'), (3950, 2893, 10, G + '6f94b8'),
 # Kemal Ataturk Avenue, west to east (town2, Street View 2021 to 2023)
 (3438, 1432, 14, G + '7d9cba'), (3476, 1445, 14, 'site'), (3508, 1441, 9, R + 'd9d2c4'), (3592, 1386, 14, G + '8fa9ba'), (3626, 1403, 9, A + 'e2e0da'), (3755, 1394, 14, G + '5f7580'), (3788, 1422, 15, G + '8fb0c4'), (3822, 1406, 14, G + '6a8296'), (3817, 1433, 12, M + '5f7580'), (3738, 1481, 14, G + '3f68b0'), (3763, 1483, 13, G + '8aa59b'), (3776, 1485, 13, 'flat:1:e6dcc8'), (3726, 1479, 12, 'flat:0:ded6c4'),
 (4012, 1522, 3, R + 'e6e6e2'), (3978, 1515, 3, R + 'e6e6e2'), (4055, 1523, 9, M + '6b5a50'), (4090, 1528, 8, M + 'cfc4b6'), (4120, 1442, 13, 'site'), (4227, 1377, 9, R + 'd9d2c4'), (4244, 1453, 11, G + '8fb0bd'), (4253, 1493, 11, R + 'd2c9ba'), (4293, 1427, 13, G + '4a5a66'), (4323, 1420, 12, M + '4a5a66'), (4349, 1411, 13, G + '4a5a66'), (4306, 1482, 10, G + '9fc0cc'), (4375, 1400, 6, 'flat:0:e9e6dc'), (4451, 1370, 10, A + 'c9b08c'), (4412, 1388, 9, A + 'c9b08c'), (4468, 1427, 12, G + '5f8fc0'), (4431, 1450, 13, G + '7fa8cc'), (4524, 1368, 12, R + 'e8e6e0'), (4550, 1414, 11, G + '5f8fc0'),
 # Banani, Road 11
 (3477, 1741, 8, R + 'e8e6e0'), (3448, 1710, 8, G + '4a5a66'), (3443, 1732, 12, G + '4a5a66'), (3502, 1735, 6, A + 'b9c0c2'), (3517, 1743, 13, G + '7f9fa8'), (3479, 1780, 6, M + '3a4a4a'), (3499, 1784, 6, M + '3a4a4a'), (3533, 1787, 8, 'site'), (3549, 1793, 9, 'flat:1:d8c4b4'), (3665, 1762, 8, 'site'), (3677, 1767, 2, R + 'b07a62'), (3702, 1770, 7, A + 'cfc4b6'), (3717, 1775, 7, M + '3a4a4a'), (3733, 1817, 15, R + 'b7aca0'), (3685, 1806, 2, 'flat:0:e9e6dc'), (3656, 1812, 10, G + '6fa89c'),
 (4077, 1813, 10, M + 'c9cfcf'), (4046, 1823, 6, 'flat:1:e9e6dc'), (4039, 1862, 10, G + '5f8fc0'), (4007, 1856, 11, G + '8fb2b0'), (4067, 1865, 2, 'flat:0:e9e6dc'), (4095, 1870, 7, 'flat:1:c99a80'),
 # Airport Road, Kakoli to Mohakhali
 (3346, 1363, 14, G + '5f8fc0'), (3345, 1403, 12, G + '7fa3bf'), (3352, 1333, 5, 'flat:1:e6dcc6'), (3355, 1321, 6, 'flat:1:e2d4bd'), (3356, 1308, 10, 'flat:0:f0eee8'), (3360, 1293, 9, 'flat:1:c99a80'), (3363, 1279, 10, 'flat:0:f0eee8'), (3370, 1264, 8, 'flat:1:d6d8d4'), (3373, 1229, 8, 'flat:0:d9d2c4'),
 (3238, 2084, 8, 'flat:0:e9e6dc'), (3240, 2070, 9, 'flat:1:f0eee8'), (3241, 2012, 10, 'flat:1:e6dcc6'), (3232, 2120, 12, R + '9a5040'), (3225, 2167, 7, 'flat:1:e4dfd2'), (3207, 2277, 6, 'flat:0:d6d8d4'), (3210, 2257, 6, 'flat:0:8fb8ac'), (3213, 2239, 6, 'flat:0:d6d8d4'), (3203, 2308, 5, A + '9a5040'), (3197, 2336, 6, 'flat:1:e4dfd2'), (3193, 2356, 7, 'flat:0:e9e6dc'), (3161, 2393, 15, G + '5f8fc0'), (3149, 2448, 13, G + '8fb2b0'),
 # Mohakhali: the road to Gulshan 1, west to east, and the corner of the bus terminal
 (3115, 2897, 7, R + 'dcdcd6'), (3080, 2924, 7, R + 'c9ced0'), (3231, 2844, 9, R + 'e8e6e0'), (3253, 2846, 9, R + 'e8e6e0'), (3292, 2849, 14, 'site'), (3327, 2851, 16, G + '3a4a4a'), (3262, 2901, 12, 'comm:-1:cfc8b0'), (3234, 2900, 11, 'comm:-1:cfc8b0'), (3333, 2903, 14, A + 'd9d2c4'), (3353, 2905, 2, 'comm'), (3456, 2859, 15, R + 'cfc4b6'), (3481, 2860, 10, R + 'cfc4b6'), (3468, 2917, 8, 'site'), (3520, 2920, 7, A + 'a07a66'),
 (3698, 2873, 9, R + 'd2c9ba'), (3725, 2877, 10, R + 'd8d2c6'), (3838, 2891, 11, R + 'e8e6e0'), (3808, 2886, 10, G + '8fb0bd'), (3872, 2898, 4, 'comm:-1:c07a4c'), (3920, 2968, 7, R + 'b7aca0'), (3965, 2974, 19, A + 'a07a66'), (3866, 2967, 2, 'comm'), (3823, 2946, 14, A + 'd9d6cf'), (4095, 2980, 12, G + '6fa89c'), (3081, 3249, 8, A + 'd9d2c4'), (3092, 3223, 8, A + 'd9d2c4'), (3078, 3173, 8, R + 'e6e6e2'), (3131, 3287, 7, 'flat:1:ded6c4'),
 # Pragati Sarani, Kuril, Airport Road (survey of `view`)
 (5385, -522, 6, R + 'a9c3d2'), (5530, 502, 9, G + '6f9fd0'), (5295, -1208, 9, G + '7fa3bf'), (5306, -1180, 6, 'flat:0:e9e6dc'), (5660, 1640, 9, G + '7fa8cc'), (5770, 2830, 15, R + '93a3ad'), (5161, -2489, 14, G + '6c93b8'), (4079, -1011, 8, R + 'd6bda6'), (5644, -731, 9, 'tower:3:dfe1de')]
# outlines of their own: x, z of the mapped house that goes, [polygon round (0, 0), floors, type]
def ring(a, b, n=20, t=0., x=0., z=0.): return [(x + a * math.cos(u) * math.cos(t) - b * math.sin(u) * math.sin(t), z + a * math.cos(u) * math.sin(t) + b * math.sin(u) * math.cos(t)) for u in (2 * math.pi * k / n for k in range(n))]
def rect(a, b, t=0., x=0., z=0.): return [(x + u * math.cos(t) - v * math.sin(t), z + u * math.sin(t) + v * math.cos(t)) for u, v in ((-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2))]
SHAPES = [
 (4797, 2879, True, [(ring(12.5, 12.5, 18, 0, 12, 1), 19, A + 'dcb7a6')]),            # round office tower on its podium
 (4941, 2241, False, [(ring(14, 9.6, 22, .03), 11, G + '8fb2b0')]),                     # oval tower
 (4672, 1513, True, [(rect(42, 19, -.23, -3, -9), 24, A + 'eceae4')]),                  # hotel: slab on a podium
 (5429, -778, 'abs', [([(5440, -815), (5449, -830), (5471, -834), (5475, -816), (5463, -813), (5450, -805), (5462, -749), (5489, -754), (5493.7, -733), (5445, -722.7), (5432, -728), (5428, -772)], 10, 'site')]),  # honeycomb shell of a hotel: its curved front is built in kuril_places.js, this is the bare frame behind it (points of the map)
 (5247, -1344, False, [(rect(34, 17, .12, 2, 8), 7, R + 'dcdcd6')]),                    # office block beside the ramp at Kuril
 (5781, 1895, True, [(rect(24, 20, .1, 4, -36), 17, R + 'd6d2c8'), (rect(24, 20, .1, 6, 26), 15, R + 'd6d2c8')]),  # shopping centre with two blocks of flats on it
 ]
KEEP = {(4797, 2879): (4, A + 'b58a7c'), (4672, 1513): (6, A + 'd6d6d2'), (5781, 1895): (5, M + 'c9c2b2')}

def h(x, z, k=0): v = math.sin(round(x, 1) * 127.1 + round(z, 1) * 311.7 + k * 74.7) * 43758.5453; return v - math.floor(v)
WHITE = ['e9e6dc', 'e4dfd2', 'ded6c4', 'f0eee8', 'd9d2c4', 'e6dcc6', 'd6d8d4', 'e2d4bd', 'cfc6b6', 'dbe0dc', 'c99a80', 'd8c4b4']
OFFICE = [(0, 'a9c4cf'), (1, 'dcdcd6'), (2, 'e2e0da'), (3, 'c9cfcf'), (0, '8fb0bd'), (1, 'd2c9ba'), (3, 'b7aca0'), (2, 'cfc4b6'), (1, 'e6e6e2'), (3, '9fb0b4'), (1, 'b07a62'), (0, '7f9fa8')]

def dress(arr, lv, ty, db, dm, types):
    arr = np.array(arr, dtype=object); lv = np.array(lv); names = [types[i] for i in ty]; c = shapely.get_coordinates(shapely.centroid(arr)); ar = shapely.area(arr); inn = {k: shapely.contains_xy(g, c) for k, g in dict(g=GULSHAN, b=BARIDHARA, n=BANANI, m=MOHAKHALI).items()}
    for i in range(len(arr)):
        d = next((k for k in inn if inn[k][i]), None)
        if not d or names[i] in ('mosque', 'school', 'site', 'hospital', 'slum', 'shed'): continue
        x, z = c[i]; a, q = h(x, z, 1), h(x, z, 2)
        if ar[i] < 60:  # a guard's room, a garage, a kitchen in the yard: one or two floors, plastered (as tall houses of 40 m2 they stood there as bare brick stumps)
            if d == 'm': lv[i] = min(lv[i], 3)
            else: names[i] = f'flat:{int(h(x, z, 4) * 2)}:' + WHITE[int(q * 12)]; lv[i] = 1 + (a > .6 and ar[i] > 25)
            continue
        if d == 'm' and (db[i] >= 48 or ar[i] <= 200 or q >= .78): continue  # behind the main road Mohakhali stays mixed
        if db[i] < 48 and ar[i] > 200 and q < .78: r, col = OFFICE[int(h(x, z, 3) * 12)]; names[i] = f'tower:{r}:{col}'; lv[i] = max(4, min(19, int(dict(g=6, b=6, n=7, m=6)[d] + a * a * (12 if d == 'n' else 9 if d == 'm' else 11) + (ar[i] > 600) * 2)))
        elif ar[i] < 110: names[i] = 'flat:0:' + WHITE[int(q * 10)]; lv[i] = 1 + int(a * 2.2)
        else: names[i] = f'flat:{int(h(x, z, 4) * 2)}:' + WHITE[int(h(x, z, 3) * 12)]; lv[i] = {'g': 4 + int(a * 3) + (q > .9) * 4, 'b': 5 + int(a * 4), 'n': 5 + int(a * 4.6)}[d]
    # Badda, Pragati Sarani, Kuril and Mohakhali keep the mixed look; the glass there is for the main road only and every fourth house beside it is a low old shop
    for i in np.where(db < 34)[0]:
        x, z = c[i]
        if any(v[i] for v in inn.values()) or names[i] not in ('res', 'comm', 'glass', 'house') or not (x > 2650): continue
        if h(x, z, 5) < .24 and ar[i] < 420: names[i] = 'comm'; lv[i] = 1 + int(h(x, z, 6) * 2)
        elif names[i] == 'glass' and ar[i] > 260: r, col = OFFICE[int(h(x, z, 3) * 12)]; names[i] = f'tower:{r}:{col}'
    for i in np.where((c[:, 0] > 3030) & (c[:, 0] < 3085) & (c[:, 1] > 2400) & (c[:, 1] < 2800) & (db < 40))[0]:
        x, z = c[i]
        if ar[i] > 45: names[i] = 'comm:-1:' + ('cfc8b0', '8b8780', 'cfc4b6')[int(h(x, z, 9) * 3)]; lv[i] = 3 + int(h(x, z, 6) * 2.6)
    t = STRtree(arr); near = lambda x, z, m: (t.query_nearest(Point(x, z), max_distance=m)[:1].tolist() or [None])[0]; find = lambda x, z: next(iter(t.query(Point(x, z), predicate='intersects')), None) if len(t.query(Point(x, z), predicate='intersects')) else near(x, z, 14); miss = []
    for x, z, n, k in HOUSES:
        i = find(x, z)
        if i is None: miss.append((x, z)); continue
        lv[i] = n; names[i] = k or names[i]
    more = []; gone = np.zeros(len(arr), bool)
    for x, z, stay, L in SHAPES:
        i = find(x, z)
        if i is None: miss.append((x, z)); continue
        if stay is True: lv[i], names[i] = KEEP[(x, z)]
        else: gone[i] = True
        o = Point(0, 0) if stay == 'abs' else arr[i].centroid
        for p, n, k in L: more.append((shapely.geometry.polygon.orient(Polygon([(o.x + u, o.y + v) for u, v in p]), 1.0), n, k, db[i], dm[i]))
    print('town: special houses', len(HOUSES) + len(SHAPES), 'not found', miss)
    ok = ~gone; arr = np.array([*arr[ok], *[m[0] for m in more]], dtype=object); lv = np.r_[lv[ok], [m[1] for m in more]].astype(np.uint8); names = [n for n, o in zip(names, ok) if o] + [m[2] for m in more]; db = np.r_[db[ok], [m[3] for m in more]]; dm = np.r_[dm[ok], [m[4] for m in more]]
    all_ = list(types) + sorted(set(names) - set(types)); assert len(all_) < 250, len(all_); ix = {n: i for i, n in enumerate(all_)}; print('town: types', len(all_), 'flats', sum(n.startswith('flat') for n in names), 'towers', sum(n.startswith('tower') for n in names))
    return arr, lv, np.array([ix[n] for n in names], np.uint8), db, dm, all_

def plots(arr, ty, types, ground, surf, solid, water, skip=None):
    """Walls between the footpath and the plots of the flats, and trees behind them."""
    flats = np.array([types[t].startswith('flat') for t in ty]); near = unary_union([a.buffer(13) for a in arr[flats]]); shapely.prepare(near); dist = unary_union([GULSHAN, BARIDHARA, BANANI]); bt = STRtree(arr); rs = [r for r in ground if r['k'] in ('residential', 'unclassified', 'living_street', 'tertiary') and r['line'].intersects(dist)]
    lines, trees = [], []; no = solid.buffer(.45); shapely.prepare(no)
    for r in rs:
        e = surf(r, max(r.get('side') or 0, .9) + .35).boundary
        for g in getattr(e.difference(no).intersection(dist).intersection(near), 'geoms', [e.difference(no).intersection(dist).intersection(near)]):
            if g.is_empty or g.length < 3: continue
            hit = bt.query(g.buffer(.5), predicate='intersects'); g = g.difference(unary_union([arr[i].buffer(.45) for i in hit])) if len(hit) else g; g = g.difference(water)
            for l in getattr(g, 'geoms', [g]):
                if l.length < 3: continue
                l = l.simplify(.15); n = max(1, math.ceil(l.length / 40))
                for k in range(n): lines.append(shapely.ops.substring(l, l.length * k / n, l.length * (k + 1) / n))
    # main roads: where no shop house or tower stands at the footpath, a wall, a gate and trees (Street View of all of them)
    import build_map as BM
    zone = dist.union(MOHAKHALI); big = [r for r in ground if r['k'] in BM.SIDEW and r['line'].intersects(zone)]
    if big:
        e = unary_union([surf(r, max(r.get('side') if r.get('side') is not None else BM.SIDEW[r['k']], .9) + .62) for r in big]).buffer(5).buffer(-5).boundary; busy = unary_union([a.buffer(11) for a, k in zip(arr, ty) if types[k].split(':')[0] in ('tower', 'comm', 'glass', 'hospital', 'mosque', 'site') and a.area > 60]); g = e.intersection(zone).difference(no).difference(busy).difference(water); m0 = len(lines)
        if skip is not None: g = g.difference(skip)
        for q in getattr(g, 'geoms', [g]):
            hit = bt.query(q.buffer(.5), predicate='intersects'); q = q.difference(unary_union([arr[i].buffer(.45) for i in hit])) if len(hit) else q
            q = shapely.line_merge(q) if q.geom_type == 'MultiLineString' else q
            for l in getattr(q, 'geoms', [q]):
                if l.geom_type != 'LineString' or l.length < 9: continue
                l = l.simplify(.15); n = max(1, math.ceil(l.length / 40)); lines += [shapely.ops.substring(l, l.length * k / n, l.length * (k + 1) / n) for k in range(n)]
        print('town: walls along main roads', round(sum(l.length for l in lines[m0:])), 'm')
    # two roads side by side give two walls: the later one goes
    t = STRtree(lines); keep = []; 
    for i, l in enumerate(lines):
        if any(j < i and lines[j].hausdorff_distance(l) < 2.5 for j in t.query(l.buffer(1))): continue
        keep.append(l)
    road = unary_union([surf(r) for r in rs]); shapely.prepare(road)
    for l in keep:
        for s in np.arange(4, l.length - 2, 9.):
            p = l.interpolate(s); q = l.interpolate(s + 1); u = np.array([q.x - p.x, q.y - p.y]); u /= np.hypot(*u) + 1e-9; k = h(p.x, p.y, 7)
            if k > .62: continue
            for sg in (1, -1):
                d = 1.5 + k * 1.6; t_ = Point(p.x - u[1] * d * sg, p.y + u[0] * d * sg)
                if road.distance(t_) > road.distance(p) and not len(bt.query(t_.buffer(1.0), predicate='intersects')) and not no.contains(t_): trees.append((t_.x, t_.y, 5 + 3.4 * h(p.x, p.y, 8))); break
    # trees in the yards between the houses, most of them close to a wall: Gulshan and Banani are green from the air
    n0 = len(trees); T = {}; free = lambda x, z: all((x - a) ** 2 + (z - b) ** 2 > 42 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in T.get((int(x // 8) + i, int(z // 8) + j), ())); put = lambda x, z: T.setdefault((int(x // 8), int(z // 8)), []).append((x, z)); [put(x, z) for x, z, _ in trees]; prep = dist; shapely.prepare(prep)
    for i, a in enumerate(arr):
        c = a.centroid
        if a.area < 90 or not prep.contains(c) or types[ty[i]].startswith(('slum', 'shed')): continue
        r = a.buffer(3.1).exterior; L = r.length
        for k in range(3 + int(L > 70)):
            u = h(c.x, c.y, 20 + k)
            if u > .72: continue
            p = r.interpolate((k + h(c.x, c.y, 30 + k)) / 4 % 1, True)
            if free(p.x, p.y) and not no.contains(p) and not water.contains(p) and road.distance(p) > 2.2 and not len(bt.query(p.buffer(1.7), predicate='intersects')): put(p.x, p.y); trees.append((p.x, p.y, 5.5 + 6 * h(p.x, p.y, 8)))
    print('town: trees in the yards', len(trees) - n0)
    print('town: plot walls', len(keep), round(sum(l.length for l in keep)), 'm, trees', len(trees)); return keep, trees

# yards that were looked at: ground (lane = asphalt, a car park; grass; dirt) and trees [x0, z0, x1, z1, step, height]; what stands on them is in src/world/kuril_places.js
YARDS = {'kuril': dict(
    lane=[[(5353, -716), (5372, -712), (5382, -705), (5386, -699), (5377, -690), (5369, -662), (5369, -646), (5374, -637), (5353, -627)],    # forecourt with the stalls
          [(5398, -614), (5439, -616), (5468, -622), (5470, -606), (5467, -594), (5430, -590), (5400, -589)],         # car park behind the grey and orange sheets
          [(5464, -808), (5502, -815), (5514, -758), (5492, -757), (5456, -752)]],                                    # car park between the shell and the mall
    grass=[[(5383, -687), (5389, -692), (5516, -721), (5526, -671), (5462, -652), (5392, -637), (5381, -641), (5376, -653)]],                # inside the fence of the fun fair
    dirt=[[(5355, -836), (5386, -838), (5440, -815), (5428, -772), (5430, -728), (5444, -721), (5400, -710), (5373, -716.5), (5358, -720)]], # site of the shell, behind its hoarding
    trees=[(5386, -684, 5379, -652, 8, 7), (5394, -691, 5478, -709.5, 9, 8), (5396, -640, 5450, -651, 9, 8), (5484, -659, 5520, -669, 9, 8), (5524, -676, 5517, -712, 9, 8), (5404, -604.5, 5464, -606, 12, 5), (5360, -828, 5362, -728, 9, 7), (5503, -806, 5510, -764, 9, 6), (5378, -600, 5390, -622, 8, 7)])}
def yards(nm, key): return [Polygon(p) for p in YARDS.get(nm, {}).get(key, [])]
def yard_trees(nm):
    o = []
    for x0, z0, x1, z1, st, t in YARDS.get(nm, {}).get('trees', []):
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / st))
        for k in range(n + 1): x, z = x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n; o.append((x + h(x, z, 11) * 1.6 - .8, z + h(x, z, 12) * 1.6 - .8, t * (.8 + .5 * h(x, z, 13))))
    return o

# places where the two carriageways of a main road lie so close together in the map that their kerbs overlap; in the street there is a planted strip of about 2 m (found by `view2`)
TWINS = [(5290, -1130, 5390, -870), (5235, -1450, 5335, -1250), (3270, 3900, 4690, 4090), (4660, 3700, 4740, 3940)]
def apart(R, sidew, log, gap=2.0, ease=30.):
    """Moves the lines of such pairs apart until `gap` metres lie between the kerbs; corners go along, places where a deck lands stay."""
    G = [r for r in R if r['one'] and r['k'] in sidew and not r['fly'] and not r['link']]; stay = {v for r in R if r['fly'] for v in r['nodes']}; move = {}
    for b in TWINS:
        x0, z0, x1, z1 = b; bx = box(*b); L = [r for r in G if r['line'].intersects(bx)]
        for r in L:  # a point every 8 m, so that a long straight can bend
            P, V, p, v = np.asarray(r['p'], float), list(r['nodes']), [], []
            for i in range(len(P)):
                p.append(P[i]); v.append(V[i])
                if i + 1 < len(P):
                    m = int(np.hypot(*(P[i + 1] - P[i])) // 8)
                    for c in range(1, m + 1): p.append(P[i] + (P[i + 1] - P[i]) * c / (m + 1)); v.append(-(r['id'] * 10000 + i * 100 + c))
            r['p'], r['nodes'], r['line'] = np.array(p), v, LineString(p)
        way = lambda l, s: (lambda a, b: np.array([b.x - a.x, b.y - a.y]) / (a.distance(b) + 1e-9))(l.interpolate(max(0, s - 2)), l.interpolate(min(l.length, s + 2)))
        for r in L:
            for q, v in zip(r['p'], r['nodes']):
                if not (x0 < q[0] < x1 and z0 < q[1] < z1) or v in stay: continue
                q_ = Point(*q); d = way(r['line'], r['line'].project(q_)); best = None
                for o in L:
                    g = o['line'].distance(q_)
                    if o is r or g > 16 or g < .5: continue
                    u = o['line'].project(q_)
                    if way(o['line'], u) @ d < -.8 and (best is None or g < best[0]): best = (g, o, o['line'].interpolate(u))
                if best is None: continue
                g, o, c = best; t = r['w'] / 2 + o['w'] / 2 + gap - g; f = min(1, min(q[0] - x0, x1 - q[0], q[1] - z0, z1 - q[1]) / ease) if x1 - x0 > 200 and z1 - z0 > 200 else min(1, (min(q[0] - x0, x1 - q[0]) if x1 - x0 > z1 - z0 else min(q[1] - z0, z1 - q[1])) / ease)
                if t > 0: m = np.array([q[0] - c.x, q[1] - c.y]) / g * t / 2 * f; move[v] = m if v not in move or np.hypot(*m) > np.hypot(*move[v]) else move[v]
    for r in R:
        if any(v in move for v in r['nodes']): r['p'] = np.array([np.asarray(q, float) + move.get(v, 0) for q, v in zip(r['p'], r['nodes'])]); r['line'] = LineString(r['p'])
    log('carriageways moved apart', len(move), 'points, at most', round(max((np.hypot(*m) for m in move.values()), default=0), 2), 'm'); return R

# ---- open plots beside the main roads. What the map leaves empty there is never bare paving in the street.
GREEN, PARK, SITE, MARKET, HOUSE = 'green', 'park', 'site', 'market', 'house'
MIX = {'g': ((GREEN, .42), (PARK, .72), (SITE, 1)), 'e': ((HOUSE, .58), (MARKET, .72), (PARK, .82), (SITE, .92), (GREEN, 1)), 'h': ((GREEN, 1),), 'u': ((GREEN, .9), (PARK, 1))}
KIND = {'kuril': ((lambda x, z: any(g.contains(Point(x, z)) for g in (GULSHAN, BARIDHARA, BANANI)), 'g'), (lambda x, z: z < -1450 or x < 4980 and z < 640, 'h')), 'dhaka': ((lambda x, z: x > 1800 and z > 7350, 'u'),)}  # g: Gulshan and Banani; h: highway land; u: university; else e
LEAVE = {'kuril': [(5300, -850, 5560, -560)], 'dhaka': []}  # x0, z0, x1, z1: built by hand
def biggest(q, ang, s=1.5):
    """Largest upright rectangle in polygon q after turning it by -ang: middle x, z, width along ang, depth."""
    c, k = math.cos(ang), math.sin(ang); P = shapely.transform(q, lambda a: np.c_[a[:, 0] * c + a[:, 1] * k, -a[:, 0] * k + a[:, 1] * c]); x0, y0, x1, y1 = P.bounds; X, Y = np.meshgrid(np.arange(x0 + s / 2, x1, s), np.arange(y0 + s / 2, y1, s)); I = shapely.contains_xy(P, X, Y); H = np.zeros(I.shape[1], int); best = (0,)
    for j in range(I.shape[0]):
        H = np.where(I[j], H + 1, 0); st = []
        for i in range(len(H) + 1):
            v = H[i] if i < len(H) else 0; a = i
            while st and st[-1][1] >= v:
                a, u = st.pop(); w = i - a
                if u * w > best[0] and u * s >= 11 and w * s >= 11: best = (u * w, a, j - u + 1, w, u)
            st.append((a, v))
    if len(best) < 2: return None
    _, a, b, w, d = best; u, v = x0 + (a + w / 2) * s, y0 + (b + d / 2) * s; return u * c - v * k, u * k + v * c, w * s, d * s
def fill(nm, dom, roads, surf, sidew, used, arr, lv, names, db, dm, log):
    """Finds the plots (over 1500 m2, within 60 m of a main road, nothing on them), and says what stands there. Returns ground by kind, houses, trees, walls and the list for src/world/plots.js."""
    big = [r for r in roads if r['k'] in sidew and not r['fly']]; near = unary_union([surf(r, 62) for r in big]).intersection(dom); full = unary_union([used.buffer(.2), *[a.buffer(4.5) for a in arr[shapely.intersects(arr, near)]]]); keep = unary_union([box(*b) for b in LEAVE.get(nm, [])]); q = near.difference(full).difference(keep).buffer(-5).buffer(5.0, join_style=1).intersection(near)
    L = sorted([g for g in getattr(q, 'geoms', [q]) if g.area > 1500], key=lambda g: -g.area); t = STRtree([r['line'] for r in big]); print('town: bare plots beside main roads', len(L), round(sum(g.area for g in L)), 'm2; largest', [(round(g.representative_point().x), round(g.representative_point().y), round(g.area)) for g in L[:20]])
    G = dict(lane=[], grass=[], dirt=[]); houses, trees, walls, items = [], [], [], []; n = {}
    for g in L:
        rest = g.buffer(-.6)
        for turn in range(8):
            if rest.is_empty: break
            p = max(getattr(rest, 'geoms', [rest]), key=lambda a: a.area)
            if p.area < 260: break
            l = big[t.nearest(p.representative_point())]['line']; c = p.representative_point(); s = l.project(c); a, b, o = l.interpolate(max(0, s - 3)), l.interpolate(min(l.length, s + 3)), l.interpolate(s); r = biggest(p, math.atan2(b.y - a.y, b.x - a.x))
            if r is None: break
            x, z, w, d = r; ang = math.atan2(b.y - a.y, b.x - a.x); w = min(w, 84); d = min(d, 62)
            if (-math.sin(-ang)) * (o.x - x) - math.cos(-ang) * (o.y - z) < 0: ang += math.pi  # local -z looks at the road
            yaw = -ang; ex, ez = math.cos(yaw), -math.sin(yaw); fx, fz = math.sin(yaw), math.cos(yaw); W = lambda u, v: (x + ex * u + fx * v, z + ez * u + fz * v); R = lambda u0, v0, u1, v1: Polygon([W(u0, v0), W(u1, v0), W(u1, v1), W(u0, v1)])
            rect = R(-w / 2, -d / 2, w / 2, d / 2); rest = rest.difference(rect.buffer(1.2, join_style=2)); m = MIX[next((k for f, k in KIND.get(nm, ()) if f(x, z)), 'e')]; k = next(k for k, v in m if h(x, z, 40) <= v)
            if k in (PARK, MARKET) and (d < 15 or w < 18): k = GREEN if m is MIX['g'] else HOUSE
            if k == SITE and (w < 20 or d < 18): k = GREEN
            n[k] = n.get(k, 0) + 1
            if k == GREEN:
                G['grass'].append(rect); walls.append(LineString([*rect.exterior.coords])); st = 7.5
                for i in range(int(w // st)):
                    for j in range(int(d // st)):
                        u, v = -w / 2 + st * (i + .5) + 4 * (h(x + i, z + j, 41) - .5), -d / 2 + st * (j + .5) + 4 * (h(x + i, z + j, 42) - .5); e = min(w / 2 - abs(u), d / 2 - abs(v))
                        if e > 1.2 and h(x + i, z + j, 43) < (.75 if e < 9 else .35): trees.append((*W(u, v), 6 + 6 * h(x + i, z + j, 44)))
            elif k == HOUSE:
                v = -d / 2; row = 0
                while v + 9 <= d / 2:
                    dd = min(17, d / 2 - v); u = -w / 2
                    if d / 2 - v - dd < 9: dd = min(20, d / 2 - v)
                    while u + 7 <= w / 2:
                        f = 9 + 8 * h(x + u, z + v, 45); f = w / 2 - u if w / 2 - u - f < 7 else f; hh = h(x + u, z + v, 46); houses.append((R(u + .3, v + .3 + 1.5 * h(x + u, z + v, 47) * (row > 0), u + f - .5, v + dd - 1.2), 1 + int(1.7 * h(x + u, z + v, 48)) if hh < .25 else 3 + int(5.4 * h(x + u, z + v, 48)), 'comm' if row == 0 else 'res', 14. + v + d / 2, 2)); u += f
                    v += dd + (4.5 if row % 2 else .6); row += 1
            else:
                G['dirt' if k == SITE else 'lane'].append(rect); items.append((k, round(x, 1), round(z, 1), round(yaw, 3), round(w, 1), round(d, 1)))
                if k == SITE: a_, b_ = min(26, w - 9), min(20, d - 9); houses.append((R(-a_ / 2, -b_ / 2 + 2, a_ / 2, b_ / 2 + 2), 2 + int(9 * h(x, z, 49)), 'site', 25., 2))
                if k == PARK: trees += [(*W(u, d / 2 - 1.1), 5 + 3 * h(x + u, z, 44)) for u in np.arange(-w / 2 + 3, w / 2 - 2, 9.)]
    print('town: filled with', n); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'world', f'plots_{nm}.js'), 'w', encoding='utf8', newline='\n').write('// Written by tools/map/build_region.py (town.fill): open plots beside the main roads, [kind, x, z, turn, width, depth].\nexport default ' + json.dumps(items) + ';\n'); return G, houses, trees, walls

def prune(R, sidew, edge, log):
    """One-way pieces of a main road that lead nowhere (the way on lies in closed ground): cut back to the last corner with a way out."""
    n = 0; again = True
    while again:
        again = False; out, inn, use = {}, {}, {}
        for r in R:
            for v in set(r['nodes']): use[v] = use.get(v, 0) + 1
            for a, d in ((r['nodes'][:-1], out), (r['nodes'][1:], inn)):
                for v in a: d[v] = d.get(v, 0) + 1
            if not r['one']:
                for a, d in ((r['nodes'][1:], out), (r['nodes'][:-1], inn)):
                    for v in a: d[v] = d.get(v, 0) + 1
        for r in list(R):
            if not r['one'] or r['k'] not in sidew or r['fly'] or r.get('seam') or r['line'].length > 400: continue
            for end, d in ((-1, out), (0, inn)):
                v = r['nodes'][end]
                if d.get(v) or edge.distance(Point(*r['p'][end])) < 1: continue
                ix = range(len(r['nodes']) - 2, -1, -1) if end else range(1, len(r['nodes'])); k = next((i for i in ix if use[r['nodes'][i]] > 1), None); n += 1; log('  one-way end cut back', r['way'], np.round(r['p'][end]).tolist())
                if k is None or (k == 0 if end else k == len(r['nodes']) - 1): R.remove(r)
                else: s = slice(0, k + 1) if end else slice(k, None); r['nodes'] = r['nodes'][s]; r['p'] = np.asarray(r['p'])[s]; r['line'] = LineString(r['p'])
                again = True; break
            if again: break
    return R
