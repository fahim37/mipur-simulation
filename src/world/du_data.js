// The faculty blocks of the university: which houses of the map they are, their colour, floors and the front du_campus.js puts on them. No three.js here: the page and the chunk workers read it too (sp_data.js).
// Names of the buildings are invented and stand on the boards of city_signs.js.
import { placeHomes } from './gul_homes_data.js';
/** [x, z of the middle of the corners, front (v veranda, s sun shades, f cream frames, 0 plain), paint, floors, board or 0]. */
const RED = [154, 80, 64], ROSE = [165, 92, 70], CREAM = [230, 220, 198], IVORY = [226, 222, 210], SAND = [216, 202, 172], WARM = [222, 208, 184];
export const CAMPUS = [
  [2692.6, 8142.5, 'v', RED, 4, 'bk4'], [2513.6, 8289.8, 's', WARM, 4, 0], [2534.8, 8413.6, 'v', ROSE, 4, 0], [2783.8, 8430.5, 's', CREAM, 4, 'bk2'], [2782.1, 8512.7, 'v', RED, 4, 0], [2529.9, 8544.6, 'f', RED, 5, 0],
  [2490.3, 8863.5, 's', WARM, 4, 0], [2414.4, 8804.5, 'f', RED, 5, 0], [2324.3, 8904.1, 'v', IVORY, 4, 0], [3054.3, 8615.7, 'f', WARM, 4, 0], [2876.1, 8833.2, 's', CREAM, 4, 'bk1'], [2898.5, 8888.4, 'v', RED, 4, 'bk3'],
  [3019, 8846.8, 's', WARM, 4, 0], [3311.5, 8297.2, 'f', ROSE, 4, 0], [3098.3, 8651.3, 'f', ROSE, 4, 0], [3284, 8807.5, 'v', CREAM, 4, 'bk2'], [3180.7, 8841.4, 'v', RED, 4, 'bk1'], [3312.8, 8854.1, 'v', IVORY, 4, 'bk4'],
  [3371, 8317.4, 'f', RED, 6, 0], [3374.2, 8407.3, 's', WARM, 5, 0], [3386.5, 8561.1, 'f', RED, 5, 0], [3439.3, 8861.4, 'v', ROSE, 4, 0], [3376.6, 8873.6, 's', IVORY, 4, 'bk3'], [2589.9, 8121.8, 's', SAND, 4, 0], [2660.8, 8088.1, 'v', ROSE, 4, 0], [2559, 8060.1, 's', WARM, 4, 0], [2507.6, 8052.4, 'f', RED, 4, 0], [2483.3, 8048.9, 's', IVORY, 5, 0],
  // blocks the map has as flats with garage doors
  [2765.1, 8878.3, 's', IVORY, 4, 0], [2835.4, 8867.8, 'v', ROSE, 4, 0], [3038.6, 8725.6, 'v', CREAM, 4, 0], [3111.1, 8698.7, 's', IVORY, 4, 0], [2780.2, 8467.4, 'v', RED, 4, 0], [2804.5, 8354.7, 'f', ROSE, 4, 0], [2852.9, 8452.7, 'f', ROSE, 4, 0], [3272.7, 8927.9, 'v', RED, 4, 0], [3260.8, 8845.7, 's', CREAM, 3, 0], [3338.7, 8873.4, 'v', RED, 4, 0], [3480.9, 8827.3, 'v', ROSE, 4, 0], [3459, 8764.1, 'v', ROSE, 3, 0], [3516.4, 8864.9, 'f', RED, 4, 0], [2435.3, 8897.5, 'v', ROSE, 4, 0], [2535, 8327.7, 's', CREAM, 4, 0]
];
const BOX = [2300, 3560, 8000, 8960];
/** Middle of the corners of house b in square cx, cz, as M.bO and M.A.bXZ have it. */
export function midOf(M, b, cx, cz) { const A = M.A, o = M.bO[b], n = A.bN[b]; let x = 0, z = 0; for (let i = 0; i < n; i++) { x += A.bXZ[(o + i) * 2] / 32 / n; z += A.bXZ[(o + i) * 2 + 1] / 32 / n; } return [x + cx * 256, z + cz * 256]; }
/** Houses of the squares cx, cz with an entry of CAMPUS: f(b, entry). */
export function campusIn(M, k, cx, cz, f) { const A = M.A; if (k < 0 || A.bStart[k] === undefined || (cx + 1) * 256 < BOX[0] || cx * 256 > BOX[1] || (cz + 1) * 256 < BOX[2] || cz * 256 > BOX[3]) return; for (let b = A.bStart[k]; b < A.bStart[k + 1]; b++) { const [x, z] = midOf(M, b, cx, cz); for (const c of CAMPUS) if (Math.abs(c[0] - x) < 0.6 && Math.abs(c[1] - z) < 0.6) { f(b, c); break; } } }
/** Called at the end of placeMap() (sp_data.js): from now on a part of the map that arrives gets its faculty blocks: the kind "school" (windows on every side, never a shop), the paint, the floors. A part takes the numbers of houses that left, so their paint goes first. */
export function placeCampus(M) {
  const A = M.A, T = M.h.btypes.indexOf('school'); if (T < 0 || !A.bShop) return;
  const dress = (s, n) => { for (let cx = Math.floor(BOX[0] / 256); cx <= Math.floor(BOX[1] / 256); cx++) for (let cz = Math.floor(BOX[2] / 256); cz <= Math.floor(BOX[3] / 256); cz++) { const k = M.idx(cx, cz); if (k < s || k >= s + n) continue; campusIn(M, k, cx, cz, (b, c) => { const q = M.A; q.bTy[b] = T; q.bShop[b] = 0; if (c[4]) q.bLv[b] = c[4]; M.paint.set(b, c[3]); }); } };
  const was = M.part; M.part = function (s, n) { was.call(M, s, n); for (let b = M.A.bStart[s]; b < M.A.bStart[s + n]; b++) M.paint.delete(b); dress(s, n); }; dress(0, M.slots); placeHomes(M); /* lanes of Mohammadpur and Mohakhali */
}
