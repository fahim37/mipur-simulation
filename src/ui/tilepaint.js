// Paints one square of the street map onto a 2D canvas. Pure code: runs in the tile worker, or in the page if workers are missing.
// Level L means 2^L pixels per metre; a tile is always T pixels wide, so level 1 is a 256 m square (one map chunk).
export const T = 512, PAD = 2, LMIN = -4, LMAX = 2;
export const COL = { void: '#0d2023', land: '#1b3638', grass: '#2f6b41', pitch: '#3a8050', dirt: '#3b4034', path: '#48675b', water: '#1674a0', bld: '#2a4b4c', bldTall: '#345a59', mark: '#3e5f6b', worship: '#2c6357',
  casing: '#0c1d20', lane: '#5b7772', street: '#829a92', tert: '#bdc3ab', sec: '#e6dcb9', prim: '#f7e8bd', trunk: '#ffd778', fly: '#ff9d3c', flyCase: '#3a1410', metro: '#18b877', metroCase: '#083024', station: '#fff6e0' };
// road class -> drawing group. 0 is the smallest. Kinds: trunk primary secondary tertiary unclassified residential living_street service pedestrian track
const GROUP = [6, 5, 4, 3, 2, 1, 0, 0, 0, 0, 0, 0, 0], FILL = ['lane', 'street', 'street', 'tert', 'sec', 'prim', 'trunk'];
// thinnest a group may get, in CSS pixels, per level -4..2 (0 = not drawn)
const MINW = [[0, 0, 0, .9, 1.4, 2, 3], [0, 0, .75, 1.15, 2, 3, 4], [0, .5, .85, 1.3, 2.2, 3.2, 4.4], [.7, 1, 1.5, 2, 3, 4.2, 6], [1, 1.5, 2, 2.6, 3.6, 5, 7], [1.3, 1.9, 2.5, 3.2, 4.4, 6, 8], [1.6, 2.1, 2.7, 3.4, 4.6, 6.4, 8.5]];

import { Rooms, OLD } from '../map/parts.js'; import { STRIP } from '../world/field_data.js'; import { RUN } from '../world/base_data.js';
/** The arrays the painter needs, in a form that can be posted to a worker. Each one is a copy: a view of the map file would take the whole file along. */
export function tileData(map) {
  const A = map.A, n = map.slots, start = new Uint32Array(n + 1); let c = 0; for (let k = 0; k < n; k++) { start[k] = c; c += map.eBins.get(k)?.length || 0; } start[n] = c;
  const idx = new Uint32Array(c); for (let k = 0; k < n; k++) { const a = map.eBins.get(k); if (a) idx.set(a, start[k]); }
  const a = {}; for (const k of ['gStart', 'gKind', 'gRings', 'gLen', 'gXZ', 'bStart', 'bN', 'bXZ', 'bLv', 'bTy', 'eK', 'eF', 'eW', 'eN', 'eXZ', 'mXZ', 'cK', 'cN', 'cXZ', 'cS']) if (A[k]) a[k] = A[k].slice();
  if (map.skip) for (let b = 0, e = a.bStart[OLD]; b < e; b++) if (map.skip[b]) a.bN[b] = 0; // houses that made room for a landmark
  if (map.rooms) for (const k of ['bStart', 'gStart']) a[k].fill(0, OLD + 1); // parts that are here on the page: the painter gets its own
  return { a, start, idx, CH: map.CH, at: map.at.slice(), cx0: map.cx0, cz0: map.cz0, nx: map.nx, nz: map.nz, bounds: map.h.bounds, st: map.h.stations.map((s) => s.s), ground: map.h.ground, btypes: map.h.btypes, parts: map.h.parts, bO: map.bO, gO: map.gO, rO: map.rO, eO: map.eO };
}

export class Painter {
  constructor(d, k = 1) { Object.assign(this, d); this.k = k; this.seen = new Uint32Array(d.a.eK.length); this.stamp = 0; this.gk = {}; d.ground.forEach((n, i) => { this.gk[n] = i; }); this.bt = {}; d.btypes.forEach((n, i) => { this.bt[n] = i; }); this.A = d.a; this.rooms = d.parts ? new Rooms(this, d.parts) : null; if (d.a.cK) { const n = d.a.cN, o = this.cO = new Uint32Array(n.length + 1); for (let i = 0; i < n.length; i++) o[i + 1] = o[i] + n[i]; } }
  paint(g, L, ix, iz) {
    const s = 2 ** L, W = T / s, x0 = ix * W, z0 = iz * W, m = PAD / s, k = this.k, C = this.CH, a = this.a, b = this.bounds, px = 1 / s;
    g.setTransform(s, 0, 0, s, PAD - x0 * s, PAD - z0 * s); g.fillStyle = COL.void; g.fillRect(x0 - m, z0 - m, W + 2 * m, W + 2 * m); g.fillStyle = COL.land; g.fillRect(b[0], b[1], b[2] - b[0], b[3] - b[1]);
    g.save(); g.beginPath(); g.rect(b[0], b[1], b[2] - b[0], b[3] - b[1]); g.clip(); g.lineJoin = 'round';
    const cx0 = Math.max(this.cx0, Math.floor((x0 - m) / C)), cx1 = Math.min(this.cx0 + this.nx - 1, Math.floor((x0 + W + m) / C)), cz0 = Math.max(this.cz0, Math.floor((z0 - m) / C)), cz1 = Math.min(this.cz0 + this.nz - 1, Math.floor((z0 + W + m) / C));
    const key = (cx, cz) => this.idx2(cx, cz);
    const ground = (name, col) => {
      const want = this.gk[name]; g.beginPath(); let any = false;
      for (let cz = cz0; cz <= cz1; cz++) for (let cx = cx0; cx <= cx1; cx++) { const q = key(cx, cz), ox = cx * C, oz = cz * C; if (q < 0) continue;
        if (L < 0 && a.cS) { for (let i = a.cS[q]; i < a.cS[q + 1]; i++) { if (a.cK[i] !== want) continue; any = true; const o = this.cO[i], n = a.cN[i]; for (let p = 0; p < n; p++) { const x = ox + a.cXZ[(o + p) * 2] / 64, z = oz + a.cXZ[(o + p) * 2 + 1] / 64; p ? g.lineTo(x, z) : g.moveTo(x, z); } g.closePath(); } if (q > OLD) continue; } // joined regions from far: coarse outlines, their parts need not be here
        for (let i = a.gStart[q]; i < a.gStart[q + 1]; i++) { if (a.gKind[i] !== want) continue; any = true;
          for (let r = this.gO[i]; r < this.gO[i + 1]; r++) { const o = this.rO[r], n = a.gLen[r]; for (let p = 0; p < n; p++) { const x = ox + a.gXZ[(o + p) * 2] / 64, z = oz + a.gXZ[(o + p) * 2 + 1] / 64; p ? g.lineTo(x, z) : g.moveTo(x, z); } g.closePath(); } } }
      if (!any) return; g.fillStyle = g.strokeStyle = col; g.lineWidth = 1.3 * px; g.fill(); g.stroke(); // the thin stroke hides the cuts between chunks
    };
    if (L >= -1) ground('dirt', COL.dirt); ground('grass', COL.grass); ground('pitch', COL.pitch); ground('water', COL.water); if (L >= 0) ground('path', COL.path);
    if (L >= 0) this.buildings(g, x0, z0, W, px, L);
    if (L >= -2) for (const { x, z, ux, uz, l, w: wide } of [STRIP, RUN]) { g.lineCap = 'butt'; for (const [w, c, d] of [[Math.max(wide || 25, 3 * px), '#9fb0b3', []], [Math.max(1.2, .7 * px), '#f4f6f4', [12, 10]]]) { g.beginPath(); g.moveTo(x, z); g.lineTo(x + ux * l, z + uz * l); g.strokeStyle = c; g.lineWidth = w; g.setLineDash(d); g.stroke(); } g.setLineDash([]); } // the flying grounds
    // roads
    const buckets = new Map(), fly = [], st = ++this.stamp, mw = MINW[L - LMIN];
    for (let cz = cz0; cz <= cz1; cz++) for (let cx = cx0; cx <= cx1; cx++) { const q = key(cx, cz); if (q < 0) continue; for (let j = this.start[q]; j < this.start[q + 1]; j++) { const e = this.idx[j]; if (this.seen[e] === st) continue; this.seen[e] = st; if (a.eF[e] & 2) { fly.push(e); continue; } const gr = GROUP[a.eK[e]]; if (!mw[gr]) continue; const w = Math.max(a.eW[e] / 10 * s, mw[gr] * k), bk = gr * 512 + Math.round(w * 2); let l = buckets.get(bk); if (!l) buckets.set(bk, l = []); l.push(e); } }
    const keys = [...buckets.keys()].sort((p, q) => p - q), trace = (l) => { g.beginPath(); for (const e of l) { const o = this.eO[e], n = a.eN[e]; g.moveTo(a.eXZ[o * 2], a.eXZ[o * 2 + 1]); for (let p = 1; p < n; p++) g.lineTo(a.eXZ[(o + p) * 2], a.eXZ[(o + p) * 2 + 1]); } };
    g.lineCap = 'round'; const ink = (L >= 0 ? 1.1 : .7) * k;
    if (L >= -2) for (const bk of keys) { const gr = bk >> 9; if (gr < 3 && L < 0) continue; trace(buckets.get(bk)); g.strokeStyle = COL.casing; g.lineWidth = ((bk & 511) / 2 + ink * 2) * px; g.stroke(); }
    for (const bk of keys) { const gr = bk >> 9; trace(buckets.get(bk)); g.strokeStyle = COL[FILL[gr]]; g.globalAlpha = L < -1 && gr < 3 ? .7 : 1; g.lineWidth = (bk & 511) / 2 * px; g.stroke(); } g.globalAlpha = 1;
    this.metro(g, x0, z0, W, L, k, px);
    if (fly.length) { trace(fly); g.lineCap = 'round'; const w = Math.max(9 * s, (L < 0 ? 3 : 5) * k); g.strokeStyle = COL.flyCase; g.lineWidth = (w + (L < 0 ? 1.6 : 3.4) * k) * px; g.stroke(); g.strokeStyle = COL.fly; g.lineWidth = w * px; g.stroke(); if (L >= 0) { g.strokeStyle = '#ffd9a0'; g.lineWidth = Math.max(1, w * .12) * px; g.setLineDash([9 * k * px, 7 * k * px]); g.lineCap = 'butt'; g.stroke(); g.setLineDash([]); } }
    g.restore();
    if (L < 1) { g.strokeStyle = '#2d5256'; g.lineWidth = 2 * px * k; g.strokeRect(b[0], b[1], b[2] - b[0], b[3] - b[1]); }
  }
  buildings(g, x0, z0, W, px, L) {
    const a = this.a, C = this.CH, M = 45, bt = this.bt, c0 = Math.max(this.cx0, Math.floor((x0 - M) / C)), c1 = Math.min(this.cx0 + this.nx - 1, Math.floor((x0 + W + M) / C)), d0 = Math.max(this.cz0, Math.floor((z0 - M) / C)), d1 = Math.min(this.cz0 + this.nz - 1, Math.floor((z0 + W + M) / C));
    const P = [new Path2D(), new Path2D(), new Path2D(), new Path2D()], lo = x0 - M, hi = x0 + W + M, lz = z0 - M, hz = z0 + W + M;
    for (let cz = d0; cz <= d1; cz++) for (let cx = c0; cx <= c1; cx++) { const q = this.idx2(cx, cz), ox = cx * C, oz = cz * C; if (q < 0) continue;
      for (let i = a.bStart[q]; i < a.bStart[q + 1]; i++) { const o = this.bO[i], n = a.bN[i], fx = ox + a.bXZ[o * 2] / 32, fz = oz + a.bXZ[o * 2 + 1] / 32; if (fx < lo || fx > hi || fz < lz || fz > hz) continue;
        const t = a.bTy[i], p = P[t === bt.mosque ? 3 : t === bt.school || t === bt.hospital || t === bt.glass ? 2 : a.bLv[i] > 7 ? 1 : 0]; p.moveTo(fx, fz); for (let j = 1; j < n; j++) p.lineTo(ox + a.bXZ[(o + j) * 2] / 32, oz + a.bXZ[(o + j) * 2 + 1] / 32); p.closePath(); } }
    [COL.bld, COL.bldTall, COL.mark, COL.worship].forEach((c, i) => { g.fillStyle = c; g.fill(P[i]); if (L >= 1) { g.strokeStyle = COL.land; g.lineWidth = .8 * px * this.k; g.stroke(P[i]); } });
  }
  /** Which slot holds a square, -1 = no map there. */
  idx2(cx, cz) { return this.at[(cz - this.cz0) * this.nx + cx - this.cx0] ?? -1; }
  line(s) { const m = this.a.mXZ, n = m.length / 2, i = Math.max(0, Math.min(n - 2, Math.floor(s / 10))), f = s / 10 - i; return [m[i * 2] + (m[i * 2 + 2] - m[i * 2]) * f, m[i * 2 + 1] + (m[i * 2 + 3] - m[i * 2 + 1]) * f]; }
  /** Is there a map at this point? The metro runs on beyond its edge. */
  land(x, z) { const cx = Math.floor(x / 256), cz = Math.floor(z / 256); return cx >= this.cx0 && cx < this.cx0 + this.nx && this.idx2(cx, cz) >= 0; }
  metro(g, x0, z0, W, L, k, px) {
    const m = this.a.mXZ, n = m.length / 2, r = 120; let on = false; g.beginPath(); for (let i = 0; i < n; i++) { const x = m[i * 2], z = m[i * 2 + 1], inn = x > x0 - r && x < x0 + W + r && z > z0 - r && z < z0 + W + r && this.land(x, z); if (inn) { on ? g.lineTo(x, z) : g.moveTo(x, z); } on = inn; }
    const w = (L < -2 ? 1.6 : L < 0 ? 2.2 : L < 1 ? 3 : 4) * k; g.lineCap = 'butt'; g.strokeStyle = COL.metroCase; g.lineWidth = (w + 2 * k) * px; g.stroke(); g.strokeStyle = COL.metro; g.lineWidth = w * px; g.stroke();
    if (L < -1) return;
    for (const s of this.st) { const c = this.line(s); if (c[0] < x0 - 200 || c[0] > x0 + W + 200 || c[1] < z0 - 200 || c[1] > z0 + W + 200) continue; g.beginPath(); for (let d = -88; d <= 88; d += 22) { const p = this.line(s + d); d === -88 ? g.moveTo(p[0], p[1]) : g.lineTo(p[0], p[1]); } const h = Math.max(15, 5.5 * k * px); g.strokeStyle = COL.metroCase; g.lineWidth = h + 2.4 * k * px; g.stroke(); g.strokeStyle = COL.station; g.lineWidth = h; g.stroke(); g.strokeStyle = COL.metro; g.lineWidth = h * .36; g.stroke(); }
  }
}
