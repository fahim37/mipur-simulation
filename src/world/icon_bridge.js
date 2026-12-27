// The footbridge over the Mirpur 1 crossing: three arms with maroon roofs that meet on a round concrete platform over the police box, five stairs. Positions from the map (OpenStreetMap).
import { footbridge } from './lm_props.js'; import { K, L, mat } from './lm_kit.js';
const Y = 5.5, HUB = [-1566.3, 932.9, 3.4], ENDS = [ // [x, z, feet of the stairs]
  [-1581.4, 901.4, [-1566.1, 894], [-1591.4, 910.6]], [-1545.3, 940.4, [-1547, 958], [-1541.3, 929.7]], [-1590.6, 956.3, [-1590.5, 969.7]]];
const conc = mat(L.cast, '#d8d5cc', { dirt: 0.5 }), steel = mat(L.metal, '#8499a6', { rough: 0.9, metal: 0.2, dirt: 0.35 }), tin = mat(L.tin, '#8a2f2c', { dirt: 0.35 }), white = mat(L.smooth, '#e6e6e0', { dirt: 0.35 });
const dir = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l, l]; };
/** Round platform with rails, open towards every [dx, dz, width]. */
function deck(M, x, z, r, thick, open, low) {
  const u = M.at(x, z).u, n = low ? 12 : 16, P = (i, q = r, y = Y) => [Math.cos(i / n * 6.28318) * q, y, Math.sin(i / n * 6.28318) * q], W = (p) => [p[0] + x, p[1], p[2] + z]; u.setMat(conc); u.lathe(0, 0, 0, [[0.02, Y - thick], [r, Y - thick], [r, Y], [0.02, Y]], n, true); for (let i = 0; i < n; i += 2) M.walk(W([0, Y, 0]), W(P(i)), W(P(i + 1)), W(P(i + 2)));
  u.setMat(white); for (let i = 0; i < n; i++) { const a = (i + 0.5) / n * 6.28318, c = Math.cos(a), s = Math.sin(a); if (open.some(([dx, dz, w]) => c * dx + s * dz > Math.cos(Math.asin(Math.min(0.95, w / 2 / r)) + 0.12))) continue; for (const h of [0.6, 1.15]) u.rod(P(i, r - 0.06, Y + h), P(i + 1, r - 0.06, Y + h), h > 1 ? 0.045 : 0.025, 4); u.rod(P(i, r - 0.06), P(i, r - 0.06, Y + 1.15), 0.03, 4); u.rod(P(i + 1, r - 0.06), P(i + 1, r - 0.06, Y + 1.15), 0.03, 4); const p = W(P(i)), q = W(P(i + 1)); M.wall([p[0], p[2]], [q[0], q[2]], Y - 0.4, Y + 1.3); }
}
/** clear(x, z): metres to the nearest carriageway. */
export function buildIconBridge(M, clear, low) {
  const [hx, hz, hr] = HUB; deck(M, hx, hz, hr, 1.3, ENDS.map((e) => { const d = dir(HUB, e); return [d[0], d[1], 3]; }), low);
  for (const [i, e] of ENDS.entries()) { const d = dir(HUB, e), S = e.slice(2), R = 2.1; deck(M, e[0], e[1], R, 0.28, [[-d[0], -d[1], 3], ...S.map((f) => { const s = dir(e, f); return [s[0], s[1], 2.3]; })], low);
    footbridge(M, { p: [[hx + d[0] * (hr - 0.15), hz + d[1] * (hr - 0.15)], [e[0] - d[0] * (R - 0.5), e[1] - d[1] * (R - 0.5)]], w: 3, y: Y, frame: steel, roof: tin, pots: 1, banner: i + 1, legs: [[e[0], e[1]]].filter((q) => clear(...q) > 0.5), stairs: S.map((f) => { const s = dir(e, f); return [e[0] + s[0] * (R - 0.1), e[1] + s[1] * (R - 0.1), s[0], s[1], s[2] - R]; }), stairRoof: tin }); }
  /* the police box under the platform */ const u = M.at(hx, hz).u, n = low ? 10 : 16; u.setMat(white); u.cyl(0, 0, 0, 1.45, 1.45, 3.0, n, 't'); u.setMat(K.blue); u.cyl(0, 2.25, 0, 1.5, 1.5, 0.6, n, 't'); u.setMat(K.dark); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.4, c = Math.cos(a), s = Math.sin(a), p = (t, y) => [c * 1.47 - s * t, y, s * 1.47 + c * t]; u.quad(p(0.5, 1.05), p(-0.5, 1.05), p(-0.5, 2), p(0.5, 2), [c, 0, s], [0, 0], [1, 0], [1, 1], [0, 1]); } M.post(0, 0, 1.55, 0, 3.1);
  u.setMat(conc); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + 0.3, x = Math.cos(a) * 2.3, z = Math.sin(a) * 2.3; if (clear(hx + x, hz + z) < 0.35) continue; u.cyl(x, 0, z, 0.2, 0.2, Y - 1.3, low ? 5 : 8, ''); M.post(x, z, 0.25, 0, 4); } M.out.lamps.push([...M.w(0, 3.4, 2), 0]);
}
