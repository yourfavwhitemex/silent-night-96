# SILENT NIGHT '96 - notes for whoever works on this next

A MexGaming game. Plain HTML/JS, no build step, phone-first, late-'90s pixel look (32-bit pass on top).
Credits always read "A MEXGAMING GAME".

## Where it runs
- Live copy: `yourfavwhitemex/play`, folder `silent-night-96/` -> https://play.victorianuestra.com/silent-night-96/
- This repo is the source of truth. When you change the game, copy the same files into `play/silent-night-96/` and push both.

## Files
- `index.html` - the whole game (render, update, HUD, shop, bosses, camera crane, transitions, living buttons).
- `progression.js` - saved profile, XP/levels, end-of-night results, garage (paint jobs, trails), trophies, daily run.
- `sw.js` (generated) + `manifest.webmanifest` + `icon-*.png` - installable, offline app.
- `osm_town.js` - real streets: Overpass download queue, per-town cache, label-raster map builder, coastline sea, landmarks.
- `takeoff.js` - opening cutscene (North Pole runway). Plays only when a run starts from the title with a known home town; also covers the street-map download.
- `worldmap.js` - loads `geo/world.png` + `geo/world.json` and paints the map in 144 px chunks (climate palettes `BIO`, sprites `wmSprites`, `wmXY(lat, lon)` -> map px).
- `mapflight.js` - the flight between two stops (`S.mode === 'fly'`, state in `FLY`): steering, towns to deliver, rockets, dawn. `flyStart(from, to, after)`; skips straight to `after` if the map file didn't load.
- `landart.js` - town ground colours by climate (`landTheme`, `landRGB`), leafy tree sprites, groves, rooftop detail. `NIGHT_A` sets how dark towns are.
- `panel.js` - gradient lettering (`bigText`), navy boxes, the flight panel, title screen.
- `controls.js` - keyboard play: keys, menu highlight (`navItems` lists what each screen offers), key-cap HUD, pause screen. `touchUI()` says which controls to show.
- `sakuga_port.js` - anime VFX (port of finktheartist/sakuga-vfx, MIT).
- `pixelfx.js` - esbuild bundle of patch-gg/pixelfx (MIT).
- `sprites/` - sprite-stack strips (`*.png`, emissive `*_e.png`), `models.json`, Santa team atlases (`santa_team*.png`, `deer_rear*.png`).
- `vfx/` - sprite-stacking VFX strips. `audio/` - only the sound files the game uses (see `audio/NOTICE.txt`).

## Releasing
After changing models or any loaded asset: `python3 tools/models.py` (if models changed), then `python3 tools/pack_atlas.py sprites`, then `python3 tools/build_sw.py .` so the offline cache picks up the new files. Push `main`: GitHub Pages serves this repo at silentnight.victorianuestra.com (`CNAME`). The old address, `play/silent-night-96/`, becomes a forwarding page once the new one is live (branch `silent-night-move` in the Play repo).

## Tools (`tools/`)
- `models.py` - sculpts every stacked model with the sprite-stacking skill's VoxelVolume. Set `SPRITE_STACKING` to the skill's `scripts/` folder. Writes `sprites/`.
- `preview.py` - contact sheet of models (`check.png`).
- `pack_sleigh.py <pack_dir> <sprites_dir> <2|3>` - packs the 8-direction Santa team pack at 2x and 3x detail.
- `pack_atlas.py <sprites_dir>` - packs every model strip into `atlas_N.png` + `atlas.json` (the game loads these).
- `build_sw.py <game_dir>` - writes `sw.js` with the file list and a content-hash version.
- `pack_anims.py <pack_dir> <sprites_dir> <2|3>` - packs the flight (8), rear loop-the-loop (12) and side loop (12) animations into `santa_anim*.png/json`.
- `world_map.py <natural-earth-vector> <kgcpy>` - rebuilds `geo/`.
- `osm2overpass.py` - turns an .osm/.pbf extract into Overpass JSON for offline tests. `fake_suburb.py` - synthetic subdivision test map.

## Tests (`tests/`, Playwright)
Serve the repo root on :8765 (`python3 -m http.server 8765`), then run from the repo root, e.g. `python3 tests/boss.py`.
Screenshots go to `out/`. `osmnet.py` drives the live download path against a fake Overpass (refusal in a 200 reply, open desert, streets without buildings, dead servers); run it after any change to the loader. `start.py` checks where a run starts (location allowed, refused, slow, remembered). `keys.py` plays through by keyboard only and checks when the cutscene runs. `myhouse.py` checks that the player's own house is found, delivered to, and that their exact spot is never sent out. `osmtest.py`/`regtest.py` inject `tests/data/*.json` (Monaco data (c) OpenStreetMap contributors, ODbL).
`mapfly.py` flies every leg of the tour, plus running out of time, pausing, a missing map file and speed on a slow phone.
Check: boss.py (boss, shop, ending), bot.py (autoplay), loop.py (altitude + loops), crane.py (camera move), perf.py (throttled phone).

## Rules
- Keep the late-'90s pixel style; HD is real pixels per game pixel (2, or 3 when the screen scale is 3) and auto-drops on slow phones.
- Never commit raw asset packs from `yourfavwhitemex/asset-library` (HAP, Control Pack, Bluenote). Only the files the game uses.
- The player's exact position (`PICK.ex`) stays on the device. Map, weather and place-name requests use the position rounded to 3 decimals.
- Map data credit "(C) OPENSTREETMAP CONTRIBUTORS" must stay visible while flying a real town.

## Media kit

`press/` is the public media kit page (linked from the Media kits tab at play.victorianuestra.com). It is kept out of the offline cache: `sw.js` ignores `/press/`, or the kit page would be saved in place of the game. Never use a real player's home town in kit pictures; the example town is Zurich.
