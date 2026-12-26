// The bus station at Kalshi, on the open ground beside Ostad's workshop: three bays, noses to the main road, each with a platform on its left. Plain numbers, for workers, landmarks and the game alike.
/** Middle of the mouth at the kerb; local x to the right of somebody who drives out, local z into the plot. yaw: of a bus that stands there. */
export const DEPOT = { x: 759.3, z: -1659.5, yaw: 0.177, hw: 16.5, deep: 37 };
const S = Math.sin(DEPOT.yaw), C = Math.cos(DEPOT.yaw);
export const toWorld = (x, z, o = {}) => { o.x = DEPOT.x + x * C + z * S; o.z = DEPOT.z - x * S + z * C; return o; };
/** Middle of each bay, and of the platform left of it. */
export const BAYX = [-7.2, 0.6, 8.4], BAYZ = 15, ISLE = -2.95;
/** Kept clear: no trees, stalls, heaps or poles. */
export const inDepot = (x, z) => { const a = x - DEPOT.x, b = z - DEPOT.z; if (a * a + b * b > 2500) return false; const X = a * C - b * S, Z = a * S + b * C; return Math.abs(X) < DEPOT.hw + 1 && Z > -3 && Z < DEPOT.deep; };
