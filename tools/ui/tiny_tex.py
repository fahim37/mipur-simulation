"""A first, very small copy of every picture for the web build: python tools/ui/tiny_tex.py   Writes assets/tiny/tiny.bin (4 bytes length, JSON, pictures) and list.json (file -> md5 of the source, so that build.mjs --web notices a changed one).
The game starts with these and puts the real pictures in as they arrive (src/render/first.js). JSON: name -> [first byte after the head, bytes, width and height of the full picture]."""
import hashlib, io, json, os, struct; from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); O = os.path.join(R, 'assets', 'tiny'); os.makedirs(O, exist_ok=True); T, M = 'assets/textures', 'assets/models'
JOBS = {T + '/facade_a': (512, 72), T + '/facade_p': (512, 60), T + '/facade_n': (512, 70), T + '/facade_m': (512, 70), T + '/facade_h': (512, 60), T + '/grunge': (384, 60), T + '/leaves': (512, 70), T + '/leaves_m': (512, 75), T + '/grille': (128, 70), T + '/grille_m': (256, 75), T + '/cloth': (256, 70), T + '/signs': (1024, 62), 'assets/map/skyview': (596, 80),
        T + '/people_a': (384, 75), T + '/people_n': (512, 70), T + '/people_hero_a': (512, 78), T + '/people_hero_n': (768, 74), M + '/vehicles_atlas': (512, 75), M + '/vehicles_livery': (512, 80), M + '/vehicles_dirt': (128, 60)}
for f in sorted(os.listdir(os.path.join(R, T))):
    if f[:2].isdigit() and f.endswith('.webp'): JOBS[T + '/' + f[:-5]] = (128, 72) if f.endswith('_a.webp') else (192, 70)
H, L, B, at = {}, {}, [], 0
for k, (w, q) in JOBS.items():
    p = os.path.join(R, k + '.webp'); i = Image.open(p); h = round(i.height * w / i.width); b = io.BytesIO()
    if i.mode == 'RGBA': a = i.getchannel('A').resize((w, h), Image.BOX); c = i.convert('RGB').resize((w, h), Image.BOX); c.putalpha(a); c.save(b, 'WEBP', quality=q, method=6, exact=True, alpha_quality=85)  # colour and alpha are separate things here
    else: i.convert('RGB').resize((w, h), Image.BOX).save(b, 'WEBP', quality=q, method=6)
    d = b.getvalue(); H[os.path.basename(k)] = [at, len(d), i.width, i.height]; at += len(d); B.append(d); L[k + '.webp'] = hashlib.md5(open(p, 'rb').read()).hexdigest(); print(os.path.basename(k), i.size, (w, h), len(d) // 1024)
j = json.dumps(H, separators=(',', ':')).encode(); open(os.path.join(O, 'tiny.bin'), 'wb').write(struct.pack('<I', len(j)) + j + b''.join(B)); json.dump(L, open(os.path.join(O, 'list.json'), 'w'), indent=0); print('all', (at + len(j)) // 1024, 'KB')
