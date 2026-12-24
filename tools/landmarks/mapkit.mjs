// Loads the packed map in node for the landmark tools: ground kind anywhere, metro path, buildings.
import { readFileSync } from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { build } from 'esbuild';
export const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
export async function bundle(code) { const r = await build({ stdin: { contents: code, resolveDir: root }, bundle: true, write: false, format: 'esm', platform: 'node', loader: { '.json': 'json' }, logLevel: 'error' }); return import('data:text/javascript;base64,' + Buffer.from(r.outputFiles[0].text).toString('base64')); }
export async function loadMap() {
  const m = await bundle("export * from './src/map/mapdata.js'; export * from './src/map/graph.js'; export { kindGrid, gridAt } from './src/world/grid.js';"), map = new m.MapData(new Uint8Array(readFileSync(path.join(root, 'assets/map/mirpur.dhk')))), G = new Map();
  const kind = (x, z) => { const cx = Math.floor(x / 256), cz = Math.floor(z / 256), k = map.idx(cx, cz); if (k < 0) return 255; let g = G.get(k); if (!g) G.set(k, g = m.kindGrid(map, k)); return m.gridAt(g, x - cx * 256, z - cz * 256); };
  return { m, map, kind };
}
