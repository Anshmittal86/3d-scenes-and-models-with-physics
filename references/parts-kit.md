# The parts kit: build new scenes and series

`engine/anime/kit/` holds everything the engine can draw as separate parts. A scene is a list of layers, far to near; a layer
is a list of parts. Light, weather, haze, snow cover, wind and camera are added by the kit, so **any part works in any scene,
and any mood works on any scene.**

| File | What is in it |
|---|---|
| `kit/parts.ts` | the parts, each with a comment on its options |
| `kit/moods.ts` | light and weather as numbers: `day golden_hour sunset night monsoon downpour storm cold_mist snow` |
| `kit/scene.ts` | layers, camera, wind, weather between layers, the lens finish |
| `kit/scenes.ts` | finished examples. New scenes are added here |
| `kit/KitScene.tsx` | the Remotion component |

## Parts
| Part | Main options |
|---|---|
| `sky()` | sun, moon, stars, clouds lid, storm deck and lightning come from the mood |
| `clouds({list})` | `[x, height above horizon, size, haze, tallness]` each |
| `mountains({seed, height})` | `n`, `sharp`, `peaks: [[x, height]]`, `snowcap`, `forest`, `lit`, `shade`. Use 2, the nearer one lower |
| `hills({rise, col})` | cheap soft hills |
| `treeline({ids, y, scale, gap})` | a still far row; scale 0.15-0.35; leave a gap where the path or view goes |
| `ground({season, path, y0, y1, bump})` | `y1` ends it at water |
| `water({y0, y1, calm})` | lake or pond: mirrors everything drawn before it; rain rings, moon glitter, ice |
| `grass({y0, y1, n, size, season, path})` | a band; `clumps` for tufts, `plain` for the blurred foreground |
| `flowers({y0, y1, n, kinds})` | daisy, buttercup, cosmos, bell, coral |
| `trees([[species, seed, x, y, scale, girth]])` | species in `trees.md`. Scale 1 = 620 px tall |
| `bushes([[seed, x, y, scale]], {dry})` | |
| `fence({near, far, h, n})`, `poles({near, far, h, n})` | `[x, y]` of the nearest and farthest one |
| `drift({of, n})` | leaves or petals in the air: a species id or a list of colours |
| `fireflies({n, y})` | appear only in moods with stars |
| `rainWater`, `wetRoad`, `splashes`, `drips`, `stoneLantern`, `boulders`, `hydrangeas` | a place in the rain: read `rain.md` |
| `dirtLane(y0, y1)` | a level road straight across the frame, for travelling shots |
| `cycle({route, speed, rider})`, `cycleLamp` | a bicycle, with or without a rider, riding or parked: read `cycle.md` |
| `rickshaw`, `thela`, `naav` and their `...Lamp` | cycle rickshaw, vendor's push cart, rowing boat, with people: read `vehicles.md` |

Seasons for ground and grass: `summer spring autumn dry`. Winter is the mood `snow`, not a season.

## A new scene, step by step
1. **Decide the place in one line** (what is far, what is in the middle, what is near, where the eye goes) and the one subject.
2. **Put the horizon** (`hor`, 620-720) and the sun side (`sun`). The sun goes on the side away from the main tree.
3. **Write the layers**, far to near, with this skeleton:

```ts
my_scene: {sec: 6, hor: 680, sun: {x: 1500, y: 170}, mood: 'monsoon', gusts: [[2, 0.6]], camera: {pan: 100, zoom: [1, 1.05]}, layers: [
  {air: 1, raw: true, parts: [sky(), clouds()]},
  {air: 0.95, parts: [mountains({seed: 5, height: 300})]},
  {air: 0.65, parts: [treeline({ids: ['pine', 'fir'], y: 682})]},
  {air: 0.35, parts: [ground({path: P}), grass({y0: 680, y1: 900, n: 4000, size: [5, 32], path: P}), trees([['oak', 2, 1400, 790, 0.8, 1.8]])]},
  {air: 0.05, parts: [grass({y0: 900, y1: 1084, n: 2600, size: [32, 76], path: P})]},
  {air: 0, blur: 4, cap: 0, parts: [grass({y0: 1070, y1: 1110, n: 190, size: [110, 210], plain: true, par: 1.4})]},
]}
```
4. **Film 2-3 stills** (`node film.cjs my_scene out/a 0 180 60`), look, fix, then try it in the mood asked for.
5. **Film the rest** into a new folder.

`air` is the distance: 1 horizon, 0 lens. `raw: true` is for `sky`, `water`, `rainWater`, `wetRoad`, lamps and `fireflies` only. Lines: draw a fence or tree in the
layer whose grass should stand in front of its feet.

## Moods
- One mood: `mood: 'night'`. Changed: `mood: {base: 'golden_hour', haze: 0.6, rain: 0.3}`. The numbers are in `weather.md`.
- Over time: `mood: [[0, 'day'], [3, 'day'], [5, 'storm'], [9, 'storm'], [12, 'night']]`. Repeat a mood to hold it; give a change
  2-3 s. Lightning: `strikes: [7]`. Gusts of wind: `gusts: [[second, strength 0.3-1.2]]`.
- A look worth keeping becomes a new entry in `MOODS`.

## A series
1. **Write the place once** as a function returning its layers (like `villageRoad(season)`), with fixed seeds, tree positions and sun
   side. The same place must look the same in every shot.
2. **Each shot is one entry** using that place with its own mood, season, camera and length (see `series_1` ... `series_4`).
3. **Vary the framing** so shots do not repeat: wide (`zoom: [1, 1.04]`), push-in on a subject (`zoom: [1.1, 1.3]`, `focus: [x, y]`),
   pan right (`pan: 120`) or left (`pan: -90`). For a second angle write a second place that shares trees, season and mountains.
4. **Plan the arc first**: one line per shot (time of day, weather, what moves, length), shown to the person with one still per
   shot before filming everything.
5. Keep the place function and the shot list: the next episode starts from them.

## Layout rules that save a retry
- Trees at `[.., x, y, ..]`: scale grows with `y`. About 0.6-0.8 at 100 px below the horizon, 1.2-1.4 near the bottom.
- Water: let the far bank run 30 px below `y0`, and `y1` reach 40 px below the near bank's top.
- For a pan to the right, plant trees past x = 1920 too: they enter at the end. For a pan to the left, x is the place on screen at
  the end of the shot.
- Keep one open place in the frame (sky, path or water). Keep poles off crowns and clouds off the sun.
- Do not zoom past 1.4: things are painted once at screen size and go soft.

## A new part
Copy the closest one in `parts.ts`. It is `(options) => (world) => (g, frame) => void`: paint once, return the drawing. Position
anything on the ground at `x - frame.pan * world.par(y) * frame.p`. Read the wind with `frame.wind(x)`, light from `frame.w`,
snow from `frame.snow`. Only seeded `rng`. When many shapes share a blur use `soft()`.
To lift something out of `paintHillside.ts` or `paintHighland.ts`, export the function there and wrap it as a part; never
change how it draws, because the signature scenes must stay the same.
