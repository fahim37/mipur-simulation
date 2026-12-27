// The map in parts. The first map (Mirpur) and all roads are always there; houses and ground of the joined regions come in parts (cells of 768 m, cut by tools/map/split_map.mjs) and go again when the player is far.
// A part is copied into spare room at the end of the SAME arrays, so whoever reads map.A does not notice: a square that is not there is simply empty. Used by the page, the chunk workers and the street map's worker.
/** Slots up to here are the squares of the first map. */
export const OLD = 806;
/** Arrays that travel with the parts: which counter they follow (houses b, their corners bp, ground pieces g, rings r, ring corners gp) and how many values each has. */
export const HEAVY = { bN: ['b', 1], bLv: ['b', 1], bTy: ['b', 1], bShop: ['b', 1], bXZ: ['bp', 2], bRole: ['bp', 1], gKind: ['g', 1], gRings: ['g', 1], gLen: ['r', 1], gXZ: ['gp', 2] };
/** Lines and pieces the builders of region.js work from: decks, tracks, walls, trees. They are only in the parts. */
export const LINES = ['dV', 'dI', 'dS', 'dSF', 'dP', 'dPK', 'dG', 'dF', 'dBV', 'dBI', 'dIK', 'dSM', 'rXZ', 'rN', 'rR', 'wXZ', 'wN', 'wK', 'wT'];
const N = ['b', 'bp', 'g', 'r', 'gp'];
/** Metres from a point to the cell of a part. */
export const gap = (I, p, x, z) => { const C = I.size, a = p.x * C, b = p.z * C; return Math.hypot(Math.max(a - x, 0, x - a - C), Math.max(b - z, 0, z - b - C)); };
/** Number of the part a point belongs to; where there is none the nearest one. */
/** No part of its own: the place stands on the base map (Mirpur), which is always there. */
export const onBase = (I, x, z) => { const i = Math.floor(x / I.size), j = Math.floor(z / I.size); return !I.list.some(p => p.x === i && p.z === j); };
export function partAt(I, x, z) { const C = I.size, i = Math.floor(x / C), j = Math.floor(z / C); let best = -1, bd = 1e9; for (let k = 0; k < I.list.length; k++) { const p = I.list[k]; if (p.x === i && p.z === j) return k; const d = gap(I, p, x, z); if (d < bd) { bd = d; best = k; } } return best; }
/** Puts parts into the arrays of `T`: { A, bO, gO, rO }, A may hold only some of them, and, where there are any, skip and hand (one byte per house) and part(slot, count, first house, houses), called after a part came. */
export class Rooms {
  constructor(T, info) { this.T = T; this.I = info; this.in = new Map(); this.live = new Uint8Array(T.A.bStart.length).fill(1, 0, OLD); this.free = {}; N.forEach((w, i) => { const from = info.used[i] + 1, k = Object.keys(HEAVY).find(k => HEAVY[k][0] === w && T.A[k]), len = T.A[k].length / HEAVY[k][1]; this.free[w] = [[from, len - from]]; }); }
  has(id) { return this.in.has(id); }
  /** Room for n entries, the first that fits; makes the arrays longer when there is none. */
  take(w, n) { const F = this.free[w]; for (let i = 0; i < F.length; i++) if (F[i][1] >= n) { const at = F[i][0]; F[i][0] += n; if (!(F[i][1] -= n)) F.splice(i, 1); return at; } const A = this.T.A, own = Object.keys(HEAVY).filter(k => HEAVY[k][0] === w && A[k]), old = A[own[0]].length / HEAVY[own[0]][1], len = old + Math.max(n, Math.round(old * 0.1)), longer = (a, l) => { const q = new a.constructor(l); q.set(a); return q; }; for (const k of own) A[k] = longer(A[k], len * HEAVY[k][1]); const T = this.T, o = { b: 'bO', g: 'gO', r: 'rO' }[w]; if (o) T[o] = longer(T[o], len + 1); if (w === 'b') for (const k of ['skip', 'hand']) if (T[k]) T[k] = longer(T[k], len); this.give(w, old, len - old); return this.take(w, n); }
  give(w, at, n) { const F = this.free[w]; let i = 0; while (i < F.length && F[i][0] < at) i++; F.splice(i, 0, [at, n]); if (F[i + 1] && at + n === F[i + 1][0]) { F[i][1] += F[i + 1][1]; F.splice(i + 1, 1); } if (i && F[i - 1][0] + F[i - 1][1] === at) { F[i - 1][1] += F[i][1]; F.splice(i, 1); } }
  /** D: the arrays of p_<id>.dhk. */
  put(id, D) {
    if (this.in.has(id)) return; const T = this.T, p = this.I.list[id], at = {}; N.forEach((w, i) => { at[w] = this.take(w, p.n[i] + 1); }); const A = T.A; for (const k in HEAVY) if (A[k]) A[k].set(D[k], at[HEAVY[k][0]] * HEAVY[k][1]);
    const run = (o, from, n, len, v) => { for (let i = 0; i < n; i++) { o[from + i] = v; v += len[from + i]; } o[from + n] = v; }; run(T.bO, at.b, p.n[0], A.bN, at.bp); run(T.gO, at.g, p.n[2], A.gRings, at.r); run(T.rO, at.r, p.n[3], A.gLen, at.gp);
    if (T.skip) T.skip.fill(0, at.b, at.b + p.n[0]); if (T.hand) T.hand.fill(0, at.b, at.b + p.n[0]); for (let i = 0; i <= p.k; i++) { A.bStart[p.s + i] = at.b + D.sB[i]; A.gStart[p.s + i] = at.g + D.sG[i]; } this.live.fill(1, p.s, p.s + p.k); this.in.set(id, at); T.part?.(p.s, p.k);
  }
  drop(id) { const at = this.in.get(id); if (!at) return; const p = this.I.list[id], A = this.T.A; this.in.delete(id); A.bStart.fill(0, p.s, p.s + p.k + 1); A.gStart.fill(0, p.s, p.s + p.k + 1); this.live.fill(0, p.s, p.s + p.k); N.forEach((w, i) => this.give(w, at[w], p.n[i] + 1)); }
}
