// The iconic buildings round Sony circle and Mirpur 1: which houses of the map wear a shell from Blender (tools/landmarks/icons.py). No three.js here, the workers read it too.
/** [x, z of the middle, floors, type, paint]. The map keeps drawing the walls (glass, lit windows at night) and they stay solid; its own trimmings, boards and shop fronts stay away. */
const HOUSES = [
  [-1355.3, 708.3, 6, 'tower:0:9fb0b4', [176, 194, 198]], [-1377.4, 671, 7, 'tower:0:3c474c', [58, 68, 74]], // Sony Square and the narrow house beside it
  [-1418.9, 776.9, 12, 'tower:0:3f7fb8', [60, 126, 186]], [-1409.7, 755.8, 12, 'tower:0:3f7fb8', [60, 126, 186]], // the blue tower
  [-1528.3, 925.1, 9, 'tower:1:4a555c', [74, 85, 92]], [-1513.1, 910.3, 8, 'tower:0:2f6cb4', [44, 104, 180]], // Mirpur 1: concrete fins, blue hotel
  [-1599, 965, 6, 'tower:0:3f9a72', [70, 158, 120]], [-1513.5, 1181.4, 4, 'tower:0:4a6a84', [74, 106, 132]]]; // green corner, foot of the round tower
/** Called by placeMap() (sp_data.js); near: its nearest(). */
export function placeIcons(M, near) {
  const A = M.A, T = M.h.btypes; for (const [x, z, lv, ty, paint] of HOUSES) { const b = near(M, x, z); if (b < 0) continue; let t = T.indexOf(ty); if (t < 0) t = T.push(ty) - 1; M.hand[b] = 1; M.own.set(b, 'icon'); A.bTy[b] = t; A.bLv[b] = lv; A.bShop[b] = 0; M.paint.set(b, paint); }
}
/** Light the shops and boards throw on the street at night: [x, z, reach, r, g, b]. */
export const ICON_LIGHT = [[-1356.5, 737.5, 12, 1.3, 1.0, 0.6], [-1349, 739.5, 8, 1.2, 0.3, 0.3], [-1329, 731, 10, 1.1, 0.8, 0.5], [-1389, 706, 11, 1.2, 0.35, 0.3], [-1377, 723, 10, 1.2, 0.5, 0.35], [-1401, 769, 9, 0.8, 0.95, 1.1], [-1532, 912, 9, 0.5, 1.0, 0.7], [-1522, 900, 8, 0.6, 0.8, 1.2], [-1598, 956, 9, 0.5, 1.1, 0.8], [-1539, 1181, 9, 1.1, 0.85, 0.5]];
/** Street clutter and trees stay off these spots, so that the entrance and the boards are to be seen: [x, z, radius, ...]. */
export const ICON_CLEAR = [-1369, 733.5, 4.5, -1361, 736, 5, -1353, 738, 5, -1346, 740, 4.5, -1334, 735.5, 4, -1375, 725, 4, -1383, 713, 4];
/** Before these fronts plants stay low, or nobody would see the cinema for the trees: [corner x, z, along x, z, from, to, metres deep]. */
const VIEW = [[-1369.88, 729.38, 0.9649, 0.2625, 1, 27.5, 17], [-1342.84, 736.75, 0.8275, -0.5615, -2, 24, 16], [-1393.88, 690.84, 0.5286, 0.8488, 9, 33, 14], [-1393.88, 690.84, 0.5286, 0.8488, 33, 62, 26] /* the middle strip of Zoo Road where it meets the circle */];
/** Height a plant may reach at (x, z), Infinity nearly everywhere. */
export function iconAir(x, z) { if (x < -1420 || x > -1310 || z < 680 || z > 765) return Infinity; for (const [a, b, u, v, s0, s1, d] of VIEW) { const s = (x - a) * u + (z - b) * v, t = (z - b) * u - (x - a) * v; if (s > s0 && s < s1 && t > -1 && t < d) return 2.2; } return Infinity; }

/** The hospital at Shahbag: [x, z of the middle of the corners, floors, paint]. All its blocks are cream, no clothes shops on the ground floor. What stands before them: bld_hospital.js. */
const HOSPITAL = [[2714.1, 7519.1, 9, [226, 219, 200]], [2742.8, 7473.2, 8, [222, 214, 194]], [2715.3, 7472.9, 8, [222, 214, 194]], [2651, 7516.2, 7, [218, 210, 192]], [2685.7, 7496.9, 7, [222, 216, 200]], [2669.9, 7552, 8, [224, 216, 198]], [2690.5, 7478.9, 7, [218, 210, 192]], [2629.9, 7548.5, 8, [226, 220, 204]], [2592.8, 7521.4, 5, [222, 214, 194]]];
/** The way in from the avenue: the fence of the yard leaves it open (dhaka_green.js). */
export const atGate = (x, z) => x > 2756 && x < 2762 && z > 7504.9 && z < 7516.1;
/** Called after placeCampus() in sp_data.js: like there, a part of the map that arrives gets its blocks dressed. */
export function placeHospital(M) {
  const T = M.h.btypes.indexOf('hospital'); if (T < 0 || !M.A.bShop) return; const dress = (s, n) => { for (let cx = 10; cx <= 10; cx++) for (let cz = 29; cz <= 29; cz++) { const k = M.idx(cx, cz), A = M.A; if (k < s || k >= s + n || A.bStart[k] === undefined) continue; for (let b = A.bStart[k]; b < A.bStart[k + 1]; b++) { let x = 0, z = 0; const o = M.bO[b], m = A.bN[b]; for (let i = 0; i < m; i++) { x += A.bXZ[(o + i) * 2] / 32 / m; z += A.bXZ[(o + i) * 2 + 1] / 32 / m; } x += cx * 256; z += cz * 256; for (const [X, Z, lv, c] of HOSPITAL) if (Math.abs(X - x) < 0.6 && Math.abs(Z - z) < 0.6) { A.bTy[b] = T; A.bShop[b] = 0; A.bLv[b] = lv; M.paint.set(b, c); } } } };
  const was = M.part; M.part = function (s, n) { was.call(M, s, n); dress(s, n); }; dress(0, M.slots);
}
