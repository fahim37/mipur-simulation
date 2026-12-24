import * as THREE from 'three'; import { createStage, hourFromUrl } from './stage.js'; import { worldMat } from '../render/shade.js'; import { cast } from '../render/shadows.js';
try {
  const s = createStage({ hour: hourFromUrl() }); const add = (g, surf, x, y, z) => { const m = new THREE.Mesh(g, worldMat({ surf })); m.position.set(x, y, z); cast(m); s.scene.add(m); return m; };
  add(new THREE.BoxGeometry(1, 1, 1), 's.alb = vec3( 0.55, 0.12, 0.08 ); s.rough = 0.7;', -1.6, 0.5, 0); add(new THREE.SphereGeometry(0.6, 48, 32), 's.alb = vec3( 0.03, 0.14, 0.09 ); s.rough = 0.35; s.coat = 1.0;', 0, 0.6, 0); add(new THREE.SphereGeometry(0.6, 48, 32), 's.alb = vec3( 0.8 ); s.metal = 1.0; s.rough = 0.12;', 1.6, 0.6, 0); add(new THREE.BoxGeometry(6, 9, 0.4), 's.alb = vec3( 0.62, 0.56, 0.45 );', 0, 4.5, -5); add(new THREE.CylinderGeometry(0.1, 0.1, 5), 's.alb = vec3( 0.4 );', 3.4, 2.5, 1);
  s.onLights.push(l => { l.add(3.4, 1, 9, 2.4, 1.5, 0.7); l.add(-3, 3, 14, 2.2, 2.1, 1.7, 0.4); }); s.look(3.2, 2.0, 6.2, 0, 1.2, 0, 50); window.G = { info: () => s.info(), s, hour: (h, c, r) => { s.setHour(h, c, r); s.render(); } }; window.__ready = 1;
} catch (e) { window.__err = e.stack; }
