// Known places in the city: the domed mall at Karwan Bazar and the ones after it. Forms: made in Blender by tools/landmarks/city.py, here only numbers (city_model.js). The houses under them are houses of the map (tools/map/add_places.py). Names are invented.
import { Lm } from './lm_kit.js'; import { placeKit } from './place_kit.js'; import { MATS, CELLS, MODELS } from './city_model.js'; import { BW, BH, BS } from './city_cells.js'; import { rng, tree, palm } from './kit.js'; import { rows } from './yard_kit.js'; import { footbridge } from './lm_props.js'; import { mat } from './geo.js'; import { buildGulshan } from './gul_streets.js'; import { buildHomes } from './gul_homes.js'; import { LAYER as L } from './layers.js';
const { put, boards } = placeKit({ MATS, CELLS }, { BW, BH, BS }, 'city');
/** Model, x, z, turn, what else belongs to it. */
const SX = 1003.3, SZ = 4932, SY = 0.06; // parliament: middle of the hall and turn of the whole place
const PLACES = [['mall', 2231, 6222, -0.2201, mall], ['sangsad', SX, SZ, SY, null], ['splaza', SX, SZ, SY, plaza, 0, 165], ['nplaza', SX, SZ, SY, null, 0, -118],
  ['mpa', 1126.7, 5001.3, 0, null], ['mpb', 859.5, 5012.1, 0, null], ['mpc', 1331.5, 4759.1, 0, null], ['mpd', 1272.2, 4823.1, 0, null], ['mpe', 788, 4941, 0, null], ['mpf', 741, 4901, 0, null], ['mpg', 694, 4862, 0, null], ['mph', 648, 4821, 0, null],
  ['novo', 1891.8, 4784.25, Math.PI + 0.0603, novo], ['hotel', 2636.5, 6374.7, 0.3641, hotel],
  ['agar', 1101.3, 3178, 0.2662, agar], ['conf', 1291.1, 4178.8, 0.085, conf], ['ekat', 74.3, 3470.4, 0.2806, null], ['libr', 542, 3440.6, 0, null],
  ['heart', -687.3, 354.1, 0.5957, heart], ['indoor', -232.8, -524.5, 0.2257, indoor], ['swim', -336.5, -26.1, 0.519, swim], ['memo', -2337.8, 1522, 0, memo], ['mazar', -1997, 1147.5, 0.4225, mazar], ['masjid', -2025.8, 1059.4, -0.06, null],
  ['church', 2378.5, 5267.9, 1.677, church], ['fanch', 2398, 5309, 0, null], ['term', 3314.7, 3765.2, 0.3699, term], ['cine', 2184, 5535.4, 3.0339, cine], ['kbaz', 2567, 5940, 0.3444, kbaz], ['dheu', 2638.4, 6202.2, 0, null], ['fold', 3751, 1482, -0.1071, fold], ['hplaza', 4833, 3763, 0, null], ['pinkm', 4792, 1614.3, 0, null], ['banb', 3814.6, 1518.2, 0, null], ['chst', 4209, 3278.4, 3.1116, null], ['nmkt', 1540, 8170, 0, null], ['votb', 601.8, 3204.3, 0, null], ['sci', 244.4, 3100.7, -2.142, sci], ['purb', -383.8, -1405.9, 1.844, sci], ['gul2', 4702.8, 1229.1, 0, null], ['phb', 5839.7, -585.1, 0, null], ['farm', 2148.8, 5446, 0, null], ['jfp', 5644, -731, 0, jfp], ['court', 3540.3, 8390.2, 1.7224, court], ['stamb', 3038.2, 8133.5, 0, stamb], ['doyel', 3218, 8738, 0, doyel], ['stad', 3614.9, 146.9, -0.1535, stad], ['gaus', 4113, 2892, 0, gaus], ['uhos', 4775.8, 232.2, 0, uhos], ['gul1', 4782.3, 3018.1, 0, gul1], ['gsc', 4852.9, 2989.8, 0, null], ['gram', 4216.1, 2999.4, 0, null], ['skst', 2853.6, 3153.7, 0, skst], ['titu', 3611, 2869, 0, titu], ['azad', 4672.7, 1860, 0, azad], ['bmsq', 3785.1, 1573.5, 0, bmsq], ['gsoc', 4807.5, 3386.3, 0, null], ['khbr', 2054.1, 5261.7, 0, null], ['bracu', 5662, 3718, 0, bracu], ['nsu', 5845, -911, 0, nsu], ['grab', -782.4, 481, 0, grab], ['sqr', 1315.8, 5963.7, 0, sqr], ['naty', 3814.9, 8058.4, 0, naty], ['ewu', 5799, 4235, 0, ewu], ['shpil', 2746, 7631.4, 0.3, shpil], ['gul2b', 4643.6, 1391.9, 0, gul2b], ['tarps', 2934.5, 3205.7, -2.802, tarps], [null, 3277, 1444, 0, kakoli], ['apar', 2418, 8096, 0, apar], ['asadg', 425, 5201, 0, asadg], ['smh', 2242, 8598, 0, smh], [null, 2439, 6301, 0, kbfb]];
export function buildCity(map, scene, S, out, low, names) { buildHomes(map, scene, S, out, low, names); buildGulshan(map, scene, S, out, low, names);
  const M = new Lm(out, names || {}); let any = false; for (const [n, x, z, yaw, more, ax = 0, az = 0] of PLACES) { const c = Math.cos(yaw), s = Math.sin(yaw); const px = x + ax * c + az * s, pz = z - ax * s + az * c; if (map.mine && !map.mine(px, pz) || map.base?.(px, pz)) continue; /* asked with a point of its own */ any = true; const q = []; M.at(x, z, yaw); if (n) { put(M, MODELS[n], !!low, q); boards(scene, n, q); } more?.(M, () => M.at(x, z, yaw), !!low, out); } if (any) M.done(scene, S);
}
const lamp = (M, x, y, z) => M.out.lamps.push([...M.w(x, y, z), 0]);
/** Trees of a place [1 palm / 0 tree, x, z, height]. */
function plants(M, again, low, T) { for (const [k, x, z, h] of T) { const p = M.w(x, 0, z), r = rng((p[0] * 7 | 0) * 31 + (p[2] * 7 | 0)); again(); if (k) palm(M.C, x, 0, z, h, r, low ? 1 : 2); else tree(M.C, x, 0, z, h, r, { D: low ? 1 : 2 }); M.post(x, z, 0.25, 0, 3); } }
function jfp(M) { /* the tents on the roof shine at night, lamps under the canopy in the south */ for (const [x, z] of [[11, -13.6], [-47.4, -46.6], [45, -69.7], [67, 26], [-28, 49]]) lamp(M, x, 32, z); for (const x of [34, 46, 58]) lamp(M, x, 4, 106 - (x - 34) * 0.24); }
function court(M) { for (const x of [-9, 9]) lamp(M, x, 4, 11); for (const x of [-50, -30, 30, 50]) lamp(M, x, 4.5, 6); lamp(M, 0, 23.5, 7); lamp(M, 0, 2.6, 38.2); }
function stamb(M) { for (const [x, z] of [[-6.5, -6.5], [6.5, -6.5], [6.5, 6.5], [-6.5, 6.5], [-14, -47]]) lamp(M, x, 2, z); }
function stad(M) { for (const x of [-1, 1]) for (const z of [-84, -28, 28, 84]) lamp(M, x * (Math.abs(z) > 50 ? 66 : 50), Math.abs(z) > 50 ? 30 : 9, z); lamp(M, -74.5, 4.6, 0); lamp(M, -83, 5, -20); lamp(M, -83, 5, 20); }
/** The covered footbridge over the west arm of the crossing at Karwan Bazar: green roof, red sides, one stair at each end along the footpath. */
function kbfb(M) {
  const N = [2443.8, 6285.7], S = [2437.5, 6317], l = Math.hypot(S[0] - N[0], S[1] - N[1]), d = [(S[0] - N[0]) / l, (S[1] - N[1]) / l], w = [-d[1], d[0]], top = (p) => [p[0] + w[0] * 1.6, p[1] + w[1] * 1.6], tin = mat(L.tin, '#3d8a63', { dirt: 0.4 }), red = mat(L.metal, '#a03a34', { rough: 0.9, dirt: 0.4 });
  footbridge(M, { p: [N, S], w: 3.2, lap: 1.2, open: [[2.4, 2.4]], frame: red, roof: tin, legs: [N, S], stairs: [[...top(N), -0.97, -0.25, 12, 2.2], [...top(S), -0.935, -0.355, 12, 2.2]], stairRoof: tin });
  const u = M.at((N[0] + S[0]) / 2, (N[1] + S[1]) / 2, Math.atan2(-d[0], -d[1])).u, h = l / 2 + 1.2; u.setMat(red); for (const y of [6.2, 6.8]) { for (const e of [-1, 1]) { u.rod([-1.6, y, e * h], [1.6, y, e * h], 0.045, 5); u.rod([-1.6, y, e * h], [-1.6, y, e * (h - 2.4)], 0.045, 5); } } for (const e of [-1, 1]) { M.wallL(-1.6, e * h, 1.6, e * h, 5.2, 7); M.wallL(-1.6, e * h, -1.6, e * (h - 2.4), 5.2, 7); lamp(M, 0, 7.6, e * h * 0.5); }
}
function shpil(M) { for (const [x, z] of [[2.4, 0], [-2.4, 0]]) lamp(M, x, 0.6, z); }
function gul2b(M) { for (const x of [-6, 0, 6]) lamp(M, x, 17.4, -3.2); lamp(M, -16, 12.4, -2); }
function tarps(M) { for (const x of [-5.7, 1.9]) lamp(M, x, 2.2, 0.4); lamp(M, -1.9, 2.1, 0.4); lamp(M, 5.7, 2.1, 0.4); }
/** The footbridge over the airport road at Kakoli: brick-red sides, a flat tin roof, a stair along the footpath at each end. */
function kakoli(M) {
  const d = [0.9895, 0.1444], w = [-d[1], d[0]], P = (t) => [3270.7 + d[0] * t, 1442.9 + d[1] * t], N = P(-8.9), S = P(23.2), red = mat(L.metal, '#a5402f', { rough: 0.95, dirt: 0.45 }), tin = mat(L.tin, '#7d4034', { dirt: 0.5 }), top = (p) => [p[0] + w[0] * 1.6, p[1] + w[1] * 1.6], mid = P(7.15);
  footbridge(M, { p: [N, S], w: 3, y: 5.8, lap: 1.2, open: [[2.4, 2.4]], frame: red, roof: tin, stairRoof: tin, banner: 2, legs: [N, mid, S], stairs: [[...top(N), ...w, 12.5, 2.2], [...top(S), ...w, 12.5, 2.2]] });
  const u = M.at((N[0] + S[0]) / 2, (N[1] + S[1]) / 2, Math.atan2(-d[0], -d[1])).u, h = Math.hypot(S[0] - N[0], S[1] - N[1]) / 2 + 1.2; u.setMat(red); u.box(1.52, 5.7, -h, 1.56, 6.75, h, 'xXyYzZ'); u.box(-1.56, 5.7, -h + 2.4, -1.52, 6.75, h - 2.4, 'xXyYzZ'); for (const e of [-1, 1]) { u.box(-1.5, 5.7, e * h - 0.03, 1.5, 6.9, e * h + 0.03, 'xXyYzZ'); M.wallL(-1.5, e * h, 1.5, e * h, 5.2, 7.2); lamp(M, 0, 8, e * h * 0.5); }
}
function gul1(M) { /* the car park before the market, two rows back to back */ rows(M, [[-34.1, -1, -36, 14], [-39.1, 1, -34, 14]], 0.78); for (const x of [-52, -30, -8, 14]) lamp(M, x, 2.6, -24); for (const z of [-12, 8]) lamp(M, 66, 2.6, z); }
function skst(M) { for (const t of [0.22, 0.4, 0.58, 0.74]) lamp(M, 90.2 - 117 * t + 0.8, 5.4, 0.3 + 54.3 * t + 1.6); }
function bracu(M, again, low) { for (const x of [-9, 0, 9]) lamp(M, x, 4, 12); for (const x of [-46, -30, 30, 46]) lamp(M, x, 4, 53); for (const x of [-50, 0, 50]) lamp(M, x, 46, -20); plants(M, again, low, [[0, -34, 60, 7], [0, -20, 61, 6], [0, 20, 61, 6], [0, 34, 60, 7], [1, -8, 40, 7], [1, 8, 40, 7]]); }
function nsu(M) { for (const x of [-16, 0, 16]) lamp(M, x + 5, 5, 39); for (const x of [-20, 20, 50]) lamp(M, x, 5, 6); }
function grab(M) { for (const [x, z] of [[4, -18], [-12, -16], [0, 0]]) lamp(M, x, x ? 4 : 76, z); }
function sqr(M) { for (const z of [34, 48, 62]) lamp(M, -22.8, 6, z); for (const x of [-4, 8, 18]) lamp(M, x, 4, 25); }
function naty(M) { for (const z of [-22, -8, 6, 20]) lamp(M, -33, 5, z); }
function ewu(M) { for (const [x, z] of [[-20, -3], [0, 2], [18, 10]]) lamp(M, x, 4, z); }
function asadg(M) { for (const x of [-3.4, 3.4]) lamp(M, x, 1, -2.4); }
function smh(M) { for (const [x, z] of [[-12, -86], [12, -86], [-40, -57], [40, -57], [0, 66], [-40, 0], [40, 0]]) lamp(M, x, 4, z); }
function apar(M) { for (const [x, z] of [[-4, 3], [4, 3]]) lamp(M, x, 1.2, z); }
function titu(M) { lamp(M, 0, 5.1, 0); }
function azad(M) { for (const [x, z] of [[-12, -22], [12, -22], [-12, 22], [12, 22], [22, 0], [-22, 0]]) lamp(M, x, 3, z); lamp(M, -22.8, 29.5, 23.5); }
function bmsq(M) { for (const z of [-7, 0, 7]) lamp(M, 14, 6.5, z); }
function gaus(M) { for (const x of [-13, -2]) lamp(M, x, 4, 28); lamp(M, -26.5, 32.5, -13.5); lamp(M, 34, 5, 0); }
function uhos(M) { for (const z of [-10, -3, 4]) lamp(M, -24, 4.4, z); }
function doyel(M) { for (const x of [-5.5, 5.5]) lamp(M, x, 1.6, 0); }
function plaza(M) { for (const x of [-78, 80]) for (const z of [122, 170, 210]) lamp(M, x, 9.4, z); for (const x of [-30, 32]) lamp(M, x, 9.4, 118); }
function novo(M) { for (const [x, z] of [[-24, 46], [24, 46], [-8, 62], [8, 62], [-44, 20], [44, 20]]) lamp(M, x, 4.2, z); for (const x of [-9, 9]) lamp(M, x, 1.2, 24); for (const x of [-22, 22]) lamp(M, x, 9, 14); }
function heart(M) { for (const x of [-5, 5]) lamp(M, x, 3.5, -26); for (const x of [-11, 11]) lamp(M, x, 3, -21); }
function indoor(M) { for (const z of [-10, 0, 10]) lamp(M, 40, 5, z); }
function swim(M) { for (const z of [-22, 0, 22]) lamp(M, -22, 12.6, z); }
function memo(M, again, low) { for (const x of [-30, -9, 9, 30]) lamp(M, x, 1.4, -11); plants(M, again, low, [...Array(10)].map((_, i) => [1, -72 + i * 16, 25 + (i % 2) * 3, 8.5 + (i * 7 % 5) * 0.4])); }
function mazar(M, again, low) { for (const x of [-6, 6]) lamp(M, x, 6.4, 2.6); lamp(M, 0, 5.6, 0); plants(M, again, low, [[0, -14, -16, 10], [0, 12, -30, 11], [0, -22, -34, 10]]); }
function church(M, again, low) { for (const x of [-4.5, 4.5]) lamp(M, x, 4.2, 16.5); plants(M, again, low, [[1, -11, 22, 8], [1, 11, 22, 8.6], [1, -11, 34, 9], [1, 11, 34, 8.2], [0, -14, 4, 9], [0, 14, -8, 8]]); }
function term(M) { for (const z of [-40, -20, 0, 30, 50, 66]) lamp(M, -22, 4.4, z); for (const z of [-40, -20, 0]) lamp(M, 28, 4.4, z); for (const z of [-30, 10, 50]) lamp(M, 64, 9, z); }
function kbaz(M) { for (const x of [-28, -12, 4, 20]) { lamp(M, x, 2.3, -25); lamp(M, x + 4, 2.3, -32); } lamp(M, -40, 2.6, 0); lamp(M, 0, 7.4, -19); }
function fold(M) { for (const x of [-24, -8, 8, 24]) lamp(M, x, 3.3, -17); }
function sci(M) { for (const x of [-5, 5]) lamp(M, x, 3.4, 2); }
function cine(M) { for (const x of [-9, 0, 9]) lamp(M, x, 3.4, 2); }
function agar(M) { for (const z of [-24, -44, -60]) lamp(M, 21, 3.4, z); lamp(M, 0, 3, 18); }
function conf(M) { for (const x of [-40, -20, 0, 20, 40]) lamp(M, x, 13, -60); for (const z of [-30, 0, 30]) for (const s of [-1, 1]) lamp(M, s * 54, 12, z); }
function hotel(M, again, low) { for (const x of [-20, -4]) lamp(M, x, 3.4, -20); for (const x of [-50, -25, 0, 25, 50]) lamp(M, x, 4, 13); lamp(M, -57.5, 3.5, 0); for (const s of [-1, 1]) lamp(M, s * 57.5, 24, 0);
  plants(M, again, low, [[1, -62, 16, 9], [1, -63, 6, 8.4], [1, -62.5, -8, 9.4], [1, -40, 20, 8.6], [1, -26, 22, 9.2], [1, -12, 19, 8.2], [1, 2, 24, 9], [1, 40, 30, 8.8], [1, 41, 44, 9.4], [1, 46, 22, 8.5], [1, -60, -40, 9], [1, -46, -53, 8.8], [1, -34, -56, 9.3], [1, -22, -58, 8.6], [1, -10, -58, 9], [1, 4, -57, 8.8]]); }
function mall(M, again, low) {
  for (const x of [-8, 0, 8]) lamp(M, x, 3.9, 1); for (const x of [-54, -38, -24, 22, 36, 50, 64]) lamp(M, x, 3.4, 5.4); lamp(M, -46, 25.5, 8); lamp(M, 0, 9, 6.4);
  plants(M, again, low, [...Array(12)].map((_, i) => [1, -54 + i * 9.4 + (i > 5 ? 3 : 0), 18.2, 8.4 + (i * 7 % 5) * 0.35])); // the row of palms in the green bed at the street
}
