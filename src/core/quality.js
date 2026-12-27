// Picks a render path for the device. ?q=high|low (medium)|lite (low) overrides it, see tier.js.
import { pickTier } from './tier.js';
export const url = new URLSearchParams(typeof location === 'undefined' ? '' : location.search);
export function detect(force) {
  const { tier, touch, gpu, strong, weak, lite, auto } = (!force && globalThis.WEB?.pick) || pickTier(force);
  const Q = tier === 'high'
    ? { tier, layer: 1024, facade: 512, atlas: 1, casc: [{ r: 26, n: 2048, every: 1 }, { r: 95, n: 2048, every: 2 }, { r: 380, n: 2048, every: 12 }], msaa: 4, post: true, px: 2.3e6, dprMax: 1.5, aniso: 8, lm: 512, view: 1500, near: 230, detail: 170, crowd: 1, traffic: 1 }
    : lite ? { tier, layer: 512, facade: 256, atlas: 0.5, casc: [{ r: 24, n: 1024, every: 1 }, { r: 115, n: 768, every: 10 }], msaa: 0, post: false, px: 0.6e6, dprMax: 2.2, aniso: 2, lm: 256, view: 410, near: 100, detail: 52, crowd: 0.28, traffic: 0.34 }
    : { tier, layer: 512, facade: 256, atlas: 0.5, casc: [{ r: 24, n: 1024, every: 1 }, { r: 130, n: 1024, every: 6 }], msaa: 0, post: false, px: strong ? 1.5e6 : weak ? 0.7e6 : 0.95e6, dprMax: 2.2, aniso: 3, lm: 256, view: strong ? 750 : weak ? 460 : 560, near: 130, detail: 70, crowd: weak ? 0.35 : 0.45, traffic: weak ? 0.4 : 0.5 };
  Q.touch = touch; Q.gpu = gpu; Q.low = tier === 'low'; Q.strong = strong; Q.weak = weak; Q.lite = !!lite; Q.auto = !!auto; return Q;
}
