// Loader of the web build (node tools/build.mjs --web). Fetches the game's files with real progress, tries again when the net drops, gives phones the small pictures, then starts the game.
// window.WEB = { A: files by number, M: list from the build, pick: the tier that was chosen }. The game's modules read WEB.A when WEB.go() runs.
import { pickTier } from '../core/tier.js';
const W = window.WEB, M = W.M, B = window.BOOT, low = (W.pick = pickTier()).tier === 'low', TXT = { bn: 'নামছে', en: 'Downloading' }, wait = (ms) => new Promise((r) => setTimeout(r, ms));
// M.f: [number, kind, path, bytes, bytes on the wire, phone's path, bytes, bytes on the wire, 1 = later, arrays that travel as differences (thin() in tools/build.mjs)]
const jobs = M.f.map((f) => { const p = low && f[5]; return { i: f[0], k: f[1], u: p ? f[5] : f[2], n: p ? f[6] : f[3], z: p ? f[7] : f[4], late: f[8], R: f[9], got: 0 }; }), now = jobs.filter((j) => !j.late), js = { u: M.js[0], n: M.js[1], z: M.js[2], got: 0 }, all = [...now, js], sum = all.reduce((a, j) => a + j.z, 0);
W.bytes = sum; B.from = .72; const show = () => { let a = 0; for (const j of all) a += j.z * Math.min(1, j.got / j.n); B.put(a / sum * B.from, { bn: TXT.bn + ' ' + (a / 1048576).toFixed(1) + ' / ' + (sum / 1048576).toFixed(1) + ' MB', en: TXT.en }, .4); };
const fat = (u, R) => { for (const [o, n, z, lag, zz] of R) { const s = u.slice(o, o + n * z), T = z === 1 ? Uint8Array : z === 2 ? Uint16Array : Uint32Array, d = new T(n); for (let c = 0; c < z; c++) for (let i = 0, k = c * n, sh = c * 8; i < n; i++) d[i] |= s[k + i] << sh; if (zz) for (let i = 0; i < n; i++) d[i] = (d[i] >>> 1) ^ -(d[i] & 1); if (lag) for (let i = lag; i < n; i++) d[i] += d[i - lag]; u.set(new Uint8Array(d.buffer), o); } };
class Gone extends Error {}
/** One file, whole and of the right length, or an error. A silent line counts as broken after 15 s. */
async function get(j, fresh) {
  const c = new AbortController(); let t = setTimeout(() => c.abort(), 20000); const alive = () => { clearTimeout(t); t = setTimeout(() => c.abort(), 15000); }; j.got = 0;
  try {
    const r = await fetch(j.u, { signal: c.signal, cache: fresh ? 'reload' : 'default' }); if (r.status === 404 || r.status === 410) throw new Gone(); if (!r.ok) throw new Error(r.status); let out;
    if (r.body?.getReader) { const u = new Uint8Array(j.n), rd = r.body.getReader(); let o = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; alive(); if (o + value.length > j.n) throw new Error('longer than expected'); u.set(value, o); o += value.length; j.got = o; if (!j.late) show(); } if (o !== j.n) throw new Error('cut off'); out = u; } else { out = new Uint8Array(await r.arrayBuffer()); if (out.length !== j.n) throw new Error('cut off'); }
    if (j.R) fat(out, j.R); j.got = j.n; W.A[j.i] = j.k === 'webp' ? new Blob([out], { type: 'image/webp' }) : out; /* pictures leave the script's memory */ j.ok = true;
  } finally { clearTimeout(t); }
}
const NONET = { bn: 'নেট নেই, অপেক্ষা করছি', en: 'No connection, waiting' };
async function sure(j, tries = 5) { for (let n = 0; ; n++) try { return await get(j, n > 0); } catch (e) { if (e instanceof Gone && n) throw e; if (n >= tries - 1) throw e; await wait(400 * 2 ** n + Math.random() * 300); if (!navigator.onLine) { if (!j.late) B.put(0, NONET); await Promise.race([new Promise((r) => addEventListener('online', r, { once: true })), wait(3500)]); } } }
const script = async () => { for (let n = 0; ; n++) { const ok = await new Promise((r) => { const s = document.createElement('script'); s.src = js.u; s.async = true; s.onload = () => r(!!W.go); s.onerror = () => { s.remove(); r(false); }; document.head.append(s); }); if (ok) { js.got = js.n; js.ok = true; show(); return; } if (n >= 4) throw new Error('script'); await wait(500 * 2 ** n); } };
async function run() {
  show(); const Q = now.filter((j) => !j.ok), code = js.ok ? null : script().then(() => null, (e) => e); let err = null; await Promise.all(Array.from({ length: 5 }, async () => { while (Q.length && !err) { const j = Q.shift(); try { await sure(j); if (j.k === 'woff2' && !W.font) W.font = 1; } catch (e) { err ||= e; } } })); err ||= await code;
  if (err) { // an old page whose files have been replaced: fetch the page itself again, once
    if (err instanceof Gone) { let again = true; try { again = !sessionStorage.getItem('gj-new'); sessionStorage.setItem('gj-new', '1'); } catch { again = false; } if (again) { const u = new URL(location.href); u.searchParams.set('v', Date.now().toString(36)); location.replace(u); return; } }
    B.fail('নেট কেটে গেছে। যতটুকু নেমেছে, তা থেকে যাবে।', 'The connection was lost. What has arrived is kept.', run); addEventListener('online', () => document.querySelector('#boot.bad button')?.click(), { once: true }); return;
  }
  try { sessionStorage.removeItem('gj-new'); } catch { /* private window */ } B.put(B.from, { bn: 'চালু হচ্ছে', en: 'Starting' }, .3, .02); await wait(30); W.go(); W.go = null;
  while (!window.__ready && !window.__err) await wait(400); await wait(2500); for (const j of jobs) if (j.late && !window.__err) { try { await sure(j, 8); if (window.G?.voice) G.voice.bytes = W.A[j.i]; } catch { /* the game goes on without it: voices stay as text */ } } W.A = {};
}
run();
