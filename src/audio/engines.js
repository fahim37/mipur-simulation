// Engine sounds. Every firing of a cylinder is one pressure pulse sent down a resonating pipe, plus noise and mechanical parts.
// Loops are rendered at three speeds per kind; the mixer cross fades and bends them, so the pitch follows rpm exactly.
import { TAU, lerp, clamp, rng, flt, circular, finish, Svf } from './dsp.js';

// cyc = engine cycles per second at idle and at full rpm. cyl = firings per cycle, order = uneven firing strengths.
// blade [beats per cycle, strength, width ms, swish of air, place in the cycle], sec = length of the loops, wander = how far the revolutions stray, cab = duller and softer in the cockpit [Hz idle, Hz full load, level]
// air = level of the noise and clatter against the pulses, dB. w pulse ms, pipe [ms, feedback], lp muffler Hz, pk body peaks, nz combustion noise, knock diesel clatter, whine [multiple of cyc, level]
export const ENGINES = {
  sedan:    { cyc: [6.6, 50],  order: [1, .8, .95, .86], air: -14,            w: 5.5, pipe: [3.1, .42], lp: 2600, pk: [[95, 1, 2], [230, 1.3, 5], [620, 1.4, 9]], nz: .16, knock: 0, whine: [[21, .02], [34, .012]], drive: 1.1, lvl: [-33, -23], ref: 6, hiss: [1500, 4200], closed: 1 },
  sports:   { cyc: [7.5, 65],  order: [1, .62, .92, .68, .98, .58], air: -13,  w: 3.4, pipe: [2.3, .55], lp: 4200, pk: [[120, 1, 6], [410, 1.4, 6], [1150, 1.4, 4]], nz: .22, knock: 0, whine: [[29, .02], [47, .02]], drive: 2.0, lvl: [-29, -18], ref: 8, hiss: [1800, 7500], closed: 1 },
  cng:      { cyc: [9.5, 47],  order: [1], air: -11,                 w: 3.2, pipe: [1.9, .62], lp: 2900, pk: [[165, 1.2, 6], [370, 2.2, 8], [930, 2.4, 7]], nz: .36, knock: .22, whine: [[17, .01], [26, .008]], drive: 2.2, lvl: [-28, -20], ref: 6, jit: .035, hiss: [1500, 5600] },
  moto:     { cyc: [11, 75],   order: [1], air: -12,                 w: 2.9, pipe: [2.5, .58], lp: 2600, pk: [[130, 1, 5], [310, 1.8, 7], [760, 1.8, 5]], nz: .26, knock: .1, whine: [[14, .006], [31, .008]], drive: 1.7, lvl: [-31, -20], ref: 6, jit: .018, hiss: [1500, 6500] },
  bus:      { cyc: [4.4, 16.5], order: [1, .97, .99, .96, 1, .98], air: -23, w: 9.5, pipe: [5.6, .28], lp: 1900, pk: [[58, 1, 3.5], [112, 1.1, 3], [470, .8, 10]], nz: .12, knock: .05, whine: [[57, .006]], drive: .95, lvl: [-34, -24.5], ref: 7, jit: .005, hiss: [700, 2300], closed: 1 }, // a modern coach: a smooth six at the far end of the bus (user, 26 Dec: quiet, premium)
  truck:    { cyc: [5, 21.5],  order: [1, .7, .94, .8], air: -12,    w: 8,   pipe: [6.1, .52], lp: 2100, pk: [[62, 1, 5], [135, 1.2, 7], [390, 1.2, 8]], nz: .34, knock: .62, whine: [[43, .02], [90, .012]], drive: 1.9, lvl: [-26, -17], ref: 10, jit: .012, hiss: [1200, 3900], closed: 1 },
  heli:     { cyc: [2.6, 11.5], order: [1, .93, .97], air: -11,  w: 17,  pipe: [7.5, .35], lp: 1700, pk: [[58, .9, 5], [120, 1.1, 5], [260, 1, 4], [760, 1.2, 4]], nz: .55, knock: 0, jit: .02, sec: 4, wander: .0025, blade: [3, .4, 6.5, .5, 0], whine: [[61, .016], [61.5, .013], [122, .009]], drive: 1.5, lvl: [-30.5, -19], ref: 13, hiss: [1100, 4200], cab: [650, 1500, .72] }, // blades slapping, a small turbine above it
  prop:     { cyc: [6.5, 23.5], order: [1, .84, .95, .8], air: -10, w: 4.2, pipe: [4.4, .45], lp: 2500, pk: [[90, 1, 2], [250, 1.1, 6], [520, 1.2, 5], [1000, 1.3, 4]], nz: .34, knock: .05, jit: .022, sec: 4, wander: .005, blade: [4, .55, 5, .6, .37], whine: [[24, .006], [41, .005]], drive: 1.5, lvl: [-31, -19.5], ref: 12, hiss: [1500, 4600], cab: [600, 1300, .7] }, // a small aero engine: four cylinders and two blades on one shaft, so both beat together, never quite evenly
  easybike: { cyc: [7, 62],    motor: [[6, .55], [12, .3], [18, .2], [36, .09], [1, .22]], nz: .1, lvl: [-43, -26.5], ref: 5, hiss: [2200, 5200] },
  erick:    { cyc: [9, 84],    motor: [[6, .5], [12, .34], [24, .2], [48, .1], [1, .3], [2.5, .12]], nz: .22, rattle: 1, lvl: [-41, -26], ref: 5, hiss: [2600, 6200] },
  rickshaw: { cyc: [.42, 1.35], pedal: 1, lvl: [-44, -31], ref: 4, hiss: [5000, 7500] },
  bicycle:  { cyc: [.5, 1.7],  free: 1, lvl: [-48, -36], ref: 3, hiss: [6500, 9000] },
};
/** Cycles per second at rpm 0..1. */
export const cycAt = (k, rpm) => { const c = ENGINES[k].cyc; return c[0] + (c[1] - c[0]) * rpm; };
export const ANCHORS = (k) => { const c = ENGINES[k].cyc, q = c[1] / c[0]; return q > 4 ? [c[0] * 1.12, c[0] * q ** .52, c[0] * q ** .87] : [c[0] * 1.15, c[0] * q ** .75]; };

/** Pulses, noise and mechanics for n samples; cps(i) = cycles per second at sample i; wrap = place things on a circle. */
function excite(K, sr, n, cps, r, wrap) {
  const x = new Float32Array(n), y = new Float32Array(n), add = (b, i, v) => { if (i >= n) { if (!wrap) return; i %= n; } b[i] += v; };
  if (K.pedal || K.free) return light(K, sr, n, cps, r, wrap, x, add);
  let ph = 0, idx = 0; const ev = K.order ? K.order.length : 0;
  if (K.motor) { const p = K.motor.map(() => 0); for (let i = 0; i < n; i++) { const c = cps(i); for (let j = 0; j < p.length; j++) { p[j] += K.motor[j][0] * c / sr; x[i] += Math.sin(TAU * p[j] + .8 * Math.sin(TAU * p[0] * .5)) * K.motor[j][1]; } y[i] = (r() * 2 - 1) * K.nz * (.7 + .3 * Math.sin(TAU * p[4])); } if (K.rattle) { const T = n / sr, m = Math.round(T * (5 + cps(0) * .22)); for (let q = 0; q < m; q++) { const i = (r() * n) | 0, f = 260 + r() * 900, a = .5 * r() * K.rattle, d = .006 + r() * .01; for (let j = 0; j < d * 5 * sr; j++) add(y, i + j, (Math.sin(TAU * f * j / sr) + (r() - .5)) * a * Math.exp(-j / (d * sr))); } } return [x, y]; }
  if (K.blade) { const [m, a0, w, sw, at] = K.blade; let p = 0, q = 0; for (let i = 0; i < n; i++) { if (p * m >= q + at) { const W = w / 1000 * sr, a = a0 * (q & 1 ? .86 : 1) * (1 + (r() - .5) * .3), S = Math.min(.45 / (cps(i) * m), .03) * sr; for (let j = 0; j < W * 3; j++) { const u = j / W; add(x, i + j, a * (u < .35 ? u / .35 : Math.exp(-(u - .35) * 2.2) * Math.cos((u - .35) * 2.6))); } for (let j = 0; j < S * 2; j++) { const u = j / S - .5; add(y, i + j, (r() * 2 - 1) * K.nz * sw * a * Math.exp(-u * u * 7)); } q++; } p += cps(i) / sr; } }
  const per0 = 1 / ev; let next = 0; for (let i = 0; i < n; i++) {
    const c = cps(i); if (ph >= next - 1e-9) { const f = c * ev, W = Math.max(6, Math.min(K.w / 1000, .36 / f) * sr), a = K.order[idx % ev] * (1 + (r() - .5) * (K.jit || .012) * 8), j0 = i + (((r() - .5) * (K.jit || .01) / f * sr) | 0) + 40; for (let j = 0; j < W * 2.2; j++) { const u = j / W; add(x, j0 + j, a * (u < 1 ? Math.sin(Math.PI * u ** .6) : -.32 * Math.sin(Math.PI * (u - 1) / 1.2))); }
      const tn = Math.min(.012, .5 / f) * sr; for (let j = 0; j < tn * 3; j++) add(y, j0 + j, (r() * 2 - 1) * Math.exp(-j / tn) * K.nz * a); if (K.knock) { const f1 = 1350 + r() * 350, f2 = 2500 + r() * 600, k = K.knock * (.5 + r() * .8); for (let j = 0; j < .009 * sr; j++) add(y, j0 + 20 + j, (Math.sin(TAU * f1 * j / sr) + .6 * Math.sin(TAU * f2 * j / sr) + (r() - .5)) * k * .4 * Math.exp(-j / (.0021 * sr))); } idx++; next += per0; }
    ph += c / sr; for (const [m, a] of K.whine) y[i] += Math.sin(TAU * m * ph) * a; y[i] += (r() * 2 - 1) * K.nz * .05;
  } return [x, y];
}
/** Pedal vehicles: chain links, a dry bearing that squeaks once per turn, rattling body. The bicycle has a ticking freewheel. */
function light(K, sr, n, cps, r, wrap, x, add) {
  let ph = 0, tick = 0; const y = new Float32Array(n), hit = (i, f, d, a) => { const N = d * 5 * sr; for (let j = 0; j < N; j++) add(y, i + j, (Math.sin(TAU * f * j / sr) + (r() - .5) * .7) * a * Math.exp(-j / (d * sr)) * Math.min(1, j / 12)); }, per = K.free ? 26 : 22;
  for (let i = 0; i < n; i++) { const c = cps(i); if (ph * per >= tick) { const u = (tick % per) / per; if (K.free) { hit(i, 3100 + (tick & 1) * 260, .0024, .4 + r() * .1); hit(i + 60, 1700, .003, .18); } else { hit(i, 1500 + r() * 900, .003, .12 + r() * .13); if (u === 0 || Math.abs(u - .5) < .03) { const f0 = 1420 + r() * 60, N = .11 * sr; for (let j = 0; j < N; j++) { const t = j / N; add(y, i + j, Math.sin(TAU * (f0 * j / sr + 26 * t * t)) * Math.sin(Math.PI * t) ** 2 * .22); } } if (r() < .2) { hit(i, 240 + r() * 200, .012, .55 * r()); hit(i + 200, 620 + r() * 300, .008, .3 * r()); } } tick++; } ph += c / sr; y[i] += (r() * 2 - 1) * (K.free ? .06 : .035); }
  return [x, y];
}
function pipe(K, sr, x, y) {
  const n = x.length; if (K.motor) { flt(y, sr, 'bp', 1400, .7); for (let i = 0; i < n; i++) x[i] += y[i]; flt(x, sr, 'lp', 5200, .7); return x; }
  if (K.pedal || K.free) { flt(y, sr, 'hp', 160, .7); flt(y, sr, 'lp', 6500, .7); x.set(y); return x; }
  const D = Math.max(2, Math.round(K.pipe[0] / 1000 * sr)), L = new Float32Array(D), fb = K.pipe[1]; let p = 0, z = 0; for (let i = 0; i < n; i++) { const v = x[i] - (z += (L[p] - z) * .45) * fb; L[p] = v; p = p + 1 === D ? 0 : p + 1; x[i] = v + y[i] * .75; }
  for (const [f, q, g] of K.pk) flt(x, sr, 'pk', f, q, g); flt(x, sr, 'lp', K.lp, .6); let m = 0; for (let i = 0; i < n; i++) m += x[i] * x[i]; m = Math.sqrt(m / n) || 1; const k = K.drive / m * .5; for (let i = 0; i < n; i++) x[i] = Math.tanh(x[i] * k); flt(y, sr, 'hp', 420, .7); flt(y, sr, 'lp', 5200, .6); let a = 0, b = 0; for (let i = 0; i < n; i++) { a += x[i] * x[i]; b += y[i] * y[i]; } const air = 10 ** (K.air / 20) * Math.sqrt(a / (b || 1)); for (let i = 0; i < n; i++) x[i] += y[i] * air; flt(x, sr, 'hp', 28, .7); return x;
}
/** Seamless loop number j of kind k: [samples, { cyc }]; cyc is the exact cycle rate in the loop. */
export function engineLoop(k, j, sr) {
  const K = ENGINES[k], c = ANCHORS(k)[j], sec = K.sec || (K.pedal || K.free ? 2 / c : Math.max(.9, 9 / c)), N = K.sec ? 2 * Math.round(sec * c / 2) : Math.max(2, Math.round(sec * c)), n = Math.round(N * sr / c), cyc = N * sr / n, W = K.wander || 0, f = TAU / n, [x, y] = excite(K, sr, n, W ? (i) => cyc * (1 + W * (Math.sin(f * 3 * i + j) + .7 * Math.sin(f * 7 * i + 2) + .5 * Math.sin(f * 17 * i))) : () => cyc, rng(j * 97 + 13), true);
  const X = new Float32Array(n * 2), Y = new Float32Array(n * 2); X.set(x); X.set(x, n); Y.set(y); Y.set(y, n); const o = pipe(K, sr, X, Y).slice(n), u = j / (ANCHORS(k).length - 1);
  return finish([o], sr, lerp(K.lvl[0], K.lvl[1], u ** .8), { loop: true, ceil: .85 }).concat({ cyc });
}
/** A free run with moving rpm, for baked sounds. rpm(t) 0..1. */
export function engineRun(k, sr, sec, rpm, seed) { const K = ENGINES[k], n = Math.round(sec * sr), [x, y] = excite(K, sr, n, (i) => cycAt(k, rpm(i / sr)), rng(seed), false), o = pipe(K, sr, x, y); let m = 0; for (const v of o) m += v * v; m = .22 / Math.sqrt(m / n || 1); for (let i = 0; i < n; i++) o[i] *= m; return o; }
