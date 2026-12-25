// Shared headless Chrome launcher. At most three run at once across all workers: this PC has 16 GB of RAM and one GPU.
import puppeteer from 'puppeteer-core';
import { mkdirSync, rmSync, statSync, writeFileSync, readFileSync } from 'node:fs';
import { tmpdir, freemem } from 'node:os'; import path from 'node:path';
export const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const SLOTS = 3, dir = path.join(tmpdir(), 'mirpur-gpu'); mkdirSync(dir, { recursive: true });
const alive = (pid) => { try { process.kill(pid, 0); return true; } catch { return false; } };
async function slot() {
  for (let t = 0; ; t++) {
    for (let i = 0; i < SLOTS; i++) {
      const d = path.join(dir, 's' + i);
      try { mkdirSync(d); writeFileSync(path.join(d, 'pid'), String(process.pid)); return d; } catch { /* taken */ }
      try { const p = +readFileSync(path.join(d, 'pid'), 'utf8'); if (p > 0 ? !alive(p) : Date.now() - statSync(d).mtimeMs > 5000) rmSync(d, { recursive: true, force: true }); } catch { try { if (Date.now() - statSync(d).mtimeMs > 5000) rmSync(d, { recursive: true, force: true }); } catch { /* gone */ } }
    }
    if (t === 8) console.log('waiting for a free browser slot...'); await new Promise(r => setTimeout(r, 400));
  }
}
export async function launch({ width = 1280, height = 720, gpu = true, extra = [] } = {}) {
  const d = await slot(); let held = true; const free = () => { if (!held) return; held = false; try { if (+readFileSync(path.join(d, 'pid'), 'utf8') === process.pid) rmSync(d, { recursive: true, force: true }); } catch { /* gone */ } }; /* once only: the slot may belong to somebody else by now */
  for (let t = 0; freemem() < 2.5e9 && t < 60; t++) { if (!t) console.log('waiting for free memory...'); await new Promise(r => setTimeout(r, 1000)); }
  process.on('exit', free);
  try {
    const b = await puppeteer.launch({ executablePath: CHROME, headless: true, protocolTimeout: 300000, defaultViewport: { width, height, deviceScaleFactor: 1 },
      args: ['--no-first-run', '--no-default-browser-check', '--mute-audio', '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required', `--window-size=${width},${height}`,
        ...(gpu ? ['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11', '--disable-frame-rate-limit', '--disable-gpu-vsync'] : []), ...extra] });
    b.on('disconnected', free); return b;
  } catch (e) { free(); throw e; }
}
