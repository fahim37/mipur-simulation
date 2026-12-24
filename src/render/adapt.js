// Quality that follows the measured frame time. Two dials: `r`, the resolution (what the graphics card has to do), and `c`, how far small things reach and how
// many people and vehicles are about, and how often the farther shadow maps are redrawn (what the processor has to do). Too slow for half a second: one step down on the dial that is to blame. Steady for a while:
// one careful step up; if that was too much it goes back and waits twice as long before the next try. Phones that cannot hold 60 pictures a second get an even 30.
// g.settings.res (0.5..1) is the upper limit of the resolution, g.fpsCap 0 = automatic, 30 or 60. Not used with ?fixed.
const RES = [1, 0.92, 0.85, 0.78, 0.71, 0.65, 0.59, 0.53], LODK = [1, 0.92, 0.84, 0.76, 0.7], DENS = [1, 1, 0.88, 0.75, 0.62], SHADE = [0, 1, 1, 2, 2], N = 32, SURE = 20; // SURE: seconds until a step up counts as good
export class Adapt {
  constructor(g, apply) { this.g = g; this.apply = apply; this.r = 0; this.c = 0; this.t = new Float32Array(N); this.s = new Float32Array(N); this.js = 0; this.n = 0; this.up = 0; this.tried = 0; this.since = 9; this.cap = 0; this.B = [0, 0]; this.W = [4, 4]; /* per dial: the step up that failed last, and how many seconds until it is tried again */ this.capWait = 45; this.low = g.Q.low; }
  /** Shortest time between two pictures, in seconds (0 = as fast as the screen). */
  gap() { const c = this.g.fpsCap || this.cap; return c ? 1 / c : 0; }
  goal() { const c = this.g.fpsCap || this.cap; return c === 30 ? 1 / 30 : 1 / 60; }
  fresh() { this.B[0] = this.B[1] = 0; this.W[0] = this.W[1] = 4; }
  set(r, c) { r = Math.max(0, Math.min(RES.length - 1, r)); c = Math.max(0, Math.min(LODK.length - 1, c)); if (r === this.r && c === this.c) return false; this.r = r; this.c = c; this.since = 0; this.n = 0; this.up = 0; this.push(); return true; }
  push() { this.apply(Math.min(RES[this.r], this.g.settings?.res || 1), LODK[this.c], DENS[this.c], SHADE[this.c]); }
  /** dt: time since the last picture, js: milliseconds this thread worked for it. */
  step(dt, js) {
    if (dt > 0.099) return; this.since += dt; this.js += (js - this.js) * 0.06; this.t[this.n++] = dt; if (this.n < N) return; this.n = 0; const s = this.s; s.set(this.t); s.sort(); const m = s[N >> 1], goal = this.goal();
    if (m > goal * 1.2) { this.up = 0; if (this.tried && this.since < SURE) { const t = this.tried, d = t > 0 ? 0 : 1; this.tried = 0; this.B[d] = t; this.W[d] = Math.min(120, this.W[d] * 3); this.set(this.r + (t > 0 ? 1 : 0), this.c + (t < 0 ? 1 : 0)); return; } /* the last step up was one too many: back, and longer until the next try */ this.tried = 0; const busy = this.js > goal * 1000 * 0.62; if (this.set(this.r + (busy ? 0 : m > goal * 1.6 ? 2 : 1), this.c + (busy ? 1 : 0)) || this.set(this.r + (busy ? 1 : 0), this.c + (busy ? 0 : 1))) return;
      if (this.low && !this.g.fpsCap && !this.cap && m > goal * 1.35) { this.cap = 30; this.fresh(); } return; } // everything is down and it is still not enough
    if (s[(N * 0.9) | 0] > goal * 1.45) { this.up = 0; return; } this.up += m * N; if (this.tried && this.since > SURE) { const d = this.tried > 0 ? 0 : 1; if (this.tried === this.B[d]) { this.B[d] = 0; this.W[d] = Math.max(4, this.W[d] / 3); } this.tried = 0; }
    if (this.up < 4) return; const c = this.js < goal * 1000 * 0.42 && this.c ? -this.c - 1 : 0, ok = (k, d) => k && (k !== this.B[d] || this.up >= this.W[d]), k = ok(c, 1) ? c : ok(this.r ? this.r + 1 : 0, 0) ? this.r + 1 : 0; // the step to try: r + 1 for the resolution, -c - 1 for the reach
    if (k) { if (k > 0) this.set(this.r - 1, this.c); else this.set(this.r, this.c - 1); this.tried = k; return; }
    if (this.cap && !this.r && !this.c && this.js < 9 && this.up > this.capWait) { this.up = 0; this.cap = 0; this.capWait = Math.min(600, this.capWait * 3); this.fresh(); }
  }
}
/** ?stats=1: a small meter in the corner. */
export class Meter {
  constructor(g) { this.g = g; const d = this.d = document.createElement('div'); d.style.cssText = 'position:fixed;right:178px;top:0;z-index:99999;pointer-events:none;background:rgba(0,0,0,.62);color:#e8f4ea;font:11px/1.35 ui-monospace,Consolas,monospace;padding:4px 7px;white-space:pre;border-radius:0 0 6px 6px'; this.p = document.createElement('div'); this.cv = document.createElement('canvas'); this.cv.width = 240; this.cv.height = 34; this.cv.style.cssText = 'display:block;width:240px;height:34px'; d.append(this.p, this.cv); document.body.append(d); this.F = new Float32Array(240); this.i = 0; this.T = 0; this.max = 0; this.n = 0; this.sum = 0; }
  step(dt) {
    const g = this.g, ms = dt * 1000; this.F[this.i = (this.i + 1) % 240] = ms; this.T += dt; this.n++; this.sum += ms; if (ms > this.max) this.max = ms; if (this.T < 0.5) return; const I = g.R.info, a = g.adapt, M = performance.memory;
    this.p.textContent = `${(1000 * this.n / this.sum).toFixed(0)} fps  ${(this.sum / this.n).toFixed(1)} ms  worst ${this.max.toFixed(0)}  js ${(g.stats.js || 0).toFixed(1)} (sim ${(g.stats.sim || 0).toFixed(1)})\n${(I.render.triangles / 1000).toFixed(0)}k triangles  ${I.render.calls} calls  ${g.city.ch.size} squares${g.city.busy ? ' +' + g.city.busy : ''}\n${M ? (M.usedJSHeapSize / 1048576).toFixed(0) + ' MB heap  ' : ''}${I.memory.geometries} meshes  ${g.pipe.w}x${g.pipe.h}  steps ${a.r}/${a.c}${a.gap() ? '  cap ' + Math.round(1 / a.gap()) : ''}`;
    const x = this.cv.getContext('2d'); x.clearRect(0, 0, 240, 34); for (let i = 0; i < 240; i++) { const v = this.F[(this.i + 1 + i) % 240]; x.fillStyle = v > 34 ? '#ff5a4a' : v > 18 ? '#ffc24a' : '#5fd08a'; const h = Math.min(34, v); x.fillRect(i, 34 - h, 1, h); } this.T = this.max = this.n = this.sum = 0;
  }
}
