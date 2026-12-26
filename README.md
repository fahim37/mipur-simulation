# ঢাকা ভাইস: Dhaka Vice

An open-world game on the real map of Mirpur, Dhaka. Walk, steal any vehicle and sell it, hire a rickshaw, ride the metro, do odd jobs, rob a bank, outrun the police.

**Play:** https://dv.famstack.cloud (Chrome or Edge is best; hold a phone sideways).
**Offline:** `npm install`, `npm run build`, then double-click `dist/index.html`. It is one file.
**On a phone:** serve `dist/index.html` from any web address and open that. Graphics choose themselves; force them with `?q=high` or `?q=low`.

## Controls
| | Keyboard and mouse | Gamepad | Phone |
|---|---|---|---|
| Move, look | W A S D, mouse | sticks | drag on the left, drag on the right |
| Run, jump | Shift, Space | A, X | runner (tap to keep running), arrow |
| Get in or out | F | Y | red wheel button, beside a vehicle |
| Talk, buy, sell, hire, take a job | E | B | red button; its picture shows what it does |
| Hit | left click | RT | fist |
| Aim | hold right click | LT | target button, tap again to lower |
| Fire | left click | RT | gun button; keep the finger on it and drag to move the aim |
| Change weapon | Q or mouse wheel | LB, RB | button with the weapon and the rounds |
| Reload | R | left on the cross | round arrow, while aiming (by itself when empty) |
| Gas, brake, steer | W, S, A D | RT, LT, left stick | two arrows, green gas, red brake; brake in a corner to drift. Arrows on the other side, stick or tilt: Settings |
| Handbrake, horn, lights, next station | Space, H, L, R | A, L3, right, left | horn button; the radio beside the small map, lights behind the three dots; the red brake does the handbrake too |
| Faster for a while (rickshaw, rickshaw van, bicycle) | hold Shift | A | hold the runner button |
| Look back, change camera | X, C | R3, down | drag |
| Map, phone, pause | M, T, Esc | View, up, Menu | small map; three dots at the top (phone, map, lights); pause |

On a phone the driving buttons are large, the others small so that the street stays in view; how big and how strong they are, and left-handed use, is under Settings, Touch. With a gamepad connected they go away.

The full list is in the game under Controls. Hints come once, at the moment they are needed; Settings, "Hints" turns them off. The game speaks Bangla, English or both (Settings).

## Things to do
- **Jobs:** the yellow marks. The first one finds you by itself: somebody pushes a bag into your hands. New ones arrive as messages on the phone.
- **Finding things:** open the map and choose from "Where to?": jobs, weapon store, choto bhais, workshop, bank, shops, tea, clothes, metro. The nearest one is marked and the way is shown. Any mark or place on the map can be picked too.
- **Passengers:** drive a rickshaw, CNG, easy bike, van or car and press E to carry people for money. Bus stands give work as a bus driver.
- **Rides and metro:** stand next to a rickshaw, CNG or bike that has a driver and press E to be driven; Space skips the ride. Climb any of the six metro stations and ride along.
- **Fights:** people hit back. Whoever goes down leaves his money floating above him; walk over it. Tea brings your health back, clothes shops sell outfits, a helmet and a bat.
- **Your guns:** you start with a revolver and 36 rounds; it stays in your pocket until you change weapon. Eleven choto bhais (green marks with rounds) hand out free rounds for every gun you carry, again after a short wait, and now and then a gun: a pistol from the second you meet, a shotgun from the fourth, an SMG from the seventh. When you run out, the nearest one is named on the screen.
- **Weapon store** (red mark, Mirpur 11 and Mirpur 1): knife, bat, pistol, shotgun, SMG, rounds and a vest, in the back room of the hardware shop. No service while the police are after you, and the SMG only after your first robbery. Police and other armed people drop their guns when beaten. Pistol and SMG also work from a vehicle.
- **Robberies:** aim at a shopkeeper and keep the gun on him while he fills the bag. Some have a stick or a gun under the counter. People in the street put their hands up too.
- **Your own vehicles:** Ostad at the workshop on Kalshi Road sells a motorbike (2,500), a CNG (4,500), an SUV (9,500) and a sports car (21,000). They wait beside his workshop, stay in the save, come back whole when they are wrecked or left behind, and his boy brings one when you ask on the phone (Rides).
- **Flying Rickshaw:** six helicopter pads (marked on the map), the first beside Kalshi More. Arrows turn, up and down hold the height, the green pad flies ahead; jump out in the air and an umbrella opens.
- **Workshop** (blue mark, Kalshi Road): drive a stolen vehicle into the left bay to sell it, into the right bay for new paint, which also shakes off the police when nobody is looking. After the first sale or a few jobs, orders for special vehicles come by phone; dents cost money.
- **Bank** (green mark, between Mirpur 10 and 11): walk in, draw a gun, make the manager open the vault and get away with the bag.
- **Money van:** after your first robbery, and with a pistol, it shows up from time to time between the bank and the metro stations. Stop it, deal with the guards, crack the back door.
- **Story:** after two jobs Uncle Rangila waits in the yard of the workshop. Eight missions, from the first gun to the bank and the escape over the Kalshi flyover; whoever fails starts again from the last checkpoint.
- **Police:** the red lamps at the top right are how badly they want you. Leave the blue circle on the small map and stay out of sight. From three lamps on they shoot, earlier only if you fire or aim at them.

## Changing it
`npm install`, `node tools/gen-assets.mjs`, then `npm run build`. Everything else, including how the map is made, is in `docs/DESIGN.md`.
Tests: `node tools/playtest.mjs` (gameplay), `node tools/uitest.mjs <folder> [mobile]` (interface), `node tools/pace.mjs` (speed). `FILE=dist/index.html` tests the final file.

## Voices
The script is `docs/voice/voice-script.md`. Put recordings in `assets/voice/raw/` with the names given there (`03_cng_driver.mp3` and so on). For each new one run `python tools/voice/match.py "assets/voice/raw/<file>" 03_cng_driver`, then `node tools/voice/cut.mjs` and build. `node tools/voice/test.mjs` checks every line in the game. Until then the lines appear as subtitles.

## Made with
Map data © OpenStreetMap contributors (ODbL). three.js (MIT). Anek Bangla font (SIL Open Font License).
Base body shapes of the people: MakeHuman (CC0). Shotgun model: Quaternius (CC0). Voices are computer-generated. All other models, textures, signs, animation, music and sound were made for this game. Shop names and people are invented.
