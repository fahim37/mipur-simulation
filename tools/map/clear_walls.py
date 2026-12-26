"""Plot walls (wkind 1) leave every roadway free. clear(o) changes walls and wkind of a region (region_<name>.pkl as a dict): a wall is cut where it comes nearer than `gap` to the edge of a road on the ground,
a bit of less than `least` metres that then stands alone goes, and a wall that was cut ends in a post: a line of kind 0, 0.2 m long, which src/world/tracks.js draws as a square concrete post.
python tools/map/clear_walls.py in.pkl out.pkl"""
import sys, pickle
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree

def clear(o, gap=.5, least=4.):
    way = unary_union([r['line'].buffer(r['w'] / 2 + (.1 if r['k'] in ('footway', 'path', 'steps', 'pedestrian') else gap), quad_segs=4) for r in o['R'] if not r['fly']]); shapely.prepare(way)
    old = [LineString(w) for w, k in zip(o['walls'], o['wkind']) if k == 1 and len(w) > 1]; rest = [(w, k) for w, k in zip(o['walls'], o['wkind']) if k != 1 or len(w) < 2]; ends = lambda L: [Point(l.coords[i]) for l in L for i in (0, -1)]
    P = []
    for l in old:
        d = l.difference(way) if way.intersects(l) else l; P += [q for q in getattr(d, 'geoms', [d]) if not q.is_empty and q.length > .3]
    E = ends(P); t = STRtree(E); up = list(range(len(P)))
    def root(i):
        while up[i] != i: i = up[i]
        return i
    for i, e in enumerate(E):
        for j in t.query(e.buffer(.3), predicate='intersects'): up[root(i // 2)] = root(int(j) // 2)
    size = {}
    for i, l in enumerate(P): size[root(i)] = size.get(root(i), 0) + l.length
    whole = {l.wkb for l in old}; P = [l for i, l in enumerate(P) if size[root(i)] >= least or l.wkb in whole]; E = ends(P); t = STRtree(E); t0 = STRtree(ends(old)); posts = []
    for i, e in enumerate(E):
        if len(t0.query(e.buffer(.3), predicate='intersects')) == 1: continue  # it always ended here, at a house or a gap
        if len(t.query(e.buffer(.3), predicate='intersects')) > 1: continue
        l = P[i // 2]; q = l.interpolate(.2 if i % 2 == 0 else l.length - .2); posts.append(np.array([[e.x, e.y], [q.x, q.y]]))
    print('clear_walls: plot walls', len(old), '->', len(P), ' metres', round(sum(l.length for l in old)), '->', round(sum(l.length for l in P)), ' posts', len(posts))
    o['walls'] = [w for w, _ in rest] + [shapely.get_coordinates(l) for l in P] + posts; o['wkind'] = [k for _, k in rest] + [1] * len(P) + [0] * len(posts); return o

if __name__ == '__main__': pickle.dump(clear(pickle.load(open(sys.argv[1], 'rb'))), open(sys.argv[2], 'wb'))
