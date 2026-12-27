"""data/osm -> tools/map/woods.json: outlines of parks, woods, burial grounds and playing fields, game metres. Run again only when the map data changes. Map data (c) OpenStreetMap contributors, ODbL."""
import gzip, json, glob, os, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
KX, KZ, LA, LO = 101850., 110750., 23.8069, 90.3687; seen = set(); out = []
FIELD = ('field', 'math', 'playground', 'stadium', 'maidan', 'play ground')
for f in sorted(glob.glob('data/osm/**/*.json.gz', recursive=True)):
    for e in json.load(gzip.open(f, 'rt', encoding='utf8'))['elements']:
        g = e.get('tags') or {}; k = g.get('leisure') or g.get('landuse') or g.get('natural'); i = (e['type'], e['id'])
        if k == 'pitch' and g.get('sport', 'soccer') in ('soccer', 'football', 'multi', 'soccer;cricket', 'cricket;soccer'): k = 'goal'
        if k not in ('goal', 'park', 'garden', 'playground', 'recreation_ground', 'cemetery', 'wood', 'forest', 'village_green') or i in seen: continue
        seen.add(i); L = [e['geometry']] if e.get('geometry') else [m['geometry'] for m in e.get('members', []) if m.get('geometry') and m.get('role') != 'inner']
        P = unary_union([shapely.make_valid(Polygon(l)) for l in ([((p['lon'] - LO) * KX, -(p['lat'] - LA) * KZ) for p in l if p] for l in L) if len(l) > 3])
        if P.area < 700: continue
        name = (g.get('name:en') or g.get('name') or '').lower(); w = 'goal' if k == 'goal' else 'rim' if k in ('playground', 'recreation_ground') or any(q in name for q in FIELD) else 'wood' if k in ('wood', 'forest') else 'grave' if k == 'cemetery' else 'park'
        for q in getattr(P, 'geoms', [P]):
            if q.geom_type == 'Polygon' and q.area > 700: q = q.simplify(.8); out.append([w, [[round(a, 1), round(b, 1)] for a, b in q.exterior.coords[:-1]]])
out.sort(key=lambda o: ('goal', 'rim', 'grave', 'wood', 'park').index(o[0])); json.dump(out, open('tools/map/woods.json', 'w'), separators=(',', ':')); print({w: sum(o[0] == w for o in out) for w in ('goal', 'rim', 'grave', 'wood', 'park')})
