// node tools/ui/shots.mjs outDir "844x390@2t,1280x720" name=js name=js ...   One browser, many screens. t = touch phone. bg=white in the js changes the backdrop.
import { launch } from '../browser.mjs'; import { pathToFileURL } from 'node:url'; import path from 'node:path';
const [out, sizes, ...jobs] = process.argv.slice(2), b = await launch({ width: 1280, height: 720 }); let bad = 0;
for (const z of sizes.split(',')) {
  const [, w, h, d = 1, t] = /^(\d+)x(\d+)(?:@([\d.]+))?(t)?$/.exec(z), p = await b.newPage(); p.on('pageerror', (e) => { bad++; console.log('[pageerror]', e.message); }); p.on('console', (m) => { if (m.type() === 'error') { bad++; console.log('[error]', m.text().slice(0, 400)); } });
  await p.setViewport({ width: +w, height: +h, deviceScaleFactor: +d, isMobile: !!t, hasTouch: !!t }); await p.goto(pathToFileURL(path.resolve('dist/ui.html')).href + (t ? '?touch' : '')); await p.waitForFunction('window.__ready || window.__err', { timeout: 60000 }); const e = await p.evaluate(() => window.__err); if (e) { console.log(e); break; }
  for (const j of jobs) { const i = j.indexOf('='), n = j.slice(0, i), r = await p.evaluate((s) => (0, eval)('(async()=>{' + s + '})()'), j.slice(i + 1)).catch((x) => 'ERR ' + x.message); if (r != null) console.log(n, z, JSON.stringify(r)); await new Promise((q) => setTimeout(q, 700)); await p.screenshot({ path: path.join(out, `${n}_${w}x${h}.jpg`), type: 'jpeg', quality: 86 }); }
  await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
