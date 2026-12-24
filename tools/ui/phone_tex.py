"""Half-size pictures for phones: python tools/ui/phone_tex.py   Writes assets/phone/<name>.webp and list.json (name -> md5 of the source, so that build.mjs --web notices a changed source)."""
import hashlib, json, os; from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); O = os.path.join(R, 'assets', 'phone'); os.makedirs(O, exist_ok=True); T, M = 'assets/textures', 'assets/models'
JOBS = {T + '/facade_a': (.5, 80), T + '/facade_p': (.5, 82), T + '/facade_n': (.5, 82), T + '/facade_m': (.5, 80), T + '/facade_h': (.5, 80), T + '/signs': (.5, 82), T + '/cloth': (.5, 80), T + '/people_a': (.5, 84), T + '/people_n': (.5, 88), T + '/people_hero_a': (.5, 88), T + '/people_hero_n': (.5, 90), M + '/vehicles_atlas': (.5, 86)}
for f in sorted(os.listdir(os.path.join(R, T))):
    if f[:2].isdigit() and f.endswith('.webp'):
        n = f[:-5]; h = Image.open(os.path.join(R, T, f)).height
        if h > 512: JOBS[T + '/' + n] = (512 / h, 84 if n.endswith('_h') else 82)
L = {}
for k, (s, q) in JOBS.items():
    p = os.path.join(R, k + '.webp'); i = Image.open(p); w, h = round(i.width * s), round(i.height * s); b = os.path.basename(k); o = os.path.join(O, b + '.webp')
    if i.mode == 'RGBA':  # colour and alpha are separate things here (alpha is a mask), so they are scaled separately
        a = i.getchannel('A').resize((w, h), Image.LANCZOS); c = i.convert('RGB').resize((w, h), Image.LANCZOS); c.putalpha(a); c.save(o, 'WEBP', quality=q, method=6, exact=True, alpha_quality=90)
    else: i.convert('RGB').resize((w, h), Image.LANCZOS).save(o, 'WEBP', quality=q, method=6)
    L[k + '.webp'] = hashlib.md5(open(p, 'rb').read()).hexdigest(); print(b, i.size, os.path.getsize(p) // 1024, '->', (w, h), os.path.getsize(o) // 1024)
json.dump(L, open(os.path.join(O, 'list.json'), 'w'), indent=0)
