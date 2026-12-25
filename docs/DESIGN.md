# Mirpur open world: design and contracts

An open-world crime-comedy sandbox in the spirit of the big console city games, set in the **real Mirpur, Dhaka**.
Walk, run, steal any vehicle, ride rickshaws, take the metro, run from the police, do odd jobs. It has to look
**realistic**, feel fun in the first ten seconds, and run on a desktop GPU (Radeon RX 570) and on Android phones.
Everything here is original: no Rockstar names, no real brands, no real people, no official logos.

## Game feel (user feedback on the rooftop game, passed on by the other session)
No automatic steering. Always something to do, never just standing around.

## Order of work (the user's own order)
1. **Map first.** Start with the **Kalshi flyover** and **E-Block** (the Mirpur Section 12 road grid northwest of Kalshi More: Kalshi Road on its south, the DOHS link road on its east), then spread out until all of Mirpur is covered, metro included.
   **Main roads get the detail first** (user, 2026-12-24): Mirpur 10 circle, Begum Rokeya Avenue under the metro through Mirpur 11 and 12, Kalshi Road and the flyover. Inner lanes come after.
2. Character, stealing cars, rickshaws.
3. Everything that makes it fun: traffic, people, police, jobs, metro rides, day and night, rain, radio.

## Content rules
- Invented shop names only. Bangla first, English second. No real logos, no party politics, no real people, nothing that mocks religion.
- Adults only on the streets: no children anywhere, because anybody can be hit by a car.
- Fights and guns are part of the game: people hit back, and somebody beaten or shot badly enough stays down and leaves his money. No blood, no gore, and most missions can be done without killing.
- The game must say "Map data © OpenStreetMap contributors" (ODbL).

## World
- Units are metres. **+x east, +y up, -z north.** Origin is the Mirpur 10 roundabout, 23.8069 N 90.3687 E.
  `x = (lon - 90.3687) * 101850`, `z = -(lat - 23.8069) * 110750`.
- Models face **-z**. `yaw` is three.js `rotation.y`: yaw 0 faces north, positive turns left. Forward = `(-sin yaw, 0, -cos yaw)`.
- Ground is flat at y = 0 (Mirpur really is flat). Footpaths are at y = 0.16. Raised things: Kalshi flyover, metro viaduct, stations, footbridges.
- **Traffic drives on the left.**
- Map covers x -3400..3072, z -4200..3500. East of x 2650 only the strip at Matikata is built; the rest there is closed ground (`map.h.closed`): wall, trees, ponds. Chunks are 256 m squares, `cx = floor(x / 256)`, `cz = floor(z / 256)`.
- Key places (x, z): Kalshi junction (870, -1690), E-Block, Section 12 grid, about x 150..850, z -2550..-1650; Bauniabadh (1220, -1400), Mirpur 12 (370, -2050), Mirpur 11 station (-347, -1351), Mirpur 10 station (-45, -162), Kazipara (335, 848), Shewrapara (693, 1765), stadium about (-560, 0), Mirpur 1 (-1550, 1000), zoo (-2400, -650), Mirpur DOHS (70, -3330).

## Tech
three.js r0.188, WebGL2, esbuild. `node tools/build.mjs --dev` gives `dist/dev.html`, without `--dev` the minified `dist/index.html`. One self-contained file that opens by double-click.
Two render paths: `?q=high` (desktop: HDR, MSAA, AO, bloom) and `?q=low` (phones: straight to canvas).

### Budgets (whole frame)
| | desktop | phone |
|---|---|---|
| triangles | 1.8 M | 350 k |
| draw calls | 450 | 160 |
| GPU | 9 ms at 1080p on RX 570 | about 1.3 ms on the RX 570 at 1 MP |
| JS per frame | 5 ms | |

### Hard-won rules
- Never use `flat` varyings (ANGLE emulates them with a geometry shader, 3x slower).
- Set wrap mode on a render target texture before its first render.
- Apple needs `texture()` for shadow samplers, Direct3D wants `textureLod()`: use the `SHTEX` macro.
- Compile and draw every material once while loading, or the first use hitches.
- No allocation in per-frame code: reuse vectors, typed arrays and pools.

## File ownership
Each worker edits only its own files. Need something elsewhere? Say so in your report.
| owner | files |
|---|---|
| lead | `docs/DESIGN.md`, `tools/{build,browser,shot,dhk}*`, `tools/map/*`, `src/main.js`, `src/core/*`, `src/map/*`, `src/render/*`, `src/world/*` |
| streets | `docs/streetview/*` |
| vehicles | `src/vehicles/{models,fleet}.js`, `tools/vehicles/*`, `assets/models/vehicles*` |
| people | `src/actors/{people,anim,crowd}.js`, `tools/people/*`, `assets/models/people*`, `assets/textures/people*` |
| facades | `tools/facades/*`, `assets/textures/{facade,signs}*` |
| audio | `src/audio/*`, `tools/audio/*` |
| landmarks | `src/world/{landmarks,trains}.js`, `src/world/lm_*.js`, `tools/landmarks/*` |
| ui | `src/ui/*`, `tools/ui/*`, `assets/textures/ui*` |

## Shared formats
**`.dhk`** container: `DHK1`, uint32 header length, JSON header (space padded to 4 bytes), then raw arrays. Header `arrays: {name: {t: 'f32|i16|u8|i8|u16|u32', o: byteOffset, n: count}}` plus any metadata.
Read with `parseDhk(bytes)` from `src/core/dhk.js` (arrays land in `.A`), write with `tools/dhk.py` `write_dhk(path, arrays, meta)`.

### Rendering contract (`src/render/shade.js`, by lead)
Lit things share one light model so everything matches, day, night and rain. Supply a surface snippet:
```js
import { worldMat, depthMat, U } from '../render/shade.js';
const m = worldMat({ name: 'car', uniforms: {...}, vertPars: '...', vert: '...', fragPars: '...', surf: '...', side, transparent });
const d = depthMat({ name: 'car', uniforms, vertPars, vert });   // same vertex code, for the shadow maps
mesh.userData.depth = d;                                           // the shadow pass picks this up
```
- GLSL ES 3.00. Attributes `position`, `normal`, `uv` and (with instancing) `instanceMatrix` are declared for you.
- `vert` may change `vec3 pos` and `vec3 nrm` (object space, before the instance and model matrix). Write your own `out` varyings.
- `surf` fills `Surf s`: `s.alb` (linear rgb), `s.n` (world normal), `s.rough`, `s.metal`, `s.ao`, `s.emis` (linear, added after lighting), `s.coat` (0..1 clear coat for paint and glass). Available: `vW` world position, `vN` world normal, `vUv`, `V` direction to the eye, `uTime`, `uNight` 0..1, `uWet` 0..1, `lin(vec3 srgb)`.
- `dev/stage.js` gives `createStage({ q, hour })`: renderer, scene, camera, ground, sun, shadows, `stage.render()`. Use it for your test pages.

### Vehicles (`src/vehicles/models.js`, `fleet.js`)
```js
const fleet = await createFleet({ scene, Q });
const h = fleet.add('sedan', { paint: 0x8a1f1f, seed: 7 });     // plain object, write its fields every step
// h.x h.y h.z h.yaw h.pitch h.roll h.steer(rad) h.wheel(spin, rad) h.susp[4] h.brake h.reverse h.head h.indL h.indR h.siren h.damage 0..1 h.rider(bool)
// h.dr[4]: doors 0 shut .. 1 open (front right, front left, rear right, rear left). Only the full model has them. Move them with g.jack.swing(b, i, to, speed, wait)
fleet.remove(h); fleet.update(camera, dt, sunOnly);
fleet.meta.sedan // { len, wid, hei, wheelbase, track, wheelR, mass, class, seats:[{x,y,z,yaw,pose}], doors:[{x,z}], head:[[x,y,z]], tail:[[..]], exhaust, cam:{dist,h}, horn }
```
meta.leaves = [front, rear]: { h: [x, z, angle] hinge, l: length, p: handle } or { s: [x, z] } for a sliding door on the left; the left doors are the mirrored right ones (parts 10, 14 in tools/vehicles, 13, 15 made while loading).
Origin: centre of the wheelbase on the ground. All vehicles of one type and LOD draw in one instanced call.

### People (`src/actors/people.js`)
```js
const people = await createPeople({ scene, Q });
const hero = people.hero;      // group, setOutfit(i), play(clip, {fade, speed, layer}), locomotion(speed, turnRate, dt), update(dt), socket('handR'|'head'|...)
const c = people.crowd.add('man_shirt', seed);  // plain object: x y z yaw clip phase speed scale visible
people.crowd.remove(c); people.crowd.update(camera, dt);
```
Clips: idle, idle2, talk, phone, walk, walkF, run, sprint, jump, fall, land, roll, punchL, punchR, kick, hit, knock, getup, flee, handsup, cheer, sitcar, drive, sitpass, moto, pedal, sitstool, tea, enterL, enterR, exitL, exitR, batidle, bat, vend, dead-free "lie". Also film, angry, clap, dance, watch, stop, wave (loops), point, stepback, bowl.
Base body shapes: MakeHuman (CC0), fitted to our own skeleton; clothes, hair, shoes, textures and clips are made by `tools/people` (`build.py` cloth, `make.py` models and sheets, `MH_DIR` = folder with the MakeHuman data).

### Facades and signs
`assets/textures/facade_{a,n,m}.webp`: sheets of 512 px tiles, 8 per row, one tile = one bay **3.2 m wide by 3.2 m tall**. `facade.json` lists the layers with a `kind`.
a = rgb colour, alpha in `facade_p` = where the building's paint colour applies. n = normal xy, roughness. m = glass, night light, ambient occlusion.
`assets/textures/signs.webp` plus `signs.json` `{ name: {r:[x,y,w,h], cat, trade} }`.

### Landmarks and trains (`src/world/landmarks.js`, `src/world/trains.js`, more files `src/world/lm_*.js`)
```js
buildLandmarks({ map, scene, S, out, Q });    // S: materials from surfaces.js (S.prop, S.sign, S.grille, S.leaf). Build with Cells + kit.js (see flyover.js, viaduct.js)
out.walls.push([ax, az, bx, bz, y0, y1]); out.circles.push([x, z, r, y0, y1]); out.lamps.push([x, y, z, 0]);
out.surfaces.push({ V: Float32Array xyz, I: Uint32Array, kind: 3 });   // anything you can stand on: stairs as ramps, concourse, platforms, footbridge decks
out.metro = { path, len, stations: [{ n, b, s }] }                        // made by viaduct.js: path points every 10 m, rail top y 13.4, tracks 2.3 m each side (left hand running)
const trains = new Trains(g);  trains.step(dt); trains.update(camera, dt);   // g is the game object of src/main.js: g.player {x,y,z}, g.world, g.audio, g.scene, g.surf, g.out, g.Q
trains.near(x, y, z) -> { train, car, door } | null when a stopped train with open doors is within reach;  trains.pose(train, car, lx, lz, out) -> world x y z yaw of a point inside a car
trains.list[i] = { s, v, dir: 1|-1, doors: 0..1, stop: station index | -1, wait }
```

### Audio (`src/audio/audio.js`)
Everything synthesised with WebAudio, no files. See the header of that file for the API. `glue.js` is the only place that connects it to the game (engines, crowd, place, gun hooks); `hooks.js` just re-exports it. Speech has its own bus: while somebody talks everything else drops. Check: `node tools/audio/check.mjs`.

### Interface (`src/ui/ui.js`, `src/ui/style.css`, more files in `src/ui/`)
```js
const ui = createUI({ map, Q, actions });     // map: MapData (src/map/mapdata.js); actions: callbacks listed below
ui.update(state, dt);                           // every frame, cheap: touch the DOM only when a value changed
state = { mode: 'foot'|'drive'|'ride'|'metro'|'cut', x, z, yaw, camYaw, health, armour (0..100), money (taka), wanted (0..5), wantedFlash,
  speed (km/h), vehicle: { name, bn, kind, damage 0..1, fare } | null, hour (0..24), rain, zone: { en, bn }, road: { en, bn }, weapon: { id, name },
  blips: [{ x, z, kind, label, edge }], route: Float32Array [x, z, ...] | null, waypoint: { x, z } | null, radio: { on, name, song } | null, timer: seconds | null, objective: string, fps }
ui.toast(text, { icon, kind }); ui.subtitle(who, text, seconds); ui.banner({ title, sub, kind: 'pass'|'fail'|'busted'|'wasted'|'info', reward }); ui.prompt(id, { key, text } | null);
ui.zone(en, bn); ui.fade(to 0..1, seconds); ui.open('pause'|'map'|'phone'|'title'|'shop', data); ui.close(); ui.isOpen(); ui.setLoading(0..1, text);
ui.touch   // { mx, my (-1..1 stick), lookX, lookY (pixels since last read, then zeroed), down: { action: bool }, tap: { action: bool (cleared by reader) } }
actions = { setWaypoint(x, z), clearWaypoint(), resume(), setSetting(k, v), getSettings(), startNew(), continueGame(), hasSave(), phone: { call(service), job(id) }, buy(item), radioNext(), sound(name), pause(b) }
```
Input action names (keyboard, pad and touch all map to these): move, look, sprint, jump, attack, enter (get in or out), action (talk, buy, use), handbrake, horn, brake, lights, radio, phone, map, pause, camera, lookback, aim, weapon.

## How the code hangs together
- `tools/map/build_map.py` (OSM -> `data/stage1.pkl`, 35 s), `pack_map.py` (-> `assets/map/mirpur.dhk`), `sky_view.py` (-> `skyview.webp`). Python: the geo venv named in WORKERS.md (numpy scipy shapely mapbox_earcut pillow). Landmark height fixes go in `KNOWN` in build_map.py.
- `node tools/gen-assets.mjs` after adding any file in `assets/`, then `node tools/build.mjs --dev`.
- `src/main.js` boots everything, `window.G` is the game object. `G.run(seconds)` steps it in tests. URL flags: `?q=high|low&still&fixed&new&play&at=x,z,yaw&hour=21`.
- `src/world/`: `city.js` streams 256 m squares from `chunk.worker.js` (`build.js` ground, marks, walls; `detail.js` close-up things; `grid.js` half-metre ground kinds), `styles.js` picks facade tiles (same hash in GLSL), `flyover.js`, `viaduct.js`.
- `src/map/`: `mapdata.js` decode, `graph.js` lanes and A* routes, `world.js` collisions and heights.
- `src/game/`: `player`, `cars` (traffic, parked, crews), `peds`, `police`, `rides` (hire a rickshaw), `missions` (story jobs, cab fares, shops), `rules` (consequences), `fx`, `camera`, `hud` (UI glue), `hooks` (sound glue). `src/vehicles/drive.js` physics.
- Tests: `node tools/test-map.mjs`, `node tools/pace.mjs "q=high" 1920x1080 4` (frame times), `node tools/shot.mjs dist/dev.html out.jpg "q=high&still&fixed&new" 1280x720 "js"...`.
- Voices: script in `docs/voice/voice-script.md` (user generates audio in ElevenLabs, Eleven v4), raw files go to `assets/voice/raw/<name>.mp3`, then `node tools/voice/cut.mjs`, then build. Until then lines show as subtitles.

## Progress log
- 2026-12-24 evening: city, flyover, viaduct, traffic, theft, police, hiring rides, 9 missions, fares, shops, weather, day and night, UI and synthesised sound all run together. Workers still busy then: people (final meshes), vehicles (last types), streets (04-06 notes), landmarks (stations, trains, circles, stadium).
- To do: people and landmarks integration, metro riding (`g.metro`), voices when the user delivers them, performance pass (desktop and phone), long play tests, README, final build.
- 2026-12-24 21:55: landmarks, trains, metro riding, final people, baked free strips (`lanes.js`) and the play tests are in. Voices: `tools/voice/match.py` finds which line each phrase is, `pace.py` speeds up slow delivery (a tempo per phrase, pitch kept) and shortens gaps, `cut.mjs` packs them; plans live in `tools/voice/plans`. Recorded so far: rickshaw mama 14, bus helper 11, apa 13, rich uncle 6, police 8, bike bhai 7, CNG 8, tea mama 7, hero 14, radio host 4 lines. Khala was dropped at the user's wish (women in sari and burqa use apa); chacha 4 lines; the young man is still to come. `src/audio/voice.js` decides who talks (`step()` starts the talk nobody triggers), `tools/voice/test.mjs` forces every event. Police start facing the route to the player and cannot lose somebody they have not seen yet.
- In progress then: main roads (Mirpur 10 and Rokeya Avenue; Mirpur 11, 12 and Kalshi Road in `src/world/road_*.js`), and a test and controls pass. E-Block in `src/world/lane_*.js` too. Later: the other inner lanes.
- 2026-12-24 22:15: Mirpur 10 and Rokeya Avenue pass done (`kerb.js`, `clutter.js`). `HUBS` in `peds.js` marks the packed junctions: 45 % more people, more buses and rickshaws, ranks at the kerb (`cars.rank`). Traffic no longer locks up: `cars.unjam` (pass what is parked, one of a ring of waiting vehicles goes first), and nobody enters a junction whose way out is full. After 150 s at Mirpur 10 and 11 about 30 % still move (1 to 9 % before).
- 2026-12-24 22:28: Mirpur 11, 12 and Kalshi Road done (`road_places.js`, `road_props.js`, `road_dress.js`). Job and shop markers step out of solid things (`jobs.free`). The car radio comes on in the first car; the host speaks every 55 to 90 s with the music lowered. Open: E-Block (`lane_*.js`), test and camera pass, triangles on phones above 350 k at Mirpur 10 and 11.
- 2026-12-24 22:37: the game is called গ্যাঞ্জাম (since 2026-12-25: **আবার ঝামেলা**, Abar Jhamela, with JAM CITY below); all twelve voices are recorded and in (101 lines). `dist/voices.html` (from `tools/voice/listen.py`) plays every line, original and fixed.
- 2026-12-24 22:52: E-Block done (`lane_*.js`; bazaar sellers are `peds.seller`), control and camera pass done, police cut a fast driver off from the front, hired rides cannot get stuck. Running: phone triangles, Mirpur 1/2 and stadium (`west_*.js`). To do: per-frame garbage (about 200 KB on desktop: `shadows.js`, `cars.look/ai/seat`, `peds.step`), long frames of 144 to 192 ms seen on desktop.
