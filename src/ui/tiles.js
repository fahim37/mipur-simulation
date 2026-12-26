// Store of painted map squares, shared by the minimap and the full map. Painting happens in a worker; missing squares are covered by coarser or finer ones.
import src from './tiles.worker.js?worker'; import { Painter, tileData, T, PAD, LMIN, LMAX } from './tilepaint.js';
import FILES from '../map/part_files.js'; import { parseDhk } from '../core/dhk.js';
export { T, PAD, LMIN, LMAX };
const KEY = (L, ix, iz) => ((L + 8) * 1024 + ix + 512) * 1024 + iz + 512;
export class Tiles {
  constructor(map, { low = false, k = 1 } = {}) {
    this.map = map; this.m = new Map(); this.want = []; this.fly = 0; this.frame = 1; this.cap = 24; this.low = low; this.k = k; this.ms = 0; this.n = 0; this.version = 0; const b = map.h.bounds; this.b = b; this.parts = FILES && map.rooms ? map.h.parts : null; this.have = new Map(); this.come = new Map(); /* parts of the map the painter has (when last used) and those on their way */ let d = tileData(map); /* large: gone as soon as the worker has it */
    try { if (typeof OffscreenCanvas === 'undefined') throw 0; this.w = new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' }))); this.w.onmessage = (e) => this.got(e.data); this.w.onerror = () => { this.w = null; this.fly = 0; this.have.clear(); this.local(tileData(map)); }; this.w.postMessage({ init: d, k }); } catch { this.w = null; this.local(d); } d = null;
  }
  local(d) { this.p = new Painter(d, this.k); }
  got({ key, b, ms }) { this.fly--; this.n++; this.ms += ms; const t = this.m.get(key); if (t) { t.b = b; this.version++; } else b.close?.(); }
  inside(L, ix, iz) { const W = T / 2 ** L, b = this.b; return ix * W < b[2] && (ix + 1) * W > b[0] && iz * W < b[3] && (iz + 1) * W > b[1]; }
  /** The bitmap, or null while it is being painted. ask=false only looks. */
  get(L, ix, iz, ask = true) {
    const key = KEY(L, ix, iz); let t = this.m.get(key); if (t) { t.f = this.frame; return t.b; } if (!ask || !this.inside(L, ix, iz)) return null;
    t = { b: null, f: this.frame, L, ix, iz, key, sent: false }; this.m.set(key, t); this.want.push(t); return null;
  }
  /** Draws a square in world metres; the context transform maps metres to pixels. Returns false if only a stand-in was available. */
  draw(g, L, ix, iz) {
    const s = 2 ** L, W = T / s, b = this.get(L, ix, iz); if (b) { const p = PAD / s; g.drawImage(b, ix * W - p, iz * W - p, W + 2 * p, W + 2 * p); return true; }
    for (let d = 1; d < 6 && L - d >= LMIN; d++) { const px = ix >> d, pz = iz >> d, q = this.get(L - d, px, pz, false); if (!q) continue; const n = T >> d; g.drawImage(q, PAD + (ix - (px << d)) * n, PAD + (iz - (pz << d)) * n, n, n, ix * W, iz * W, W, W); return false; }
    if (L < LMAX) for (let j = 0; j < 4; j++) { const cx = ix * 2 + (j & 1), cz = iz * 2 + (j >> 1), q = this.get(L + 1, cx, cz, false); if (q) g.drawImage(q, PAD, PAD, T, T, cx * W / 2, cz * W / 2, W / 2, W / 2); }
    return false;
  }
  /** Fine squares show houses: the painter must have the parts of the map under them. False while one is on its way. */
  bring(t) {
    const W = T / 2 ** t.L, m = 60, C = this.parts.size, x0 = t.ix * W - m, z0 = t.iz * W - m, x1 = x0 + W + 2 * m, z1 = z0 + W + 2 * m; let all = true; this.parts.list.forEach((p, id) => { if (p.x * C > x1 || p.z * C > z1 || (p.x + 1) * C < x0 || (p.z + 1) * C < z0) return; if (this.have.has(id)) { this.have.set(id, this.frame); return; } all = false; const c = this.come.get(id); if (c > performance.now()) return; this.come.set(id, performance.now() + 20000);
      FILES[id]().then((b) => { this.come.delete(id); if (this.have.has(id)) return; this.have.set(id, this.frame); if (this.w) { const q = b.slice().buffer; this.w.postMessage({ part: id, bytes: q }, [q]); } else this.p.rooms.put(id, parseDhk(b).A); }, () => this.come.set(id, performance.now() + 4000)); });
    if (all && this.have.size > 10) { let o = -1, f = this.frame; for (const [id, q] of this.have) if (q < f) { f = q; o = id; } if (o >= 0) { this.have.delete(o); if (this.w) this.w.postMessage({ away: o }); else this.p.rooms.drop(o); } } return all;
  }
  /** Once per frame: hand work to the painter, newest first, and drop squares nobody used lately. */
  tick() {
    const w = this.want; let wait = null; if (w.length) { for (let i = w.length - 1; i >= 0 && this.fly < 2; i--) { const t = w[i]; w.length = i; if (this.m.get(t.key) !== t) continue; if (t.f < this.frame - 2) { this.m.delete(t.key); continue; } if (this.parts && t.L >= 0 && !this.bring(t)) { (wait ??= []).push(t); continue; } if (this.w) { this.fly++; this.w.postMessage({ key: t.key, L: t.L, ix: t.ix, iz: t.iz }); } else { this.fly++; this.paintHere(t); break; } } if (wait) w.unshift(...wait.reverse()); }
    if (this.m.size > this.cap) { let old = null; for (const t of this.m.values()) if (t.b && t.f < this.frame - 1 && (!old || t.f < old.f)) old = t; if (old) { old.b.close?.(); this.m.delete(old.key); } }
    this.frame++;
  }
  paintHere(t) { const c = document.createElement('canvas'); c.width = c.height = T + PAD * 2; const t0 = performance.now(); this.p.paint(c.getContext('2d', { alpha: false }), t.L, t.ix, t.iz); this.got({ key: t.key, b: c, ms: performance.now() - t0 }); }
  /** Position on the metro line, s metres from its start. */
  metroAt(s) { const m = this.map.A.mXZ, n = m.length / 2, i = Math.max(0, Math.min(n - 2, Math.floor(s / 10))), f = s / 10 - i; return [m[i * 2] + (m[i * 2 + 2] - m[i * 2]) * f, m[i * 2 + 1] + (m[i * 2 + 3] - m[i * 2 + 1]) * f]; }
}
