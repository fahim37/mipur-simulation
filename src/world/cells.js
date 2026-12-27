// Collects big static structures into 256 m cells so they can be culled, then turns them into meshes.
import * as THREE from 'three'; import { Ctx, stems } from './kit.js'; import { trim } from './over.js'; import { toGeometry, TileMesh, tileDepth, shed } from './meshes.js'; import { tile } from './grid.js'; import { CAST } from '../render/shadows.js';
export class Cells {
  constructor(size = 256) { this.size = size; this.m = new Map(); }
  /** Trees in their light form, see tree() in kit.js. Set by region.js while it builds for a phone. */
  static light = false;
  /** The list of things that can be knocked over (out.loose), while a worker builds: trees go into it by themselves. */
  static trees = null;
  at(x, z) { const k = Math.floor(x / this.size) + ':' + Math.floor(z / this.size); let c = this.m.get(k); if (!c) { this.m.set(k, c = new Ctx(1024)); c.light = Cells.light; c.trees = Cells.trees; } return c; }
  build(scene, S, far = 1e9, name = 'cell') {
    const raw = (g, leaf) => { const R = g.raw(); leaf ? trim(R, true) : g.kind === 'uber' && trim(R, true, stems(R)); return R; }; /* no branch over a flyover */
    const out = []; for (const c of this.m.values()) for (const [g, m, sh, dep] of [[c.base, S.prop, 1], [c.p, S.prop, 1], [c.s, S.sign, 0], [c.g, S.grille, 0], [c.l, S.leaf, 1, S.leafD], [c.cloth, S.cloth, 0]]) { if (!g || !g.n) continue; const G = raw(g, m === S.leaf); if (scene.isScene) { // in the running game: one tiled mesh per material, like the rest of the city (the structures worker joins its meshes itself)
      const d = tile(G, { size: 32, lod: g.kind === 'uber' }), e = toGeometry(d, g.kind, true); e.setIndex(new THREE.BufferAttribute(d.I, 1)); e.computeBoundingSphere(); const q = new TileMesh(shed(e), m, d); q.name = name; q.matrixAutoUpdate = false; if (sh) { q.layers.enable(CAST); q.userData.depth = dep || tileDepth; } if (d.loose) (out.raw ??= []).push([out.length, d.P, d.I, d.loose]); scene.add(q); out.push(q); continue; }
      const q = new THREE.Mesh(toGeometry(G, g.kind), m); q.name = name; q.matrixAutoUpdate = false; if (g.loose) q.userData.loose = g.loose; if (sh) { q.layers.enable(CAST); if (dep) q.userData.depth = dep; } scene.add(q); out.push(q); } this.m.clear(); return out;
  }
}
/** Sweep a profile [[x, y], ...] (x to the right of travel) along path points {x, z, y, rx, rz}; outward = left of the profile's direction of travel. */
export function sweep(cells, prof, path, set, { closed = false, vscale = 1 } = {}) {
  const n = prof.length, m = closed ? n : n - 1; for (let i = 0; i < path.length - 1; i++) { const a = path[i], b = path[i + 1], C = cells.at((a.x + b.x) / 2, (a.z + b.z) / 2), u = C.u; u.m = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]; set(u, a, i); let uu = 0;
    for (let k = 0; k < m; k++) { const p = prof[k], q = prof[(k + 1) % n], dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1, nx = dy / l, ny = -dx / l, P = (o, r) => [o.x + o.rx * r[0], (o.y || 0) + r[1], o.z + o.rz * r[0]], N = [(a.rx + b.rx) / 2 * nx, ny, (a.rz + b.rz) / 2 * nx], ta = [a.s, uu * vscale], tb = [a.s, (uu + l) * vscale], tc = [b.s, (uu + l) * vscale], td = [b.s, uu * vscale]; u.quad(P(a, p), P(b, p), P(b, q), P(a, q), N, ta, td, tc, tb); uu += l; } }
}
/** Path points every `step` metres with right vectors, from [[x,z]..] or a flat array. */
export function pathOf(P, y = 0, i0 = 0, i1 = P.length / 2) { const o = []; let s = 0; for (let i = i0; i < i1; i++) { const x = P[i * 2], z = P[i * 2 + 1], a = Math.max(i0, i - 1), b = Math.min(i1 - 1, i + 1); let dx = P[b * 2] - P[a * 2], dz = P[b * 2 + 1] - P[a * 2 + 1]; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; if (o.length) s += Math.hypot(x - o[o.length - 1].x, z - o[o.length - 1].z); o.push({ x, z, y, rx: -dz, rz: dx, dx, dz, s }); } return o; }
export function sampleAt(path, s) { let a = 0, b = path.length - 1; while (b - a > 1) { const m = (a + b) >> 1; path[m].s <= s ? a = m : b = m; } const p = path[a], q = path[b], t = Math.min(1, Math.max(0, (s - p.s) / (q.s - p.s || 1))); const dx = p.dx + (q.dx - p.dx) * t, dz = p.dz + (q.dz - p.dz) * t, l = Math.hypot(dx, dz) || 1; return { x: p.x + (q.x - p.x) * t, z: p.z + (q.z - p.z) * t, y: p.y, dx: dx / l, dz: dz / l, rx: -dz / l, rz: dx / l, s, yaw: Math.atan2(-dx, -dz) }; }
