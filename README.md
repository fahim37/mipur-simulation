# আবার ঝামেলা (Abar Jhamela): Jam City

An open-world game on the real map of Mirpur, Dhaka. Walk, steal any vehicle, hire a rickshaw, ride the metro, outrun the police, do odd jobs.

**Play:** https://fahimstack.tech/mirpur (Chrome or Edge is best; hold a phone sideways).
**Offline:** `npm install`, `npm run build`, then double-click `dist/index.html`. It is one file.
**On a phone:** serve `dist/index.html` from any web address and open that. Graphics choose themselves; force them with `?q=high` or `?q=low`.

## Controls
| | Keyboard and mouse | Phone |
|---|---|---|
| Move, look | W A S D, mouse | left stick, drag on the right |
| Run, jump, hit | Shift, Space, left click | buttons |
| Get in or out | F | wheel button |
| Talk, buy, hire, pick up fares | E | hand button |
| Handbrake, horn, lights, radio | Space, H, L, R | buttons |
| Map, phone, camera, pause | M, T, C, Esc | buttons at the top |

A gamepad works too. The full list is in the game under Controls.

## Things to do
- Nine jobs, starting with Tea Mama near Kalshi More (yellow marks on the map).
- Drive a rickshaw, CNG, easy bike, van or car and press E to carry passengers for money.
- Stand next to a rickshaw, CNG or bike that has a driver and press E to be driven. Pick a place on the map; Space skips the ride.
- Climb any of the six metro stations, wait for a train, ride along, walk through the carriages.
- Tea stalls heal you. Clothes shops sell outfits, a helmet and a cricket bat.

## Changing it
`npm install`, `node tools/gen-assets.mjs`, then `npm run build`. Everything else, including how the map is made, is in `docs/DESIGN.md`.
Tests: `node tools/playtest.mjs` (gameplay), `node tools/uitest.mjs <folder> [mobile]` (interface), `node tools/pace.mjs` (speed). `FILE=dist/index.html` tests the final file.

## Voices
The script is `docs/voice/voice-script.md`. Put recordings in `assets/voice/raw/` with the names given there (`03_cng_driver.mp3` and so on). For each new one run `python tools/voice/match.py "assets/voice/raw/<file>" 03_cng_driver`, then `node tools/voice/cut.mjs` and build. `node tools/voice/test.mjs` checks every line in the game. Until then the lines appear as subtitles.

## Made with
Map data © OpenStreetMap contributors (ODbL). three.js (MIT). Anek Bangla font (SIL Open Font License).
Base body shapes of the people: MakeHuman (CC0). All other models, textures, signs, animation, music and sound were made for this game. Shop names and people are invented.
