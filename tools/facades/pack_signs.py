"""signs.png + signs.json (from signs.mjs) -> assets/textures.  python tools/facades/pack_signs.py <raw dir> [quality]"""
import sys, os, json
from PIL import Image
src = sys.argv[1]; q = int(sys.argv[2]) if len(sys.argv) > 2 else 80
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'textures')
im = Image.open(os.path.join(src, 'signs.png')).convert('RGB'); p = os.path.join(dst, 'signs.webp'); im.save(p, quality=q, method=6, use_sharp_yuv=True)
R = json.load(open(os.path.join(src, 'signs.json'), encoding='utf8'))
A = [(k, *v['r']) for k, v in R.items()]
for i, a in enumerate(A):   # sanity: inside the sheet, no overlaps
    assert a[1] >= 0 and a[2] >= 0 and a[1] + a[3] <= 4096 and a[2] + a[4] <= 4096, a
    for b in A[i+1:]: assert a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1] or a[2] + a[4] <= b[2] or b[2] + b[4] <= a[2], (a, b)
json.dump(R, open(os.path.join(dst, 'signs.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
c = {}
for v in R.values(): c[v['cat']] = c.get(v['cat'], 0) + 1
print(im.size, f'{os.path.getsize(p)/1048576:.2f} MB', len(R), c)
