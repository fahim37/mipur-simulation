// Light things on the footpath that a vehicle can go through: tea stalls, carts, tarps, crates, stools. The builders say which these are and where their triangles lie; the game (game/stalls.js) takes those triangles out of the joined mesh and lets them fly.
// Nothing here is drawn or kept twice. A builder's vertices keep their order when a mesh is joined and tiled, so a thing is a range of vertices, and after tile() a handful of runs of indices.
/** Into how many pieces a thing breaks. */
export const PIECES = 5; const WALL_R = 0.3;
/** What a piece rests on: so many of its outermost corners, and after them the direction that points up when it lies on its broad side. Three numbers each: millimetres from its middle, the direction in 1/10000. */
export const FEET = 10, FOOT = (FEET + 1) * 3;
/** From here on, until shut(), everything built in the drawing kit C is one thing that can be knocked over. circles, walls: the lists its solid parts go into. */
export const open = (C, L, circles, walls) => (C.held = true) && ({ C, L, circles, walls, n: new Map(C.all.map(g => [g, g.n])), c0: circles.length, w0: walls ? walls.length : 0 });
export function shut(t) {
  if (!t) return; t.C.held = false; const id = t.L.length, R = []; for (const g of t.C.all) { const a = t.n.get(g) || 0; if (g.n > a) R.push([g, a, g.n]); } if (!R.length) return; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const [g, a, b] of R) { (g.loose ??= []).push([id, a, b]); if (g.kind === 'uber') for (let i = a; i < b; i++) { const x = g.P[i * 3], z = g.P[i * 3 + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; } }
  if (x1 < x0) { x0 = x1 = R[0][0].P[R[0][1] * 3]; z0 = z1 = R[0][0].P[R[0][1] * 3 + 2]; } t.L.push({ c: [t.c0, t.circles.length], w: t.walls ? [t.w0, t.walls.length] : null, x: (x0 + x1) / 2, z: (z0 + z1) / 2, r: Math.max(0.2, Math.min(x1 - x0, z1 - z0) / 2 * 0.8), fence: t.fence || 0 });
}
/** A bay of a fence: like open(), but its walls stay walls until it is hit. hard: masonry with bars on it, wants more speed. */
export const bay = (C, out, hard = 0) => { if (C.held) return null; const t = open(C, (out.loose ??= []), out.circles, out.walls); t.fence = hard ? MASONRY : LIGHT; return t; };
/** Makes f(M, x, z, ...) of the landmark builders such a bay. */
export const fenced = (f, hard = 0) => (M, x, z, ...a) => { if (M.within) return f(M, x, z, ...a); const t = bay(M.cells.at(x, z), M.out, hard); M.within = true; const r = f(M, x, z, ...a); M.within = false; shut(t); return r; };
/** What S.T says of a thing: 0 a stall or a pole, up to 199 a tree of so many decimetres, else a fence. */
export const LIGHT = 200, MASONRY = 201;
/** A tree at the local point x, y, z of the frame of C, h high, built by f: it falls over in one piece. C.trees is the list of things (Ctx, Cells). Its trunk is pushed into `circles` later by whoever plants it: seal() finds it by its place. Nothing on a roof, and nothing inside another thing. */
export function felled(C, x, y, z, h, f) {
  const m = C.u.m, Y = m[1] * x + m[4] * y + m[7] * z + m[10]; if (!C.trees || C.held || h < 1.7 || Y > 1.2 || Y < -0.8) return f(); const n = C.all.map(g => g.n); C.held = true; const r = f(); C.held = false; const id = C.trees.length; let any = false; C.all.forEach((g, i) => { const a = n[i] || 0; if (g.n > a) { (g.loose ??= []).push([id, a, g.n]); any = true; } });
  if (any) C.trees.push({ c: [0, 0], w: null, x: m[0] * x + m[3] * y + m[6] * z + m[9], z: m[2] * x + m[5] * y + m[8] * z + m[11], r: 0.2, tree: Math.min(199, Math.round(h * 10)) }); return r;
}
/** Makes f(M, x, z, ...) of the landmark builders such a thing. One inside another counts once. */
export const loose = (f) => (M, x, z, ...a) => { if (M.within) return f(M, x, z, ...a); M.within = true; const t = open(M.cells.at(x, z), (M.out.loose ??= []), M.out.circles, M.out.walls), r = f(M, x, z, ...a); M.within = false; shut(t); return r; };
/** What the game needs, as a few typed arrays. L: the things; meshes: [key, positions, indices, ranges [id, first, end] in rising order]. Call after tile().
 *  T: what it is (LIGHT); W: number in T, wall ax, az, bx, bz of a fence;
 *  H: x, z, reach of each; D: id, x, z, radius of every round that is hit; C: number in `circles`, id; B: middle of every piece; K: its corners (FEET); runs[key]: id * 8 + piece, first index, how many. */
export function seal(L, circles, meshes, walls = null) {
  const n = L?.length; if (!n) return null; const H = new Float32Array(n * 3), D = [], C = [], B = new Float32Array(n * PIECES * 3), K = new Int16Array(n * PIECES * FOOT), all = new Map(), runs = {}, T = new Uint8Array(n), WL = [];
  if (L.some(q => q.tree)) { const at = new Map(), key = (x, z) => Math.floor(x) * 65536 + Math.floor(z), own = new Set(); for (const q of L) for (let k = 0; k < q.c.length; k += 2) for (let i = q.c[k]; i < q.c[k + 1]; i++) own.add(i); circles.forEach((c, i) => { if (own.has(i)) return; const k = key(c[0], c[1]); (at.get(k) || at.set(k, []).get(k)).push(i); });
    for (const q of L) if (q.tree) { let b = -1, m = 0.12; for (const i of new Set([0, 1, 2, 3].flatMap(k => at.get(key(q.x + (k & 1 ? m : -m), q.z + (k & 2 ? m : -m))) || []))) { const d = Math.hypot(circles[i][0] - q.x, circles[i][1] - q.z); if (d < m) { m = d; b = i; } } if (b >= 0) q.c = [b, b + 1]; } }
  L.forEach((q, id) => { T[id] = q.tree || q.fence || 0; if (q.fence) { let R = 0.3; for (const w of q.wall ? [q.wall] : walls.slice(q.w[0], q.w[1])) { WL.push(id, w[0], w[1], w[2], w[3]); R = Math.max(R, Math.hypot(w[0] - q.x, w[1] - q.z), Math.hypot(w[2] - q.x, w[3] - q.z)); } H[id * 3] = q.x; H[id * 3 + 1] = q.z; H[id * 3 + 2] = R; return; } const own = []; for (let k = 0; k < q.c.length; k += 2) for (let i = q.c[k]; i < q.c[k + 1]; i++) { C.push(i, id); own.push(circles[i]); } if (!own.length) own.push([q.x, q.z, q.r]); let R = 0; for (const c of own) { D.push(id, c[0], c[1], c[2]); R = Math.max(R, Math.hypot(c[0] - q.x, c[1] - q.z) + c[2]); } H[id * 3] = q.x; H[id * 3 + 1] = q.z; H[id * 3 + 2] = R; });
  for (const [key, P, I, A] of meshes) {
    if (!A?.length) continue; const lo = A[0][1], hi = A[A.length - 1][2], out = []; let was = -1, end = -1; for (let t = 0; t < I.length; t += 3) { const v = I[t]; if (v < lo || v >= hi) continue; let a = 0, b = A.length - 1; while (a < b) { const m = (a + b + 1) >> 1; A[m][1] <= v ? a = m : b = m - 1; } const [id, v0, v1] = A[a]; if (v >= v1) continue; const tree = L[id].tree, p = id * 8 + (tree ? 0 : Math.min(PIECES - 1, Math.floor((v - v0) * PIECES / (v1 - v0))));
      if (p === was && t === end) out[out.length - 1] += 3; else out.push(p, t, 3); was = p; end = t + 3; const o = id * PIECES + (p & 7); let Q = all.get(o); if (!Q) all.set(o, Q = []); if (tree && t % 9) continue; /* a third of its triangles tells its size */ for (let k = 0; k < 3; k++) { const i = I[t + k] * 3; Q.push(P[i], P[i + 1], P[i + 2]); } }
    if (out.length) runs[key] = Uint32Array.from(out);
  }
  for (const [o, Q] of all) if (Q.length) feet(Q, B, o * 3, K, o * FOOT, L[o / PIECES | 0].tree);
  return { n, H, T, W: Float64Array.from(WL), D: Float32Array.from(D), C: Uint32Array.from(C), B, K, runs };
}
/** Q: the corners of a piece, three by three its triangles. Finds its middle, on which side it lies flattest (the direction in which it is thinnest: tried are the axes and its largest faces) and the corners it can come to rest on. */
function feet(Q, B, b, K, k, tree) {
  const n = Q.length, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], F = []; for (let i = 0; i < n; i++) { const j = i % 3, w = Q[i]; if (w < lo[j]) lo[j] = w; if (w > hi[j]) hi[j] = w; } for (let j = 0; j < 3; j++) { B[b + j] = (lo[j] + hi[j]) / 2; } const mx = B[b], my = B[b + 1], mz = B[b + 2];
  for (let i = 0; i < n; i += 9) { const ax = Q[i + 3] - Q[i], ay = Q[i + 4] - Q[i + 1], az = Q[i + 5] - Q[i + 2], bx = Q[i + 6] - Q[i], by = Q[i + 7] - Q[i + 1], bz = Q[i + 8] - Q[i + 2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, l = Math.hypot(x, y, z); if (l < 1e-6 || (F.length > 9 && l <= F[F.length - 1][3])) continue; const s = 1 / l; if (F.some(f => Math.abs(f[0] * x + f[1] * y + f[2] * z) * s > 0.995)) continue; F.push([x * s, y * s, z * s, l]); F.sort((p, q) => q[3] - p[3]); if (F.length > 10) F.pop(); }
  const wide = (x, y, z) => { let a = 1e9, c = -1e9; for (let i = 0; i < n; i += 3) { const d = Q[i] * x + Q[i + 1] * y + Q[i + 2] * z; if (d < a) a = d; if (d > c) c = d; } return c - a; }; let N = null, m = 1e9; for (const f of tree ? [[1, 0, 0], [0, 0, 1], [0.7071, 0, 0.7071], [0.7071, 0, -0.7071]] /* never standing up */ : [[0, 1, 0], ...F, [1, 0, 0], [0, 0, 1]]) { const w = wide(f[0], f[1], f[2]); if (w < m - 0.004) { m = w; N = f; } }
  // two directions across it, the first one where it is narrowest
  let ux = N[1], uy = -N[0], uz = 0, l = Math.hypot(ux, uy); if (l < 0.3) { ux = 0; uy = N[2]; uz = -N[1]; l = Math.hypot(uy, uz); } ux /= l; uy /= l; uz /= l; const vx = N[1] * uz - N[2] * uy, vy = N[2] * ux - N[0] * uz, vz = N[0] * uy - N[1] * ux; let ang = 0; m = 1e9; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 12, c = Math.cos(a), s = Math.sin(a), w = wide(ux * c + vx * s, uy * c + vy * s, uz * c + vz * s); if (w < m - 0.004) { m = w; ang = a; } }
  for (let f = 0; f < FEET; f++) { const sd = f & 1 ? 1 : -1, a = ang + Math.PI / 4 + (f >> 1) * Math.PI / 2, c = f > 7 ? 0 : Math.cos(a), s = f > 7 ? 0 : Math.sin(a), x = ux * c + vx * s + N[0] * sd, y = uy * c + vy * s + N[1] * sd, z = uz * c + vz * s + N[2] * sd; let best = -1e9, at = 0; for (let i = 0; i < n; i += 3) { const d = Q[i] * x + Q[i + 1] * y + Q[i + 2] * z; if (d > best) { best = d; at = i; } } K[k++] = (Q[at] - mx) * 1000; K[k++] = (Q[at + 1] - my) * 1000; K[k++] = (Q[at + 2] - mz) * 1000; }
  for (let j = 0; j < 3; j++) K[k++] = N[j] * 10000;
}
/** The same for landmarks and parts of the map: L is the list of meshes in the order in which they go to the page. Low walls of such things become rows of rounds, or they could not be taken away one by one. Call when nothing asks for out.walls any more. */
export function sealOut(out, L) {
  const S = out.loose; delete out.loose; if (!S?.length) return; const gone = new Set(); for (const q of S) { if (q.fence || !q.w || q.w[0] === q.w[1]) continue; const a = out.circles.length; for (let i = q.w[0]; i < q.w[1]; i++) { const w = out.walls[i], l = Math.hypot(w[2] - w[0], w[3] - w[1]), n = Math.max(1, Math.round(l / 0.55)); gone.add(i); for (let k = 0; k <= n; k++) out.circles.push([w[0] + (w[2] - w[0]) * k / n, w[1] + (w[3] - w[1]) * k / n, WALL_R, Math.min(0, w[4] ?? 0), w[5] ?? 3]); } q.c.push(a, out.circles.length); }
  const all = [...out.walls]; if (gone.size) { const W = out.walls.filter((_, i) => !gone.has(i)); out.walls.length = 0; for (const w of W) out.walls.push(w); } out.stalls = seal(S, out.circles, L.map((m, i) => [i, m.geometry.attributes.position?.array, m.geometry.index?.array, m.userData.loose]), all); for (const m of L) delete m.userData.loose;
}
