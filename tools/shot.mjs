// node tools/shot.mjs page.html out.png "query" WxH "js to run" ...   Waits for window.__ready, reports window.__err. Each js string gives one picture.
import { launch } from './browser.mjs'; import { pathToFileURL } from 'node:url'; import path from 'node:path';
const [page, out, query = '', size = '1280x720', ...js] = process.argv.slice(2), [w, h] = size.split('x').map(Number), t0 = Date.now();
const b = await launch({ width: w, height: h }), p = await b.newPage(); if (process.env.MOBILE) await p.setViewport({ width: w, height: h, deviceScaleFactor: +process.env.MOBILE, isMobile: true, hasTouch: true });
p.on('console', m => { const t = m.text(); if (!/GPU stall|GL Driver Message/.test(t)) console.log('[page]', m.type(), t.slice(0, +process.env.LONG || 900)); }); p.on('pageerror', e => console.log('[pageerror]', e.message));
let code = 0; try {
  await p.goto(pathToFileURL(path.resolve(page)).href + '?' + query); await p.waitForFunction('window.__ready || window.__err', { timeout: 90000 });
  const err = await p.evaluate(() => window.__err); if (err) { console.log('BOOT ERROR', String(err).slice(0, 3000)); code = 1; }
  else { const list = js.length ? js : ['']; for (let i = 0; i < list.length; i++) { if (list[i]) { const r = await p.evaluate(s => { const v = (0, eval)('(async()=>{' + s + '})()'); return v; }, list[i]); if (r != null) console.log(JSON.stringify(r)); } const f = list.length > 1 ? out.replace(/\.(png|jpg)$/, `_${i}.$1`) : out; await p.screenshot({ path: f, ...(f.endsWith('jpg') ? { type: 'jpeg', quality: 88 } : {}) }); }
    if (await p.evaluate(() => !!window.G?.info)) console.log(JSON.stringify(await p.evaluate(() => window.G.info()))); }
} catch (e) { console.log('FAILED', e.message); code = 1; }
await b.close(); console.log('took', ((Date.now() - t0) / 1000).toFixed(1) + 's'); process.exit(code);
