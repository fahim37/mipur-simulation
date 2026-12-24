// Skeleton, pose channels, inverse kinematics, gait and every human clip. No three.js in here: plain typed arrays, so it also runs in node.
// Space: metres, y up, the person faces -z, their right hand is +x. Angles in degrees.

const D = Math.PI / 180, { sin, cos, sqrt, abs, min, max, atan2, acos, asin, PI, hypot } = Math;
const clamp = (x, a, b) => x < a ? a : x > b ? b : x, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t;

// ------------------------------------------------------------------ skeleton (the same numbers live in tools/people/skel.py)
const SH = [.172, 1.400, .012], EL = [.362, 1.168, .020], WR = [.518, .966, -.016];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = (a) => { const l = hypot(...a); return a.map(x => x / l); };
export const AD = unit(sub(EL, SH)), HD = unit(sub(WR, EL)); // upper arm and forearm directions in the bind pose
export const PALM = unit(add([-.78, -.60, 0], HD, -dot([-.78, -.60, 0], HD))), RADIAL = cross(HD, PALM); // the way the palm faces, the thumb side
const KNUCK = add(WR, HD, .092), FIN2 = add(add(KNUCK, HD, .036), PALM, .021), THUMB = add(add(add(WR, HD, .028), RADIAL, .026), PALM, .008);
const HB = [['clav', 2, [.028, 1.410, .000]], ['arm', 'clav', SH], ['fore', 'arm', EL], ['twist', 'fore', add(EL, sub(WR, EL), .5)], ['hand', 'twist', WR], ['fing', 'hand', KNUCK], ['fin2', 'fing', FIN2], ['thumb', 'hand', THUMB],
  ['thigh', 0, [.090, .905, .006]], ['shin', 'thigh', [.094, .495, -.006]], ['foot', 'shin', [.096, .086, .024]], ['toe', 'foot', [.100, .026, -.100]]];
/** [name, parent index, x, y, z] */
export const BONES = [['hips', -1, 0, .940, .004], ['spine', 0, 0, 1.040, .010], ['chest', 1, 0, 1.200, .014], ['neck', 2, 0, 1.445, .022], ['head', 3, 0, 1.535, .008]];
for (const [s, n] of [[1, 'R'], [-1, 'L']]) for (const [b, p, h] of HB) BONES.push([b + n, typeof p === 'number' ? p : BONES.findIndex(q => q[0] === p + n), h[0] * s, h[1], h[2]]);
export const NB = BONES.length, BI = Object.fromEntries(BONES.map((b, i) => [b[0], i])), RB = 5, LB = 17; // first bone of the right side and of the left side
const J = new Float64Array(NB * 3); BONES.forEach((b, i) => J.set([b[2], b[3], b[4]], i * 3)); const NECK = [.012, .016]; // the modelled neck is long: the neck and head joints sit this much lower

// ------------------------------------------------------------------ pose channels
// trunk: position x y z, then pitch (forward +), yaw (left +), roll for hips, spine, chest, neck+head
// arm: s swing forward, a away from the body, t turn inward, e elbow, p palm down, w wrist to palm, d wrist to thumb, f finger curl, h thumb curl, l shoulder up, q shoulder forward
// leg: h thigh forward, a outward, r turn out, k knee, f toes up, y foot turn out, o foot roll, t toe up
const CT = ['hx', 'hy', 'hz', 'hp', 'hw', 'hr', 'sp', 'sw', 'sr', 'cp', 'cw', 'cr', 'np', 'nw', 'nr'];
const CA = ['s', 'a', 't', 'e', 'p', 'w', 'd', 'f', 'h', 'l', 'q'], CL = ['h', 'a', 'r', 'k', 'f', 'y', 'o', 't'];
const CH = [...CT, ...CA.map(c => 'aR' + c), ...CA.map(c => 'aL' + c), ...CL.map(c => 'lR' + c), ...CL.map(c => 'lL' + c)];
export const NP = CH.length, F = Object.fromEntries(CH.map((c, i) => [c, i])); export const AR = F.aRs, AL = F.aLs, LR = F.lRh, LL = F.lLh, NA = CA.length, NL = CL.length;
// authoring only: feet on the ground (offset of the ball of the foot from the normal stance: x outward, y lift, z back, w turn out, p pitch, k knee turn) and wrist targets (i weight, x y z, o elbow out)
const CG = ['x', 'y', 'z', 'w', 'p', 'k'], CI = ['i', 'x', 'y', 'z', 'o']; const EX = [...CG.map(c => 'gR' + c), ...CG.map(c => 'gL' + c), ...CI.map(c => 'iR' + c), ...CI.map(c => 'iL' + c)];
const NX = NP + EX.length, FX = { ...F, ...Object.fromEntries(EX.map((c, i) => [c, NP + i])) };
const BASE = new Float64Array(NX); { const d = { a: 7, t: 14, e: 14, p: 8, f: 4 }; for (const k in d) { BASE[F['aR' + k]] = d[k]; BASE[F['aL' + k]] = d[k]; } }
const MIR = ['hx', 'hw', 'hr', 'sw', 'sr', 'cw', 'cr', 'nw', 'nr'].map(k => F[k]);
/** Swap left and right. Authoring vectors keep absolute foot and wrist x, so those change sign. */
export function mirrorP(o, p) {
  const swap = (a, b, n) => { for (let i = 0; i < n; i++) { const x = p[a + i]; o[a + i] = p[b + i]; o[b + i] = x; } }; swap(AR, AL, NA); swap(LR, LL, NL); for (let i = 0; i < 15; i++) o[i] = p[i]; for (const k of MIR) o[k] = -p[k];
  if (p.length === NX) { swap(NP, NP + 6, 6); swap(NP + 12, NP + 17, 5); for (const k of [FX.gRx, FX.gLx, FX.iRx, FX.iLx]) o[k] *= -1; } return o;
}

// ------------------------------------------------------------------ 3x3 helpers on flat arrays (row major)
function rAxis(o, k, x, y, z, deg) { const a = deg * D, c = cos(a), s = sin(a), t = 1 - c; o[k] = t * x * x + c; o[k + 1] = t * x * y - s * z; o[k + 2] = t * x * z + s * y; o[k + 3] = t * x * y + s * z; o[k + 4] = t * y * y + c; o[k + 5] = t * y * z - s * x; o[k + 6] = t * x * z - s * y; o[k + 7] = t * y * z + s * x; o[k + 8] = t * z * z + c; }
const _m = new Float64Array(9), _m2 = new Float64Array(9), _m3 = new Float64Array(9), _t9 = new Float64Array(9);
function mul(o, k, a, i, b, j) { for (let r = 0; r < 3; r++) { const x = a[i + r * 3], y = a[i + r * 3 + 1], z = a[i + r * 3 + 2]; _t9[r * 3] = x * b[j] + y * b[j + 3] + z * b[j + 6]; _t9[r * 3 + 1] = x * b[j + 1] + y * b[j + 4] + z * b[j + 7]; _t9[r * 3 + 2] = x * b[j + 2] + y * b[j + 5] + z * b[j + 8]; } for (let r = 0; r < 9; r++) o[k + r] = _t9[r]; }
function then(o, k, x, y, z, deg) { if (deg) { rAxis(_m, 0, x, y, z, deg); mul(o, k, o, k, _m, 0); } } // o = o * R(axis, deg)
function tmul(o, a, i, b, j) { for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) _t9[r * 3 + c] = a[i + r] * b[j + c] + a[i + 3 + r] * b[j + 3 + c] + a[i + 6 + r] * b[j + 6 + c]; for (let r = 0; r < 9; r++) o[r] = _t9[r]; } // a^T b
function mulT(o, a, b) { for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) _t9[r * 3 + c] = a[r * 3] * b[c * 3] + a[r * 3 + 1] * b[c * 3 + 1] + a[r * 3 + 2] * b[c * 3 + 2]; for (let i = 0; i < 9; i++) o[i] = _t9[i]; } // a b^T
function basis(o, ax, ay, az, bx, by, bz) { let k = ax * bx + ay * by + az * bz; bx -= k * ax; by -= k * ay; bz -= k * az; k = hypot(bx, by, bz); bx /= k; by /= k; bz /= k; o[0] = ax; o[3] = ay; o[6] = az; o[1] = bx; o[4] = by; o[7] = bz; o[2] = ay * bz - az * by; o[5] = az * bx - ax * bz; o[8] = ax * by - ay * bx; } // columns a, b, a x b
function twistOf(m, x, y, z) { const w = 1 + m[0] + m[4] + m[8], qx = m[7] - m[5], qy = m[2] - m[6], qz = m[3] - m[1]; let a = 2 * atan2(qx * x + qy * y + qz * z, w) / D; a -= 360 * Math.round(a / 360); return a; } // how far m turns about an axis
function blendM(m, R, k, w) { for (let i = 0; i < 9; i++) m[i] = R[k + i] + (m[i] - R[k + i]) * w; let l = hypot(m[0], m[3], m[6]) || 1; m[0] /= l; m[3] /= l; m[6] /= l; l = m[0] * m[1] + m[3] * m[4] + m[6] * m[7]; m[1] -= l * m[0]; m[4] -= l * m[3]; m[7] -= l * m[6]; l = hypot(m[1], m[4], m[7]) || 1; m[1] /= l; m[4] /= l; m[7] /= l; m[2] = m[3] * m[7] - m[6] * m[4]; m[5] = m[6] * m[1] - m[0] * m[7]; m[8] = m[0] * m[4] - m[3] * m[1]; }
export const M3 = { rAxis, then, mul, tmul, mulT, basis };

const CURL = cross(HD, PALM), DEV = cross(HD, RADIAL), TH = unit(cross(RADIAL, PALM)), EX_R = unit(cross(AD, [0, 0, -1])), ABIND = atan2(AD[0], -AD[1]) / D;
const legV = (() => { const t = RB + 8, a = [0, 1, 2].map(i => J[(t + 1) * 3 + i] - J[t * 3 + i]), b = [0, 1, 2].map(i => J[(t + 2) * 3 + i] - J[(t + 1) * 3 + i]), an = (u) => atan2(u[2], -u[1]); return { a, b, la: hypot(a[1], a[2]), lb: hypot(b[1], b[2]), rel: (an(b) - an(a)) / D }; })();
export const LEG = legV.la + legV.lb, ANKLE = [0, 1, 2].map(i => J[(RB + 10) * 3 + i]), ARM1 = hypot(...sub(EL, SH)), ARM2 = hypot(...sub(WR, EL));
const upOf = (s, a) => max(0, acos(clamp(cos(s * D) * cos(a * D), -1, 1)) / D - 55) * .26; // the shoulder blade joins in when the arm goes up

/** Turns a pose vector into bone matrices. L: local 3x3 per bone, R: world 3x3 per bone, T: world joint positions. */
export class Rig {
  constructor() { this.L = new Float64Array(NB * 9); this.R = new Float64Array(NB * 9); this.T = new Float64Array(NB * 3); for (let i = 0; i < NB; i++) this.L[i * 9] = this.L[i * 9 + 4] = this.L[i * 9 + 8] = 1; this.root = new Float64Array([1, 0, 0, 0, 1, 0, 0, 0, 1]); this.rt = new Float64Array(3); this.hx = this.hy = this.hz = 0; }
  trunk(P) { const L = this.L, e = (b, p, y, r) => { rAxis(L, b * 9, 0, 1, 0, y); then(L, b * 9, 1, 0, 0, -p); then(L, b * 9, 0, 0, 1, r); }; e(0, P[3], P[4], P[5]); e(1, P[6], P[7], P[8]); e(2, P[9], P[10], P[11]); e(3, P[12] * .42, P[13] * .42, P[14] * .45); e(4, P[12] * .58, P[13] * .58, P[14] * .55); this.hx = P[0]; this.hy = P[1]; this.hz = P[2]; }
  arm(P, s) {
    const L = this.L, o = s ? AL : AR, b = s ? LB : RB, g = s ? -1 : 1, sw = P[o], up = upOf(sw, P[o + 1]), kf = min(1, abs(sw) / 60) * .55, a = b + 1, h = b + 4, pr = -P[o + 4];
    rAxis(L, b * 9, 0, 0, g, P[o + 9] + up); then(L, b * 9, 0, g, 0, P[o + 10]);
    rAxis(L, a * 9, 1, 0, 0, sw - (sw > 0 ? up * kf : 0)); then(L, a * 9, 0, 0, g, P[o + 1] - ABIND - up * (1 - kf)); then(L, a * 9, AD[0], AD[1] * g, AD[2] * g, -P[o + 2]);
    rAxis(L, (b + 2) * 9, EX_R[0], EX_R[1] * g, EX_R[2] * g, P[o + 3]); rAxis(L, (b + 3) * 9, HD[0], HD[1] * g, HD[2] * g, pr * .5);
    rAxis(L, h * 9, HD[0], HD[1] * g, HD[2] * g, pr * .5); then(L, h * 9, CURL[0], CURL[1] * g, CURL[2] * g, P[o + 5]); then(L, h * 9, DEV[0], DEV[1] * g, DEV[2] * g, P[o + 6]);
    rAxis(L, (b + 5) * 9, CURL[0], CURL[1] * g, CURL[2] * g, P[o + 7] * .85); rAxis(L, (b + 6) * 9, CURL[0], CURL[1] * g, CURL[2] * g, P[o + 7] * 1.25); rAxis(L, (b + 7) * 9, TH[0], TH[1] * g, TH[2] * g, P[o + 8]);
  }
  leg(P, s) {
    const L = this.L, o = s ? LL : LR, b = (s ? LB : RB) + 8, g = s ? -1 : 1; rAxis(L, b * 9, 1, 0, 0, P[o]); then(L, b * 9, 0, 0, g, P[o + 1]); then(L, b * 9, 0, -g, 0, P[o + 2]); rAxis(L, (b + 1) * 9, 1, 0, 0, -P[o + 3]);
    rAxis(L, (b + 2) * 9, 0, -g, 0, P[o + 5]); then(L, (b + 2) * 9, 1, 0, 0, P[o + 4]); then(L, (b + 2) * 9, 0, 0, g, P[o + 6]); rAxis(L, (b + 3) * 9, 1, 0, 0, P[o + 7]);
  }
  set(P) { this.trunk(P); this.arm(P, 0); this.arm(P, 1); this.leg(P, 0); this.leg(P, 1); return this; }
  /** World transforms of bones a..b (parents must be up to date). */
  fk(a = 0, b = NB) {
    const { L, R, T, root: q, rt } = this;
    for (let i = a; i < b; i++) {
      if (!i) { mul(R, 0, q, 0, L, 0); const x = J[0] + this.hx, y = J[1] + this.hy, z = J[2] + this.hz; T[0] = q[0] * x + q[1] * y + q[2] * z + rt[0]; T[1] = q[3] * x + q[4] * y + q[5] * z + rt[1]; T[2] = q[6] * x + q[7] * y + q[8] * z + rt[2]; } else { mul(R, i * 9, R, BONES[i][1] * 9, L, i * 9); this.pos(i); }
    } return this;
  }
  /** Joint position of bone i from its parent. */
  pos(i) { const { R, T } = this, p = BONES[i][1], q = p * 9, h = p * 3, k = i * 3, x = J[k] - J[h], y = J[k + 1] - J[h + 1] - (i === 3 ? NECK[0] : i === 4 ? NECK[1] : 0), z = J[k + 2] - J[h + 2]; T[k] = R[q] * x + R[q + 1] * y + R[q + 2] * z + T[h]; T[k + 1] = R[q + 3] * x + R[q + 4] * y + R[q + 5] * z + T[h + 1]; T[k + 2] = R[q + 6] * x + R[q + 7] * y + R[q + 8] * z + T[h + 2]; }
  /** Skinning matrices, 12 floats per bone (three rows of a 3x4 matrix). */
  palette(o, k = 0) { const { R, T } = this; for (let i = 0; i < NB; i++) { const r = i * 9, t = i * 3, x = J[t], y = J[t + 1], z = J[t + 2]; for (let c = 0; c < 3; c++) { const a = R[r + c * 3], b = R[r + c * 3 + 1], d = R[r + c * 3 + 2]; o[k++] = a; o[k++] = b; o[k++] = d; o[k++] = T[t + c] - (a * x + b * y + d * z); } } return o; }
  /** World position of a bind-space point stuck to bone b. */
  point(o, b, x, y, z) { const { R, T } = this, r = b * 9, t = b * 3; x -= J[t]; y -= J[t + 1]; z -= J[t + 2]; o[0] = R[r] * x + R[r + 1] * y + R[r + 2] * z + T[t]; o[1] = R[r + 3] * x + R[r + 4] * y + R[r + 5] * z + T[t + 1]; o[2] = R[r + 6] * x + R[r + 7] * y + R[r + 8] * z + T[t + 2]; return o; }
  /** Leg channels that put the ankle at (ax, ay, az) with foot rotation FR (world 3x3). turn: knee turned out. The hips must be solved. */
  legTo(P, s, ax, ay, az, FR, turn) {
    const { R, T, L } = this, g = s ? -1 : 1, b = (s ? LB : RB) + 8, o = s ? LL : LR, t = b * 3, { la, lb, a, b: v2 } = legV, hx = J[t], hy = J[t + 1] - J[1], hz = J[t + 2] - J[2];
    ax -= R[0] * hx + R[1] * hy + R[2] * hz + T[0]; ay -= R[3] * hx + R[4] * hy + R[5] * hz + T[1]; az -= R[6] * hx + R[7] * hy + R[8] * hz + T[2];
    let dx = R[0] * ax + R[3] * ay + R[6] * az, dy = R[1] * ax + R[4] * ay + R[7] * az, dz = R[2] * ax + R[5] * ay + R[8] * az; const dl = hypot(dx, dy, dz), lim = (la + lb) * .9985; if (dl > lim) { const q = lim / dl; dx *= q; dy *= q; dz *= q; }
    const wx = (a[0] + v2[0]) * g, d2 = max(1e-4, min(dl, lim) ** 2 - wx * wx), k = acos(clamp((d2 - la * la - lb * lb) / (2 * la * lb), -1, 1)) / D - legV.rel;
    const ck = cos(-k * D), sk = sin(-k * D), vy = a[1] + ck * v2[1] - sk * v2[2], vz = a[2] + sk * v2[1] + ck * v2[2], cr = cos(-g * turn * D), sr = sin(-g * turn * D), ux = cr * wx + sr * vz, uz = -sr * wx + cr * vz; // thigh turned about its own axis
    const rr = hypot(ux, vy), A = -acos(clamp(dx / rr, -1, 1)) - atan2(vy, ux), y1 = sin(A) * ux + cos(A) * vy; let h = (atan2(dz, dy) - atan2(uz, y1)) / D; h -= 360 * Math.round(h / 360); let ab = A / D; ab -= 360 * Math.round(ab / 360);
    P[o] = h; P[o + 1] = ab * g; P[o + 2] = turn; P[o + 3] = k; rAxis(L, b * 9, 1, 0, 0, h); then(L, b * 9, 0, 0, 1, ab); then(L, b * 9, 0, -g, 0, turn); mul(R, b * 9, R, 0, L, b * 9); rAxis(L, (b + 1) * 9, 1, 0, 0, -k); mul(R, (b + 1) * 9, R, b * 9, L, (b + 1) * 9);
    tmul(_m2, R, (b + 1) * 9, FR, 0); P[o + 4] = asin(clamp(-_m2[5], -1, 1)) / D; P[o + 5] = -g * atan2(_m2[2], _m2[8]) / D; P[o + 6] = g * atan2(_m2[3], _m2[4]) / D;
  }
  /** Bend an arm so the wrist reaches (x, y, z), elbow towards the pole direction. HR: optional world rotation of the hand. w: how much. Changes matrices only. */
  armTo(s, x, y, z, px, py, pz, HR, w = 1) {
    const { R, T, L } = this, g = s ? -1 : 1, b = s ? LB : RB, a = b + 1, t = a * 3; let dx = x - T[t], dy = y - T[t + 1], dz = z - T[t + 2]; const d = hypot(dx, dy, dz) || 1e-6, dd = clamp(d, .12, (ARM1 + ARM2) * .995); dx /= d; dy /= d; dz /= d;
    const c = clamp((ARM1 * ARM1 + dd * dd - ARM2 * ARM2) / (2 * ARM1 * dd), -1, 1), sn = sqrt(1 - c * c); let k = px * dx + py * dy + pz * dz, ox = px - k * dx, oy = py - k * dy, oz = pz - k * dz; k = hypot(ox, oy, oz) || 1; ox /= k; oy /= k; oz /= k;
    const ux = dx * c + ox * sn, uy = dy * c + oy * sn, uz = dz * c + oz * sn; let fx = dx * dd - ux * ARM1, fy = dy * dd - uy * ARM1, fz = dz * dd - uz * ARM1; k = hypot(fx, fy, fz); fx /= k; fy /= k; fz /= k;
    let nx = uy * fz - uz * fy, ny = uz * fx - ux * fz, nz = ux * fy - uy * fx; k = hypot(nx, ny, nz); if (k < 1e-4) return; nx /= k; ny /= k; nz /= k; // hinge axis
    const put = (i, vx, vy, vz, ax) => { basis(_m, vx, vy, vz, nx, ny, nz); basis(_m2, ax[0] * g, ax[1], ax[2], EX_R[0], EX_R[1] * g, EX_R[2] * g); mulT(_m3, _m, _m2); if (w < 1) blendM(_m3, R, i * 9, w); for (let j = 0; j < 9; j++) R[i * 9 + j] = _m3[j]; }; put(a, ux, uy, uz, AD); this.pos(b + 2); put(b + 2, fx, fy, fz, HD); this.pos(b + 3);
    if (!HR) { this.fk(b + 3, b + 8); return; }
    const h = b + 4, hx = HD[0], hy = HD[1] * g, hz = HD[2] * g; tmul(_m3, R, (b + 2) * 9, HR, 0); rAxis(L, (b + 3) * 9, hx, hy, hz, twistOf(_m3, hx, hy, hz) * .5 * w); mul(R, (b + 3) * 9, R, (b + 2) * 9, L, (b + 3) * 9); this.pos(h); // half of the hand's twist goes to the forearm
    mul(R, h * 9, R, (b + 3) * 9, L, h * 9); for (let i = 0; i < 9; i++) _m3[i] = HR[i]; if (w < 1) blendM(_m3, R, h * 9, w); for (let i = 0; i < 9; i++) R[h * 9 + i] = _m3[i]; this.fk(b + 5, b + 8);
  }
  /** Read arm channels back from the matrices (after armTo without HR), so a baked clip keeps the result. */
  armRead(P, s) {
    const g = s ? -1 : 1, b = s ? LB : RB, o = s ? AL : AR; tmul(_m2, this.R, b * 9, this.R, (b + 1) * 9); const m = _m2, c0 = sqrt(1 - AD[2] * AD[2]);
    const vx = (m[0] * AD[0] * g + m[1] * AD[1] + m[2] * AD[2]) * g, vy = m[3] * AD[0] * g + m[4] * AD[1] + m[5] * AD[2], vz = m[6] * AD[0] * g + m[7] * AD[1] + m[8] * AD[2], th = -acos(clamp(vx / c0, -1, 1)); let s1 = (atan2(vz, vy) - atan2(AD[2], sin(th) * c0)) / D; s1 -= 360 * Math.round(s1 / 360); const a1 = 90 + th / D;
    let sw = s1, ab = a1; for (let i = 0; i < 6; i++) { const up = upOf(sw, ab), kf = min(1, abs(sw) / 60) * .55; sw = s1 + (sw > 0 ? up * kf : 0); ab = a1 + up * (1 - kf); } P[o] = sw; P[o + 1] = ab; // undo the automatic shoulder lift
    rAxis(_m3, 0, 1, 0, 0, s1); then(_m3, 0, 0, 0, g, a1 - ABIND); const q = _m3.slice(); tmul(_m3, q, 0, m, 0); P[o + 2] = -twistOf(_m3, AD[0], AD[1] * g, AD[2] * g); tmul(_m3, this.R, (b + 1) * 9, this.R, (b + 2) * 9); P[o + 3] = twistOf(_m3, EX_R[0], EX_R[1] * g, EX_R[2] * g);
  }
}

// ------------------------------------------------------------------ the foot on the ground
const BALL = [.100, 0, -.100], TIP = .078, HEEL = .172, A0 = [ANKLE[0] - BALL[0], ANKLE[1], ANKLE[2] - BALL[2]]; // ball of the foot, toe length, ball to heel, ankle seen from the ball
const _f = { x: 0, y: 0, z: 0, toe: 0, R: new Float64Array(9) };
/** Ankle and foot rotation for a foot whose ball stands at (x, z) on height y, turned out by w, pitched by p (+ toes up on the heel, - heel up on the ball, then on the toes). */
export function footOn(s, x, y, z, w, p) {
  const g = s ? -1 : 1, R = _f.R; rAxis(R, 0, 0, -g, 0, w); const cw = R[0], sw = R[2]; let fx = A0[0] * g, fy, fz;
  if (p >= 0) { const c = cos(p * D), n = sin(p * D), az = A0[2] - HEEL; fy = A0[1] * c - az * n; fz = HEEL + A0[1] * n + az * c; _f.toe = 0; }
  else { const q = -p, tau = max(0, q - 32) * .92, c = cos(q * D), n = sin(q * D); fy = TIP * sin(tau * D) + A0[1] * c + A0[2] * n; fz = TIP * (cos(tau * D) - 1) - A0[1] * n + A0[2] * c; _f.toe = q - tau; }
  _f.x = x + cw * fx + sw * fz; _f.y = y + fy; _f.z = z - sw * fx + cw * fz; then(R, 0, 1, 0, 0, p); return _f;
}

// ------------------------------------------------------------------ gait: one continuous function from a stroll to a sprint. The planted foot moves back at exactly the ground speed, so it cannot slide.
const GV = [.6, 1.35, 2.2, 3.6, 5.0, 7.0], GT = {
  T: [1.36, 1.06, .86, .71, .62, .515], D: [.67, .61, .50, .345, .29, .235], mid: [-.055, -.035, -.015, .030, .045, .060], w: [.082, .074, .062, .046, .036, .030], out: [9, 8, 6, 4, 3, 2], hs: [13, 21, 13, 3, -3, -7], to: [54, 62, 62, 60, 62, 66], rise: [.62, .56, .48, .42, .38, .30],
  hy: [-.020, -.024, -.044, -.058, -.056, -.052], bob: [.010, .016, .020, .036, .034, .028], hi: [.31, .31, .37, .425, .43, .43], yaw: [4, 6, 7, 8, 9, 11], ty: [3, 6, 8, 10, 12, 14], roll: [2.5, 3.4, 3.2, 3, 3, 3], sway: [.022, .018, .013, .008, .006, .004],
  lean: [1, 2, 4, 7, 9, 13], sp: [2, 2, 3, 4, 5, 6], lift: [.0, .012, .080, .205, .300, .400], arm: [11, 19, 24, 30, 38, 52], ac: [-1, 1, 0, -8, -5, 2], el: [12, 18, 48, 84, 90, 94], es: [3, 8, 12, 12, 12, 16], ab: [6, 6, 9, 13, 13, 11], tn: [5, 5, 10, 16, 16, 12], fin: [4, 4, 12, 26, 20, 4], back: [.30, .34, .38, .42, .46, .5] };
const GP = {}, GK = Object.keys(GT); for (const k of GK) GP[k] = 0;
const seg = (v) => { let i = 0; while (i < GV.length - 2 && v > GV[i + 1]) i++; return i; };
function gaitParams(v) { v = clamp(v, GV[0], GV[GV.length - 1]); const i = seg(v), t = (v - GV[i]) / (GV[i + 1] - GV[i]); for (const k of GK) GP[k] = lerp(GT[k][i], GT[k][i + 1], t); return GP; }
/** Seconds for one stride (two steps) at speed v. */
export const strideTime = (v) => { const c = clamp(v, GV[0], GV[GV.length - 1]), i = seg(c), T = lerp(GT.T[i], GT.T[i + 1], (c - GV[i]) / (GV[i + 1] - GV[i])); return v < GV[0] ? T * (1 + (GV[0] - v) * .5) : T; };
const C1 = (p, o) => cos(2 * PI * (p - o)), herm = (a, b, ma, mb, u) => { const u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * a + (u3 - 2 * u2 + u) * ma + (-2 * u3 + 3 * u2) * b + (u3 - u2) * mb; };
export const STYLE = { arm: 1, roll: 1, twist: 1, width: 1, elbow: 0, stoop: 0, hand: 0 }; const grig = new Rig();
/** Right foot strikes at phase 0, left at 0.5. o: pose vector to fill. S: style, see STYLE. */
export function gait(o, v, p, S = STYLE) {
  const g = gaitParams(v), tw = S.twist ?? 1, T = strideTime(v), k = sm(1.9, 3.2, v), low = 1 - .35 * (1 - sm(.2, .6, v)); p -= Math.floor(p); for (let i = 0; i < NP; i++) o[i] = BASE[i];
  o[F.hx] = g.sway * C1(p, .30); o[F.hy] = g.hy + g.bob * cos(4 * PI * (p - g.hi)) - S.stoop * .0008; o[F.hz] = 0; o[F.hp] = g.lean + S.stoop * .25 + (1 - k) * .8 * cos(4 * PI * (p - .10)); o[F.hw] = g.yaw * tw * C1(p, lerp(.98, .90, k)); o[F.hr] = g.roll * S.roll * C1(p, .16) * low;
  const cy = -(g.yaw + g.ty) * tw * C1(p, lerp(.99, .93, k)); o[F.sp] = g.sp + S.stoop * .5; o[F.sw] = cy * .42; o[F.sr] = -o[F.hr] * .60; o[F.cp] = 1.5 + g.sp * .4 + S.stoop * .55 + k * 1.6 * cos(4 * PI * (p - .05)); o[F.cw] = cy * .58; o[F.cr] = -o[F.hr] * .55 + 1.2 * S.arm * C1(p, .20);
  o[F.np] = -(o[F.hp] + o[F.sp] + o[F.cp]) * .86 + .8 * cos(4 * PI * (p - .12)); o[F.nw] = -(o[F.hw] + o[F.sw] + o[F.cw]) * .92; o[F.nr] = -(o[F.hr] + o[F.sr] + o[F.cr]) * .8; grig.trunk(o); grig.fk(0, 1); const tr = max(v, 0) * g.D * T, z0 = g.mid - tr / 2;
  for (let s = 0; s < 2; s++) {
    let q = p + s * .5, f; q -= Math.floor(q); const sg = s ? -1 : 1, bx = sg * (g.w * S.width) + o[F.hx] * .35, hsP = g.hs, toP = -g.to, turn = g.out * .75, tk = (s ? LL : LR) + 7;
    if (q < g.D) { // on the ground
      const u = q / g.D, pit = hsP * (1 - sm(0, hsP > 0 ? .16 : .22, u)); f = footOn(s, bx, 0, z0 + tr * u, g.out, u > g.rise ? toP * ((u - g.rise) / (1 - g.rise)) ** 1.55 : pit); o[tk] = f.toe; grig.legTo(o, s, f.x, f.y, f.z, f.R, turn);
    } else { // in the air: leaves with the toe-off attitude, arrives with the strike attitude
      const u = (q - g.D) / (1 - g.D), Ts = (1 - g.D) * T; f = footOn(s, bx, 0, z0 + tr, g.out, toP); const ax = f.x, ay = f.y, az = f.z, tt = f.toe; f = footOn(s, bx, 0, z0, g.out, hsP); const m = v * Ts * g.back;
      const lift = g.lift * sin(PI * u ** .72) ** 1.6 + .018 * sin(PI * u) * (1 - k), y = herm(ay, f.y, lerp(.05, .55, k) * (1 + g.lift) * .5, -lerp(.10, .35, k) * .5, u) + lift, z = herm(az, f.z, m, m * lerp(.35, .85, k), u), pit = toP * (1 - sm(0, lerp(.52, .80, k), u)) + (hsP + 6 * (1 - k)) * sm(.45, .92, u) - 6 * (1 - k) * sm(.9, 1, u), x = lerp(ax, f.x, u * u * (3 - 2 * u)) + sg * .014 * sin(PI * u);
      rAxis(_f.R, 0, 0, -sg, 0, g.out); then(_f.R, 0, 1, 0, 0, pit); o[tk] = tt * (1 - sm(0, .22, u)); grig.legTo(o, s, x, y, z, _f.R, turn);
    }
    // the arm swings against the leg of its own side; forearm, wrist and fingers trail behind it
    const a = s ? AL : AR, c = C1(q, .52), c2 = C1(q, .57), c3 = C1(q, .62); o[a] = g.ac + g.arm * S.arm * c - (1 - k) * 2; o[a + 1] = g.ab + (1 - c) * .6 * (1 - k) + k * 2 * c; o[a + 2] = g.tn + (1 - k) * 4 * c + k * 14 * c; o[a + 3] = max(4, g.el + S.elbow + g.es * S.arm * c2); o[a + 4] = lerp(14, 4, k) + S.hand; o[a + 5] = lerp(4, 8, k) - lerp(5, 8, k) * c3; o[a + 6] = 4 * k; o[a + 7] = g.fin - 3 * c3; o[a + 8] = g.fin * .4; o[a + 9] = k * 3 + S.stoop * .1; o[a + 10] = lerp(2.5, 7, k) * c * S.arm + S.stoop * .25;
  } return o;
}

// ------------------------------------------------------------------ keyed clips
const LAG = new Float64Array(NX); for (const a of ['aR', 'aL']) { LAG[F[a + 'e']] = .022; for (const k of ['p', 'w', 'd']) LAG[F[a + k]] = .040; LAG[F[a + 'f']] = LAG[F[a + 'h']] = .05; } LAG[F.nw] = LAG[F.np] = .015;
/** keys: [time, {channel: value}]. A channel only has the keys that mention it; between them runs a monotone cubic, so holds hold and nothing overshoots. */
function track(keys, dur, loop, base) {
  const tr = [], names = new Set(); for (const [, k] of keys) for (const n in k) names.add(n);
  for (const n of names) {
    const i = FX[n]; if (i === undefined) throw new Error('unknown channel ' + n); let T = [], V = []; for (const [t, k] of keys) if (n in k) { T.push(t); V.push(k[n]); }
    if (loop) { const t0 = T, v0 = V; T = []; V = []; for (let c = -2; c <= 2; c++) t0.forEach((t, j) => { T.push(t + c * dur); V.push(v0[j]); }); } else if (T[0] > 0) { T.unshift(0); V.unshift(base[i]); }
    const N = T.length, M = new Array(N).fill(0); for (let j = 1; j < N - 1; j++) { const h0 = T[j] - T[j - 1], h1 = T[j + 1] - T[j], d0 = (V[j] - V[j - 1]) / h0, d1 = (V[j + 1] - V[j]) / h1; if (d0 * d1 > 0) { const w1 = 2 * h1 + h0, w2 = h1 + 2 * h0; M[j] = (w1 + w2) / (w1 / d0 + w2 / d1); } } tr.push({ i, T, V, M, N });
  }
  return (o, t) => { for (const { i, T, V, M, N } of tr) { const q = loop ? t - LAG[i] : max(0, t - LAG[i] * min(1, (dur - t) / .1)); let j = 0; while (j < N - 1 && q >= T[j + 1]) j++; if (j >= N - 1 || q <= T[j]) { o[i] = V[j]; continue; } const h = T[j + 1] - T[j]; o[i] = herm(V[j], V[j + 1], M[j] * h, M[j + 1] * h, (q - T[j]) / h); } };
}
const S1 = (t, T, o = 0) => sin(2 * PI * (t / T + o)); // T must divide the clip length so that loops close
const both = (o) => { const r = {}; for (const k in o) if (k.length === 3 && k[1] === 'B') { r[k[0] + 'R' + k[2]] = o[k]; r[k[0] + 'L' + k[2]] = o[k]; } else r[k] = o[k]; return r; }; // aBs = both arms, gBy = both feet, lBk = both legs
/** Where the baked seat clips expect things, measured from the seat surface under the pelvis. car: seat height above the road, door: sideways distance to the door. */
export const SEATS = { hip: .098, floor: -.30, stool: .34, car: .52, door: .82, wheel: { x: 0, y: .38, z: -.50, r: .185, tilt: 26 }, bar: { x: .33, y: .23, z: -.54 }, peg: { x: .17, y: -.47, z: -.14 }, crank: { x: .10, y: -.60, z: -.40, r: .165 } };
const sitHip = SEATS.hip - .905, CLIPS = [];
/** o: { loop, speed, legs: 'fk' | 'ik' | 'done', ground: rest the lowest body point on y = 0, abs: foot x and z are absolute, base, post(o, t), ev: { name: time }, end: root offset of the last frame } */
function clip(name, dur, keys, o = {}) { const base = BASE.slice(), b = both(o.base || {}); for (const k in b) { if (FX[k] === undefined) throw new Error(name + ': ' + k); base[FX[k]] = b[k]; } CLIPS.push({ legs: 'ik', speed: 0, ...o, name, dur, loop: !!o.loop, base, at: keys ? track(keys.map(([t, k]) => [t, both(k)]), dur, !!o.loop, base) : null }); }

const breathe = (o, t, dur, n, a = 1) => { const b = S1(t, dur / n); o[F.cp] -= .9 * a * b; o[F.sp] -= .5 * a * b; o[F.np] += 1.1 * a * b; o[F.aRl] += 1.0 * a * b; o[F.aLl] += 1.0 * a * b; o[F.hy] += .0015 * a * b; };
const STAND = { gBw: 7, sp: 2, cp: 2, np: -3, hy: -.006 };

// standing about
clip('idle', 6, [[0, { hx: .026, hr: 2.6, sr: -2.4, cr: -1.2, hw: -3, cw: 2, nw: 2, gLx: .03, gLz: -.03, gLk: 14, gRk: 5, aRs: -1, aLs: 3, aRe: 14, aLe: 20, nr: 1 }], [1.9, { nw: 7, np: -2 }], [2.5, { hx: .030, hr: 3.0 }], [3.2, { hx: -.024, hr: -2.4, sr: 2.2, cr: 1.2, hw: 3, cw: -2, nw: -6, gLk: 6, gRk: 12, aRs: 3, aLs: 0, aRe: 19, aLe: 14, nr: -1 }], [5.0, { nw: -9, hx: -.027, np: -4 }]], { loop: 1, base: STAND, post: (o, t) => breathe(o, t, 6, 2) });
clip('idle2', 7, [[0, { hx: -.030, hr: -3.4, sr: 3, cr: 1.5, hw: 4, gRx: .02, gRz: -.05, gRk: 16, aLs: -8, aLa: 40, aLt: 62, aLe: 88, aLp: -10, aLw: 42, aLf: 16, aRs: 2, aRe: 16, nw: -4 }], [1.2, { nw: 24, cw: 5, np: -3 }], [2.6, { nw: 26, np: -5 }], [3.4, { nw: -18, cw: -5, hx: -.024 }], [4.3, { aRs: 2, aRa: 8, aRe: 16, aRf: 4, aRt: 14 }], [4.9, { aRs: 62, aRa: 16, aRe: 128, aRt: 44, aRf: 20, np: 3, nw: -10 }], [5.5, { aRs: 66, aRa: 18, aRe: 134, aRt: 42 }], [6.2, { aRs: 6, aRa: 8, aRe: 20, aRt: 16, np: -3, nw: -5 }]], { loop: 1, base: STAND, post: (o, t) => breathe(o, t, 7, 2) });
clip('talk', 5, [[0, { hx: .020, hr: 2, sr: -2, gLk: 12, gLz: -.04, aRs: 18, aRa: 10, aRt: 34, aRe: 78, aRp: -50, aRw: -6, aRf: 0, aLs: 4, aLe: 24, nw: 4, np: 0 }], [.5, { aRs: 30, aRe: 66, aRp: -70, aRw: -20, np: 5, cw: -3 }], [.9, { aRs: 22, aRe: 86, aRp: -40, np: -2 }], [1.35, { aRs: 36, aRe: 62, aRp: -74, aRw: -22, nw: -4, np: 4 }], [1.9, { aRs: 20, aRe: 82, aRa: 11, np: -4, cw: 2 }], [2.4, { hx: .004, hr: .5, aLs: 20, aLe: 74, aLp: -40, aLt: 30, nw: 7 }], [2.8, { aRs: 28, aRa: 22, aRe: 80, aRp: -80, aRw: -16, aLs: 28, aLa: 22, aLe: 78, aLp: -80, aLw: -16, aRl: 7, aLl: 7, np: 6 }], [3.3, { aRs: 24, aRa: 20, aRe: 84, aLs: 24, aLa: 20, aLe: 82, aRl: 6, aLl: 6, np: 2, nr: 4 }], [3.9, { aLs: 6, aLa: 8, aLe: 28, aLp: 4, aLt: 14, aLw: 0, aLl: 0, aRl: 0, aRa: 10, aRs: 14, aRe: 80, aRp: -40, nr: 0, np: -3, nw: 2 }], [4.5, { hx: .020, hr: 2, aRs: 26, aRe: 70, aRp: -62, np: 4 }]], { loop: 1, base: STAND, post: (o, t) => breathe(o, t, 5, 2, .7) });
clip('phone', 5, [[0, { hx: -.022, hr: -2.4, sr: 2, gRk: 12, gRz: -.03, nw: -6, np: 3, nr: 6, cw: -2 }], [1.7, { nw: 8, np: 5, hx: -.018 }], [2.6, { hx: .016, hr: 1.6, sr: -1.4, cw: 3 }], [3.6, { nw: 14, np: 0, nr: 8 }], [4.4, { nw: -2, hx: -.012, hr: -1 }]], { loop: 1, base: { ...STAND, iRi: 1, iRx: .150, iRy: 1.470, iRz: -.130, iRo: .05, aRp: 6, aRw: 8, aRd: 4, aRf: 24, aRh: 16, aLs: 14, aLa: 10, aLt: 52, aLe: 62, aLp: 20 }, post: (o, t) => { breathe(o, t, 5, 2, .7); o[F.aLs] += 5 * S1(t, 5 / 2, .2); o[F.aLe] += 8 * S1(t, 5 / 3); } });
clip('handsup', 2.4, null, { loop: 1, base: { ...STAND, hy: -.02, aBs: 118, aBa: 34, aBt: -30, aBe: 62, aBp: 30, aBw: -14, aBf: -12, aBl: 8, np: 1, hp: -2, gBk: 4 }, post: (o, t) => { breathe(o, t, 2.4, 2, 1.8); o[F.aRe] += 2.5 * S1(t, 2.4 / 4); o[F.aLe] += 2.5 * S1(t, 2.4 / 3, .3); o[F.hx] += .008 * S1(t, 2.4); o[F.nw] += 5 * S1(t, 2.4, .2); } });
clip('cheer', 1.4, [[0, { hy: -.075, hp: 6, aBs: 118, aBa: 28, aBt: -4, aBe: 92, np: -2, cp: 4 }], [.26, { hy: .015, hp: -2, aBs: 166, aBa: 24, aBt: -16, aBe: 24, np: -14, cp: -5 }], [.44, { hy: .010, aBe: 18 }], [.70, { hy: -.065, hp: 5, aBs: 126, aBa: 27, aBe: 84, np: -4, cp: 3 }], [.96, { hy: .015, hp: -2, aBs: 168, aBa: 24, aBt: -16, aBe: 22, np: -14, cp: -5 }], [1.14, { hy: .008, aBe: 18 }]], { loop: 1, base: { ...STAND, aBf: 56, aBh: 30, aBp: 20, gBx: .02 }, post: (o, t) => { const u = max(0, sin(2 * PI * (t / .7) - .55)); o[FX.gRp] = o[FX.gLp] = -26 * u * u; o[F.hw] = 6 * S1(t, 1.4); } });

// gaits
const G = (name, v, st, post, n = 1) => { const T = strideTime(v), S = { ...STYLE, ...st }; clip(name, T * n, null, { loop: 1, speed: v, gait: (o, t) => gait(o, v, t / T, S), post, legs: 'done', ev: { stepR: 0, stepL: T / 2 } }); };
G('walk', 1.35); G('walkF', 1.2, { arm: .72, roll: 1.75, width: .62, elbow: 5 }); G('run', 3.6); G('sprint', 6.8);
G('flee', 4.8, { arm: .35 }, (o, t) => { const T = strideTime(4.8) * 4, k = sm(-.1, .9, S1(t, T)); o[F.cw] += 16 * k; o[F.nw] += 52 * k; for (const a of [AR, AL]) { const q = S1(t, T / 8, a === AR ? 0 : .37); o[a] += 16 + 26 * S1(t, T / 4, a === AR ? .75 : .25) * .9; o[a + 1] += 16 + 4 * q; o[a + 2] -= 16; o[a + 3] += 22 + 8 * S1(t, T / 8, .2); o[a + 7] = -8; o[a + 9] += 9; } o[F.cp] -= 3; }, 4);
G('limp', .8, { arm: .6, stoop: 16 }, (o, t) => { const d = .5 + .5 * cos(2 * PI * (t / strideTime(.8) - .75)); o[F.sr] += 5 * d; o[F.cp] += 5 * d; o[F.aLs] = -6; o[F.aLt] = 48; o[F.aLe] = 74; o[F.aLa] = 14; o[F.np] -= 4 * d; });

// in the air
clip('jump', .62, [[0, { hy: -.05, hp: 8, sp: 5, aBs: 4, aBe: 30, lBh: 24, lBk: 44, lBf: 20 }], [.10, { hy: -.13, hp: 18, sp: 10, cp: 5, np: -16, aBs: -38, aBa: 16, aBe: 34, lRh: 46, lRk: 72, lRf: 26, lLh: 42, lLk: 70, lLf: 28 }], [.23, { hy: .03, hp: 7, sp: 1, cp: -3, np: -5, aBs: 60, aBa: 20, aBe: 62, lRh: 16, lRk: 14, lRf: -22, lLh: -12, lLk: 8, lLf: -38, lLt: 20 }], [.40, { hp: 6, aRs: 4, aRa: 30, aRe: 58, aRt: 4, aLs: 58, aLa: 24, aLe: 74, aLt: 10, lRh: 58, lRk: 66, lRf: 0, lLh: -4, lLk: 44, lLf: -26, lLt: 0 }], [.62, { hy: 0, hp: 5, sp: 4, aRs: -26, aRa: 34, aRe: 46, aRt: -10, aLs: 46, aLa: 34, aLe: 70, aLt: 0, lRh: 50, lRk: 56, lRf: 4, lLh: 8, lLk: 46, lLf: -16 }]], { legs: 'fk' });
clip('fall', 1.2, null, { loop: 1, legs: 'fk', base: { hp: 6, sp: 3, np: 2, aRs: -6, aLs: 8, aBa: 62, aBe: 52, aBt: -52, aBp: 20, aBf: -10, aBl: 10, lRh: 44, lRk: 54, lLh: 14, lLk: 50, lBf: -14, lBa: 6 }, post: (o, t) => { const a = S1(t, .6), b = S1(t, .6, .25), c = S1(t, 1.2); o[F.aRs] += 16 * a; o[F.aRa] += 12 * b; o[F.aLs] -= 16 * a; o[F.aLa] -= 12 * b; o[F.aRe] += 10 * b; o[F.aLe] -= 10 * b; o[F.lRh] += 9 * c; o[F.lRk] += 10 * c; o[F.lLh] -= 9 * c; o[F.lLk] -= 8 * c; o[F.hr] += 3 * c; } });
clip('land', .5, [[0, { hy: -.06, hp: 8, sp: 5, aBs: 30, aBa: 42, aBe: 44, gBp: -10 }], [.09, { hy: -.25, hp: 26, sp: 12, cp: 8, np: -22, aBs: 8, aBa: 36, aBe: 40, gBp: 0 }], [.16, { hy: -.27, hp: 30, np: -26, aBs: 2, aBa: 30 }], [.5, { hy: -.006, hp: 0, sp: 2, cp: 2, np: -3, aBs: 0, aBa: 7, aBe: 14 }]], { base: { ...STAND, gRz: -.06, gLz: .05, gBk: 6 } });
clip('roll', .82, [[0, { hy: -.30, hp: 34, sp: 22, cp: 16, np: 8, aBs: 66, aBa: 18, aBe: 30, lRh: 92, lRk: 84, lLh: 50, lLk: 84 }], [.14, { hp: 96, sp: 36, cp: 30, np: 34, aRs: 96, aLs: 66, aRa: 20, aRe: 64, aLe: 82, aRt: 50, lRh: 84, lRk: 74, lLh: 70, lLk: 74 }], [.34, { hp: 214, sp: 40, cp: 32, np: 36, aBs: 62, aBe: 104, lRh: 112, lRk: 118, lLh: 104, lLk: 112 }], [.54, { hp: 318, sp: 34, cp: 26, np: 26, aBs: 70, aBe: 74, lRh: 116, lRk: 128, lLh: 100, lLk: 124, lBf: 14 }], [.68, { hp: 388, sp: 16, cp: 10, np: -16, aBs: 40, aBe: 50, lRh: 100, lRk: 104, lRf: 22, lLh: 62, lLk: 98, lLf: 20 }], [.82, { hp: 372, sp: 6, cp: 4, np: -8, aBs: 14, aBa: 12, aBe: 40, aRt: 14, lRh: 48, lRk: 66, lRf: 16, lLh: 28, lLk: 58, lLf: 16 }]], { legs: 'fk', ground: 1, post: (o, t) => { o[F.hr] = 16 * sin(PI * clamp(t / .7, 0, 1)); o[F.hw] = -10 * sin(PI * clamp(t / .6, 0, 1)); } });

// fighting: weight goes through the feet, the hip leads the shoulder, the shoulder leads the fist
const GUARD = { gRx: .03, gRz: .16, gRw: 34, gRk: 22, gLx: 0, gLz: -.17, gLw: 4, hy: -.055, hw: -24, sw: -5, cw: -6, hp: 5, sp: 6, cp: 5, np: -8, nw: 32, aRs: 40, aRa: 12, aRt: 40, aRe: 124, aRp: 10, aLs: 54, aLa: 8, aLt: 34, aLe: 106, aLp: 20, aBf: 58, aBh: 34, aBl: 6 };
clip('punchL', .46, [[0, { iLi: 0, hw: -24, cw: -6, sw: -5, aLs: 54, aLe: 106, hz: 0 }], [.07, { iLi: 0, hw: -30, cw: -14, aLs: 46, aLe: 124, hz: .01 }], [.17, { hw: -8, sw: 0, cw: -18, nw: 24, hz: -.045, iLi: 1, aLp: 80, aLl: 8, aLq: 14, aRe: 132, gRp: -14 }], [.23, { iLi: 1, hz: -.045 }], [.38, { iLi: 0 }], [.46, { hw: -24, sw: -5, cw: -6, nw: 32, hz: 0, aLs: 54, aLa: 8, aLt: 34, aLe: 106, aLp: 20, aLl: 6, aLq: 0, aRe: 124, gRp: 0 }]], { base: { ...GUARD, iLx: .01, iLy: 1.42, iLz: -.765, iLo: .3 }, ev: { hit: .17 } });
clip('punchR', .56, [[0, { iRi: 0, hw: -24, cw: -6, aRs: 40, aRe: 124 }], [.10, { iRi: 0, hw: -34, sw: -9, cw: -14, nw: 48, aRs: 18, aRe: 134, aRa: 20, hz: .025, hx: .015 }], [.24, { hw: 22, sw: 14, cw: 22, nw: -44, hz: -.07, hx: -.02, hy: -.075, iRi: 1, aRp: 80, aRl: 8, aRq: 16, aLs: 40, aLe: 128, gRp: -38, gRw: 8, gRk: 2 }], [.31, { iRi: 1, hw: 23 }], [.47, { iRi: 0 }], [.56, { hw: -24, sw: -5, cw: -6, nw: 32, hz: 0, hx: 0, hy: -.055, aRs: 40, aRa: 12, aRt: 40, aRe: 124, aRp: 10, aRl: 6, aRq: 0, aLs: 54, aLe: 106, gRp: 0, gRw: 34, gRk: 22 }]], { base: { ...GUARD, iRx: -.01, iRy: 1.43, iRz: -.835, iRo: .3 }, ev: { hit: .24 } });
clip('kick', .78, [[0, { hx: 0, hw: -24 }], [.14, { hx: -.05, hz: -.05, hy: -.05, hw: 0, hp: -2, aRs: 12, aRa: 24, aRe: 80 }], [.27, { hw: 16, hp: -14, sp: 12, hy: -.02, hz: -.09 }], [.36, { hw: 26, hp: -24, sp: 16, cp: 8, np: 6, nw: -20, hy: -.012, hx: -.06, hz: -.12, aRs: -34, aRa: 38, aRe: 40, aLs: 62, aLa: 20 }], [.44, { hw: 24, hp: -20 }], [.78, { hx: 0, hz: 0, hy: -.055, hw: -24, hp: 5, sp: 6, cp: 5, np: -8, nw: 32, aRs: 40, aRa: 12, aRe: 124, aLs: 54, aLa: 8 }]], { base: GUARD, ev: { hit: .36 }, post: (o, t) => { // the right leg leaves the ground: knee first, then the snap
  const up = sm(.10, .26, t) * (1 - sm(.50, .74, t)), ex = sm(.24, .36, t) * (1 - sm(.42, .56, t)); o.kick = up; o[F.lRh] = lerp(10, 100, up) - 6 * ex; o[F.lRk] = lerp(40, lerp(108, 12, ex), up); o[F.lRf] = lerp(0, -8 + 14 * ex, up); o[F.lRa] = 4 + 22 * up; o[F.lRr] = 6; } });
clip('hit', .52, [[0, {}], [.06, { hp: -6, cp: -12, sp: -9, np: 18, cw: 16, nw: 22, hz: .03, aBs: 14, aBa: 26, aBe: 50 }], [.16, { hp: -10, cp: -16, sp: -12, np: 4, cw: 20, nw: 26, hz: .10, hy: -.05, aBs: 24, aBa: 34, aBe: 70, gRz: .10, gRy: .03 }], [.26, { gRy: 0, gRz: .17 }], [.52, { hp: 6, sp: 8, cp: 8, np: -6, cw: 0, nw: 4, hz: .06, hy: -.05, aBs: 14, aBa: 14, aBe: 60, gRz: .17 }]], { base: { ...STAND, gRw: 14 } });
const LIE = { hp: -89, sp: 1, cp: 2, np: 10, hr: 0, aRs: -4, aRa: 44, aRe: 34, aRt: -20, aRp: 20, aLs: 6, aLa: 58, aLe: 62, aLt: -46, lRh: 10, lRk: 14, lRa: 10, lRr: 24, lRf: -28, lLh: 26, lLk: 46, lLa: 12, lLr: 26, lLf: -20 };
clip('knock', 1.15, [[0, { hp: 0, sp: 2, cp: 2, lBh: 2, lBk: 6 }], [.10, { hp: -10, sp: -14, cp: -16, np: 24, aBs: 34, aBa: 30, aBe: 40, lRh: 14, lRk: 20, lLh: -4, lLk: 26, lBf: 0 }], [.30, { hp: -38, sp: 8, cp: 6, np: 26, aBs: 62, aBa: 44, aBe: 30, lRh: 52, lRk: 54, lLh: 24, lLk: 60, lBf: -10 }], [.50, { hp: -66, sp: 24, cp: 18, np: 30, aRs: 20, aLs: 30, aBa: 60, aBe: 24, lRh: 62, lRk: 40, lLh: 52, lLk: 66, lBf: -20 }], [.66, { hp: -90, sp: 4, cp: 0, np: 4, aRs: -6, aRa: 64, aRe: 20, aLs: 0, aLa: 70, aLe: 40, lRh: 44, lRk: 34, lLh: 42, lLk: 60 }], [.80, { hp: -87, sp: 5, cp: 5, np: 16, aRa: 50, lRh: 14, lRk: 18, lLh: 30, lLk: 50 }], [1.15, LIE]], { legs: 'fk', ground: 1, ev: { floor: .52 }, base: { aBt: 0 } });
clip('lie', 4, null, { loop: 1, legs: 'fk', ground: 1, base: LIE, post: (o, t) => { const b = S1(t, 2); o[F.cp] -= 1.6 * b; o[F.sp] += .8 * b; o[F.nw] = 9 * S1(t, 4); o[F.aRe] += 3 * S1(t, 4, .3); } });
clip('getup', 2.1, [[0, LIE], [.34, { hp: -62, hr: 24, hw: 18, sp: 30, cp: 24, np: 20, aRs: 24, aRa: 30, aRe: 60, aRt: 10, aLs: -42, aLa: 40, aLe: 60, aLt: 0, aLp: 60, aLw: -40, lRh: 70, lRk: 92, lRr: 8, lRa: 4, lLh: 66, lLk: 96, lLa: 4, lLr: 20 }], [.78, { hp: 6, hr: 20, hw: 24, sp: 26, cp: 18, np: -14, aRs: 40, aRa: 24, aRe: 50, aLs: -14, aLa: 44, aLe: 10, aLp: 70, aLw: -60, lRh: 106, lRk: 118, lRf: 12, lRr: 10, lLh: 58, lLk: 124, lLa: 8, lLf: -34, lLr: 14 }], [1.14, { hp: 36, hr: 4, hw: 8, sp: 18, cp: 10, np: -26, aRs: 60, aRa: 14, aRe: 48, aRp: 50, aLs: 20, aLa: 26, aLe: 36, aLp: 20, aLw: 0, lRh: 112, lRk: 98, lRf: 18, lRr: 6, lLh: 36, lLk: 108, lLa: 2, lLf: -26, lLt: 34, lLr: 6 }], [1.52, { hp: 40, hr: 0, hw: 2, sp: 14, cp: 8, np: -28, aRs: 46, aRa: 10, aRe: 30, aRp: 30, aLs: 30, aLa: 16, aLe: 30, lRh: 74, lRk: 62, lRf: 22, lLh: 42, lLk: 62, lLf: -8, lLt: 26 }], [2.1, { hp: 1, sp: 3, cp: 3, np: -4, aRs: 0, aRa: 8, aRe: 16, aRp: 8, aRt: 14, aLs: 0, aLa: 8, aLe: 16, aLt: 14, aLp: 8, lRh: 4, lRk: 6, lRf: 2, lRr: 6, lRa: 2, lLh: 0, lLk: 6, lLf: 4, lLt: 0, lLr: 6, lLa: 2 }]], { legs: 'fk', ground: 1 });
const BATG = { ...GUARD, hy: -.05, aRs: 40, aRa: 26, aRe: 108, aRt: 20, aRp: 14, aRd: 18, aRf: 62, aRh: 34, aLs: 44, aLe: 88, aLa: 12, aLf: 20 };
clip('batidle', 3, null, { loop: 1, base: BATG, post: (o, t) => { breathe(o, t, 3, 2, 1.2); o[F.aRe] += 4 * S1(t, 3); o[F.aRd] += 6 * S1(t, 1.5, .1); o[F.hx] += .010 * S1(t, 3); o[F.hy] += .005 * S1(t, 1.5); } });
clip('bat', .74, [[0, { hw: -24, cw: -6, aRs: 40, aRa: 26 }], [.16, { hw: -40, sw: -12, cw: -24, nw: 66, aRs: 66, aRa: 56, aRe: 112, aRt: -30, aRd: 26, aRl: 14, hz: .03, hx: .02, aLs: 60, aLe: 70 }], [.32, { hw: 14, sw: 10, cw: 16, nw: -30, aRs: 82, aRa: 20, aRe: 26, aRt: 48, aRp: 40, aRd: -14, aRl: 8, hz: -.06, hx: -.01, hy: -.09, aLs: 12, aLe: 96, gRp: -30, gRw: 12 }], [.44, { hw: 32, sw: 14, cw: 26, nw: -58, aRs: 50, aRa: -14, aRe: 40, aRt: 66, aRp: 54, aRd: -26, hp: 12, sp: 12, gRp: -40 }], [.74, { hw: -24, sw: -5, cw: -6, nw: 32, hz: 0, hx: 0, hy: -.05, hp: 5, sp: 6, aRs: 40, aRa: 26, aRe: 108, aRt: 20, aRp: 14, aRd: 18, aRl: 6, aLs: 44, aLe: 88, gRp: 0, gRw: 34 }]], { base: BATG, ev: { hit: .33 } });

// sitting. Vehicle seat clips have their origin on the seat surface under the pelvis; stool clips have it on the ground.
const FOOT = (x, y, z, w = 8, p = 0) => ({ gBx: x - .112, gBy: y, gBz: z + .1, gBw: w, gBp: p });
const CARSEAT = { hy: sitHip, hp: -11, sp: 4, cp: 8, np: -1, ...FOOT(.12, SEATS.floor, -.62, 8, 14), gBk: 6 };
/** Wrist targets on a steering wheel turned by a radians (left +). */
export function wheelGrip(o, s, a, w = SEATS.wheel) { const g = s ? -1 : 1, q = g * 1.05 - a, x = sin(q) * w.r, y = cos(q) * w.r; o[0] = w.x + x + g * .030; o[1] = w.y + y * cos(w.tilt * D) - .045; o[2] = w.z - y * sin(w.tilt * D) + .085; return o; }
const _g3 = [0, 0, 0], grip = (o, s, x, y, z, e) => { const k = NP + 12 + s * 5; o[k] = 1; o[k + 1] = x; o[k + 2] = y; o[k + 3] = z; o[k + 4] = e; };
clip('sitcar', 5, [[0, { nw: 4 }], [1.4, { nw: -26, np: 4 }], [2.3, { nw: -30 }], [3.0, { nw: 6, np: 7 }], [4.2, { nw: 12, np: 3 }]], { loop: 1, seat: 1, base: { ...CARSEAT, aBs: 26, aBa: 12, aBt: 30, aBe: 52, aBp: 60 }, post: (o, t) => breathe(o, t, 5, 2) });
clip('drive', 4, [[0, { nw: 0 }], [1.1, { nw: 9, np: 4 }], [2.1, { nw: -8 }], [3.1, { nw: 2, np: 6 }]], { loop: 1, seat: 1, base: { ...CARSEAT, aBf: 50, aBh: 26, aBp: 50, aBw: -6, gRz: -.50, gLz: -.44, gLp: 6 }, post: (o, t) => { breathe(o, t, 4, 1); for (let s = 0; s < 2; s++) { wheelGrip(_g3, s, .07 * S1(t, 4) + .04 * S1(t, 4 / 3)); grip(o, s, _g3[0], _g3[1], _g3[2], .35); } } });
clip('sitpass', 5, [[0, { hr: 1, nw: 8 }], [1.6, { nw: 34, np: 0, cw: 5 }], [2.6, { nw: 30 }], [3.5, { nw: -14, cw: -3, hr: -1, np: 5 }]], { loop: 1, seat: 1, base: { hy: sitHip, hp: -7, sp: 7, cp: 7, np: -2, ...FOOT(.11, -.44, -.42, 8), gBk: 8, aRs: 22, aRa: 10, aRt: 34, aRe: 58, aRp: 62, aLs: 14, aLa: 22, aLt: 14, aLe: 44, aLp: 50 }, post: (o, t) => { breathe(o, t, 5, 2); o[F.sr] += 1.2 * S1(t, 5 / 3); } });
// low roofs (rickshaw hood, leguna, back of a sedan, sports car): slumped, back round, 10 cm less headroom
const LEGS = FOOT(.12, -.11, -.78, 8, 30); // nearly on the floor, legs stretched out
clip('carlow', 5, [[0, { nw: 6 }], [1.6, { nw: 28 }], [2.6, { nw: 24 }], [3.7, { nw: -12 }]], { loop: 1, seat: 1, base: { hy: sitHip, hz: -.15, hp: -50, sp: 14, cp: 22, np: 12, ...LEGS, gBk: 6, aRs: 34, aRa: 8, aRt: 34, aRe: 50, aRp: 62, aLs: 30, aLa: 8, aLt: 14, aLe: 44, aLp: 50 }, post: (o, t) => breathe(o, t, 5, 2) });
clip('sitlow', 5, [[0, { hr: 1, nw: 8 }], [1.6, { nw: 30, cw: 4 }], [2.6, { nw: 26 }], [3.5, { nw: -14, cw: -3, hr: -1 }]], { loop: 1, seat: 1, base: { hy: sitHip, hz: -.09, hp: -26, sp: 26, cp: 26, np: -14, ...FOOT(.11, -.44, -.42, 8), gBk: 8, aRs: 34, aRa: 10, aRt: 34, aRe: 50, aRp: 62, aLs: 26, aLa: 18, aLt: 14, aLe: 40, aLp: 50 }, post: (o, t) => { breathe(o, t, 5, 2); o[F.sr] += 1.2 * S1(t, 5 / 3); } });
clip('drivelow', 4, [[0, { nw: 0 }], [1.1, { nw: 8 }], [2.1, { nw: -8 }], [3.1, { nw: 2 }]], { loop: 1, seat: 1, base: { ...CARSEAT, ...LEGS, hz: -.15, hp: -50, sp: 14, cp: 22, np: 12, aBf: 50, aBh: 26, aBp: 50, aBw: -6, gRz: -.50, gLz: -.44, gLp: 6 }, post: (o, t) => { breathe(o, t, 4, 1); for (let s = 0; s < 2; s++) { wheelGrip(_g3, s, .07 * S1(t, 4) + .04 * S1(t, 4 / 3)); grip(o, s, _g3[0], _g3[1], _g3[2], .35); } } });
clip('moto', 3, null, { loop: 1, seat: 1, base: { hy: sitHip, hp: 9, sp: 9, cp: 8, np: -18, ...FOOT(SEATS.peg.x, SEATS.peg.y, SEATS.peg.z, 10, -4), gBk: 5, aBf: 52, aBh: 28, aBp: 62, aBw: -24, aBl: 2 }, post: (o, t) => { breathe(o, t, 3, 1, .6); o[F.nw] += 5 * S1(t, 3); const b = SEATS.bar; for (let s = 0; s < 2; s++) grip(o, s, (s ? -1 : 1) * (b.x + .005), b.y + .035 + .003 * S1(t, .5), b.z + .085, .75); } });
clip('sitbox', 6, [[0, { hr: 1, nw: 4 }], [1.8, { nw: 26, np: 0, cw: 3 }], [2.9, { nw: 22 }], [4.2, { nw: -12, cw: -2, hr: -1, np: 5 }]], { loop: 1, seat: 1, base: { hy: sitHip, hp: -9, sp: 9, cp: 9, np: -2, ...FOOT(.10, -.46, -.37, 6), gBk: 5, aRs: 24, aRa: 6, aRt: 34, aRe: 58, aRp: 62, aLs: 27, aLa: 6, aLt: 32, aLe: 50, aLp: 60 }, post: (o, t) => { breathe(o, t, 6, 2); o[F.sr] += .8 * S1(t, 2); } }); // passenger on a narrow bench: elbows in, hands on the thighs
clip('erick', 5, [[0, { nw: 0, np: -8 }], [1.4, { nw: 12, np: -6 }], [2.4, { nw: -10 }], [3.7, { nw: 4, np: -4 }]], { loop: 1, seat: 1, base: { hy: sitHip, hp: 1, sp: 9, cp: 9, np: -8, ...FOOT(.13, -.44, -.36, 7), gBk: 9, aBf: 46, aBh: 24, aBp: 62, aBw: -22, aBl: 2 }, post: (o, t) => { breathe(o, t, 5, 2, .8); const b = SEATS.bar; for (let s = 0; s < 2; s++) grip(o, s, (s ? -1 : 1) * (b.x + .005), b.y + .035, b.z + .085, .6); } }); // battery rickshaw: upright on the box, feet flat on the floor, hands on a wide bar
/** Ball of the foot on a pedal at crank angle a. */
export function pedalFoot(o, s, a, c = SEATS.crank) { const q = a + s * PI; o[0] = c.x; o[1] = c.y + c.r * cos(q); o[2] = c.z - c.r * sin(q); o[3] = -20 - 14 * sin(q - .4); return o; }
const _g4 = [0, 0, 0, 0];
clip('pedal', 1.0, null, { loop: 1, seat: 1, speed: 2.6, base: { hy: sitHip + .005, hp: 17, sp: 12, cp: 8, np: -28, gBw: 5, aBf: 52, aBh: 28, aBp: 58, aBw: -20 }, post: (o, t) => { const a = 2 * PI * t, b = SEATS.bar; for (let s = 0; s < 2; s++) { const k = NP + s * 6; pedalFoot(_g4, s, a); o[k] = _g4[0] - .112; o[k + 1] = _g4[1]; o[k + 2] = _g4[2] + .1; o[k + 4] = _g4[3]; o[k + 5] = 7; grip(o, s, (s ? -1 : 1) * (b.x - .08), b.y + .06, b.z + .10, .6); } o[F.hr] = -3.5 * cos(a + .35); o[F.hx] = -.012 * cos(a + .35); o[F.sr] = 4 * cos(a + .35); o[F.cr] = 2 * cos(a + .2); o[F.hw] = 4 * sin(a); o[F.cw] = -4 * sin(a); o[F.nr] = -2.5 * cos(a + .3); } });
const STOOL = { hy: SEATS.stool + sitHip, hp: 4, sp: 14, cp: 12, np: -14, gRx: .10, gRz: -.36, gLx: .08, gLz: -.30, gBw: 14, gBk: 18 };
clip('sitstool', 6, [[0, { nw: 0, hw: 2 }], [1.4, { nw: 20, np: -12, cw: 4 }], [2.8, { nw: 16, np: -6 }], [3.9, { nw: -18, cw: -4, np: -14, hw: -2 }], [5.2, { nw: -10 }]], { loop: 1, base: { ...STOOL, aBs: 34, aBa: 20, aBt: 34, aBe: 52, aBp: 70, aBw: 10 }, post: (o, t) => breathe(o, t, 6, 2) });
clip('tea', 6, [[0, { iRx: .15, iRy: 1.20, iRz: -.30, aRp: -10, aRw: 0, np: -6, nw: 6 }], [1.5, { iRx: .15, iRy: 1.20, iRz: -.30, np: -4, nw: 14 }], [2.2, { iRx: .125, iRy: 1.475, iRz: -.215, aRp: 10, aRw: 4, np: 3, nw: 0 }], [2.9, { iRx: .12, iRy: 1.50, iRz: -.21, aRp: 24, aRw: 12, np: -7, nw: 0 }], [3.7, { iRx: .16, iRy: 1.21, iRz: -.30, aRp: -10, aRw: 0, np: -3, nw: -12 }], [4.8, { nw: -16, np: -5 }]], { loop: 1, base: { ...STAND, hx: .024, hr: 2.4, sr: -2.4, gLk: 14, gLz: -.05, iRi: 1, iRo: .15, aRf: 38, aRh: 18, aLs: -14, aLa: 12, aLt: 64, aLe: 54, aLp: 30 }, post: (o, t) => breathe(o, t, 6, 2, .8) });
clip('vend', 4.8, [[0, { iRx: .20, iRy: 1.03, iRz: -.40, iLx: -.17, iLy: 1.01, iLz: -.42, np: 24, nw: -4, aRp: 20 }], [.7, { iRy: 1.36, iRz: -.36, iRx: .16, iLy: .99, aRp: 60, np: 20, nw: 2 }], [1.7, { iRy: 1.40, iRx: .14, aRp: 66, np: 16 }], [2.2, { iRy: 1.04, iRx: .22, iRz: -.42, aRp: 20, np: 24, nw: -6 }], [2.7, { iRx: .10, iRz: -.46, iLx: -.21 }], [3.0, { iRx: .19, iRz: -.40, iLx: -.16 }], [3.3, { iRx: .10, iRz: -.47 }], [3.6, { iRx: .20, iRz: -.41, np: 22, nw: 4 }], [4.1, { iLx: -.24, iLz: -.52, iLy: 1.04, np: 2, nw: 16 }], [4.5, { iLx: -.18, iLz: -.44, iLy: 1.01, np: 14, nw: 4 }]], { loop: 1, base: { ...STAND, hp: 5, sp: 7, cp: 5, iBi: 1, iBo: .3, aBf: 40, aBh: 20, aBp: 20 }, post: (o, t) => { breathe(o, t, 4.8, 2, .6); o[F.cw] = 2.5 * S1(t, 2.4); } });

// getting in and out: the origin is the seat (as for drive), the road is SEATS.car lower, the door is on the person's left (L) or right (R)
const SC = -SEATS.car, SX = -SEATS.door, FL = SEATS.floor, enterKeys = [[0, { hx: SX, hy: SC - .006, hz: .02, hw: -40, hp: 2, sp: 2, cp: 2, np: 4, nw: -18, hr: 0, gRx: SX + .07, gRy: SC, gRz: -.10, gRw: 38, gRp: 0, gLx: SX - .10, gLy: SC, gLz: -.04, gLw: -28, gLp: 0, aRs: 6, aRa: 10, aRe: 20, aRp: 8, aLs: 6, aLa: 8, aLe: 20, aLp: 8 }],
  [.16, { hx: SX + .06, hw: -30, hp: 8, aRs: 62, aRa: 26, aRe: 44, aLs: 52, aLa: 30, aLe: 40 }],
  [.38, { hx: SX + .24, hy: SC - .10, hz: .04, hw: -14, hp: 18, sp: 16, cp: 12, np: 6, nw: 4, hr: -10, gRx: -.26, gRy: FL + .10, gRz: -.46, gRw: 6, aRs: 78, aRa: 14, aRe: 40, aLs: 40, aLa: 44, aLe: 34 }],
  [.56, { hx: -.22, hy: sitHip + .06, hz: .03, hw: -4, hp: 6, sp: 18, cp: 14, np: 8, hr: -8, gRx: .11, gRy: FL, gRz: -.60, gRp: 10, gLx: SX + .02, gLy: SC, gLz: -.06, gLw: 0, gLp: -20 }],
  [.72, { hx: -.02, hy: sitHip, hz: 0, hw: 0, hp: -9, sp: 8, cp: 9, hr: -2, gLx: -.40, gLy: FL + .14, gLz: -.42, gLp: 0 }],
  [1.0, { hx: 0, hy: sitHip, hp: -11, sp: 4, cp: 8, np: -1, nw: 0, hr: 0, gRx: .12, gRy: FL, gRz: -.62, gRw: 8, gRp: 14, gLx: -.12, gLy: FL, gLz: -.58, gLw: 8, gLp: 10, aRs: 40, aRa: 12, aRe: 60, aRp: 40, aLs: 40, aLa: 12, aLe: 60, aLp: 40 }]];
clip('enterL', 1.0, enterKeys, { seat: 1, abs: 1, base: { gBk: 4 } }); clip('exitL', .92, enterKeys.map(([t, k]) => [.92 * (1 - t) ** .92, k]).reverse(), { seat: 1, abs: 1, base: { gBk: 4 }, end: [SX, SC, .02] });
for (const [name, of] of [['enterR', 'enterL'], ['exitR', 'exitL']]) { const c = CLIPS.find(q => q.name === of); CLIPS.push({ ...c, name, mirror: true, end: c.end && [-c.end[0], c.end[1], c.end[2]] }); }

// ------------------------------------------------------------------ baking
const SPH = [['head', 0, 1.640, .020, .100], ['head', 0, 1.60, -.06, .055], ['neck', 0, 1.46, .05, .045], ['chest', .10, 1.33, .055, .065], ['chest', -.10, 1.33, .055, .065], ['spine', 0, 1.10, .05, .070], ['hips', .075, .90, .045, .080], ['hips', -.075, .90, .045, .080], ['hips', 0, .95, -.03, .085], ['chest', 0, 1.24, -.04, .090],
  ...['R', 'L'].flatMap((n, i) => { const g = i ? -1 : 1; return [['arm' + n, .19 * g, 1.385, .012, .055], ['fore' + n, EL[0] * g, EL[1], EL[2], .042], ['hand' + n, WR[0] * g, WR[1], WR[2], .030], ['fing' + n, KNUCK[0] * g, KNUCK[1], KNUCK[2], .024], ['shin' + n, .094 * g, .495, -.020, .056], ['foot' + n, .097 * g, .034, .060, .034], ['toe' + n, .100 * g, .026, -.10, .026], ['toe' + n, .100 * g, .020, -.165, .020]]; })].map(([b, x, y, z, r]) => [BI[b], x, y, z, r]);
export const FPS = 30; const brig = new Rig(), _pt = [0, 0, 0], FR = new Float64Array(9);
/** Lowest point of the posed body. */
export function lowest(rig) { let m = 1e9; for (const [b, x, y, z, r] of SPH) m = min(m, rig.point(_pt, b, x, y, z)[1] - r); return m; }
function solve(c, t, out) { // one frame of a clip into a plain pose vector
  let o = c._w || (c._w = new Float64Array(NX)); o.set(c.base); o.kick = 0; if (c.gait) c.gait(o, t); if (c.at) c.at(o, t); if (c.post) c.post(o, t); if (c.mirror) o = mirrorP(c._m || (c._m = new Float64Array(NX)), o); brig.set(o).fk();
  if (c.legs === 'ik') for (let s = 0; s < 2; s++) { const k = NP + s * 6, g = s ? -1 : 1, l = s ? LL : LR, w = !s && o.kick || 0, own = w ? o.slice(l, l + NL) : null, f = c.abs ? footOn(s, o[k], o[k + 1], o[k + 2], o[k + 3], o[k + 4]) : footOn(s, g * (.112 + o[k]), o[k + 1], BALL[2] + o[k + 2], o[k + 3], o[k + 4]); o[l + 7] = f.toe; FR.set(f.R); brig.legTo(o, s, f.x, f.y, f.z, FR, o[k + 5]); if (own) for (let i = 0; i < NL; i++) o[l + i] = lerp(o[l + i], own[i], w); }
  for (let s = 0; s < 2; s++) { const k = NP + 12 + s * 5, g = s ? -1 : 1, b = s ? LB : RB; if (o[k] > .001) { const o0 = AR + s * NA, keep = o.slice(o0, o0 + 4); for (let it = 0; it < 5; it++) { brig.arm(o, s); brig.fk(b, b + 8); brig.armTo(s, o[k + 1], o[k + 2], o[k + 3], g * (.3 + o[k + 4]), -1, .35, null, 1); brig.armRead(o, s); } for (let i = 0; i < 4; i++) o[o0 + i] = lerp(keep[i], o[o0 + i], o[k]); } }
  if (c.ground) { o[F.hy] -= lowest(brig.set(o).fk()); } for (let i = 0; i < NP; i++) out[i] = o[i]; return out;
}
let BAKED = null;
/** All clips at 30 fps, long calm loops at 15: { list, byName: { name: { name, id, n frames, dur, loop, speed, row, ev, end, seat, P } }, frames, tex: Float32Array(frames * NB * 12) }. A looping clip has no repeated last frame. */
export function bakeClips(tex = true) {
  if (BAKED && (BAKED.tex || !tex)) return BAKED; const list = [], byName = {}, v = new Float32Array(NP); let row = 0;
  for (const c of CLIPS) { const n = max(2, Math.round(c.dur * (c.loop && c.dur >= 2.4 && !c.gait && c.name !== 'moto' ? FPS / 2 : FPS))) + (c.loop ? 0 : 1), P = new Float32Array(n * NP), st = c.dur / (c.loop ? n : n - 1); for (let i = 0; i < n; i++) P.set(solve(c, i * st, v), i * NP); const q = { name: c.name, id: list.length, n, dur: c.dur, loop: c.loop, speed: c.speed, row, ev: c.ev || {}, end: c.end || null, seat: !!c.seat, P }; list.push(q); byName[c.name] = q; row += n; }
  let T = null; if (tex) { T = new Float32Array(row * NB * 12); const r = new Rig(); for (const c of list) for (let i = 0; i < c.n; i++) r.set(c.P.subarray(i * NP, i * NP + NP)).fk().palette(T, (c.row + i) * NB * 12); } return BAKED = { list, byName, frames: row, tex: T };
}
/** Pose at time t (seconds) of a baked clip. */
export function sample(out, c, t) { let x = t / c.dur * (c.loop ? c.n : c.n - 1), i, j; if (c.loop) { x -= c.n * Math.floor(x / c.n); i = Math.floor(x) % c.n; j = (i + 1) % c.n; } else { x = clamp(x, 0, c.n - 1); i = Math.floor(x); j = min(c.n - 1, i + 1); } const f = x - Math.floor(x), P = c.P, a = i * NP, b = j * NP; for (let k = 0; k < NP; k++) out[k] = P[a + k] + (P[b + k] - P[a + k]) * f; return out; }
export const basePose = () => Float32Array.from(BASE.subarray(0, NP));
