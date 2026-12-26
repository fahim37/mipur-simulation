// What hangs over a point of the ground: flyovers, the metro, footbridges, stairs. One test for all who plant trees or set up poles, so that no branch, pole or cable comes up through a deck or over its rail.
// A worker says once which map it works on (setOver); kit.js, detail.js, cells.js and the tree makers ask from then on. Every part of the map brings its own decks (dV, dI); the old flyover, the metro and the footbridges are always there.
import { SPANS } from './over_data.js'; import { freeAir } from './field_data.js';
/** Metres a crown keeps from the rail and from the underside; metres of parapet that things of the street may not enter either. */
const SIDE = 0.8, BELOW = 0.5, RAIL = 0.45, CELL = 16;
class Roofs {
  constructor() { this.T = []; this.m = new Map(); this.k = NaN; this.l = undefined; }
  /** Triangles of the cell; neighbours in a mesh ask for the same cell again and again. */
  at(x, z) { const k = Math.floor(x / CELL) * 8192 + Math.floor(z / CELL); if (k !== this.k) { this.k = k; this.l = this.m.get(k); } return this.l; }
  /** Triangle (three corners x, y, z) whose underside lies `thick` below. */
  add(a, b, c, thick) {
    if (Math.max(a[1], b[1], c[1]) < 0.02) return; const d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]); if (Math.abs(d) < 1e-5) return; const s = d > 0 ? 1 : -1, E = [[a, b], [b, c], [c, a]].map(([p, q]) => { const x = q[0] - p[0], z = q[2] - p[2], l = Math.hypot(x, z) || 1; return [-z / l * s, x / l * s, (z * p[0] - x * p[2]) / l * s]; });
    const g = (b[2] - c[2]) / d, h = (c[0] - b[0]) / d, i = (c[2] - a[2]) / d, j = (a[0] - c[0]) / d, kx = (a[1] - c[1]) * g + (b[1] - c[1]) * i, kz = (a[1] - c[1]) * h + (b[1] - c[1]) * j; /* y = kx x + kz z + k0 */
    const at = this.T.length; this.T.push(...E.flat(), kx, kz, c[1] - kx * c[0] - kz * c[2], thick, Math.min(a[1], b[1], c[1]), Math.max(a[1], b[1], c[1])); const lo = (n) => Math.floor((Math.min(a[n], b[n], c[n]) - SIDE - 0.3) / CELL), hi = (n) => Math.floor((Math.max(a[n], b[n], c[n]) + SIDE + 0.3) / CELL); for (let u = lo(0); u <= hi(0); u++) for (let v = lo(2); v <= hi(2); v++) { const k = u * 8192 + v; let l = this.m.get(k); if (!l) this.m.set(k, l = []); l.push(at); }
  }
  /** Lowest surface over (x, z) into o.y, height that a plant may reach into o.p. */
  ask(x, z, m, o) { const l = this.at(x, z), T = this.T; if (l) for (const a of l) { if (T[a] * x + T[a + 1] * z + T[a + 2] < -m || T[a + 3] * x + T[a + 4] * z + T[a + 5] < -m || T[a + 6] * x + T[a + 7] * z + T[a + 8] < -m) continue; const y = Math.min(T[a + 14], Math.max(T[a + 13], T[a + 9] * x + T[a + 10] * z + T[a + 11])); if (y < 0.35) continue; if (y < o.y) o.y = y; if (y - T[a + 12] - BELOW < o.p) o.p = y - T[a + 12] - BELOW; } }
  /** The surface nearest to height h, if one is within reach. */
  near(x, z, h, o) { const l = this.at(x, z), T = this.T; if (l) for (const a of l) { if (T[a] * x + T[a + 1] * z + T[a + 2] < -0.02 || T[a + 3] * x + T[a + 4] * z + T[a + 5] < -0.02 || T[a + 6] * x + T[a + 7] * z + T[a + 8] < -0.02) continue; const y = T[a + 9] * x + T[a + 10] * z + T[a + 11]; if (Math.abs(y - h) < Math.abs(o.y - h)) o.y = y; } }
}
const deck = (V, I, thick) => { const R = new Roofs(), p = (i) => [V[i * 3], V[i * 3 + 1], V[i * 3 + 2]]; for (let i = 0; i + 2 < I.length; i += 3) R.add(p(I[i]), p(I[i + 1]), p(I[i + 2]), thick); return R; };
/** The old flyover, metro line and stations, footbridges and stairs. */
function always(M) {
  const A = M.A, R = deck(A.fV || [], A.fI || [], 1.95), quad = (a, b, c, d, t) => { R.add(a, b, c, t); R.add(a, c, d, t); }; const P = A.mXZ || [], halts = M.h.stations || []; let s = 0;
  for (let i = 0; i + 3 < P.length; i += 2) { const x = P[i], z = P[i + 1], dx = P[i + 2] - x, dz = P[i + 3] - z, l = Math.hypot(dx, dz); if (l < 0.01) continue; const band = (w, y, t, a = 0, b = l) => { const nx = -dz / l * w, nz = dx / l * w, q = (u, k) => [x + dx * u / l + nx * k, y, z + dz * u / l + nz * k]; quad(q(a, -1), q(b, -1), q(b, 1), q(a, 1), t); }; band(5.0, 12.95, 2.6); for (const h of halts) { const a = Math.max(0, h.s - 91 - s), b = Math.min(l, h.s + 91 - s); if (b > a) band(11.4, 7.4, 1.9, a, b); } s += l; }
  const N = SPANS.split(' '), q = [0, 0, 0], C = []; for (let i = 0; i < N.length; i += 3) { for (let k = 0; k < 3; k++) q[k] += +N[i + k]; C.push([q[0] / 10, q[1] / 10, q[2] / 10]); if (C.length === 4) { quad(...C, 0.35); C.length = 0; } } return R;
}
let M = null, ox = 0, oz = 0; const O = { y: 0, p: 0 }, kept = new WeakMap(), of = (V, I) => { let r = kept.get(V); if (!r) kept.set(V, r = deck(V, I, 1.75)); return r; };
/** From now on questions are about map m, points counted from (x, z). null = no questions, nothing is trimmed. */
export function setOver(m, x = 0, z = 0) { M = m; ox = x; oz = z; }
/** The decks of a part of the map, for workers that hold several parts; without D they are forgotten. */
export function partOver(m, id, D) { m.decks ??= new Map(); if (D && D.dI.length) m.decks.set(id, [D.dV, D.dI]); else m.decks.delete(id); }
/** What is over a point: { y: lowest surface, p: how high a plant may grow }, both Infinity in the open. The same object every time. */
export function over(x, z, m = SIDE) { O.y = O.p = Infinity; if (!M) return O; x += ox; z += oz; (M._ov ??= always(M)).ask(x, z, m, O); if (M.decks) for (const d of M.decks.values()) of(d[0], d[1]).ask(x, z, m, O); else if (M.A.dI?.length) of(M.A.dV, M.A.dI).ask(x, z, m, O); const f = freeAir(x, z); /* the ends of the flying ground */ if (f < O.y) { O.y = f; O.p = Math.min(O.p, f - 0.3); } return O; }
/** Surface of the raised way at (x, z) near height h, NaN where there is none within 0.6 m. */
export function deckY(x, z, h) { O.y = 1e9; if (!M) return NaN; x += ox; z += oz; (M._ov ??= always(M)).near(x, z, h, O); if (M.decks) for (const d of M.decks.values()) of(d[0], d[1]).near(x, z, h, O); else if (M.A.dI?.length) of(M.A.dV, M.A.dI).near(x, z, h, O); return Math.abs(O.y - h) < 0.6 ? O.y : NaN; }
/** Room for a tree of height h whose crown reaches r metres to the side: [height, share of the width]. Under a deck it stays low, beside one it grows narrow. */
export function room(x, z, h, r) {
  if (!M) return [h, 1]; const p = over(x, z, 1.1).p; if (p < Infinity) return [Math.min(h, Math.max(0.6, p / 1.12)), p < h * 1.12 ? 0.8 : 1]; let d = r; for (let i = 0; i < 12; i++) { const a = i * 0.5236, c = Math.cos(a), s = Math.sin(a); for (let q = 0.8; q < d; q += 0.6) if (over(x + c * q, z + s * q).p < h * 1.1) { d = q; break; } } return d >= r ? [h, 1] : [h, Math.max(0.34, (d - 0.3) / r)];
}
/** Local point of a frame (Geo.m) on the ground, for the builders that work in turned frames. */
export const roomIn = (m, x, z, h, r) => room(m[0] * x + m[6] * z + m[9], m[2] * x + m[8] * z + m[11], h, r);
/** Takes out of raw arrays { P, I } every face with a corner in or above a deck. plant: leaves and stems, they also keep their distance from the underside. only(i): which corners are asked at all. Returns how many triangles went. */
export function trim(R, plant = false, only = null) {
  if (!M || !R?.I?.length) return 0; const P = R.P, I = R.I, n = P.length / 3, bad = new Uint8Array(n); let any = 0; for (let i = 0; i < n; i++) { if (only && !only(i)) continue; const y = P[i * 3 + 1]; if (y < 0.3) continue; const o = over(P[i * 3], P[i * 3 + 2], plant ? SIDE - 0.05 : 0.65); if (y > (plant ? Math.min(o.p + 0.25, o.y - RAIL) : o.y - RAIL)) { bad[i] = 1; any++; } } if (!any) return 0;
  let w = 0; const hit = (t) => bad[I[t]] || bad[I[t + 1]] || bad[I[t + 2]], share = (a, b) => { let k = 0; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) if (I[a + i] === I[b + j]) k++; return k > 1; }; const gone = new Uint8Array(I.length / 3); for (let t = 0; t < gone.length; t++) if (hit(t * 3)) { gone[t] = 1; if (t && share(t * 3, t * 3 - 3)) gone[t - 1] = 1; if (t + 1 < gone.length && share(t * 3, t * 3 + 3)) gone[t + 1] = 1; } /* both halves of a card */
  for (let t = 0; t < gone.length; t++) if (!gone[t]) { I[w++] = I[t * 3]; I[w++] = I[t * 3 + 1]; I[w++] = I[t * 3 + 2]; } const out = I.length - w; R.I = I.slice(0, w); return out / 3;
}
/** Cables as pieces [from, to, ...], one span after the other: a span that meets a deck goes as a whole. */
export function trimWires(W) { if (!M) return W; const o = []; for (let i = 0; i < W.length;) { let j = i + 1; while (j < W.length && W[j][0] === W[j - 1][1]) j++; let bad = false; for (let k = i; k < j && !bad; k++) { const [a, b] = W[k]; for (const t of [0, 0.25, 0.5, 0.75, 1]) { const y = a[1] + (b[1] - a[1]) * t; if (y > over(a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t).y - 0.6) { bad = true; break; } } } if (!bad) for (let k = i; k < j; k++) o.push(W[k]); i = j; } return o; }
