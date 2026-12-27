// The flying ground at Kalshi, on the open field north of the main road: one strip, three stands, and the air that must stay free over both of its ends. Plain numbers, for workers, landmarks and the game alike.
/** Strip: north-west end, unit vector to the south-east end, length and half width. Local metres: s along it, t to its left hand seen from the north-west end's back, that is to the south-west. */
import { inBase, baseAir } from './base_data.js';
export const STRIP = { x: 1071, z: -2146, ux: 0.5023, uz: 0.8647, l: 314.6, w: 12.5, yaw: 3.668 };
/** Stands: kind, s, t; all noses look at the strip (yaw 5.239). */
export const STANDS = [['heli', 210, 64], ['plane', 236, 64], ['jet', 264, 64]], STAND_YAW = 5.239;
/** Hard standing: s from, s to, t from, t to. */
export const APRON = [198, 278, 50, 84];
export const world = (s, t) => [STRIP.x + s * STRIP.ux - t * STRIP.uz, STRIP.z + s * STRIP.uz + t * STRIP.ux];
const O = [0, 0], local = (x, z) => { const a = x - STRIP.x, b = z - STRIP.z; O[0] = a * STRIP.ux + b * STRIP.uz; O[1] = b * STRIP.ux - a * STRIP.uz; return O; };
/** Mown and kept clear: no trees, stalls, heaps or poles. */
export const inField = (x, z) => { if (x < 1000 || x > 1290 || z < -2200 || z > -1830) return x > 2650 && inBase(x, z); const [s, t] = local(x, z); return s > -16 && s < STRIP.l + 22 && Math.abs(t) < 50 || s > 190 && s < 300 && t >= 50 && t < 106; };
/** Height that nothing planted or set up may reach: low beside the strip, a slope of one in eight over 95 m behind each end. Infinity elsewhere. */
export const freeAir = (x, z) => { if (x < 960 || x > 1330 || z < -2290 || z > -1740) return x > 2650 ? baseAir(x, z) : Infinity; const [s, t] = local(x, z), q = s < 0 ? -s : s - STRIP.l; if (q <= 0) return Math.abs(t) < 45 ? 0.9 : Infinity; return q < 95 && Math.abs(t) < 24 ? 0.9 + q * 0.125 : Infinity; };
