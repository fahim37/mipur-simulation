// Test page: paints tiles of a few levels side by side to judge the map drawing and time it.
import bytes from '../../assets/map/mirpur.dhk'; import { MapData } from '../../src/map/mapdata.js'; import { Painter, tileData, T, PAD } from '../../src/ui/tilepaint.js';
try {
  const map = new MapData(bytes), P = new Painter(tileData(map), 1), out = []; document.body.style.cssText = 'margin:0;background:#000;display:flex;flex-wrap:wrap;gap:4px';
  window.G = { P, map, info: () => out, one: (L, x, z) => { const c = document.createElement('canvas'); c.width = c.height = T + PAD * 2; const g = c.getContext('2d', { alpha: false, willReadFrequently: true }), W = T / 2 ** L; let t = performance.now(); P.paint(g, L, Math.floor(x / W), Math.floor(z / W)); g.getImageData(0, 0, 1, 1); out.push([L, +(performance.now() - t).toFixed(1)]); document.body.append(c); } };
  window.__ready = 1;
} catch (e) { window.__err = e.stack; }
