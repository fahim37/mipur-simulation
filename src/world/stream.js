// Keeps the parts of the map round the player: fetches them, hands houses and ground to the page's map and the chunk workers, has decks and landmarks built (region.worker.js), and lets everything go again when it is far. Used by City only; with the whole map in one piece it does not exist.
import FILES from '../map/part_files.js'; import src from './region.worker.js?worker'; import { parseDhk } from '../core/dhk.js'; import { gap, HEAVY } from '../map/parts.js'; import { makeMeshes } from './structs.js';
/** Metres beyond the view: data comes, structures are built, structures go, data goes. On the high level the houses reach 1500 m; the haze leaves less than a tenth of what stands 2000 m away, seen from a helicopter, and 3 percent seen from the road. */
const LOW = { get: 500, build: 340, unbuild: 480, away: 700 }, HIGH = { get: 900, build: 500, unbuild: 700, away: 1100 };
export class Stream {
  static for(city, names) { return FILES && city.map.rooms ? new Stream(city, names) : null; }
  constructor(city, names) { this.city = city; this.map = city.map; this.names = names; this.I = this.map.h.parts; this.near = city.Q.low ? LOW : HIGH; this.P = this.I.list.map((p, id) => ({ id, p, st: 0, bs: 0, d: 1e9, no: 0 })); this.owner = new Map(); for (const q of this.P) for (let k = q.p.s; k < q.p.s + q.p.k; k++) this.owner.set(k, q); this.jobs = []; this.fly = 0; /** region workers: { w, now: { id } while it builds }; the second one only on the high level and only while somebody waits for a jump */ this.W = []; this.world = null; this.lamps = null; this.ms = []; this.idle = 0; }
  /** The page's solid world and its list of lamps, as soon as they exist. */
  join(world, lamps) { this.world = world; this.lamps = lamps; }
  /** x, z: here; ax, az: where the player will soon be. */
  update(x, z, ax, az) {
    const V = this.city.Q.view, t = performance.now(); for (const q of this.P) { const d = q.d = Math.min(gap(this.I, q.p, x, z), gap(this.I, q.p, ax, az)); if (q.bs && d > V + this.near.unbuild) this.unbuild(q); if (q.st && d > V + this.near.away) this.away(q); }
    for (;;) { if (this.fly > 2) break; let n = null; for (const q of this.P) if (!q.st && q.d < V + this.near.get && q.no < t && (!n || q.d < n.d)) n = q; if (!n) break; this.fetch(n); }
    this.build(); const u = this.owner.get(this.map.idx(Math.floor(x / 256), Math.floor(z / 256))); if (u && u.st < 2 && !this.city.hold && t > (this.told || 0)) { this.told = t + 15000; globalThis.G?.toast?.('ম্যাপের এই অংশ নামছে', 'This part of the map is still downloading'); }
  }
  /** Something near is still on its way. What stands more than r beyond the view (haze, and mostly behind houses) comes in the seconds after a jump. */
  lacks(r = 120) { const V = this.city.Q.view; return this.P.some(q => q.d < V + r && (q.st < 2 || q.bs < 2)) || this.jobs.length > 0; }
  async fetch(q) { q.st = 1; const turn = q.turn = {}; this.fly++; try { const b = await FILES[q.id](); if (q.turn === turn) { q.st = 2; q.tries = 0; this.arrive(q, b); } } catch (e) { if (q.turn === turn) { q.st = 0; q.tries = (q.tries || 0) + 1; q.no = performance.now() + Math.min(15000, 1000 * 2 ** q.tries); console.warn('part of the map', q.id, String(e)); } } this.fly--; this.city.stale = true; }
  arrive(q, b) { const t = performance.now(); for (const w of this.city.ws) { const c = b.slice().buffer; w.postMessage({ part: q.id, bytes: c }, [c]); } this.map.rooms.put(q.id, parseDhk(b).A); q.b = b; this.ms.push(performance.now() - t); }
  away(q) { if (q.bs) this.unbuild(q); if (q.st === 2) { for (const w of this.city.ws) w.postMessage({ away: q.id }); this.world?.forget(q.p.s, q.p.k); this.map.rooms.drop(q.id); } q.st = 0; q.turn = q.b = null; }
  // ---- structures: bs 1 being built, 2 built (their keep-clear list is known, the meshes are on their way to the graphics card)
  async build() {
    const most = this.city.hold && !this.city.Q.low ? 2 : 1; if (this.W.reduce((k, o) => k + !!o.now, 0) >= most) return; let s = this.W.find(o => !o.now); if (!s) this.W.push(s = { w: null, now: null }); const V = this.city.Q.view; let n = null; for (const q of this.P) if (q.st === 2 && !q.bs && q.d < V + this.near.build && (!n || q.d < n.d)) n = q; if (!n) return; n.bs = 1; const turn = n.bt = s.now = { id: n.id }; if (most > 1) this.build(); /* the other one may begin too */ let b = n.b; n.b = null; if (!b) try { b = await FILES[n.id](); } catch { if (n.bt === turn) n.bs = 0; s.now = null; return; } // it was built before and went; the next look tries again
    if (n.bt !== turn) { s.now = null; return; } if (!s.w) this.start(s); const c = b.byteLength === b.buffer.byteLength ? b.buffer : b.slice().buffer; /* nobody else holds these bytes */ s.w.postMessage({ id: n.id, bytes: c }, [c]);
  }
  start(s) { const url = this.url ??= URL.createObjectURL(new Blob([src], { type: 'text/javascript' })), w = s.w = new Worker(url), M = this.map, A = {}; w.onmessage = (e) => this.built(e.data, s); w.onerror = (e) => { if (s.now) this.built({ id: s.now.id, err: e.message }, s); }; for (const k in M.A) A[k] = k in HEAVY ? new M.A[k].constructor(0) : k === 'bStart' || k === 'gStart' ? new Uint32Array(M.A[k].length) : M.A[k].slice(); /* roads and names only */ const { A: _, arrays, ...h } = M.h; w.postMessage({ h, A, Q: { ...this.city.Q }, names: this.names }); }
  built(d, s) {
    const q = this.P[d.id], C = this.city, turn = s.now; s.now = null; this.idle = 0; if (d.err) { console.error('part', d.id, d.err); d = { id: d.id, meshes: [], out: { walls: [], circles: [], lamps: [], surfaces: [] }, keep: new Float32Array(0) }; } // the game goes on without its decks
    if (!q || q.bt !== turn) { this.build(); return; } const t = performance.now(), L = q.L = makeMeshes(d.meshes, C.surf, C.Q); q.J = { c: { base: L, dead: false }, L, i: 0, d: null, near: false }; C.up.push(q.J); for (const w of C.ws) w.postMessage({ keep: d.keep, of: q.id }); q.lamps = d.out.lamps; q.stalls = d.out.stalls; const o = d.out; this.jobs.push({ q, g: null, o }); q.bs = 2; C.stale = true; this.ms.push(performance.now() - t); this.built_ms = d.ms; this.build();
  }
  unbuild(q) { q.bt = null; if (q.bs === 2) { this.city.onPart?.(q); /* before anything is deleted */ q.J.c.dead = true; for (const m of q.L) if (m.parent) { this.city.group.remove(m); } for (const m of q.L) m.geometry.dispose(); const i = this.jobs.findIndex(j => j.q === q); if (i >= 0) { const j = this.jobs[i]; this.jobs.splice(i, 1); if (j.g) { let r; do r = j.g.next(); while (!r.done); q.own = r.value; } } if (q.own) this.world.take(q.own); if (q.lit) { const S = new Set(q.lamps), A = this.lamps; let n = 0; for (const l of A) if (!S.has(l)) A[n++] = l; A.length = n; } } q.L = q.J = q.own = q.lamps = null; q.lit = false; q.bs = 0; }
  /** Once a frame: walls and decks into the solid world, a slice at a time. */
  step(ms = 0.8) {
    if (this.jobs.length && this.world) { const t = performance.now(); while (this.jobs.length) { const j = this.jobs[0]; if (!j.g) { j.g = this.world.give(j.o); for (const l of j.q.lamps) this.lamps.push(l); j.q.lit = true; } const r = j.g.next(); if (r.done) { j.q.own = r.value; this.jobs.shift(); } if (performance.now() - t > ms) break; } }
    if (this.W.length && !this.W.some(o => o.now) && ++this.idle > (this.W.length > 1 ? 120 : 600)) this.W.pop().w?.terminate();
  }
  /** May a square's street details be made: do we know what stands round it? */
  clear(cx, cz) { for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const q = this.owner.get(this.map.idx(cx + i, cz + j)); if (q && q.bs < 2) return false; } return true; }
}
