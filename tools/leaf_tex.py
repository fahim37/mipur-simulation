"""Fine leaf sprays for the crowns of street trees, painted into cells 0, 8, 10 and 11 of the leaf atlas (4 x 4 cells). One spray stands for 1 to 2 m of crown, so a leaf is only a few pixels.
0 long hanging leaves (mango, debdaru), 8 small round leaves (bokul, krishnachura without flowers), 10 the same but thin and dry, 11 feathery (rain tree). OUT=preview.png for a look."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/textures'); a = Image.open(f'{D}/leaves.webp').convert('RGB'); m = Image.open(f'{D}/leaves_m.webp').convert('L').resize(a.size); C = a.size[0] // 4; K = 4; N = C * K
def leaf(d, dm, x, y, an, L, W, col):
    c, s = np.cos(an), np.sin(an); P = [(x + c * L * t - s * W * w, y + s * L * t + c * W * w) for t, w in ((0, 0), (.3, .5), (.62, .42), (1, 0), (.62, -.42), (.3, -.5))]; d.polygon(P, fill=col); dm.polygon(P, fill=255); d.line([P[0], P[3]], fill=tuple(int(v * 1.18) for v in col), width=2)
def spray(i, seed, twigs, per, L, W, base, dry, hang=0, reach=.44, feather=False):
    r = np.random.default_rng(seed); im = Image.new('RGB', (N, N), tuple(int(v * .5) for v in base)); mk = Image.new('L', (N, N), 0); d, dm = ImageDraw.Draw(im), ImageDraw.Draw(mk); Q = []
    for t in range(twigs): # twigs start near the middle and end at an uneven edge: lumps and gaps, not a disc
        an = t / twigs * 6.283 + r.normal(0, .25); ln = N * reach * r.uniform(.55, 1.0); x, y = N / 2 + r.normal(0, N * .05), N / 2 + r.normal(0, N * .05); n = 9; bend = r.normal(0, .06)
        for k in range(n):
            q = (x + np.cos(an) * ln / n, y + np.sin(an) * ln / n); Q.append((k / n, 0, x, y, q[0], q[1], an)); x, y = q; an += bend + r.normal(0, .10)
    for f, _, x, y, X, Y, an in Q: d.line([(x, y), (X, Y)], fill=(62, 50, 36), width=int(9 - 6 * f)); dm.line([(x, y), (X, Y)], fill=255, width=int(9 - 6 * f))
    order = sorted(range(len(Q) * per), key=lambda j: r.uniform() + Q[j // per][0] * .6)
    for z, j in enumerate(order):
        f, _, x, y, X, Y, an = Q[j // per]; t = r.uniform(); x, y = x + (X - x) * t, y + (Y - y) * t; dep = z / len(order); lit = .52 + .60 * dep + r.normal(0, .07); col = np.array(base) * lit
        if r.uniform() < dry: col = np.array([126, 112, 58]) * (.55 + .5 * dep)
        col = tuple(int(np.clip(v + r.normal(0, 4), 0, 255)) for v in col)
        if feather: # a leaf made of two rows of tiny leaflets
            A = an + r.choice([-1, 1]) * r.uniform(.5, 1.3); n = 9
            for k in range(1, n):
                for s in (-1, 1): leaf(d, dm, x + np.cos(A) * L * k / n, y + np.sin(A) * L * k / n, A + s * 1.05, W * 2.3 * (1 - .4 * k / n), W * .8, col)
        else:
            A = an + r.choice([-1, 1]) * r.uniform(.3, 1.5); A = A * (1 - hang) + (1.5708 + r.normal(0, .3)) * hang if hang else A; leaf(d, dm, x + r.normal(0, L * .35), y + r.normal(0, L * .35), A, L * r.uniform(.75, 1.2), W * r.uniform(.8, 1.15), col)
    e = 4; box = Image.new('L', (N, N), 0); ImageDraw.Draw(box).rectangle([e * K, e * K, N - e * K, N - e * K], fill=255); mk = Image.fromarray(np.minimum(np.asarray(mk), np.asarray(box))); spread = im.copy() # colour runs a little past the edge, so mipmaps do not pull in the background
    for q in (13, 25): b = im.filter(ImageFilter.GaussianBlur(q)); spread = Image.composite(spread, b, mk.filter(ImageFilter.MaxFilter(5)))
    at = (i % 4 * C, i // 4 * C); a.paste(spread.resize((C, C), Image.LANCZOS), at); m.paste(mk.resize((C, C), Image.LANCZOS), at); print(i, 'covers %.2f' % (np.asarray(mk).mean() / 255))
spray(0, 5, 15, 7, 92, 21, (86, 112, 50), .05, hang=.45)
spray(8, 11, 17, 11, 50, 27, (82, 106, 50), .05)
spray(10, 23, 13, 6, 46, 23, (110, 112, 58), .30)
spray(11, 31, 13, 3, 120, 11, (84, 110, 52), .05, feather=True)
a.save(f'{D}/leaves.webp', quality=88, method=6); m.save(f'{D}/leaves_m.webp', quality=90, method=6)
if os.environ.get('OUT'): b = Image.new('RGB', a.size, (170, 185, 195)); b.paste(a, (0, 0), m); b.save(os.environ['OUT'])
