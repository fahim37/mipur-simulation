"""Lawns, garden paths, trees and campus fences of region `dhaka`. Called once by build_region.py, after the houses are final and before the ground is cut.
Rule: on the plots of universities, schools, hospitals, courts and offices everything that is not road, path or house is lawn with a strip of paving round the houses; anywhere else a gap of more than about 16 m between houses is rough grass, unless the map calls it a market, a car park, a yard. The parliament grounds, closed ground and playing fields stay as they are.
Trees come out as (x, z, 100 * kind + height); kinds as in src/world/dhaka_green.js: 1 rain tree, 2 mahogany, 3 royal palm, 4 small garden tree. Fences as (kind, line): 3 brick panels with iron bars (campus), 4 low wall with an iron fence (parks), 5 brick edging of a lawn.
Map data (c) OpenStreetMap contributors, ODbL."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union, substring
from shapely.strtree import STRtree
import town
CAMPUS = ('university', 'college', 'school', 'hospital', 'courthouse', 'research_institute', 'planetarium', 'arts_centre', 'conference_centre', 'library', 'theatre'); PAVED = ('parking', 'marketplace', 'bus_station', 'fuel', 'Plot')
OLD = {24448418: .5, 236956073: .95, 259718467: .6, 31664637: .7, 170195319: .85, 170196037: .85, 693550274: .85, 467543169: .85, 245004738: .5}  # share of the places in a 13 m grid that get a tree
# landmarks keep a clear view: x, z, radius without trees
VIEW = [(3385, 8790, 44), (3355, 8785, 30), (3415, 8785, 30), (2845, 8797, 42), (3178, 8606, 24), (2640, 7690, 44), (2680, 7665, 26), (2748, 8223, 19), (2750, 8305, 42), (2489, 6317, 16), (2228, 5540, 14)]
PALMS = [((3343, 8783), (3427, 8783), 10.5), ((3377, 8780), (3377, 8755), 8.3), ((3393, 8780), (3393, 8755), 8.3), ((2655, 7668), (2690, 7690), 9)]  # rows of royal palms: from, to, step
SHADE = [(1640, 5285, 1990, 5410, .7), (2560, 8380, 2760, 8480, .7), (2780, 8690, 2960, 8860, .75), (3130, 8540, 3240, 8650, .6)]  # x, z, x, z: old trees stand here, share as above
PLACE = [(2850, 8770, 47)]  # open paved places: x, z, radius (Shaheed Minar)
OLDTREES = [(2868, 8747, 17), (2850, 8741, 16), (2882, 8768, 17.5), (2834, 8752, 15.5), (2816, 8766, 16)]  # single big rain trees on them: x, z, height
h = lambda x, z, k: (math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453) % 1

def parts(g, a=0): return [q for q in shapely.get_parts(g) if q.geom_type == 'Polygon' and q.area > a]
def noise(x, z, s=62.):
    a, b = math.floor(x / s), math.floor(z / s); u, v = x / s - a, z / s - b; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (h(a, b, 1) * (1 - u) + h(a + 1, b, 1) * u) * (1 - v) + (h(a, b + 1, 1) * (1 - u) + h(a + 1, b + 1, 1) * u) * v

def green(areas, ring, xz, R, surf, arr, main_, lane, walk, path, low, A, D, S, dom, log):
    G = unary_union; E = [(e, e.get('tags', {})) for e in areas]; poly = {}
    for e, t in E:
        try: g = ring(e)
        except Exception: g = None
        if g is not None and not g.is_empty and g.area > 60: poly[e['id']] = (g.buffer(0), t)
    camp = G([g for g, t in poly.values() if t.get('amenity') in CAMPUS or t.get('landuse') in ('education', 'religious') or t.get('office') in ('government', 'educational_institution') or t.get('tourism') == 'museum' or (t.get('landuse') == 'residential' and any(w in (t.get('name:en') or t.get('name') or '') for w in ('Hall', 'Quarter', 'Officer', 'Staff', 'Residential Area,')))]).intersection(dom)
    paved = G([g for g, t in poly.values() if t.get('amenity') in PAVED or t.get('landuse') in ('commercial', 'garages', 'retail', 'industrial') or 'highway' in t])
    zone = dom.intersection(box(-9999, S.z, 99999, 99999)); road = G(main_ + lane); foot = G(walk + path); used = G([road, foot, G(A['water']), G(A['pitch']), G(A['dirt']), low]); keep = G([S.shut, S.quiet, box(-9999, -9999, 1000, 3625)]);  # the corner in the north-west belongs to the finished map
    houses = G(list(arr)); H1 = houses.buffer(2.1, join_style=2); H2 = houses.buffer(6.5, quad_segs=2)
    # ---- paths from the bigger houses of a campus to the next road or path
    near = [g for g in walk + lane + path]; nt = STRtree(near); ht = STRtree(arr); new = []; shapely.prepare(camp)
    for i in np.where(shapely.contains(camp, shapely.centroid(arr)))[0]:
        b = arr[i]
        if b.area < 170: continue
        j = nt.nearest(b); a, c = shapely.ops.nearest_points(b, near[j]); l = LineString([a, c])
        if 3 < l.length < 60 and not any(k != i and arr[k].buffer(.5).intersects(l) for k in ht.query(l.buffer(.5))) and not l.intersects(G([g for g in A['water'] if g.intersects(l)] or [Polygon()])): new.append(substring(l, 0, l.length).buffer(1.35, cap_style=3))
    path_ = G(new) if new else Polygon(); place = G([Point(x, z).buffer(r) for x, z, r in PLACE]).intersection(zone).difference(G([road, foot, houses.buffer(.4), keep, G(A['water'])])).buffer(-.6).buffer(.6); path_ = G([path_, *parts(place, 30)])
    gone = G([used, keep]); lawn = camp.intersection(zone).difference(G([gone, H1, path_])).buffer(-1.3, quad_segs=2).buffer(1.3, quad_segs=2); lawn = G([g.simplify(.15) for g in parts(lawn, 22)])
    rough = zone.difference(G([gone, H2, camp, paved])).buffer(-1.8, quad_segs=2).buffer(1.8, quad_segs=2); core = rough.buffer(-6); rough = G([g.simplify(.3) for g in parts(rough, 320) if g.intersects(core)])
    # Dhanmondi: the yards between the flats are earth and grass with a strip of paving round the houses
    flats = zone.intersection(town.DHANMONDI).difference(G([gone, houses.buffer(3.2, join_style=2), camp, paved, rough])).buffer(-1.4, quad_segs=1).buffer(1.4, quad_segs=1); flats = G([g.simplify(.3) for g in parts(flats, 45)]); rough = G([rough, flats])
    log('green: campus', round(camp.area / 1e4), 'ha, lawns', round(lawn.area / 1e4, 1), 'ha, rough grass', round(rough.area / 1e4, 1), 'ha, of it yards in Dhanmondi', round(flats.area / 1e4, 1), 'in', len(shapely.get_parts(flats)), 'pieces, new paths', len(new))
    # ---- trees
    parks = G([g for g, t in poly.values() if t.get('leisure') in ('park', 'garden') or t.get('landuse') in ('forest', 'recreation_ground', 'cemetery') or t.get('natural') in ('wood', 'grassland')] + [poly[i][0] for i in OLD if i in poly]).intersection(zone).difference(keep); deck = G([d['poly'] for d in D] + [Polygon()]).buffer(3.5); view = G([Point(x, z).buffer(r) for x, z, r in VIEW])
    base = G([road.buffer(1.4), foot.buffer(.7), path_.buffer(.7), G(A['water']).buffer(.8), G(A['pitch']), houses.buffer(2.4), deck, S.free, S.line.buffer(8), keep]); shapely.prepare(base); block = G([base, view]); shapely.prepare(block); okz = zone.buffer(-3); shapely.prepare(okz); cell = {}; T = []
    def put(x, z, k, hh, gap):
        c = (int(x // 12), int(z // 12))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for u, v in cell.get((c[0] + i, c[1] + j), ()):
                    if (u - x) ** 2 + (v - z) ** 2 < gap * gap: return False
        cell.setdefault(c, []).append((x, z)); T.append((round(x * 8) / 8, round(z * 8) / 8, 100 * k + round(hh * 4) / 4)); return True
    free = lambda P, b=block: shapely.contains_xy(okz, P) & ~shapely.contains_xy(b, P); n = {}
    def along(l, step, k, hh, gap, off=0, p=1.):
        P = np.array([l.interpolate(s + (h(s, off, 4) - .5) * step * .25).coords[0] for s in np.arange(step / 2, l.length, step)]).reshape(-1, 2)
        for (x, z), o in zip(P, free(P) if len(P) else []):
            if o and h(x, z, 5) < p: put(x, z, k, hh[0] + (hh[1] - hh[0]) * h(x, z, 6), gap)
    for a, b, st in PALMS:
        l = LineString([a, b]); P = np.array([l.interpolate(s).coords[0] for s in np.arange(0, l.length + .1, st)])
        for (x, z), o in zip(P, free(P, base)): o and put(x, z, 3, 10 + h(x, z, 6) * 1.5, 5)
    for x, z, hh in OLDTREES:
        if not road.buffer(1.2).union(foot).contains(Point(x, z)): put(x, z, 1, hh, 5)
    n['palms'] = len(T)
    for e, t in E:  # rows of trees that the map has
        if t.get('natural') == 'tree_row' and e.get('geometry'): along(LineString(xz(e['geometry'])), 8.5, 2, (10, 14.5), 6)
    n['rows of the map'] = len(T); big = G([surf(r, 2.2) for r in R if not r['fly'] and r['k'] in ('trunk', 'primary', 'secondary', 'tertiary')]); small = G([surf(r, 0) for r in R if not r['fly'] and r['k'] in ('unclassified', 'residential', 'service', 'living_street')] or [Polygon()]); land = G([lawn, parks]); wild = G([land, rough]); inner = land.buffer(-1); shapely.prepare(inner)
    for l in shapely.get_parts(big.buffer(3.6).boundary.intersection(land.buffer(1.5))): l.length > 6 and along(l, 11.5, 1, (12.5, 17), 9, 1, .92)
    for l in shapely.get_parts(small.buffer(2.6).boundary.intersection(land)): l.length > 9 and along(l, 11, 2, (10, 14), 7.5, 2, .7)
    for l in shapely.get_parts(foot.buffer(2.2).boundary.intersection(parks)): l.length > 12 and along(l, 13, 2, (9, 13.5), 8, 3, .5)
    n['along roads'] = len(T); x0, z0, x1, z1 = zone.bounds; g = np.array([(x + (h(x, z, 2) - .5) * 9, z + (h(x, z, 3) - .5) * 9) for x in np.arange(x0 + 6, x1, 13.) for z in np.arange(z0 + 6, z1, 13.)]); g = g[free(g)]; share = np.zeros(len(g)); [shapely.prepare(q) for q in (rough, parks, lawn)]; share[shapely.contains_xy(rough, g)] = .3; shapely.prepare(flats); share[shapely.contains_xy(flats, g)] = .42; share[shapely.contains_xy(parks, g)] = .62; share[shapely.contains_xy(lawn, g)] = .5
    for x_, z_, x1_, z1_, p in SHADE: share[(g[:, 0] > x_) & (g[:, 0] < x1_) & (g[:, 1] > z_) & (g[:, 1] < z1_) & (share > 0)] = p
    for i, p in OLD.items():
        if i in poly: share[shapely.contains_xy(poly[i][0], g) & (share > 0)] = p
    for (x, z), p in zip(g, share):
        v = noise(x, z)
        if p and h(x, z, 7) < p * (.35 + 1.3 * v): q = h(x, z, 8); k = 1 if q < .42 * (p > .3) else 2 if q < .72 else 4 if q < .93 else 3; put(x, z, k, {1: 12.5 + 4.5 * h(x, z, 6), 2: 8.5 + 6 * h(x, z, 6), 3: 7.5 + 4 * h(x, z, 6), 4: 4 + 2.6 * h(x, z, 6)}[k], {1: 9.5, 2: 7, 3: 5, 4: 5}[k])
    n['scattered'] = len(T); log('green: trees', n)
    # ---- fences between the footpath of a main road and a campus or a park, edging where a lawn meets a lane or a path
    front = G([Point(x, z).buffer(r) for x, z, r in VIEW if r < 43]); gates = G([road.buffer(.5), path_.buffer(1.2), G(path).buffer(1.4) if path else Polygon(), houses.buffer(.6), G(A['water']).buffer(.5), keep.buffer(3), low.buffer(2), S.free.buffer(1), front]); bw = G([surf(r, r.get('side') if r.get('side') is not None else {'trunk': 2.6, 'primary': 2.6, 'secondary': 2.2, 'tertiary': 1.5}[r['k']]) for r in R if not r['fly'] and r['k'] in ('trunk', 'primary', 'secondary', 'tertiary')]).buffer(.45); F = []
    for k, z_ in ((4, parks), (3, lawn.buffer(1.5).difference(parks.buffer(2)))):
        for l in shapely.get_parts(shapely.line_merge(bw.boundary.intersection(z_.buffer(.4)).difference(gates))):
            if l.geom_type == 'LineString' and l.length > 6: l = l.simplify(.2); m = max(1, math.ceil(l.length / 40)); F += [(k, substring(l, l.length * i / m, l.length * (i + 1) / m)) for i in range(m)]
    e_ = G([small, G([path_, G(path)]) if path else path_]).buffer(.3).boundary.intersection(lawn.buffer(.45)).difference(G([road, houses.buffer(.4), bw])); ed = [l.simplify(.15) for l in shapely.get_parts(shapely.line_merge(e_)) if l.geom_type == 'LineString' and l.length > 4]
    for l in ed: m = max(1, math.ceil(l.length / 40)); F += [(5, substring(l, l.length * i / m, l.length * (i + 1) / m)) for i in range(m)]
    log('green: fences', {k: round(sum(l.length for j, l in F if j == k)) for k in (3, 4, 5)}, 'm'); return dict(grass=[*parts(lawn), *parts(rough)], path=parts(path_), trees=T, fence=F)
