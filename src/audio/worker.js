// Audio worker: renders every sound once, then streams the radio. Bundled as text by "./worker.js?worker".
import { SFX, BEDS, LOOPS, SPEAKER, one, impulse } from './sfx.js'; import { phoneBody } from './dsp.js';
import { ENGINES, ANCHORS, engineLoop } from './engines.js';
import { Radio, tension } from './music.js';

let sr = 44100, low = false, jobs = [], total = 0, radio = null, gen = -1, bedSr = 24000, csr = 48000;
const DULL = new Set(['thunder', 'gun_far', 'gun_tail', 'wasted']); // nothing above 8 kHz in them: half the rate will do
const send = (m, ch) => self.postMessage(m, ch ? ch.map((c) => c.buffer) : []);
const job = (key, v = 0) => jobs.push({ key, v });
function plan() { // the order things are needed in; ambience beds and the pursuit score come last
  const V = (k) => low ? Math.min(3, Math.ceil(SFX[k].n / 2)) : SFX[k].n; job('ir'); for (const k of ['ui_move', 'ui_ok', 'ui_back', 'footstep_road', 'jump', 'land']) job(k); for (const k of ['sedan', 'cng', 'moto', 'bus', 'erick']) for (let j = 0; j < ANCHORS(k).length; j++) job('eng_' + k, j);
  job('traffic'); for (const k in LOOPS) if (k.startsWith('horn_')) job(k); for (const k in SFX) for (let v = 0; v < V(k); v++) if (!jobs.some((q) => q.key === k && q.v === v)) job(k, v); for (const k in ENGINES) for (let j = 0; j < ANCHORS(k).length; j++) if (!jobs.some((q) => q.key === 'eng_' + k)) { for (let i = 0; i < ANCHORS(k).length; i++) job('eng_' + k, i); break; }
  for (const k in LOOPS) if (!k.startsWith('horn_')) job(k); for (const k in BEDS) if (k !== 'traffic') job(k); job('tension'); total = jobs.length;
}
function run(j) {
  const { key, v } = j; let ch, rate = sr, meta = {};
  if (key === 'ir') { rate = csr; ch = impulse(csr, low ? .42 : .95); }
  else if (key === 'tension') { rate = low ? 24000 : Math.min(csr, 44100); tension(rate).forEach((b, i) => send({ t: 'buf', key: 'tension', v: i, sr: rate, ch: low ? [b[0]] : b, meta: {} }, low ? [b[0]] : b)); return; }
  else if (key.startsWith('eng_')) { if (ENGINES[key.slice(4)].sec) rate = Math.min(sr, 24000); const r = engineLoop(key.slice(4), v, rate); meta = r.pop(); ch = r; }
  else if (SFX[key]) { if (DULL.has(key)) rate = sr / 2; ch = [one(key, rate, v)]; }
  else if (BEDS[key]) { const sr0 = low ? 20000 : 32000, r = BEDS[key].make(sr0); r.pop(); ch = r; if (low) { const [a, b] = r; for (let i = 0; i < a.length; i++) a[i] = (a[i] + b[i]) * .707; ch = [a]; } /* phones: one channel, half the memory */ rate = Math.min(sr0, { traffic: 24000, crowd: 24000, bazaar: 24000, wind: 24000 }[key] || 32000); }
  else { if (LOOPS[key].sr) rate = Math.min(sr, LOOPS[key].sr); const r = LOOPS[key].make(rate); meta = r.pop(); ch = r; rate = Math.min(sr, { tyre: 24000, run: 24000, stall: 24000, metro: 32000, metromotor: 32000, metrobrake: 32000 }[key] || rate); }
  if (low && SPEAKER[key]) ch = ch.map((x) => phoneBody(x, rate, SPEAKER[key], !SFX[key]));
  send({ t: 'buf', key, v, sr: rate, ch, meta }, ch);
}
let on = false, T0 = 0; const loop = () => { const t = performance.now(); while (jobs.length && performance.now() - t < 12) run(jobs.shift()); if (jobs.length) setTimeout(loop, low ? 8 : 0); else { on = false; send({ t: 'done', ms: performance.now() - T0 }); } };
const chunk = (n) => { const t = performance.now(), ch = radio.render(n), jingle = !!radio.itemAt(radio.item).jingle; send({ t: 'chunk', gen, ch, song: radio.itemAt(radio.item).name, jingle, ms: performance.now() - t }, ch); };
self.onmessage = (e) => {
  const m = e.data; if (m.t === 'init') { ({ sr, low, csr } = m); if (m.plan) plan(); T0 = performance.now(); on = true; setTimeout(loop, 0); }
  else if (m.t === 'want') { const a = jobs.filter((q) => q.key === m.key); if (a.length) { jobs = jobs.filter((q) => q.key !== m.key); jobs.unshift(...a); } }
  else if (m.t === 'radio') { if (!radio || radio.sr !== m.sr) radio = new Radio(m.sr); gen = m.gen; radio.tune(m.i, m.sec); for (let i = 0; i < m.pre; i++) chunk(m.n); }
  else if (m.t === 'ir') { csr = m.csr; jobs.unshift({ key: 'ir', v: 0 }); if (!on) { on = true; setTimeout(loop, 0); } }
  else if (m.t === 'more') { if (m.gen === gen && radio) chunk(m.n); }
  else if (m.t === 'free' && radio) { radio.bank.clear(); }
};
