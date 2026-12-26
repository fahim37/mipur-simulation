// The small bag of the first job: it hangs from a fist like any other thing, and once he has it, it is strapped to his chest. There it is fixed to the chest bone of the figure, so it goes along with every step, blow, fall and seat;
// the strap runs over his left shoulder, across the back and under the right arm. It lies on the clothes he wears: every point of it moves with the skin below it. While he pulls it over his head it is a loose loop between the bag and his hand.
import * as THREE from 'three'; import { Prop, piece } from './props.js'; import { mat } from '../world/kit.js';
const W = 0.17, H = 0.115, T = 0.052, N = 40, WIDE = 0.019, ROLL = -0.2, UP = 1.165, TAU = Math.PI * 2, TRUNK = new Set([0, 1, 2, 3, 5, 17]), hyp = Math.hypot;
/** From the fist down to its middle, and from the ground up to it when it lies. */
export const HANG = 0.205, LIE = 0.125;
const cloth = () => mat(10, '#33402e', { rough: 1.2, dirt: 0.15 }), dark = () => mat(10, '#1d221b', { rough: 1.1, dirt: 0.1 }), brass = () => mat(14, '#c9a23c', { rough: 0.5, metal: 0.5 });
/** A stuffed cushion: half sizes w, h, d, middle at x y z. */
function cushion(u, x, y, z, w, h, d, n = 14, m = 7) {
  const sp = (c, e) => Math.sign(c) * Math.abs(c) ** e, at = (i, j) => { const a = i / n * TAU, b = (j / m - 0.5) * Math.PI, cb = sp(Math.cos(b), 0.45); return [sp(Math.cos(a), 0.55) * cb * w, sp(Math.sin(a), 0.55) * cb * h, sp(Math.sin(b), 0.8) * d]; }; u.grow((n + 1) * (m + 1), n * m * 6); const o = u.n;
  for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const p = at(i, j), q = [p[0] / w ** 2 * Math.abs(p[0] / w) ** 1.6, p[1] / h ** 2 * Math.abs(p[1] / h) ** 1.6, p[2] / d ** 2 * 0.9], l = hyp(...q) || 1; u.v(x + p[0], y + p[1], z + p[2], q[0] / l, q[1] / l, q[2] / l, p[0] * 2, p[1] * 2); }
  for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = o + j * (n + 1) + i, b = a + n + 1; u.tri(a, a + 1, b + 1); u.tri(a, b + 1, b); }
}
const bagPart = (g) => piece(g, (u) => { u.setMat(cloth()); cushion(u, 0, 0, 0.004, W, H, T); cushion(u, 0.008, -0.026, -0.043, W * 0.7, H * 0.6, 0.026, 12, 5); u.setMat(brass()); u.box(-0.125, 0.064, -0.0535, 0.125, 0.071, -0.043); u.rod([0.118, 0.068, -0.053], [0.122, 0.034, -0.057], 0.0042, 5, 0.006); u.box(-0.085, 0.012, -0.0705, 0.1, 0.0165, -0.057); u.setMat(dark()); for (const e of [-1, 1]) { u.box(e * W - 0.02, -0.03, -0.014, e * W + 0.02, 0.03, 0.014); u.rod([e * 0.052, 0.104, 0], [e * 0.045, 0.186, 0], 0.0085, 6); } u.rod([-0.047, 0.186, 0], [0.047, 0.186, 0], 0.0105, 7); });
/** The strap as a flat band: position and normal are filled in by band(). */
function strapPart(g, closed) { return piece(g, (u) => { u.setMat(dark()); u.grow((N + 1) * 4, N * 18); for (let i = 0; i <= N; i++) for (let k = 0; k < 4; k++) u.v(0, 1 + i * 0.01, 0, 0, 1, 0, k * 0.012, i * 0.03); for (let i = 0; i < N; i++) for (let k = 0; k < 3; k++) { const a = i * 4 + k, b = a + 4; u.tri(a, b + 1, b); u.tri(a, a + 1, b + 1); } void closed; }); }
/** Lays the band along the points P (x y z ...), its upper side towards Q (x y z ...). */
function band(m, P, Q) {
  const g = m.geometry, V = g.attributes.position.array, I = g.attributes.normal.data, M = I.array, put = (o, i, a, b, bx, by, bz, nx, ny, nz, e) => { V[o * 3] = P[i] + bx * a + nx * b; V[o * 3 + 1] = P[i + 1] + by * a + ny * b; V[o * 3 + 2] = P[i + 2] + bz * a + nz * b; let x = nx + bx * e, y = ny + by * e, z = nz + bz * e; const l = 126 / (hyp(x, y, z) || 1); M[o * 4] = x * l; M[o * 4 + 1] = y * l; M[o * 4 + 2] = z * l; };
  for (let j = 0; j <= N; j++) { const i = j * 3, a = Math.max(0, i - 3), c = Math.min(N * 3, i + 3); let tx = P[c] - P[a], ty = P[c + 1] - P[a + 1], tz = P[c + 2] - P[a + 2], l = hyp(tx, ty, tz) || 1; tx /= l; ty /= l; tz /= l; let nx = Q[i], ny = Q[i + 1], nz = Q[i + 2]; const k = nx * tx + ny * ty + nz * tz; nx -= k * tx; ny -= k * ty; nz -= k * tz; l = hyp(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; const bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx; put(j * 4, i, -WIDE, 0, bx, by, bz, nx, ny, nz, -1.4); put(j * 4 + 1, i, -WIDE * 0.8, 0.005, bx, by, bz, nx, ny, nz, -0.25); put(j * 4 + 2, i, WIDE * 0.8, 0.005, bx, by, bz, nx, ny, nz, 0.25); put(j * 4 + 3, i, WIDE, 0, bx, by, bz, nx, ny, nz, 1.4); }
  g.attributes.position.needsUpdate = true; I.needsUpdate = true;
}
/** A loop from one end of the bag round `apex` to the other end, 0.52 m of strap on each side; what is left over hangs or stands out. E: both ends and the way out of the bag there. */
function loop(P, Q, A, B, apex, side, mid) {
  for (let j = 0; j <= N; j++) { const u = j / N, h = u < 0.5, E = h ? A : B, t = h ? u * 2 : 2 - u * 2, d = hyp(apex[0] - E[0], apex[1] - E[1], apex[2] - E[2]), s = Math.sqrt(Math.max(0, 0.52 ** 2 - d * d)) * 0.42, e = h ? -1 : 1, w = 4 * t * (1 - t), r = Math.sin(t * Math.PI / 2); let i = j * 3; const o = e * (0.03 + s * 0.7) * w; P[i] = E[0] + (apex[0] - E[0]) * t + side[0] * o; P[i + 1] = E[1] + (apex[1] - E[1]) * r * 0.5 + (apex[1] - E[1]) * t * 0.5 + side[1] * o - s * 0.35 * w; P[i + 2] = E[2] + (apex[2] - E[2]) * t + side[2] * o; Q[i] = P[i] - mid[0]; Q[i + 1] = P[i + 1] - mid[1]; Q[i + 2] = P[i + 2] - mid[2] || 0.01; }
}
const _m = new THREE.Matrix4(), _n = new THREE.Matrix4(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), _v = new THREE.Vector3(), _w = new THREE.Vector3(), P1 = new Float32Array((N + 1) * 3), Q1 = new Float32Array((N + 1) * 3), P2 = new Float32Array((N + 1) * 3), Q2 = new Float32Array((N + 1) * 3);
export class ChestBag extends Prop {
  constructor(g) {
    const b = bagPart(g), s = strapPart(g); super(g, b, s); this.hang = s; const h = (this.hero = g.player.hero); this.chest = h.socket('chest'); this.body = new THREE.Mesh(b.geometry, b.material); this.body.layers.mask = b.layers.mask; this.body.name = 'prop'; this.body.matrixAutoUpdate = false; this.body.visible = false; this.chest.add(this.body); this.strap = strapPart(g); this.strap.frustumCulled = false; this.strap.visible = false; h.group.add(this.strap); this.local = new THREE.Matrix4(); this.fit = -1;
    loop(P1, Q1, [-W, 0, 0], [W, 0, 0], [0, -0.3, 0.03], [1, 0, 0], [0, -0.1, 0]); band(s, P1, Q1); s.geometry.computeBoundingSphere();
  }
  /** Hangs, lies or flies free: off his chest. */
  at(x, y, z, yaw, pitch, roll) { if (this.body) { this.body.visible = this.strap.visible = false; this.hang.visible = true; } return super.at(x, y, z, yaw, pitch, roll); }
  hide() { super.hide(); if (this.body) this.body.visible = this.strap.visible = false; }
  drop() { super.drop(); this.body.removeFromParent(); this.strap.removeFromParent(); this.strap.geometry.dispose(); }
  get worn() { return this.body.visible; }
  /** Where bag and strap lie on what he wears now: looked up once for each outfit, on the figure as it was modelled. */
  measure() {
    const h = this.hero, G = h.mesh.geometry; if (this.fit === G.id) return; this.fit = G.id; const A = G.attributes, V = A.position.array, J = A.aJ.array, X = A.aW.array, I = G.index.array, main = (v) => { let b = 0; for (let k = 1; k < 4; k++) if (X[v * 4 + k] > X[v * 4 + b]) b = k; return J[v * 4 + b]; }, F = []; let z0 = 0;
    for (let i = 0; i < I.length; i += 3) if (TRUNK.has(main(I[i])) && TRUNK.has(main(I[i + 1])) && TRUNK.has(main(I[i + 2]))) { let y = V[I[i] * 3 + 1]; if (y > 0.95 && y < 1.56) F.push(I[i], I[i + 1], I[i + 2]); }
    for (const v of F) if (Math.abs(V[v * 3]) < W * 0.8 && Math.abs(V[v * 3 + 1] - UP) < H * 0.8) z0 = Math.min(z0, V[v * 3 + 2]); this.local.makeRotationFromEuler(_e.set(-0.04, 0, ROLL, 'YXZ')).setPosition(0.012, UP - 1.2, z0 - T + 0.012 - 0.014); this.body.matrix.copy(this.local);
    // the ring: a tilted plane through the left shoulder and the right side below the arm
    const ax = -0.112, ay = 1.47, bx = 0.17, by = 1.095, cx = (ax + bx) / 2, cy = (ay + by) / 2, l = hyp(ax - cx, ay - cy), ux = (ax - cx) / l, uy = (ay - cy) / l; this.ring = new Float32Array((N + 1) * 3); this.out = new Float32Array((N + 1) * 3); this.skin = new Int32Array(N + 1);
    for (let j = 0; j <= N; j++) { const a = (j % N) / N * TAU, dz = -Math.cos(a), du = Math.sin(a), dx = du * ux, dy = du * uy; let far = 0, hit = -1; for (let i = 0; i < F.length; i += 3) { const p = F[i] * 3, q = F[i + 1] * 3, r = F[i + 2] * 3, e1x = V[q] - V[p], e1y = V[q + 1] - V[p + 1], e1z = V[q + 2] - V[p + 2], e2x = V[r] - V[p], e2y = V[r + 1] - V[p + 1], e2z = V[r + 2] - V[p + 2], hx = dy * e2z - dz * e2y, hy = dz * e2x - dx * e2z, hz = dx * e2y - dy * e2x, d = e1x * hx + e1y * hy + e1z * hz; if (Math.abs(d) < 1e-9) continue; const f = 1 / d, sx = cx - V[p], sy = cy - V[p + 1], sz = 0.01 - V[p + 2], u = f * (sx * hx + sy * hy + sz * hz); if (u < -1e-4 || u > 1.0001) continue; const qx = sy * e1z - sz * e1y, qy = sz * e1x - sx * e1z, qz = sx * e1y - sy * e1x, v = f * (dx * qx + dy * qy + dz * qz); if (v < -1e-4 || u + v > 1.0001) continue; const t = f * (e2x * qx + e2y * qy + e2z * qz); if (t > far) { far = t; hit = u > 0.5 ? F[i + 1] : v > 0.5 ? F[i + 2] : F[i]; } }
      const t = hit < 0 ? 0.15 : far, i = j * 3; this.ring[i] = cx + dx * t; this.ring[i + 1] = cy + dy * t; this.ring[i + 2] = 0.01 + dz * t; this.out[i] = dx; this.out[i + 1] = dy; this.out[i + 2] = dz; this.skin[j] = hit; }
    const R = this.ring.slice(); for (let j = 0; j <= N; j++) { const a = ((j + N - 1) % N) * 3, c = (j % N) * 3, b = ((j + 1) % N) * 3, i = j * 3; let s = 0; for (let k = 0; k < 3; k++) s += (((R[a + k] + R[b + k]) / 2) - R[c + k]) * this.out[i + k]; s = Math.max(0, s) + 0.006; /* taut over hollows, a little above the cloth */ for (let k = 0; k < 3; k++) this.ring[i + k] = R[c + k] + this.out[i + k] * s; } this.J = J; this.X = X;
  }
  /** The strap on his body as he moves now, in the space of the figure. */
  lay(P, Q) { const M = this.hero.pal, R = this.ring, O = this.out; for (let j = 0; j <= N; j++) { const i = j * 3, v = this.skin[j], x = R[i], y = R[i + 1], z = R[i + 2], a = O[i], b = O[i + 1], c = O[i + 2]; if (v < 0) { P[i] = x; P[i + 1] = y; P[i + 2] = z; Q[i] = a; Q[i + 1] = b; Q[i + 2] = c; continue; } P[i] = P[i + 1] = P[i + 2] = Q[i] = Q[i + 1] = Q[i + 2] = 0; for (let k = 0; k < 4; k++) { const w = this.X[v * 4 + k] / 255; if (!w) continue; const m = this.J[v * 4 + k] * 12; for (let r = 0; r < 3; r++) { const q = m + r * 4; P[i + r] += w * (M[q] * x + M[q + 1] * y + M[q + 2] * z + M[q + 3]); Q[i + r] += w * (M[q] * a + M[q + 1] * b + M[q + 2] * c); } } } }
  /** Its place on his chest in the world, as Prop.at wants it. */
  pose(o) { this.measure(); this.chest.updateWorldMatrix(true, false); _m.multiplyMatrices(this.chest.matrixWorld, this.local); _v.setFromMatrixPosition(_m); _e.setFromRotationMatrix(_m, 'YXZ'); o.x = _v.x; o.y = _v.y; o.z = _v.z; o.yaw = _e.y; o.pitch = _e.x; o.roll = _e.z; return o; }
  /** On his chest from now on; call every step. */
  wear() { const c = this.c, o = this.pose(this.po ??= {}); c[0] = o.x; c[1] = o.y; c[2] = o.z; c[3] = o.yaw; c[4] = o.pitch; c[5] = o.roll; for (let i = 0; i < 6; i++) this.b[i] = c[i]; this.o.visible = false; this.body.visible = this.strap.visible = true; this.lay(P1, Q1); band(this.strap, P1, Q1); }
  /** He pulls the strap on or off: the bag is where at() has put it, the loop goes through `apex` (space of the figure), k: 0 loose, 1 on his body. */
  pull(apex, k) {
    this.measure(); const g = this.hero.group; g.updateWorldMatrix(true, false); this.o.updateMatrix(); _n.copy(g.matrixWorld).invert().multiply(this.o.matrix); const p = (x) => { _w.set(x, 0, 0).applyMatrix4(_n); return [_w.x, _w.y, _w.z]; }, a = p(-W), b = p(W), mid = [(a[0] + b[0] + apex[0]) / 3, (a[1] + b[1] + apex[1]) / 3, (a[2] + b[2] + apex[2]) / 3], l = hyp(b[0] - a[0], b[1] - a[1], b[2] - a[2]) || 1; loop(P1, Q1, a, b, apex, [(b[0] - a[0]) / l, (b[1] - a[1]) / l, (b[2] - a[2]) / l], mid); if (k > 0) { this.lay(P2, Q2); for (let i = 0; i < P1.length; i++) { P1[i] += (P2[i] - P1[i]) * k; Q1[i] += (Q2[i] - Q1[i]) * k; } } band(this.strap, P1, Q1); this.hang.visible = false; this.strap.visible = true;
  }
  /** Where the loop hangs when nobody holds it, in the space of the figure. */
  slack(o) { this.o.updateMatrix(); _n.copy(this.hero.group.matrixWorld).invert().multiply(this.o.matrix); _w.set(0, -0.3, 0.03).applyMatrix4(_n); o[0] = _w.x; o[1] = _w.y; o[2] = _w.z; return o; }
}

