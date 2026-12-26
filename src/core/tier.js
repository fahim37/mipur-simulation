// Which picture quality suits this device. Used by quality.js and, in the web build, by the loader, which fetches smaller pictures for phones (src/ui/webload.js).
// Three levels: high; medium (tier 'low': one pass, small pictures); low (tier 'low' and lite: the same look with fewer points, no smoothed edges, less far away). On a phone they are richer, normal and lighter versions of the phone picture.
// ?q=high|low|lite decides outright; q=low is the MEDIUM level (older than the third one, and what all the tests use).
export const LOST = 'mirpur-lost-lv'; // { l: 'mid' | 'low', t, s: the setting it was seen with }: the graphics card was taken away at the level above, see lost.js
export const SLOW = 'mirpur-slow'; // { l: 'mid' | 'low', t }: "auto" was too much for this computer the last time, see adapt.js
/** What the name of the graphics chip promises, on a computer: 'low', 'mid' or 'high'. */
export function levelOf(gpu, mem = 8) {
  const g = gpu.replace(/\((tm|r)\)/gi, ''), soft = /swiftshader|llvmpipe|software|basic render/i.test(g), intel = /intel/i.test(g), arc = /\barc\b/i.test(g);
  if (soft || intel && !/arc|xe|iris/i.test(g)) return 'low'; // HD and UHD Graphics
  const shared = intel && !(arc && /\b[ab]\d{3}/i.test(g)) || /radeon.*graphics/i.test(g) || /vega (3|6|7|8|9|10|11)\b/i.test(g), /* part of the processor, uses the ordinary memory */ small = /geforce (mx ?\d+|gt \d+|\d{3}mx?\b|gtx [67][0-6]0m?\b|gtx 9[56]0m)/i.test(g) || /radeon.*\b(r[57] m\d+|5[1-5]0x?)\b/i.test(g);
  return shared && mem <= 4 ? 'low' : shared || small ? 'mid' : 'high';
}
export function pickTier(force) { // force or ?q= decide outright
  const q = new URLSearchParams(typeof location === 'undefined' ? '' : location.search).get('q'), touch = matchMedia('(pointer: coarse)').matches, coarse = touch || navigator.maxTouchPoints > 1, small = Math.min(screen.width, screen.height) < 820; let gpu = '', none = false;
  try { const g = document.createElement('canvas').getContext('webgl2'), e = g?.getExtension('WEBGL_debug_renderer_info'); none = !g; gpu = (e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g?.getParameter(g.RENDERER)) || ''; g?.getExtension('WEBGL_lose_context')?.loseContext(); } catch { /* fall through */ }
  const get = (k) => { try { return JSON.parse(localStorage.getItem(k) || '{}') || {}; } catch { return {}; } }, mem = navigator.deviceMemory || 8, soft = /swiftshader|llvmpipe|software|basic render/i.test(gpu), mobile = (coarse && small) || /adreno|mali|powervr|xclipse|videocore|immortalis/i.test(gpu), set = get('mirpur-set-1').graphics || '', forced = force || q;
  let level = forced ? (forced === 'high' ? 'high' : forced === 'lite' ? 'low' : 'mid') : /^(high|mid|low)$/.test(set) ? set : ''; const auto = !level && !mobile;
  if (auto) { level = levelOf(gpu, mem); const s = get(SLOW); if (Date.now() - (s.t || 0) < 2.6e9 && (s.l === 'low' || s.l === 'mid' && level === 'high')) level = s.l; if (none) level = 'low'; /* no 3D at all just now: should it come back, begin with little */ }
  if (!forced && !mobile) { const o = get(LOST); if (o.s === set && Date.now() - (o.t || 0) < 864e5 && (o.l === 'low' || o.l === 'mid' && level === 'high')) level = o.l; }
  const tier = level === 'high' && (forced || !mobile) ? 'high' : 'low', lite = tier === 'low' && level === 'low' && (!mobile || forced === 'lite');
  const strong = tier === 'low' && !lite && !/^(low|mid)$/.test(set) && (mobile && set === 'high' || /adreno.*(7[3-9]\d|8\d\d)|apple|xclipse|mali-g7(1[05]|2)|immortalis/i.test(gpu)), weak = tier === 'low' && !lite && !strong && (mobile && set === 'low' || soft || set !== 'mid' && (mem <= 3 || /adreno.*\b([3-5]\d\d|6[01]\d)\b|mali-(t|g3|g5[12]\b)|powervr (sgx|rogue ge8)/i.test(gpu)));
  return { tier, coarse, touch, gpu, strong, weak, lite, auto };
}
