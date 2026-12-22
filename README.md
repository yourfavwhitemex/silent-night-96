# SILENT NIGHT '96

A MexGaming game.

The first night is your own town: the game asks for your location and builds it from real street maps, with
your street names and your own house on the delivery list. Your exact spot stays on your device. Without
location, the run starts where Santa would, at the North Pole. Between stops you steer
the sleigh across a bright pixel map of the real Earth, dropping presents on towns along the way. At each stop you drop
them down lit chimneys while you dodge missiles, flak, tanks, jets and war airships. Beat the sunrise. On
Christmas Eve, Santa's Real Night unlocks.

Play: https://silentnight.victorianuestra.com/

## Controls

| Action | Keyboard | Phone |
| --- | --- | --- |
| Steer | Left / Right or A / D | Drag left / right |
| Climb / dive | Up / Down or W / S | Drag up / down |
| Drop a present | Space | DROP |
| Boost | Shift or B | BOOST |
| Loop-the-loop | Q or E | LOOP |
| Flare | F or Z | FLARE |
| Cockpit / overhead view | C | CAM |
| Pause | P or Esc | II (top left) |
| Mute | M | Speaker (top right) |
| Menus | Arrows, then Enter; Esc goes back | Tap |

## Credits

- Sprite stacks: [sprite-stacking](https://github.com/danielwh2/sprite-stacking) by Daniel White (MIT): models sculpted with its VoxelVolume, effects from its vfx.py.
- Effects: [pixelfx](https://github.com/patch-gg/pixelfx) (MIT, Patch; parts adapt Sprite Fusion's VFX by Hugo Duprez, MIT), bundled in `pixelfx.js` with its notice.
- Lightning: bolt code ported from [Pixel Art Lightning Farm](https://github.com/iamtechartist/pixel-art-lightning-farm) (MIT).
- World map: coasts, lakes, rivers, borders, mountain ranges and towns from [Natural Earth](https://www.naturalearthdata.com/) (public domain). Climate zones after Rubel et al. 2016, from the [kgcpy](https://pypi.org/project/kgcpy/) package. All map art is drawn by the game's own code.
- Night lighting: the [LutLight2D](https://github.com/NullTale/LutLight2D) palette-lighting idea (technique only). Iris wipe after [Universal-Transition-Shader](https://github.com/cashew-olddew/Universal-Transition-Shader).
- Sound: HAP 8-Bit SFX & Music Pack V2 (Hunter Audio Production) and Weather Elements Freebie (CC BY 4.0). See `audio/NOTICE.txt`.
- Live weather: [Open-Meteo](https://open-meteo.com). Town names: BigDataCloud reverse geocoding.

### 32-bit pass
The world renders at 2x/3x pixel density (smooth sprite stacking, soft light). The Santa team and cockpit reindeer come from MexGaming's own 8-direction sprite pack (`sprites/santa_team*.png`, `sprites/deer_rear*.png`).

### Altitude and loops
- **Climb / dive:** Up/Down (or W/S); on a phone, drag up or down on the left side. Fly low to slip under SAM radar, or high to rise above the searchlights. Flak is aimed at your height, so change altitude to dodge it, and go over or under the jets.
- **Loop-the-loop:** Q (or E/L), or the LOOP button. It costs a bit of boost, you can't be hit while upside down, and any missile on your tail loses its lock (+100 per missile shaken).
- **Boost** moved to B / X (or the BOOST button).

### World map
- After each stop you fly to the next one yourself. Push the stick (or the arrows) the way you want to go.
- Two or three real towns along the way wait for a present: +250 each, +300 more for all of them. Any other town you hit is +50.
- Rockets come up from the ground. Loop to shake them or drop a flare; a hit costs 4 seconds. If the sun catches you, Rudolph takes a shortcut and you lose the time bonus.
- Forests, farms, deserts, peaks and snow follow each place's real climate, on the map and in the towns.

### Animation pass
- **Sakuga VFX** ([finktheartist/sakuga-vfx](https://github.com/finktheartist/sakuga-vfx), MIT): anime effects ported to the game in `sakuga_port.js`. They include impact rays, star novas, kira sparkles, speed lines, starbursts, corkscrew missile contrails and afterimages.
- **Pixel Worlds** method ([finktheartist/pixel-worlds](https://github.com/finktheartist/pixel-worlds), MIT): the DROP, LOOP, BOOST and FLARE buttons have small living scenes driven by the game state.
- **Universal Transition Shader** recipes ([cashew-olddew/Universal-Transition-Shader](https://github.com/cashew-olddew/Universal-Transition-Shader), CC0): star iris, diamond-grid sweep and clock wipe.

### Real streets
Every stop is a real place. Your home night is your own neighborhood, and the world tour flies over real neighborhoods in Rovaniemi, Tokyo (Setagaya), Sydney (Balmain), Prague (Malá Strana), Rio (Copacabana) and Chicago (Lincoln Park). Each is built from roads, sidewalks, house footprints (which become 3D-stacked homes with chimneys), bigger buildings, parks, water, pools and paths. Coastlines become sea and harbors, each region keeps its landmark on a real open spot, and stops download one at a time in the background and stay saved on your device. The data comes live from the Overpass API and is drawn in the game's pixel style by `osm_town.js`; tanks patrol and cars drive the real roads. If an area has too little map data, or the map can't load, the classic generated town is used instead.

Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, available under the Open Database License (ODbL).

### Camera crane
Tapping CAM doesn't cut between views. The camera flies: out of the cockpit, back and up behind the team while the dashboard drops away, tipping down into the overhead view (and swooping back down the other way).

## Working on it
Source of truth for the game; the live copy is served from The Arcade (`yourfavwhitemex/play`). See `AGENTS.md` for the files, tools, tests and rules.

### Version 2: app, tutorial, progression
- **Install it:** add to the home screen for a full-screen, offline app (manifest + service worker). It respects the notch and home bar, and keeps the screen awake while you fly.
- **Fast loading:** every model is packed into one atlas, with a real loading bar.
- **Guided first night:** steer, find a house, drop, climb, flare, loop and switch cameras, one step at a time. Practice missiles can't hurt you, and you can skip.
- **Progression:** stars and XP after every night. Levels unlock sleigh paint jobs and trails in the GARAGE, plus 12 TROPHIES and a DAILY RUN (one seeded stop with two twists, plus a streak).
