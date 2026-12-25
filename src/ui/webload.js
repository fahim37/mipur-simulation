// Loader of the web build (node tools/build.mjs --web). A worker (webfetch.js) brings the files; as soon as the script, the map and the letters are there the game starts, and pictures and models follow while it builds the city. Phones get the small pictures.
// window.WEB = { A: files by number, M: list from the build, pick: the tier that was chosen, get(i): a file that may still be on its way (await it, once) }. The game's modules read WEB when WEB.go() runs.
import { pickTier } from '../core/tier.js'; import code from './webfetch.js?worker'; import { watch } from './fresh.js';
const W = window.WEB, M = W.M, B = window.BOOT, low = (W.pick = pickTier()).tier === 'low', wait = (ms) => new Promise((r) => setTimeout(r, ms)), store = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch { return null; } };
// M.f: [number, kind, path, bytes, bytes on the wire, phone's path, bytes, bytes on the wire, 1 = later, arrays that travel as differences (thin() in tools/build.mjs), 1 = needed before the game can start, also there as .br]
const jobs = M.f.map((f) => { const p = low && f[5]; return { i: f[0], k: f[1], u: p ? f[5] : f[2], n: p ? f[6] : f[3], z: p ? f[7] : f[4], late: f[8], R: f[9], first: f[10], br: f[11] }; }), js = { i: 'js', k: 'js', u: M.js[0], n: M.js[1], z: M.js[2], first: 1, br: M.js[3] }, order = (j) => (j.i === 'js' ? 0 : j.k === 'dhk' ? 1 : 2), now = [js, ...jobs.filter((j) => !j.late)].sort((a, b) => order(a) - order(b)), size = new Map(now.map((j) => [j.i, j])), sum = now.reduce((a, j) => a + j.z, 0); W.bytes = sum;
const TXT = { bn: 'নামছে', en: 'Downloading' }, SAY = { slow: { bn: 'নেট ধীর, চেষ্টা চলছে', en: 'Slow connection, still trying' }, off: { bn: 'নেট নেই, অপেক্ষা করছি', en: 'No connection, waiting' } }, RUN = { bn: 'চালু হচ্ছে', en: 'Starting' };
// The bar: the download's share against the game's own work, from how fast the net is now and how long the start took on this device the last time.
const t0 = performance.now(), work = +store('gj-work') || (low ? 9000 : 4000); let allAt = 0, part = [], share = .5, state = 'on', running = false;
const show = () => { let a = 0; for (const [i, n] of part) { const j = size.get(i); if (j) a += j.z * n / j.n; } const t = performance.now() - t0; if (!running && t > 250 && a > 1e5) { const net = Math.max(200, t * sum / a - work * .6); share = Math.max(.12, Math.min(.85, net / (net + work))); } B.net(a / sum, share, SAY[state] || (a < sum * .999 ? { bn: TXT.bn + ' ' + (a / 1048576).toFixed(1) + ' / ' + (sum / 1048576).toFixed(1) + ' MB', en: TXT.en } : RUN)); };
const asked = new Map(), here = new Map(), bring = (i, d) => { const f = asked.get(i); if (f) { asked.delete(i); f(d); } else here.set(i, d); };
/** Handed out once: the bytes are not kept in memory by whoever imported them. */
W.get = (i) => { let used = false; return { then(ok, no) { if (used) { no(new Error('file ' + i + ' was already used')); return; } used = true; if (here.has(i)) { const d = here.get(i); here.delete(i); ok(d); } else asked.set(i, ok); } }; };
const url = URL.createObjectURL(new Blob([code], { type: 'text/javascript' })), wk = new Worker(url); let left = now.filter((j) => j.first).length, giveTo = null; const post = () => wk.postMessage({ base: document.baseURI, jobs: now });
wk.onmessage = ({ data: m }) => {
  if (m.got) { part = m.got; show(); } else if (m.state) { state = m.state; show(); } else if (m.give) giveTo?.(m.give); else if (m.fail) fail(m.fail); else if (m.end) wk.terminate(); else if (m.all) { allAt = performance.now(); try { sessionStorage.removeItem('gj-new'); } catch { /* private window */ } /* only now: a file missing later must not start a circle of reloads */ }
  else if (m.ok !== undefined) { if (m.ok === 'js') js.src = m.u; const j = size.get(m.ok); if (!j) { /* one of the two voice packs */ const f = jobs.find((q) => q.i === m.ok); if (window.G?.voice) G.voice[/story/.test(f.u) ? 'story' : 'bytes'] = m.d; } else if (j.first) { W.A[m.ok] = m.d; if (--left === 0) start().catch(() => fail('net')); } else bring(m.ok, m.d); }
};
/** Runs from the browser's cache, so that Chrome can keep it compiled for the next visit; without a cache from memory. */
const tag = (src, sec) => new Promise((r) => { const s = document.createElement('script'), end = (v) => { clearTimeout(t); if (!v) s.remove(); r(v); }, t = setTimeout(() => end(false), sec * 1000); s.src = src; s.onload = () => end(!!W.go); s.onerror = () => end(false); document.head.append(s); });
async function start() {
  if (!W.go && !await tag(js.src || js.u, 12)) { const u = URL.createObjectURL(new Blob([await new Promise((r) => { giveTo = r; wk.postMessage({ give: 'js' }); })], { type: 'text/javascript' })); if (!await tag(u, 60)) throw new Error('script'); } wk.postMessage({ drop: 1 });
  { const u = new URL(location.href); if (u.searchParams.has('v')) { u.searchParams.delete('v'); history.replaceState(history.state, '', u); } }
  running = true; show(); await wait(30); const t = performance.now(); W.go(); W.go = null; while (!window.__ready && !window.__err) await wait(250); if (window.__err) return; if (allAt && allAt - t < 1500) store('gj-work', Math.round(Math.min(40000, performance.now() - t))); /* only a start that did not wait for the net tells how fast this device is */
  await wait(2500); wk.postMessage({ late: jobs.filter((j) => j.late).sort((a, b) => /story/.test(b.u) - /story/.test(a.u)) /* a new game soon needs the story's voices */ }); W.A = {}; watch(W.v);
}
function fail(why) {
  if (why === 'gone') { // an old page whose files have been replaced: fetch the page itself again, once by itself, then with the button
    let again = true; try { again = !sessionStorage.getItem('gj-new'); sessionStorage.setItem('gj-new', '1'); } catch { again = false; } const fresh = () => { const u = new URL(location.href); u.searchParams.set('v', Date.now().toString(36)); location.replace(u); }; if (again) fresh(); else B.fail('খেলার নতুন সংস্করণ উঠছে। এক মিনিট পরে আবার চেষ্টা করো।', 'A new version of the game is being put online. Try again in a minute.', fresh); return;
  }
  B.fail('নেট কেটে গেছে। যতটুকু নেমেছে, তা থেকে যাবে।', 'The connection was lost. What has arrived is kept.', () => { state = 'on'; if (left === 0 && !running) start().catch(() => fail('net')); post(); show(); }); addEventListener('online', () => document.querySelector('#boot.bad button')?.click(), { once: true });
}
show(); post();
