// Decoded map with quick lookups. Works in the page and in the chunk worker. Format written by tools/map/pack_map.py.
import { parseDhk } from '../core/dhk.js'; import { alignMetro } from '../world/lm_align.js'; import { SKIP_BUILDINGS } from '../world/lm_data.js'; import { placeMap } from '../world/sp_data.js';
export class MapData {
  constructor(bytes) {
    const h = parseDhk(bytes), A = h.A; this.h = h; this.A = A; this.CH = h.chunk; this.cx0 = h.cx0; this.cz0 = h.cz0; this.nx = h.nx; this.nz = h.nz; const nb = A.bN.length, ng = A.gKind.length;
    this.bO = new Uint32Array(nb + 1); for (let i = 0; i < nb; i++) this.bO[i + 1] = this.bO[i] + A.bN[i]; // first point of each building
    this.gO = new Uint32Array(ng + 1); for (let i = 0; i < ng; i++) this.gO[i + 1] = this.gO[i] + A.gRings[i]; this.rO = new Uint32Array(A.gLen.length + 1); for (let i = 0; i < A.gLen.length; i++) this.rO[i + 1] = this.rO[i] + A.gLen[i];
    this.aligned = alignMetro(this); this.skip = this.leaveOut(); const ne = A.eA.length; this.eO = new Uint32Array(ne + 1); for (let i = 0; i < ne; i++) this.eO[i + 1] = this.eO[i] + A.eN[i]; this.ne = ne; this.eBins = this.bin(); this.main = new Uint8Array(A.nXZ.length / 2); this.deg = new Uint8Array(A.nXZ.length / 2);
    for (let i = 0; i < ne; i++) { this.deg[A.eA[i]]++; this.deg[A.eB[i]]++; if (A.eF[i] & 16) { this.main[A.eA[i]]++; this.main[A.eB[i]]++; } } placeMap(this);
  }
  /** Buildings the landmarks replace: 1 = leave out. */
  leaveOut() { const A = this.A, skip = new Uint8Array(A.bN.length), C = this.CH; for (const [x, z, r] of SKIP_BUILDINGS) for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const cx = Math.floor(x / C) + i, cz = Math.floor(z / C) + j, k = this.idx(cx, cz); if (k < 0) continue; for (let b = A.bStart[k]; b < A.bStart[k + 1]; b++) { const q = this.ring(b, cx, cz, []); let mx = 0, mz = 0; for (let t = 0; t < q.length; t += 2) { mx += q[t]; mz += q[t + 1]; } mx /= q.length / 2; mz /= q.length / 2; if (Math.hypot(mx - x, mz - z) < r) skip[b] = 1; } } return skip; }
  idx(cx, cz) { const x = cx - this.cx0, z = cz - this.cz0; return x < 0 || z < 0 || x >= this.nx || z >= this.nz ? -1 : z * this.nx + x; }
  bin() { const b = new Map(), P = this.A.eXZ, C = this.CH; for (let e = 0; e < this.ne; e++) { let lx = 1e9, hx = -1e9, lz = 1e9, hz = -1e9; const w = this.A.eW[e] / 20 + 4; for (let i = this.eO[e]; i < this.eO[e + 1]; i++) { const x = P[i * 2], z = P[i * 2 + 1]; if (x < lx) lx = x; if (x > hx) hx = x; if (z < lz) lz = z; if (z > hz) hz = z; } for (let cx = Math.floor((lx - w) / C); cx <= Math.floor((hx + w) / C); cx++) for (let cz = Math.floor((lz - w) / C); cz <= Math.floor((hz + w) / C); cz++) { const k = this.idx(cx, cz); if (k < 0) continue; let a = b.get(k); if (!a) b.set(k, a = []); a.push(e); } } return b; }
  /** Building ring in world metres. */
  ring(b, cx, cz, out = []) { const A = this.A, o = this.bO[b], n = A.bN[b]; out.length = 0; for (let i = 0; i < n; i++) out.push(cx * this.CH + A.bXZ[(o + i) * 2] / 32, cz * this.CH + A.bXZ[(o + i) * 2 + 1] / 32); return out; }
}
