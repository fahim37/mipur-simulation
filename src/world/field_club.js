// Kalshi Flying Club: a tarmac strip with numbers and lamps, hard standing for a helicopter, a plane and a jet, a hangar with a round roof, a small club hut, a gate and a paved way from the main road. Where: field_data.js. Lettering: circle_names.js.
// One call from landmarks.js: buildField(M, { Q }). A small civil club, name and place invented.
import { K, L, mat } from './lm_kit.js'; import { rng, tree } from './kit.js'; import { bay, shut } from './stalls.js'; import { mast, lampAt } from './yard_kit.js'; import { STRIP, STANDS, APRON, world } from './field_data.js';
const sm = (c, o = {}) => mat(L.smooth, c, { dirt: 0.2, ...o }), TAR = mat(L.asphalt, [0.92, 0.92, 0.94], { dirt: 0.25 }), CON = sm([0.27, 0.265, 0.25], { rough: 2, dirt: 0.35 }), WAY = mat(L.asphalt, [1.2, 1.18, 1.12], { dirt: 0.4 }), PAINT = sm('#eceae2', { dirt: 0.35, rough: 1.4 }), YEL = sm('#e3b233', { dirt: 0.3, rough: 1.4 }), WHITE = sm('#eef0ee', { dirt: 0.15 }), BLUE = sm('#2f7fae'), CORAL = sm('#e0704e'), CREAM = sm('#e9e2d0', { rough: 1.6, dirt: 0.12 }), TIN = mat(L.steelrib, '#b9ccd5', { metal: 0.2, dirt: 0.08 }), TINB = mat(L.steelrib, '#4d8fb0', { metal: 0.1, dirt: 0.08 }), INNER = mat(L.steelrib, '#dfe5e6', { metal: 0.1, dirt: 0.06 }), STEEL = mat(L.metal, '#dfe4e5', { rough: 0.9, metal: 0.25, dirt: 0.12 }), GLASS = sm('#8fb4bf', { rough: 0.25, metal: 0.3, dirt: 0.05 }), DARK = sm('#2c3236'), WOOD = mat(L.planks, '#a77d52', { dirt: 0.15 }), LAMP = sm('#fff1c4', { dirt: 0, rough: 0.6 });
const PI = Math.PI, Y = 0.05, YP = 0.075, SIDE = 2.097; /* yaw whose +z looks at the strip */
/** Bars of the figures, in a box 2.6 wide and 7 long: x0, y0, x1, y1. */
const FIG = { 1: [[0.95, 0, 1.75, 7], [0.25, 5.4, 0.95, 6.1]], 3: [[0, 0, 2.6, 0.8], [0.5, 3.1, 1.8, 3.9], [0, 6.2, 2.6, 7], [1.8, 0.8, 2.6, 6.2]], 5: [[0, 0, 2.6, 0.8], [0, 3.1, 1.8, 3.9], [0, 6.2, 2.6, 7], [1.8, 0.8, 2.6, 3.9], [0, 3.9, 0.8, 6.2]] };
export function buildField(M, { Q }) {
  const low = !!Q.low, r = rng(15033), { l: LEN, w: W, yaw } = STRIP;
  /** Frame at s, t: x runs to the south-west (t), -z along the strip. */
  const on = (s, t = 0, turn = 0) => M.at(...world(s, t), yaw + turn).u, flat = (u, x0, z0, x1, z1, y = YP) => u.floor(x0, z0, x1, z1, y);
  // ---- the strip, in pieces so that it can be culled
  const n = 6, pl = LEN / n; for (let i = 0; i < n; i++) {
    const u = on(i * pl); u.setMat(TAR); u.box(-W, -0.1, -pl, W, Y, 0, i ? i === n - 1 ? 'xXYz' : 'xXY' : 'xXYZ'); u.setMat(PAINT); for (const e of [-1, 1]) flat(u, e * (W - 0.7) - 0.15, -pl, e * (W - 0.7) + 0.15, 0); // edge lines
  }
  for (let s = 40; s < LEN - 44; s += 22) { const u = on(s); u.setMat(PAINT); flat(u, -0.25, -12, 0.25, 0); }
  for (const [s, turn, name] of [[0, 0, '15'], [LEN, PI, '33']]) {
    const u = on(s, 0, turn); u.setMat(PAINT); for (let i = 0; i < 4; i++) for (const e of [-1, 1]) { const x = e * (2.0 + i * 2.6); flat(u, x - 0.75, -15, x + 0.75, -3); }
    [...name].forEach((c, i) => { for (const [x0, y0, x1, y1] of FIG[c]) { const X = -3.1 + i * 3.6; flat(u, X + x0, -20 - y1, X + x1, -20 - y0); } });
  }
  // lamps along both sides, white bricks between them
  for (let s = 0; s <= LEN + 1; s += LEN / 10) for (const e of [-1, 1]) { const u = on(s, e * (W + 1.3)); u.setMat(DARK); u.cyl(0, 0, 0, 0.13, 0.1, 0.22, low ? 5 : 8, ''); u.setMat(LAMP); u.cyl(0, 0.22, 0, 0.13, 0.08, 0.16, low ? 5 : 8, 't'); M.out.lamps.push([...M.w(0, 0.5, 0), 0]); if (s < LEN - 5) { const v = on(s + LEN / 20, e * (W + 1.3)); v.setMat(WHITE); v.box(-0.45, 0, -0.18, 0.45, 0.16, 0.18, 'xXzZY'); } }
  // ---- hard standing and taxiway
  const [s0, s1, t0, t1] = APRON; { const u = on(s0); u.setMat(CON); for (let i = 0; i < 4; i++) { const d = (s1 - s0) / 4; u.box(t0, -0.1, -(i + 1) * d + 0.03, t1, Y, -i * d - 0.03, i ? i === 3 ? 'xXYz' : 'xXY' : 'xXYZ'); } u.setMat(TAR); u.box(W, -0.1, -82, t0, Y - 0.004, -70, 'zZY'); u.setMat(YEL); flat(u, W - 6, -76.15, 57, -75.85); flat(u, 56.85, -76, 57.15, -8); for (const [, s, t] of STANDS) { flat(u, 57.15, -(s - s0) - 0.15, t, -(s - s0) + 0.15); flat(u, t + 5.2, -(s - s0) - 2.2, t + 5.5, -(s - s0) + 2.2); } }
  { const [, s, t] = STANDS[0], u = on(s, t, -PI / 2), m = low ? 20 : 36, R = 5.2; u.setMat(PAINT); for (let i = 0; i < m; i++) { const a = i / m * 2 * PI, b = (i + 1) / m * 2 * PI, p = (q, d) => [Math.cos(q) * d, YP + 0.004, -Math.sin(q) * d]; u.quad(p(a, R - 0.35), p(a, R), p(b, R), p(b, R - 0.35), [0, 1, 0], [0, 0], [0.35, 0], [0.35, 1], [0, 1]); } for (const e of [-1, 1]) flat(u, e * 1.5 - 0.3, -2.2, e * 1.5 + 0.3, 2.2, YP + 0.004); flat(u, -1.2, -0.3, 1.2, 0.3, YP + 0.004); }
  hangar(M, 224, t1 + 0.4, low, r); hut(M, 243, 89, low); sock(M, 290, 55, low);
  { const u = M.at(...world(206, 92), SIDE).u; mast(M, 0, 0, 9); void u; } { M.at(...world(262, 89.5), SIDE); mast(M, 0, 0, 9); }
  gate(M, low); fence(M, low);
  // a few trees behind the hangar and the hut, well off the strip
  for (const [s, t, h] of [[206, 101, 6], [236, 103, 7.5], [250, 101, 6.5], [258, 98, 5.5]]) { const C = M.at(...world(s, t)); tree(C, 0, 0, 0, h, r, { cell: r.pick([11, 0, 8]), D: 1, spread: 1.1 }); M.post(0, 0, 0.25, 0, 3); }
  return null;
}
/** Half round shell of tin on steel arches, open to the strip; tools, drums and a ladder inside. */
function hangar(M, s, t, low, r) {
  const u = M.at(...world(s, t), SIDE).u, H0 = 2.6, A = 10, B = 5.2, D = -14, seg = low ? 10 : 18, P = [], arc = (a, k = 0) => [Math.cos(a) * (A - k), H0 + Math.sin(a) * (B - k)]; for (let i = 0; i <= seg; i++) P.push(arc(PI * i / seg));
  u.setMat(CON); u.box(-A, -0.1, D, A, Y, 0.4, 'xXZzY'); u.setMat(TIN); u.extrude([[A, 0], ...P, [-A, 0]], D, 0, { smooth: true }); u.setMat(INNER); u.extrude([[-A + 0.12, 0], ...P.map((_, i) => arc(PI - PI * i / seg, 0.12)), [A - 0.12, 0]], D, 0, { smooth: true });
  // back wall and the gable over the way in
  const G = [[-A, 0], [A, 0], ...P]; u.setMat(INNER); u.extrude(G, D - 0.02, D + 0.1, { closed: true, caps: true }); { const y = 5.15, a = Math.asin((y - H0) / B), F = []; for (let i = 0; i <= 10; i++) F.push(arc(a + (PI - 2 * a) * i / 10)); u.setMat(TINB); u.extrude(F, -0.1, 0.02, { closed: true, caps: true }); }
  u.setMat(STEEL); for (let k = 0; k < (low ? 3 : 5); k++) { const z = -0.15 + (D + 0.4) * k / (low ? 2 : 4); let p = [A - 0.16, 0, z]; for (let i = 0; i <= 8; i++) { const [x, y] = arc(PI * i / 8, 0.16), q = [x, y, z]; u.rod(p, q, 0.09, 4); p = q; } u.rod(p, [-A + 0.16, 0, z], 0.09, 4); }
  for (const e of [-1, 1]) { u.setMat(BLUE); u.box(e * A - 0.22, 0, -0.2, e * A + 0.22, H0 + 0.2, 0.12, 'xXzZY'); M.wallL(e * A, D, e * A, 0.1, 0, 4); } M.wallL(-A, D, A, D, 0, 6); { const q = [[A, H0], arc(PI * 0.25), arc(PI * 0.5), arc(PI * 0.75), [-A, H0]]; for (let i = 0; i < 4; i++) M.walk(M.w(q[i][0], q[i][1], 0), M.w(q[i][0], q[i][1], D), M.w(q[i + 1][0], q[i + 1][1], D), M.w(q[i + 1][0], q[i + 1][1], 0)); }
  // inside: bench along the back, shelves, drums, a ladder, a trolley
  u.setMat(WOOD); u.box(-6, 0.82, D + 0.2, 3, 0.9, D + 1.0); u.setMat(DARK); for (const x of [-5.8, -1.5, 2.8]) u.box(x - 0.05, 0, D + 0.3, x + 0.05, 0.82, D + 0.9, 'xXZ'); M.wallL(-6, D + 1.05, 3, D + 1.05, 0, 1); const box = [CORAL, BLUE, YEL, WHITE]; for (let i = 0; i < (low ? 5 : 10); i++) { const x = -5.6 + i * (low ? 1.7 : 0.86); u.setMat(box[i % 4]); u.box(x, 0.9, D + 0.35, x + 0.3 + r() * 0.3, 1.1 + r() * 0.25, D + 0.75, 'xXZY'); }
  u.setMat(STEEL); for (const y of [0.4, 1.1, 1.8]) u.box(5, y, D + 0.2, 8, y + 0.05, D + 0.9); for (const x of [5, 7.95]) u.box(x, 0, D + 0.2, x + 0.05, 2.2, D + 0.9, 'xXZ'); for (let i = 0; i < 6; i++) { u.setMat(box[(i * 3) % 4]); u.box(5.2 + (i % 3) * 0.95, 0.45 + (i > 2 ? 0.7 : 0), D + 0.3, 5.9 + (i % 3) * 0.95, 0.8 + (i > 2 ? 0.7 : 0), D + 0.8, 'xXZY'); }
  for (const [x, z, c] of [[-8.4, -3, BLUE], [-8.4, -3.9, BLUE], [-7.7, -3.4, CORAL]]) { u.setMat(c); u.cyl(x, Y, z, 0.29, 0.29, 0.88, low ? 8 : 14, 't'); M.post(x, z, 0.3, 0, 1); } u.setMat(STEEL); for (const e of [0, 0.45]) u.rod([8.6, 0, -5 + e], [9.2, 2.6, -5 + e], 0.03, 4); if (!low) for (let i = 1; i < 8; i++) u.rod([8.6 + i * 0.075, i * 0.32, -5], [8.6 + i * 0.075, i * 0.32, -4.55], 0.02, 3);
  for (const z of [-3.5, -10]) { M.lampP.push([M.w(0, H0 + B - 0.35, z), SIDE + PI / 2]); lampAt(M, 0, H0 + B - 0.8, z); }
}
/** Club hut: cream walls, veranda under blue tin, a table outside, tyres painted for flowers. */
function hut(M, s, t, low) {
  const u = M.at(...world(s, t), SIDE).u, w = 4, d = 5, h = 2.9; u.setMat(CON); u.box(-w - 0.4, 0, -d - 0.2, w + 0.4, 0.16, 2.5, 'xXzZY'); u.setMat(CREAM); u.box(-w, 0.16, -d, w, h + 0.5, 0, 'xXzZ'); u.setMat(BLUE); u.box(-w - 0.02, 0.16, -d - 0.02, w + 0.02, 0.7, 0.02, 'xXzZ');
  const roof = (z0, y0, z1, y1) => { const l = Math.hypot(z1 - z0, y1 - y0), N = [0, (z1 - z0) / l, (y0 - y1) / l], X = w + 0.6, a = [-X, y0, z0], b = [X, y0, z0], c = [X, y1, z1], e = [-X, y1, z1]; u.setMat(TINB); u.quad(e, c, b, a, N, [0, 0], [2 * X, 0], [2 * X, l], [0, l]); u.setMat(INNER); u.quad(a, b, c, e, N.map(v => -v), [0, 0], [2 * X, 0], [2 * X, l], [0, l]); }; roof(-d - 0.5, 3.15, -d / 2, 4.1); roof(-d / 2, 4.1, 0.3, 3.15); roof(0.2, 3.2, 2.7, 2.62);
  u.setMat(CREAM); for (const e of [-1, 1]) { const x = e * w, i = u.v(x, h, -d, e, 0, 0, 0, 0), j = u.v(x, h, 0, e, 0, 0, d, 0), k = u.v(x, 4.05, -d / 2, e, 0, 0, d / 2, 1.2); e > 0 ? u.tri(j, i, k) : u.tri(i, j, k); }
  u.setMat(WHITE); for (const x of [-w - 0.2, -1.6, 1.6, w + 0.2]) u.box(x - 0.06, 0.16, 2.25, x + 0.06, 2.72, 2.37, 'xXzZ'); u.box(-w - 0.3, 2.45, 2.28, w + 0.3, 2.62, 2.34, 'zZyY');
  u.setMat(WOOD); u.box(-0.5, 0.16, 0, 0.5, 2.25, 0.05, 'xXZY'); for (const x of [-2.4, 2.4]) { u.setMat(WHITE); u.box(x - 0.85, 1.0, 0, x + 0.85, 2.25, 0.04, 'xXZyY'); u.setMat(GLASS); u.box(x - 0.76, 1.08, 0.04, x - 0.04, 2.17, 0.06, 'Z'); u.box(x + 0.04, 1.08, 0.04, x + 0.76, 2.17, 0.06, 'Z'); }
  u.setMat(WOOD); u.box(1.4, 0.55, 0.35, 3.4, 0.62, 0.8); u.box(-3.2, 0.85, 1.0, -2.0, 0.91, 2.0); u.setMat(DARK); for (const x of [1.5, 3.3]) u.box(x - 0.04, 0.16, 0.4, x + 0.04, 0.55, 0.75, 'xXzZ'); u.box(-2.65, 0.16, 1.45, -2.55, 0.85, 1.55, 'xXzZ'); u.setMat(CORAL); for (const [x, z] of [[-3.5, 1.5], [-1.7, 1.5]]) u.box(x - 0.2, 0.55, z - 0.2, x + 0.2, 0.62, z + 0.2);
  for (const e of [-1, 1]) M.wallL(e * w, -d, e * w, 0, 0, 3.2); M.wallL(-w, -d, w, -d, 0, 3.2); M.wallL(-w, 0, w, 0, 0, 3.2); for (const x of [-w - 0.2, -1.6, 1.6, w + 0.2]) M.post(x, 2.3, 0.1, 0, 2.7); lampAt(M, 0, 2.4, 1.3); void low;
}
/** Windsock on a white pole with coral rings; the wind comes over the lake. */
function sock(M, s, t, low) {
  const u = M.at(...world(s, t), 0.6).u, g = low ? 6 : 10; u.setMat(WHITE); u.rod([0, 0, 0], [0, 6.2, 0], 0.07, 6); u.setMat(CORAL); for (const y of [1.2, 2.8, 4.4]) u.cyl(0, y, 0, 0.078, 0.076, 0.7, 6, ''); let x = 0.15, y = 6.05, R = 0.42; for (let i = 0; i < 5; i++) { const x1 = x + 0.55, y1 = y - 0.05 - i * 0.035, R1 = R * 0.86; u.setMat(i % 2 ? WHITE : CORAL); for (let k = 0; k < g; k++) { const a = k / g * 2 * PI, b = (k + 1) / g * 2 * PI, p = (X, Yy, q, d) => [X, Yy + Math.sin(q) * d, Math.cos(q) * d], m = (a + b) / 2, N = [0.1, Math.sin(m), Math.cos(m)], c = [p(x, y, a, R), p(x, y, b, R), p(x1, y1, b, R1), p(x1, y1, a, R1)], T = [[0, 0], [0, 1], [1, 1], [1, 0]]; u.quad(...c, N, ...T); u.quad(c[3], c[2], c[1], c[0], N.map(v => -v), ...T); } x = x1; y = y1; R = R1; } M.post(0, 0, 0.12, 0, 6);
}
/** Gate on the main road, x 1129: two posts and a board, a paved way over the footpath to the standing. */
function gate(M, low) {
  const u = M.at(1129, -1848).u, q = (a, b, c, d) => { const up = [0, 0.98, 0.18]; u.quad(a, b, c, d, a[1] === d[1] ? [0, 1, 0] : up, [a[0], -a[2]], [b[0], -b[2]], [c[0], -c[2]], [d[0], -d[2]]); }; u.setMat(WAY); const R = [[0.015, 2.1, 0.1], [0.2, 1.1, -0.9], [0.2, -1.7, -3.7], [0.045, -2.9, -4.9], [0.045, -38.3, -24.4]];
  for (let i = 0; i < 4; i++) { const [y0, a0, b0] = R[i], [y1, a1, b1] = R[i + 1]; q([-4, y0, a0], [4, y0, b0], [4, y1, b1], [-4, y1, a1]); }
  for (const x of [-4.6, 4.6]) { u.setMat(CREAM); u.box(x - 0.35, 0, -4.7, x + 0.35, 5.95, -4.1, 'xXzZY'); u.setMat(BLUE); u.box(x - 0.37, 0, -4.72, x + 0.37, 0.9, -4.08, 'xXzZ'); M.post(x, -4.4, 0.42, 0, 6); } u.setMat(WHITE); u.box(-4.3, 4.55, -4.5, 4.3, 5.95, -4.12, 'zZyY');
  u.setMat(STEEL); for (const e of [-1, 1]) { const x = e * 4.35; for (const y of [0.25, 0.75, 1.25]) u.rod([x, y, -4.9], [x + e * 0.3, y, -8.6], 0.035, 4); for (let i = 0; i <= (low ? 3 : 8); i++) { const k = i / (low ? 3 : 8); u.rod([x + e * 0.3 * k, 0.12, -4.9 - 3.7 * k], [x + e * 0.3 * k, 1.35, -4.9 - 3.7 * k], 0.025, 4); } M.wallL(x, -4.9, x + e * 0.3, -8.6, 0, 1.3); }
  for (const x of [-5.4, 5.4]) M.out.lamps.push([...M.w(x * 0.8, 4.4, -3.6), 0]); for (let z = -8; z > -26; z -= 8.5) for (const e of [-1, 1]) { u.setMat(WHITE); u.box(e * 4.5 - 0.12, 0, z - 0.4, e * 4.5 + 0.12, 0.2, z + 0.4, 'xXzZY'); }
}
/** Low white fence along the main road and the west side; the lake and the ponds close the rest. */
function fence(M, low) {
  for (const P of [[[1124.0, -1852.6], [1112, -1849.2], [1098.6, -1847.8], [1096.6, -1880]], [[1134.0, -1854.6], [1149, -1857.2], [1172, -1857.2], [1190, -1853.2], [1207.5, -1846.6], [1231, -1834.4]]]) for (let i = 0; i + 1 < P.length; i++) { const [ax, az] = P[i], [bx, bz] = P[i + 1], l = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.round(l / (low ? 4 : 2.5))), C = M.at(ax, az, Math.atan2(-(bz - az), bx - ax)), u = C.u; u.setMat(WHITE); for (let k = 0; k < n; k++) { const t = bay(C, M.out), a = l * k / n, b = l * (k + 1) / n; u.box(a - 0.05, 0, -0.05, a + 0.05, 1.12, 0.05, 'xXzZY'); if (k === n - 1) u.box(b - 0.05, 0, -0.05, b + 0.05, 1.12, 0.05, 'xXzZY'); for (const y of [0.45, 0.92]) u.box(a, y, -0.025, b, y + 0.09, 0.025, 'zZyY'); M.wallL(a, 0, b, 0, 0, 1.1); shut(t); } }
}
