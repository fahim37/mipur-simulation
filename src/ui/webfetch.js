import { fat } from './fat.js';
// Runs in a worker for the web build: fetches files with progress, notices a silent line, tries again. The page may be busy starting the game meanwhile without holding up a download.
// In:  { base, jobs, soon } start or go on (soon: the real pictures, after everything the start needs); { late: jobs }; { give: i } hand over file i again from memory.   Out: { got: [n, bytes] }, { ok: i, d }, { fail: 'gone' | 'net' }, { state: 'slow' | 'off' | 'on' }, { all: 1 }
const wait = (ms) => new Promise((r) => setTimeout(r, ms)), have = new Set(), keep = {}, part = new Map(); let base = '', err = null, noBr = false /* the server has no rule for .br files: take the others */, heard = Date.now(), busy = false, state = 'on', told = 0;
const say = (s) => { if (s !== state) { state = s; postMessage({ state: s }); } }, got = (force) => { const t = Date.now(); if (!force && t - told < 60) return; told = t; postMessage({ got: [...part] }); };
setInterval(() => { if (busy && state === 'on' && Date.now() - heard > 5000) say('slow'); }, 1000);
class Gone extends Error {}
/** One file, whole and of the right length, or an error. A line that stays silent for 15 s counts as broken. */
async function get(j, fresh) { const br = j.br && !noBr;
  const c = new AbortController(); let t = setTimeout(() => c.abort(), 20000), o = 0; const alive = () => { heard = Date.now(); say('on'); clearTimeout(t); t = setTimeout(() => c.abort(), 15000); };
  try {
    const r = await fetch(new URL(br ? j.u + '.br' : j.u, base), { signal: c.signal, cache: fresh ? 'reload' : 'default', priority: j.first ? 'high' : 'auto' }); if (br && !(r.ok && r.headers.get('content-encoding') === 'br')) { if (r.status < 500) { noBr = true; c.abort(); return get(j, false); } } if (r.status === 404 || r.status === 410) throw new Gone(); if (!r.ok) throw new Error(r.status); let u;
    if (r.body?.getReader) { u = new Uint8Array(j.n); const rd = r.body.getReader(); for (;;) { const { done, value } = await rd.read(); if (done) break; alive(); if (o + value.length > j.n) throw new Error('longer than expected'); u.set(value, o); o += value.length; if (!j.late || j.late === 3) { part.set(j.i, o); got(); } } } else { u = new Uint8Array(await r.arrayBuffer()); o = u.length; } if (o !== j.n) throw new Error('cut off');
    if (j.quiet) return; if (j.R) fat(u, j.R); have.add(j.i); part.set(j.i, j.n); got(true); if (j.k === 'js') { keep[j.i] = u; postMessage({ ok: j.i, u: br ? j.u + '.br' : j.u }); } else if (j.k === 'webp') postMessage({ ok: j.i, d: new Blob([u], { type: 'image/webp' }) }); else postMessage({ ok: j.i, d: u }, [u.buffer]);
  } finally { clearTimeout(t); }
}
async function sure(j, tries = 5) { for (let n = 0; ; n++) try { return await get(j, n > 0); } catch (e) { if (e instanceof Gone && n || n >= tries - 1) throw e; await wait(400 * 2 ** n + Math.random() * 300); if (!navigator.onLine) { if (!j.late) say('off'); await Promise.race([new Promise((r) => addEventListener('online', r, { once: true })), wait(3500)]); } } }
const pool = (Q, n) => Promise.all(Array.from({ length: n }, async () => { while (Q.length && !err) { const j = Q.shift(); try { await sure(j); } catch (e) { err ||= e; } } }));
let fine = null; /* the real pictures: never given up, and no reason to stop the game */
const pictures = async (Q) => { let gone = false; await Promise.all(Array.from({ length: 5 }, async () => { while (Q.length && !gone) { const j = Q.shift(); try { await sure(j); } catch (e) { if (e instanceof Gone) { gone = true; postMessage({ gone: 1 }); } else { Q.push(j); await wait(5000); } } } })); };
onmessage = async ({ data: m }) => {
  if (m.give !== undefined) return postMessage({ give: keep[m.give] }); if (m.drop) { for (const k in keep) delete keep[k]; return; }
  if (m.late) { await fine; for (const j of m.late) await sure(j, 8).catch(() => { /* the game goes on without it: voices stay as text */ }); postMessage({ end: 1 }); return; }
  if (busy) return; busy = true; base = m.base; err = null; heard = Date.now(); const L = m.jobs.filter((j) => !have.has(j.i)); await pool(L.filter((j) => j.first), 8); if (!err) await pool(L.filter((j) => !j.first), 8); busy = false; postMessage(err ? { fail: err instanceof Gone ? 'gone' : 'net' } : { all: 1 }); if (!err) fine ??= pictures(m.soon);
};
