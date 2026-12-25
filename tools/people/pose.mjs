// The pose clothes are draped in, taken from the game's own rig: node pose.mjs out.json
import { writeFileSync } from 'node:fs'; import { Rig, basePose, F, NB } from '../../src/actors/anim.js';
const P = basePose(), r = new Rig(), o = {}; for (const s of 'RL') { P[F['a' + s + 'a']] = 11; P[F['a' + s + 't']] = 8; P[F['a' + s + 'e']] = 16; P[F['a' + s + 's']] = 0; P[F['l' + s + 'a']] = -1.2; }
for (const [n, f] of [['stand', null]]) { r.set(P).fk(); const m = new Float64Array(NB * 12); r.palette(m); o[n] = [...m].map(x => +x.toFixed(6)); } writeFileSync(process.argv[2], JSON.stringify(o));
