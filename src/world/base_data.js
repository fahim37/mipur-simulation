// The Mosquito Control Air Base: an INVENTED base with a strip, on empty ground of the map. Place, plan, name and everything in it are made up for the game and follow no real one. Plain numbers, for workers, landmarks and the game alike.
/** Local metres of the base: s to the south, t to the west of this point. The strip: north end, unit vector to the south end, length, half width, yaw of a craft that looks down it, its t. West of its southern half lies a pond of the map, south of it another. */
const OX = 2995, OZ = -985; export const RUN = { x: 3019.942, z: -983.3, ux: -0.068, uz: 0.99769, l: 428, w: 13, yaw: 3.0735, t: -25 };
export const place = (s, t) => [OX + s * RUN.ux - t * RUN.uz, OZ + s * RUN.uz + t * RUN.ux];
const O = [0, 0]; export const local = (x, z) => { const a = x - OX, b = z - OZ; O[0] = a * RUN.ux + b * RUN.uz; O[1] = b * RUN.ux - a * RUN.uz; return O; };
/** Its own wall, corner after corner. The way in is a gap at t = GATE.t, from s - GATE.h to s + GATE.h. */
export const FENCE = [[-35, -58], [444, -58], [444, 112], [388, 196], [98, 196], [98, 45], [-35, 45]];
/** The gate, and the open mouth between it and the main road: from s0 to s1 the plain wall along the road leaves a gap. */
export const GATE = { s: 303, t: 196, h: 5.4, s0: 284, s1: 316 };
/** Apron, hangars [s, t of the front], where the jet stands [s, t], tower, radar, parade ground [s0, s1, t0, t1], canteen, old jet on its post, guard hut. */
export const APRON = [118, 242, 46, 93], HANGARS = [[139, 94], [180, 94], [221, 94]], JET = [180, 72], TOWER = [262, 70], RADAR = [268, 122], PARADE = [324, 384, 92, 146], CANTEEN = [342, 170], POLE = [291.5, 222], HUT = [311.6, 201];
/** On the ground of the base or in its mouth: nothing of the street grows or stands here. */
export const inBase = (x, z) => {
  if (x < 2660 || x > 3060 || z < -1030 || z > -500) return false; const [s, t] = local(x, z); if (s > GATE.s0 - 3 && s < GATE.s1 + 3 && t >= GATE.t && t < 272) return true;
  let c = false; for (let i = 0, j = FENCE.length - 1; i < FENCE.length; j = i++) { const [a, b] = FENCE[i], [d, e] = FENCE[j]; if ((b > t) !== (e > t) && s < (d - a) * (t - b) / (e - b) + a) c = !c; } return c;
};
/** The plain wall along the road stays away from here. */
export const inMouth = (x, z) => { if (x < 2660 || x > 2760 || z < -740 || z > -640) return false; const [s, t] = local(x, z); return s > GATE.s0 && s < GATE.s1 && t > 230 && t < 290; };
/** Height that nothing planted may reach behind the ends of the strip: a slope of one in eight over 95 m. */
export const baseAir = (x, z) => { if (x < 2920 || x > 3095 || z < -1090 || z > -440) return Infinity; const [s, u] = local(x, z), t = u - RUN.t, q = s < 0 ? -s : s - RUN.l; if (q <= 0) return Math.abs(t) < 45 ? 0.9 : Infinity; return q < 95 && Math.abs(t) < 26 ? 0.9 + q * 0.125 : Infinity; };
