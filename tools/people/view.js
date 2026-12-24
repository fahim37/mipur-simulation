// Contact sheets for people. Build: node tools/build.mjs tools/people/view.js <scratch>/people.html ; shoot with tools/shot.mjs. Functions are on window.V.
import * as THREE from 'three';
import { createStage, hourFromUrl } from '../../src/dev/stage.js';
import { createPeople } from '../../src/actors/people.js';
(async () => { try {
  const s = createStage({ hour: hourFromUrl(), fov: 30 }), P = await createPeople({ scene: s.scene, Q: s.Q }), C = P.crowd, cam = s.camera; const V = window.V = { s, P, THREE };
  V.clear = () => { while (C.list.length) C.remove(C.list[0]); P.hero.group.visible = false; };
  V.ortho = (x, y, w, dist = 30, ang = 0, el = 4) => { const h = w / (innerWidth / innerHeight); cam.fov = 2 * Math.atan(h / 2 / dist) * 180 / Math.PI; cam.near = 1; cam.far = 200; cam.updateProjectionMatrix(); const e = el * Math.PI / 180; cam.position.set(x + Math.sin(ang) * dist * Math.cos(e), y + Math.sin(e) * dist, Math.cos(ang) * dist * Math.cos(e)); cam.lookAt(x, y, 0); };
  V.draw = () => { C.dist = V.lod === 1 ? [0, 1e4, 1e5] : V.lod === 2 ? [0, 0, 1e5] : [1e4, 2e4, 1e5]; cam.updateMatrixWorld(); C.update(cam, 0); s.render(0); };
  /** One row per clip and view: 8 frames, side view (walking to the left) then front view. */
  V.sheet = (list, model = 'man_shirt', { cols = 8, gap = 1.25, rowH = 2.25, views = [Math.PI / 2, Math.PI] } = {}) => {
    V.clear(); const rows = list.length * views.length; list.forEach((n, r) => views.forEach((yaw, v) => { for (let i = 0; i < cols; i++) { const c = C.add(model, 3), cl = P.clips[n]; c.clip = n; c.phase = cl.loop ? (n === "flee" ? 1.09 : 1) * i / cols : i / (cols - 1); c.x = (i - (cols - 1) / 2) * gap; c.y = (rows - 1 - (r * views.length + v)) * rowH + (cl.seat ? .6 : 0); c.yaw = yaw; c.z = 0; } }));
    P.lib; s.scene.children.forEach(o => { if (o.geometry?.type === 'PlaneGeometry') o.visible = false; }); V.ortho(0, rows * rowH / 2 - .12, Math.max(cols * gap, rows * rowH * innerWidth / innerHeight), 60); V.draw(); };
  V.line = (names, yaws, seed = 1, { gap = .9, clip = 'idle', rowH = 2.05 } = {}) => { V.clear(); yaws.forEach((y, r) => names.forEach((n, i) => { const c = C.add(n, seed + i); c.clip = clip; c.phase = .02; c.x = (i - (names.length - 1) / 2) * gap; c.y = (yaws.length - 1 - r) * rowH; c.yaw = y; })); s.scene.children.forEach(o => { if (o.geometry?.type === 'PlaneGeometry') o.visible = yaws.length < 2; }); V.ortho(0, yaws.length * rowH / 2 - .1, Math.max(names.length * gap, yaws.length * rowH * innerWidth / innerHeight), 40); V.draw(); };
  /** Hero from close by. outfit, clip or null, camera angle, height, distance, target height. */
  V.hero = (o, clip, ang, y, d, ty = y, fov = 30, t = 0, el = 0) => { V.clear(); s.scene.children.forEach(q => { if (q.geometry?.type === 'PlaneGeometry') q.visible = true; }); const h = P.hero; h.group.visible = true; h.setOutfit(o); h.group.position.set(0, 0, 0); h.group.rotation.y = 0; if (clip) { h.play(clip, { fade: .001, from: t }); h.update(0); h.update(.002); } else h.update(0); cam.fov = fov; cam.near = .05; cam.updateProjectionMatrix(); cam.position.set(Math.sin(ang) * d, y, -Math.cos(ang) * d); cam.lookAt(0, ty, 0); cam.updateMatrixWorld(); C.update(cam, 0); s.render(0); };
  window.G = { info: () => ({ ...s.info(), crowd: { ...C.info } }) }; V.clear(); window.__ready = 1;
} catch (e) { window.__err = e.stack || String(e); } })();
