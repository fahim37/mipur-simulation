"""Fetches OpenStreetMap data for the areas added around Mirpur into data/osm/<area>/ (same shape as data/osm/*.json.gz).
python tools/map/fetch_osm.py kuril dhaka   Files that are there already are kept. Map data (c) OpenStreetMap contributors, ODbL."""
import gzip, json, os, sys, time, urllib.parse, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
KX, KZ, LA, LO = 101850.0, 110750.0, 23.8069, 90.3687
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'osm')
# game metres x0, z0, x1, z1 and tiles for the buildings
AREA = dict(kuril=((2500, -2900, 6500, 4700), 4, 6), dhaka=((200, 3300, 4000, 9100), 4, 5))
HOSTS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
def bb(x0, z0, x1, z1): return f'{LA - z1 / KZ:.6f},{LO + x0 / KX:.6f},{LA - z0 / KZ:.6f},{LO + x1 / KX:.6f}'
def get(job):
    path, q = job
    if os.path.exists(path): return path, 'kept'
    err = ''
    for k in range(6):
        try:
            r = urllib.request.Request(HOSTS[k // 2 % 2], urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': 'osm-map-builder/1.0', 'Accept': 'application/json'})
            d = json.loads(urllib.request.urlopen(r, timeout=200).read())
            if d.get('remark') or not d.get('elements'): raise ValueError(d.get('remark') or 'empty')
            raw = gzip.compress(json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode('utf8'), 9)
            with open(path + '.part', 'wb') as f: f.write(raw)
            os.replace(path + '.part', path); return path, f"{len(d['elements'])} elements, {len(raw) // 1024} KB"
        except Exception as e: err = f'{type(e).__name__}: {e}'[:160]; time.sleep(8 + 8 * k)
    return path, 'FAILED ' + err
jobs = []
for a in sys.argv[1:]:
    (x0, z0, x1, z1), nx, nz = AREA[a]; d = os.path.join(ROOT, a); os.makedirs(d, exist_ok=True); b = bb(x0, z0, x1, z1); h = '[out:json][timeout:180];'
    jobs += [(f'{d}/lines.json.gz', f'{h}(way[highway]({b});way[railway]({b});way[barrier]({b});way[waterway]({b}););out body geom;'),
             (f'{d}/areas.json.gz', f'{h}(wr[landuse]({b});wr[leisure]({b});wr[natural]({b});wr[amenity]({b});wr[water]({b});wr[building][name]({b}););out body geom;'),
             (f'{d}/nodes.json.gz', f'{h}node({b})[~"^(name|shop|amenity|office|highway|natural|barrier|railway|place|power|tourism)$"~"."];out body;')]
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    jobs += [(f'{d}/b_{i}_{j}.json.gz', f'{h}way[building]({bb(x0 + i * dx, z0 + j * dz, x0 + i * dx + dx, z0 + j * dz + dz)});out tags geom;') for i in range(nx) for j in range(nz)]
with ThreadPoolExecutor(2) as ex:
    for p, s in ex.map(get, jobs): print(os.path.relpath(p, ROOT), s, flush=True)
