// Does every shader of a build compile and link? esbuild does not notice shader errors; a broken ground shader shows as a white floor. node tools/shadercheck.mjs <build.html> [high|low ...]   exit code 1 when one fails
import { launch } from './browser.mjs'; import { pathToFileURL } from 'node:url'; import path from 'node:path';
const [, , file = 'dist/index.html', ...T] = process.argv, b = await launch({ width: 640, height: 360 }); let bad = 0;
for (const q of T.length ? T : ['high', 'low']) {
  const p = await b.newPage(); let n = 0; const say = (t) => { bad++; if (n++ < 6) console.log(q, t.slice(0, 1200)); }; p.on('pageerror', e => say('page: ' + e.message)); p.on('console', m => /^(LINK|SHADER) /.test(m.text()) && say(m.text()));
  await p.evaluateOnNewDocument(() => { const P = WebGL2RenderingContext.prototype, l = P.linkProgram, a = P.attachShader, m = new WeakMap(); window.__links = 0; P.attachShader = function (p, s) { (m.get(p) || m.set(p, []).get(p)).push(s); a.call(this, p, s); };
    P.linkProgram = function (p) { l.call(this, p); window.__links++; if (this.getProgramParameter(p, this.LINK_STATUS)) return; console.error('LINK ' + this.getProgramInfoLog(p)); for (const s of m.get(p) || []) { const g = this.getShaderInfoLog(s); if (g) { const n = +(g.match(/0:(\d+)/) || [])[1]; console.error('SHADER ' + g.slice(0, 400) + ' >> ' + this.getShaderSource(s).split('\n').slice(n - 1, n).join('').slice(0, 600)); } } }; });
  await p.goto(pathToFileURL(path.resolve(file)).href + `?q=${q}&still&fixed&new&sd=1&at=400,1000,0`); await p.waitForFunction('window.__ready||window.__err', { timeout: 90000 }); const r = await p.evaluate(() => { if (!window.__err) for (let i = 0; i < 3; i++) G.draw(.016); return { err: window.__err && String(window.__err), links: window.__links }; }); if (r.err) say('boot: ' + r.err); console.log(q, r.links, 'programs,', n ? n + ' errors' : 'all fine'); await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
