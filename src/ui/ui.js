// The interface. createUI() builds the page parts once; the game calls ui.update(state, dt) every frame.
//
//   const ui = createUI({ map, Q, actions, canvas, keys });     map may be null at first (loading screen), then ui.setMap(map)
//   ui.update(state, dt); ui.toast(text, { icon, kind, sub, id, time }); ui.subtitle(who, text, sec); ui.banner({ title, bn, sub, kind, reward, time });
//   ui.prompt(id, { key, text, action } | null); ui.zone(en, bn); ui.fade(to, sec); ui.setLoading(0..1, text);   1 takes the loading screen away
//   ui.open('pause'|'map'|'phone'|'title'|'shop'|'settings'|'controls'|'credits', data); ui.close(); ui.isOpen() -> name or ''; ui.toggle(name, data)
//   ui.data({ jobs, contacts, messages, radio, rides })          lists for the phone, any time, any subset
//   ui.touch  { mx, my, lookX, lookY, down, tap }                 my = 1 forward, -1 back; in a car the pedals drive my, and down.gas / down.brake are set too
// Any text may be a string or { bn, en }. While a screen is open it reads keys, pad and touch by itself and hides key presses from the game
// (the phone lets everything but arrows, Enter, Escape and its own key through, so you can walk and use it).
import { loadFonts } from './fonts.js'; import { Hud } from './hud.js'; import { Pins } from './pins.js'; import { Tiles } from './tiles.js'; import { WorldMap } from './worldmap.js'; import { Touch } from './touch.js'; import { Phone } from './phone.js'; import { Title, Loading, Sheet, Shop } from './menus.js'; import { DEFAULTS } from './settings.js'; import { KEYS } from './keys.js'; import { el, opt, clamp } from './text.js'; import { canvas as mk } from './paint.js';
/** A plain message about money or the police gets the right sign by itself. */
const KIND = (t) => { const s = typeof t === 'string' ? t : (t?.bn || '') + ' ' + (t?.en || ''); return /৳/.test(s) ? { icon: 'cash', kind: 'money' } : /পুলিশ|police/i.test(s) ? { icon: 'cop', kind: 'police' } : {}; };
const ALIAS = { pause: ['sheet', 'game'], map: ['sheet', 'map'], settings: ['sheet', 'settings'], controls: ['sheet', 'controls'], credits: ['sheet', 'credits'] };
export function createUI({ map = null, Q = {}, actions = {}, canvas = null, keys = KEYS, root: host = document.body } = {}) {
  let meta = document.querySelector('meta[name=viewport]'); if (!meta) { meta = el('meta'); meta.name = 'viewport'; meta.content = 'width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no,interactive-widget=overlays-content'; document.head.append(meta); }
  const root = el('div', '', null, host); root.id = 'ui'; root.lang = 'en'; const fonts = loadFonts(), low = !!(Q.low ?? Q.tier === 'low'), set = { ...DEFAULTS, ...(actions.getSettings?.() || {}) };
  const x = { root, set, low, actions, keys, state: null, cur: null, map: null, zones: [], wm: null, touchable: !!Q.touch || navigator.maxTouchPoints > 0, hudScale: () => clamp(set.hudSize || 1, .6, 1.6), promptChange: () => touch.hints(hud.wants('enter'), hud.wants('action')), used: () => { mode(true); touch.sensor(); }, stats: actions.stats,
    sound: (n) => actions.sound?.(n), buzz: () => { if (set.buzz) try { navigator.vibrate?.(9); } catch { /* not allowed yet */ } }, covered: () => !!x.cur && x.cur.kind !== 'phone' && x.cur.kind !== 'shop', toast: (t, o) => hud.toast(t, o),
    setS(k, v) { set[k] = v; actions.setSetting?.(k, v); apply(); if (k === 'full' && window.BOOT?.touch) v ? BOOT.full() : document.fullscreenElement && document.exitFullscreen?.().catch(() => {}); }, open: (k, d) => open(k, d, true), close: (quiet) => close(quiet),
    focusFirst(sel) { const r = x.cur?.r; if (!r) return; const e = (sel && r.querySelector(sel)) || r.querySelector('nav.menu button,main [tabindex="0"],main button,.ph-scr button,.it button'); if (e && byKeys) e.focus({ preventScroll: true }); else r.focus?.({ preventScroll: true }); },
    zoneAt(px, pz) { let b = null, bd = 1e9; for (const q of x.zones) { if (q[4] < 1) continue; const d = Math.hypot(q[2] - px, q[3] - pz) * (q[4] === 3 ? .85 : q[4] === 1 ? 1.15 : 1); if (d < bd) { bd = d; b = q; } } return b; },
    grab(cb) { shot = cb; if (performance.now() - lastUpdate > 300) { shot = null; cb(null); } } };
  const hud = new Hud(root, x), touch = new Touch(root, x), pins = new Pins(hud.r, x), layer = el('div', 'screens', null, root), black = el('div', 'fade', '', root); root.insertBefore(hud.ban, layer); let tiles = null, byKeys = !Q.touch, shot = null, lastUpdate = 0, raf = 0, openedAt = 0, padShut = 0, lastTouch = -1e9;
  const S = { phone: new Phone(x), title: new Title(x), loading: new Loading(x), sheet: new Sheet(x), shop: new Shop(x) }; for (const k in S) { S[k].r.tabIndex = -1; S[k].name = k; }

  function mode(t) { if (t) lastTouch = performance.now(); if (root.classList.contains('t') !== t) { root.classList.toggle('t', t); hud.touch(t); scale(); } if (t) keysOn(false); }
  function keysOn(v) { byKeys = v; root.classList.toggle('k', v); }
  function scale() {
    const w = innerWidth, h = innerHeight, t = root.classList.contains('t'), s = t ? clamp(Math.min(w, h) / 390, .92, 1.5) : clamp(Math.min(w / 1280, h / 720) ** .86, .62, 2.8); document.documentElement.style.fontSize = 10 * s + 'px'; root.classList.toggle('tall', h > w); root.classList.toggle('short', h < 520);
    root.style.setProperty('--hs', x.hudScale()); root.style.setProperty('--ts', clamp(set.touchSize || 1, .7, 1.4)); hud.layout(); x.cur?.fit?.(); if (x.cur === S.phone) S.phone.wall();
  }
  function apply() { opt.bn = !!set.bnNum; root.classList.toggle('lefty', !!set.lefty); root.classList.toggle('sbtn', set.steer === 'buttons'); root.classList.toggle('stilt', set.steer === 'tilt'); root.classList.toggle('l-bn', set.lang === 'bn'); root.classList.toggle('l-en', set.lang === 'en'); touch.sensor(); root.classList.toggle('nosub', set.subtitles === false); scale(); }
  function setMap(m) { if (!m || x.map) return; x.map = m; x.zones = m.h.zones; tiles = new Tiles(m, { low, k: Math.min(2, Math.max(1, (devicePixelRatio || 1) * .9)) }); fonts.then(() => { x.wm = new WorldMap(tiles, x); hud.setMap(tiles); }); }

  function open(kind, data, inside) {
    let [k, tab] = ALIAS[kind] || [kind]; const now = performance.now(); if (!S[k]) return; void inside; if (k === 'phone' && !data && now - (hud.msgAt ?? -1e9) < 7000) { hud.msgAt = -1e9; data = { app: 'people' }; } /* straight to the message that has just come */ if (k === 'sheet') data = { tab: data?.tab || tab, from: data && 'from' in data ? data.from : x.cur === S.title ? 'title' : null, ...data };
    if (k === 'sheet' && x.cur === S.sheet && S.sheet.asked === kind) return; const was = x.cur; if (was) { was.close?.(); if (was !== S[k]) was.r.classList.remove('show'), was.r.remove(); } const s = x.cur = S[k]; s.asked = kind; layer.append(s.r); root.dataset.scr = k; void s.r.offsetWidth; s.r.classList.add('show'); touch.release(); if (document.pointerLockElement) document.exitPointerLock(); openedAt = now; s.open(data); if (k === 'title') s.fit(); fonts.then(() => { if (x.cur === s) s.fit?.(); });
    const stops = k !== 'phone', stopped = !!was && was !== S.phone; if (stops !== stopped) actions.pause?.(stops); actions.cover?.(k === 'sheet'); if (!was) x.sound(k === 'title' || k === 'loading' ? '' : 'ui_ok'); padInit(); if (!raf) raf = requestAnimationFrame(loop);
  }
  function close(quiet) {
    const s = x.cur; if (!s) return; s.close?.(); x.cur = null; actions.cover?.(false); delete root.dataset.scr; const r = s.r; r.classList.remove('show'); setTimeout(() => { if (x.cur !== s) r.remove(); }, s === S.phone || s === S.loading ? 420 : 0); document.activeElement?.blur?.(); if (s !== S.phone) actions.pause?.(false); if (!quiet && s === S.sheet) actions.resume?.();
  }
  function loop() { raf = 0; if (!x.cur) return; raf = requestAnimationFrame(loop); pad(); x.wm?.on && x.wm.frame(); }

  // keys and pad while something is open
  const FOC = 'button:not([disabled]):not([tabindex="-1"]),[tabindex="0"],summary,a[href]', seen = (e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
  function nav(d) {
    keysOn(true); const s = x.cur; if (!s) return; if (d === 'back') { s.back(); return; } const a = document.activeElement, inn = s.r.contains(a) && a !== s.r ? a : null; if ((d === 'prev' || d === 'next') && s === S.sheet) return s.step(d === 'next' ? 1 : -1); if (d === 'ok') { if (inn?.ok) inn.ok(); else inn?.click(); return; } if (inn?.adj && (d === 'left' || d === 'right')) return inn.adj(d === 'right' ? 1 : -1);
    const L = [...s.r.querySelectorAll(FOC)].filter(seen); if (!L.length) return; if (!inn) { x.focusFirst(); if (document.activeElement === a) L[0].focus(); return; } const f = inn.getBoundingClientRect(), v = d === 'up' || d === 'down', sg = d === 'down' || d === 'right' ? 1 : -1; let best = null, bs = 1e9; for (const e of L) { if (e === inn) continue; const b = e.getBoundingClientRect(), main = v ? (sg > 0 ? b.top - f.bottom : f.top - b.bottom) : sg > 0 ? b.left - f.right : f.left - b.right, mid = v ? (b.top + b.bottom - f.top - f.bottom) / 2 * sg : (b.left + b.right - f.left - f.right) / 2 * sg; if (mid <= 2 || main < -Math.min(v ? b.height : b.width, v ? f.height : f.width) * .5) continue; const o0 = v ? Math.max(0, b.left - f.right, f.left - b.right) : Math.max(0, b.top - f.bottom, f.top - b.bottom), side = v ? Math.abs(b.left - f.left) : Math.abs(b.top - f.top), sc = Math.max(0, main) + o0 * 3 + side * .15; if (sc < bs) { bs = sc; best = e; } } if (best) { best.focus({ preventScroll: true }); best.scrollIntoView({ block: 'nearest' }); x.sound('ui_move'); }
  }
  const codeOf = (a) => keys.filter((k) => k.a === a).flatMap((k) => k.codes || []);
  addEventListener('keydown', (e) => {
    if (e.isTrusted !== false || e.code) { if (performance.now() - lastTouch > 700) mode(false); } if (!x.cur) return; if (e.ctrlKey || e.metaKey || e.altKey || /^F\d/.test(e.key)) return; const s = x.cur, ph = s === S.phone, stop = () => { e.preventDefault(); e.stopImmediatePropagation(); }; if (e.code === 'Escape' && performance.now() - openedAt < 90) return stop(); /* the Escape that let go of the mouse has just opened this screen */ if (s === S.loading) return stop();
    const c = e.code, dir = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' }[c] || (!ph && { KeyW: 'up', KeyS: 'down', KeyA: 'left', KeyD: 'right' }[c]); if (x.wm?.on && S.sheet.t === 'map' && x.wm.key(e, true)) return stop();
    const own = s.asked && codeOf(s.asked).includes(c) && c !== 'Escape'; if (own || (c === 'KeyP' && s === S.sheet && s.from !== 'title')) { stop(); if (e.repeat) return; if (s === S.sheet) s.leave(); else close(); x.sound('ui_back'); return; }
    if (c === 'Escape' || (c === 'Backspace' && !ph)) { stop(); if (!e.repeat) nav('back'); } else if (dir) { stop(); nav(dir); } else if (c === 'Enter' || c === 'NumpadEnter' || (c === 'Space' && !ph)) { stop(); if (!e.repeat) nav('ok'); } else if (!ph && (c === 'KeyQ' || c === 'KeyE')) { stop(); nav(c === 'KeyQ' ? 'prev' : 'next'); } else if (c === 'Backspace') { stop(); s.back(); } else if (c === 'Tab') keysOn(true); else if (!ph) stop();
  }, true);
  addEventListener('keyup', (e) => { x.wm?.on && x.wm.key(e, false); }, true);
  addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse') { if (performance.now() - lastTouch > 700) mode(false); keysOn(false); } else mode(true); }, true);
  addEventListener('resize', () => scale()); addEventListener('orientationchange', () => setTimeout(scale, 150)); root.addEventListener('contextmenu', (e) => e.preventDefault()); document.addEventListener('gesturestart', (e) => e.preventDefault());
  const last = new Uint8Array(20); let rep = 0, dirn = ''; const pads = () => { try { return navigator.getGamepads?.() || []; } catch { return []; } }; function padInit() { for (const p of pads()) if (p) p.buttons.forEach((b, i) => { last[i] = b.pressed; }); }
  function pad() { const p = [...pads()].find((q) => q && q.connected); if (!p) return; const hit = (i) => { const v = p.buttons[i]?.pressed, h = v && !last[i]; last[i] = v; return h; }, ax = p.axes[0] || 0, ay = p.axes[1] || 0, m = x.wm?.on; if (hit(0)) m ? x.wm.click(x.wm.w / 2, x.wm.h / 2) : nav('ok'); if (hit(1)) nav('back'); if (hit(9) && x.cur) nav('back'); if (hit(8) && x.cur?.asked === 'map') nav('back'); if (!x.cur) { padShut = performance.now(); return; } if (hit(4)) nav('prev'); if (hit(5)) nav('next'); if (m) { const K = x.wm.keys; K.l = ax < -.35; K.r = ax > .35; K.u = ay < -.35; K.d = ay > .35; K['+'] = p.buttons[7]?.pressed; K['-'] = p.buttons[6]?.pressed; if (K.l || K.r || K.u || K.d) x.wm.cross(true); return; } const d = p.buttons[12]?.pressed || ay < -.55 ? 'up' : p.buttons[13]?.pressed || ay > .55 ? 'down' : p.buttons[14]?.pressed || ax < -.55 ? 'left' : p.buttons[15]?.pressed || ax > .55 ? 'right' : '', now = performance.now(); if (d && (d !== dirn || now > rep)) { rep = now + (d !== dirn ? 380 : 120); nav(d); } dirn = d; }

  if (window.BOOT) { const hold = (up) => { if (up) touch.release(); actions.hold?.(up); }; BOOT.onTurn = hold; if (BOOT.up) hold(true); }
  if (Q.touch) mode(true); else keysOn(true); apply(); setMap(map); fonts.then(() => { hud.layout(); scale(); });
  const T = touch.o, ui = {
    root, touch: T, keys, ready: fonts.then(() => {}),
    update(state, dt) {
      x.state = state; lastUpdate = performance.now(); touch.setMode(state.mode); touch.arms(state); hud.update(state, dt); pins.update(state, dt); if (tiles && !x.wm?.on) tiles.tick(); if (x.cur === S.phone) S.phone.tick();
      if (shot) { const cb = shot; shot = null; queueMicrotask(() => { const c = canvas || [...document.querySelectorAll('canvas')].find((q) => !root.contains(q)); let o = null; try { if (c?.width) { const k = Math.min(1, 1920 / c.width); o = mk(c.width * k, c.height * k); o.getContext('2d').drawImage(c, 0, 0, o.width, o.height); } } catch { o = null; } cb(o); }); }
    },
    toast: (t, o) => hud.toast(t, typeof o === 'string' ? { kind: o } : o || KIND(t)), subtitle: (w, t, s) => hud.subtitle(w, t, s), banner: (o) => fonts.then(() => hud.banner(o)), prompt: (id, o) => hud.prompt(id, o), /** points at a control of the touch screen: 'move', 'look', 'sprint', 'gas', 'handbrake', 'attack', 'aim', 'weapon' or '' */ teach: (n) => { touch.r.dataset.hint = n || ''; }, zone: (en, bn) => hud.zone(en, bn), objective() {},
    fade(to, sec = .4) { black.style.transitionDuration = sec + 's'; void black.offsetWidth; black.style.opacity = to; black.style.pointerEvents = to > .9 ? 'auto' : 'none'; return new Promise((r) => setTimeout(r, sec * 1000)); },
    open: (k, d) => open(k, d), close: () => close(true), toggle(k, d) { if (x.cur && (x.cur.asked === k)) { close(true); } else if (!x.cur || x.cur === S.phone) open(k, d); }, isOpen: () => x.cur ? x.cur.asked : '', /** the pad belongs to an open screen, and so does the press that closed it */ padBusy: () => !!x.cur || performance.now() - padShut < 120, setMap, data: (d) => { S.phone.set(d); },
    setLoading(v, text) { if (v >= 1) { S.loading.put(1); if (x.cur === S.loading) close(true); return; } if (x.cur !== S.loading) open('loading', null, true); S.loading.put(v, text); }, refresh() { Object.assign(set, actions.getSettings?.() || {}); apply(); },
    hide: (v) => root.classList.toggle('nohud', !!v), get minimapMs() { return hud.map ? hud.map.ms / Math.max(1, hud.map.n) : 0; }, _x: x, _hud: hud, _t: touch, get _tiles() { return tiles; },
  }; return ui;
}
