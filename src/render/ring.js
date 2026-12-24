// Buffers that change every frame (vehicles, people, sparks, glows) exist four times on the graphics card and take turns. Writing into the one the
// card is still reading makes Direct3D wait for the whole previous frame: 5 to 80 ms. The owners keep writing into their own arrays and notice nothing.
import * as THREE from 'three'; const N = 4, dyn = (a) => { const q = a && (a.data || a); return !!q && q.usage === THREE.DynamicDrawUsage && !!(q.isInstancedBufferAttribute || q.isInstancedInterleavedBuffer); }; // skid marks are not instanced: they are written once and stay
export class Rings {
  /** groups: where to look for meshes with changing buffers (direct children only). */
  constructor(...groups) { this.G = groups; this.seen = groups.map(() => [0, null]); this.L = []; this.S = new Map(); this.on = false; }
  /** Four stand-ins for an attribute or an interleaved buffer, all reading the owner's array. */
  source(q) { let s = this.S.get(q); if (!s) { this.S.set(q, s = { q, k: 0, v: q.version, c: [] }); for (let i = 0; i < N; i++) { const a = q.isInterleavedBuffer ? new q.constructor(q.array, q.stride, q.meshPerAttribute) : new q.constructor(q.array, q.itemSize, q.normalized, q.meshPerAttribute); a.setUsage(q.usage); s.c.push(a); } } s.use = 1; return s; }
  like(a, i) { if (!dyn(a)) return a; const s = this.source(a.data || a); return a.data ? new THREE.InterleavedBufferAttribute(s.c[i], a.itemSize, a.offset, a.normalized) : s.c[i]; }
  scan() {
    const old = new Map(this.L.map(e => [e.m, e])); for (const s of this.S.values()) s.use = 0; this.L.length = 0; for (const g of this.G) for (const m of g.children) { if (!m.isMesh || m.isBatchedMesh) continue; const g0 = m.geometry, A = g0.attributes, key = dyn(m.instanceMatrix) ? m.instanceMatrix : null; let any = !!key; if (!any) for (const n in A) if (dyn(A[n])) { any = true; break; } if (!any) continue;
      let e = old.get(m); if (e && e.g0 === g0 && e.im === key) { for (const s of e.src) s.use = 1; this.L.push(e); old.delete(m); continue; } e = { m, g0, im: key, src: new Set(), g: [], M: [] };
      for (let i = 0; i < N; i++) { const g = new g0.constructor(); for (const n in A) g.setAttribute(n, this.like(A[n], i)); g.setIndex(g0.index); g.boundingSphere = g0.boundingSphere; g.boundingBox = g0.boundingBox; g.drawRange = g0.drawRange; g.userData = g0.userData; e.g.push(g); e.M.push(key ? this.like(key, i) : null); } for (const n in A) if (dyn(A[n])) e.src.add(this.S.get(A[n].data || A[n])); if (key) e.src.add(this.S.get(key.data || key)); e.src = [...e.src]; this.L.push(e); }
    for (const e of old.values()) for (const g of e.g) { g.index = null; for (const n in g.attributes) if (!dyn(g.attributes[n])) g.deleteAttribute(n); g.dispose(); } for (const [q, s] of this.S) if (!s.use) this.S.delete(q); // shared parts stay on the card
  }
  /** Before the first draw of a frame. */
  begin() {
    if (this.on) this.end(); let ch = false; for (let i = 0; i < this.G.length; i++) { const c = this.G[i].children, s = this.seen[i], l = c[c.length - 1]; if (s[0] !== c.length || s[1] !== l) { s[0] = c.length; s[1] = l; ch = true; } } if (!ch) for (const e of this.L) if (e.m.geometry !== e.g0 || (e.im && e.m.instanceMatrix !== e.im)) { ch = true; break; } if (ch) this.scan();
    for (const s of this.S.values()) { const q = s.q; if (q.version === s.v) continue; s.v = q.version; s.k = (s.k + 1) % N; const a = s.c[s.k], R = q.updateRanges, T = a.updateRanges; T.length = 0; for (let i = 0; i < R.length; i++) T.push(R[i]); R.length = 0; a.version++; }
    for (const e of this.L) { if (!e.m.visible) continue; const k = e.src[0].k, g = e.g[k]; if (g.isInstancedBufferGeometry) g.instanceCount = e.g0.instanceCount; e.m.geometry = g; if (e.im) e.m.instanceMatrix = e.M[k]; } this.on = true;
  }
  /** After the last draw: everybody gets their own buffers back. */
  end() { for (const e of this.L) { e.m.geometry = e.g0; if (e.im) e.m.instanceMatrix = e.im; } this.on = false; }
}
