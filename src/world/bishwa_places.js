// The known places of Airport Road (Bishwa Road): the big hospital behind its lake with gate and medicine shops, the hotel with the round pond, two railway stations, the rail crossing and mosque at Kuril, bus shelters, LED boards, the gate of the graveyard.
// Forms: made in Blender by tools/landmarks/bishwa.py, here only numbers (bishwa_model.js). The houses under them are houses of the map (tools/map/add_places.py), so windows, night lights, far form and walls cost nothing here. Names are invented.
// Every place asks map.mine with its middle and keeps nothing. What moves or waits there: src/game/bishwa_life.js.
import { Lm } from './lm_kit.js'; import { placeKit } from './place_kit.js'; import { MATS, CELLS, MODELS } from './bishwa_model.js'; import { BW, BH, BS } from './bishwa_cells.js'; import { rng, tree, palm } from './kit.js'; import { stallAt } from './lm_props.js';
const { put, boards } = placeKit({ MATS, CELLS }, { BW, BH, BS }, 'bishwa');
/** Model, x, z, turn, what else belongs to it. */
const PLACES = [['hosp', 4149.5, -1372, 0, hospital], ['hgate', 4247, -1122, 0, gate], ['hotel', 4081, -1010, 0, hotel], ['stn', 4255.4, -969.2, 0.62, station], ['stnw', 4255.4, -969.2, 0.5971, stationW] /* west half of the platform, along the bend of the track */, ['rgate', 5137, -1597, 0.8, crossing], ['grave', 3543, 874.9, -0.155, grave], ['bst', 3281.6, 1229.8, 1.296, null],
  ['shel', 3692.2, -1025, 0.785, shelter], ['shel', 4249.8, -1081.6, 3.08, shelter], ['shel', 4766.5, -1347.2, -2.526, shelter], ['shel', 5094.3, -1583.1, -2.437, shelter], ['shel', 3255.2, 1689.6, -1.68, shelter], ['led', 4894, -1494, 2.18, led], ['led', 3292, 1178, -0.16, led]];
export function buildBishwa(map, scene, S, out, low, names) {
  const M = new Lm(out, names || {}); let any = false; for (const [n, x, z, yaw, more] of PLACES) { if (map.mine && !map.mine(x, z)) continue; any = true; const q = []; M.at(x, z, yaw); put(M, MODELS[n], !!low, q); boards(scene, n, q); more?.(M, () => M.at(x, z, yaw), !!low, out); } if (any) M.done(scene, S);
}
// ---------------------------------------------------------------- walls, floors, lamps, plants of each place (frame = the model's)
const lamp = (M, x, y, z) => M.out.lamps.push([...M.w(x, y, z), 0]), ring = (M, x0, z0, x1, z1, h) => { M.wallL(x0, z0, x1, z0, 0, h); M.wallL(x1, z0, x1, z1, 0, h); M.wallL(x1, z1, x0, z1, 0, h); M.wallL(x0, z1, x0, z0, 0, h); }, free = (M, x, z, r) => { const p = M.w(x, 0, z); M.out.clear?.push(p[0], p[2], r); };
function plants(M, again, low, T) { for (const [k, x, z, h] of T) { const p = M.w(x, 0, z), r = rng((p[0] * 7 | 0) * 31 + (p[2] * 7 | 0)); again(); if (k) palm(M.C, x, 0, z, h, r, low ? 1 : 2); else tree(M.C, x, 0, z, h, r, { D: low ? 1 : 2 }); M.post(x, z, 0.25, 0, 3); } }
function hospital(M, again, low) { // walls and floors of the shell come with the model (S.f, S.w)
  for (const x of [-8, 4, 14]) lamp(M, x, 4.2, 42); lamp(M, -0.4, 4, 15); lamp(M, -0.4, 4.1, 26); for (const m of [-35.4, 35]) { lamp(M, m - 6, 3.9, 42); lamp(M, m + 6, 3.9, 42); } M.post(4.5, 66, 4.6, 0, 1.4); free(M, 4.5, 66, 9); lamp(M, 4.5, 5, 60);
  plants(M, again, low, [[1, -44, 54, 7], [1, -34, 55, 7.6], [1, -24, 54, 7.2], [1, 30, 55, 7.4], [1, 62, 20, 7.8], [1, 62, 34, 7], [1, 62, 48, 7.6], [0, 68, 4, 8], [0, 68, -14, 9]]);
}
function gate(M, again, low, out) {
  for (const x of [-6.9, 6.9]) M.post(x, 0, 0.95, 0, 7.6); ring(M, 7.9, -4.6, 10.3, -2, 2.7); M.wallL(11.5, -9.4, 34.2, -9.4, 0, 3.7); M.wallL(11.5, -3, 34.2, -3, 0, 1.2); for (let i = 0; i < 6; i++) M.wallL(11.6 + i * 4.5, -9.4, 11.6 + i * 4.5, -3, 0, 3.7); for (let i = 0; i < 5; i++) lamp(M, 13.8 + i * 4.5, 3.1, -3.4); lamp(M, 0, 5.3, 1); M.wallL(-13.6, 0.4, -9, 0.4, 0, 3); M.walkL(11.2, -9.7, 34.5, -2.6, 3.8);
  for (const s of [-6.11, 6.11]) M.wallL(s, -5.4, s, -0.8, 0, 2.3); free(M, 0, 0, 9); free(M, 4, 9, 9); free(M, 23, -1, 9);
  const tea = (x, z, yaw, k) => { const p = M.w(x, 0, z), r = rng(k * 977 + 13); stallAt(M, p[0], p[2], yaw, r); again(); }; tea(37.5, -1.6, 0, 1); tea(41.5, -1.4, 0, 5); if (!low) tea(-18, 1.8, 0, 9); void out;
}
function hotel(M, again, low) {
  for (const [x, z] of [[-16, -20.7], [-9.2, -20.7], [-2.4, -20.9], [4.7, -21.9]]) M.post(x, z, 0.4, 0, 4.9); M.post(-15.6, -34.4, 6.4, 0, 1.2); lamp(M, -11, 4.7, -19); lamp(M, 0, 4.7, -19); lamp(M, -15.6, 1.5, -34.4); M.wallL(-14.1, -82, -4.3, -82, 0, 4); for (const [x, z] of [[4056.5, -1070], [4066, -1070], [4020, -1057.5], [4040, -1056], [4095, -1055.5], [4000, -1036], [4030, -1030.6], [4098, -1041], [4120, -990], [4092, -963.5], [4064, -963.5], [4038, -987], [4020.5, -1006]]) { lamp(M, x - 4081, 3.2, z + 1010); M.post(x - 4081, z + 1010, 0.1, 0, 3); } for (const [x, z] of [[4035, -1071.5], [4090, -1068], [4079, -942]]) M.post(x - 4081, z + 1010, 2.9, 0, 0.35); M.walkL(-17, -22.4, 5.6, -13, 6.3);
  plants(M, again, low, [[1, -30, -26, 7], [1, -31, -42, 7.5], [1, 0, -27.5, 7.2], [1, 0.5, -42, 6.8], [1, -26, -56, 8], [1, -13, -56, 8.2], [1, -26, -62, 7.8], [1, -13, -62, 7.6], [1, -40, -78, 8.4], [1, -52, -78, 8], [1, -64, -78, 8.6], [1, 6, -78, 8.2], [1, 16, -78, 7.8]]);
}
/** Roofs of the platform: posts, lamps, floor on top. */
function sheds(M, L) { for (const [x0, x1] of L) { const m = Math.floor((x1 - x0) / 8), w = (x1 - x0 - 3.2) / (m - 1); for (let i = 0; i < m; i++) { M.post(x0 + 1.6 + i * w, -6.4, 0.2, 0, 5); if (i % 2 === 0) lamp(M, x0 + 1.6 + i * w, 4.6, -5.4); } M.walkL(x0, -10.3, x1, -1.9, 5.3); } }
/** Platform x0..x1: floor, ramp at the outer end xe, sides one cannot walk into (a jump gets one up), steps at the back from xs. */
function plat(M, x0, x1, xe, xs) { const o = xe < x0 ? x0 : x1, m = (xe + o) / 2, up = (a, b) => { if (b - a > 0.1) M.wallL(a, -10.2, b, -10.2, 0, 0.7); }; M.walkL(x0, -10.2, x1, -2.3, 0.8); M.walk(M.w(xe, 0, -10.2), M.w(o, 0.8, -10.2), M.w(o, 0.8, -2.3), M.w(xe, 0, -2.3)); M.walkL(xs, -12, xs + 4, -10.2, 0, 0.8);
  M.wallL(x0, -2.3, x1, -2.3, 0, 0.7); up(x0, xs); up(xs + 4, x1); for (const z of [-10.2, -2.3]) M.wallL(m, z, o, z, 0, 0.35); }
function stationW(M) { plat(M, -100, 0, -106, -17); sheds(M, [[-66, -18]]); }
function station(M, again, low) {
  plat(M, 0, 148, 154, 49); sheds(M, [[-10, 46], [56, 104]]); for (let i = 0; i < 4; i++) M.post(11.6 + i * 4.8, -38.9, 0.3, 0, 3.7); lamp(M, 16, 3.5, -37); lamp(M, 23, 3.5, -37);
  if (!low) { const p = M.w(-13.5, 0.8, -8.8); void p; }
}
function crossing(M, again, low) {
  ring(M, 6.6, 7.6, 9.8, 10.8, 2.7); ring(M, 4.1, 13.6, 14.9, 22, 5.2); M.post(4.3, 13.8, 0.8, 0, 11); lamp(M, 8.2, 2.5, 7.4); lamp(M, 9.5, 3.4, 13.2);
  for (const [x, z, yaw, k] of [[-7.5, -14.5, 1.57, 3], [7.5, -14.5, -1.57, 7], ...(low ? [] : [[-8, 9.4, 1.57, 11]])]) { const p = M.w(x, 0, z), y = M.f; stallAt(M, p[0], p[2], 0.8 + yaw, rng(k * 977 + 13)); void y; again(); }
}
function grave(M, again, low) { for (const x of [-4.3, 4.3]) { M.wallL(x - 0.9, -0.9, x + 0.9, -0.9, 0, 6); M.wallL(x - 0.9, 0.9, x + 0.9, 0.9, 0, 6); M.wallL(x - 0.9, -0.9, x - 0.9, 0.9, 0, 6); M.wallL(x + 0.9, -0.9, x + 0.9, 0.9, 0, 6); } lamp(M, 0, 5.4, 0); plants(M, again, low, [[0, -11, -6, 7], [0, -20, -9, 8]]); }
function shelter(M) { M.wallL(-3.6, -1.54, 3.6, -1.54, 0, 2.6); lamp(M, 0, 2.6, -0.4); free(M, 0, 0, 4.5); }
function led(M) { for (const x of [-3, 3]) M.post(x, 0, 0.6, 0, 6.5); lamp(M, 0, 9, 1.5); }
