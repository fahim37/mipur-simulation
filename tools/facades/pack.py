"""Raw baked tiles -> facade_{a,p,n,m,h}.webp + facade.json.  python tools/facades/pack.py <raw dir> [quality offset]"""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter
src, qo = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'textures')
L = json.load(open(os.path.join(src, 'list.json'), encoding='utf8')); n = len(L); rows = (n + 7) // 8
def tile(i, c): return np.fromfile(os.path.join(src, f'{i:02d}_{c}.raw'), np.uint8).reshape(512, 512, 4)[::-1, :, :3]
def sheet(c): 
    a = np.zeros((rows * 512, 4096, 3), np.uint8)
    for i in range(n): a[i // 8 * 512:i // 8 * 512 + 512, i % 8 * 512:i % 8 * 512 + 512] = tile(i, c)
    return a
def crisp(a, amt):   # light unsharp mask, tile by tile and wrapped, so it cannot make a seam
    o = np.empty_like(a)
    for y in range(0, a.shape[0], 512):
        for x in range(0, 4096, 512):
            t = np.pad(a[y:y+512, x:x+512], ((8, 8), (8, 8), (0, 0)), 'wrap'); im = Image.fromarray(t).filter(ImageFilter.UnsharpMask(radius=0.9, percent=amt, threshold=2)); o[y:y+512, x:x+512] = np.asarray(im)[8:-8, 8:-8]
    return o
tot = 0
def save(name, a, q, grey=False):
    global tot
    im = Image.fromarray(a if not grey else a[..., 0]); ref = a
    p = os.path.join(dst, name + '.webp'); im.save(p, quality=min(100, q + qo), method=6, use_sharp_yuv=not grey) if not grey else im.save(p, quality=min(100, q + qo), method=6)
    k = os.path.getsize(p); tot += k; b = np.asarray(Image.open(p).convert('RGB').resize((a.shape[1], a.shape[0]))).astype(int); e = np.sqrt(((b - ref.astype(int)) ** 2).mean((0, 1))); print(f'{name:10s} {im.size} {k/1048576:.2f} MB  rms error per channel {e.round(1)}')
save('facade_a', crisp(sheet('a'), 45), 91)
save('facade_p', np.repeat(sheet('p')[..., :1], 3, 2), 82, grey=True)
save('facade_n', sheet('n'), 92)
save('facade_m', sheet('m'), 90)
save('facade_h', sheet('h'), 88)   # extra: share of the sun's arc that is blocked, r = sun 40 degrees left of straight up, g = 40 degrees right
print(f'total {tot/1048576:.2f} MB')
keep = ('i', 'kind', 'name', 'night', 'notes', 'trade', 'open', 'ground', 'cont', 'dark', 'cropV')
json.dump([{k: t[k] for k in keep if k in t} for t in L], open(os.path.join(dst, 'facade.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
