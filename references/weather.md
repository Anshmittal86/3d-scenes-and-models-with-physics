# Weather and light (the Highland Overlook)

Everything here is drawn by code: no AI images or video, no stock footage, no downloaded textures. Every frame is a
pure function of time (hashed, never `Math.random`), so a frame renders the same every time. One worked scene comes
with it, the **Highland Overlook** (`engine/anime/highland/`): a mossy bluff with an old oak, a forested valley, a
river and mountain ranges, 1920 x 1080. **Start every new weather shot from this scene.**

## Defaults
Use these for a weather shot unless the sentence says otherwise.

- the arc: golden hour -> storm (lightning at 8.0 s) -> cold mist -> snow, 5 s each, 20 s, one continuous shot
- light: warm low sun from the right, violet shadows, amber rim light
- size: 1920 x 1080, 30 fps

## One sentence -> one mood
1. **Read the sentence for the mood:** time of day (dawn, noon, golden hour, dusk, night), the sky (clear, a few
   clouds, overcast, a storm deck), what falls (nothing, drizzle, rain, snow), the air (clear, haze, mist, fog) and
   the feeling (warm, cold, gloomy, calm).
2. **Start from the nearest preset** in `weather.ts` (`flat`, `golden_hour`, `storm`, `cold_mist`, `snow`) and write
   only the numbers that differ, as a `custom` object. Example, "autumn evening with light rain": golden hour, lower
   and redder sun, half the sun hidden, warmer, a little overcast, light rain, more wind (see `AUTUMN_EVENING` in
   `Root.example.tsx`).
3. **Still first:** register it like `Weather-autumn-still`, render one frame, look, fix, then render the moving
   version (`npx remotion render Weather-autumn out/autumn.mp4 --timeout=300000 --concurrency=4`). In the cloud workspace
   use `film.cjs` with the same `preset` and `custom` instead (`cloud-workspace.md`).
4. **To keep it,** add it to `PRESETS` in `weather.ts` as a new named preset.

## The numbers (one preset = one object, `Weather` in weather.ts)
| Group | Numbers | What they do |
|---|---|---|
| sky | `skyTop`, `skyMid`, `skyHor` (RGB) | the sky gradient, top to horizon |
| sun | `sunVis` 0..1, `sunCol`, `glow` | how much of the sun shows, its colour, the glow around it |
| clouds | `cumulus`, `deck`, `overcast` | fair-weather clouds, the dark storm deck, a flat grey lid |
| light | `rays`, `rim` + `rimCol`, `wrap` | god rays, the bright edge on everything facing the sun, light wrapping round leaves |
| shade | `shadow` (RGB) + `shadowK` | the colour shadows take (violet at golden hour, teal in mist): never just darker |
| air | `haze` + `hazeCol` | depth: far things fade into the air colour |
| grade | `exposure`, `sat`, `warmth`, `halation`, `vignette`, `grain` | the camera: brightness, colour, warm/cool, the red glow around highlights |
| weather | `dark`, `wind`, `rain`, `fog`, `snow`, `motes`, `frost` | storm darkness (travels far to near), wind strength, rain, low mist, snowfall, floating light specks, snow on the ground and trees |

Keep the numbers inside what the presets use (for example `halation` <= 0.15, `rim` <= 1.8); past that it looks
like a filter.

## The tricks that make it look painted
1. **Light is not brightness.** Golden hour changes the shadow colour (violet), adds a rim on the edges facing the
   sun and haze in the distance. Turning everything orange is the cheap version.
2. **One slider between moods.** Every number is interpolated, so weather never cuts: `weatherAt(t)` morphs each
   number on its own schedule (the storm front leads, darkness and wind follow, rain starts only once the front is
   overhead; leaving the storm, the rain stops first). Pin any moment with `weather_t`.
3. **The storm front sweeps in on a ragged, soft-edged mask,** far peaks first, then the valley, then the bluff, not a
   fade over the whole sky. See it with `view: {mask: 1}`.
4. **Lightning lights only the edges that face the bolt** for two frames, then a smaller second pulse (`STRIKE_T`,
   `boltAt`, `flashAt`). A white flash over the whole frame looks fake. `STRIKE_T` is just a number: put it on a beat
   of your music.
5. **Mist settles between the tree rows** at its depth (fog sheets behind each row, thinner over dark trees), not a
   grey blur over the picture.
6. **Snow caps each tree** on its top surfaces and keeps dark shadows underneath; tinting the frame white makes a flat
   grey lump. Falling snow comes in three layers (fine and far, swaying in the middle, big blurred flakes at the lens):
   `view: {flakes: [1, 1, 1]}` switches each one.
7. **Close-ups are rendered, not zoomed:** `view: {cam: {z: 2.2, fx: 620, fy: 330}}` renders a sharp crop at 2.2x
   centred on (620, 330). Never scale up a rendered video.
8. **The river is a mirror, not blue paint.** It reflects whatever the sky is doing (a clean silver-blue in clear
   weather with soft green tree reflections along the banks, broken up in the rain), and a lightning strike throws a
   quick glare down it (`glPaint.ts`, the river shader).

## Props (`HighlandScene`)
| Prop | Values | What it does |
|---|---|---|
| `mode` | `'timelapse'` / `'preset'` / `'wipe'` | the 20 s arc / one preset held / preset `a` with `b` wiped in |
| `preset`, `a`, `b` | preset names | which preset(s) |
| `custom` | part of a `Weather` | change some numbers of the preset or the arc (a new mood) |
| `weather_t` | 0..20 | hold the weather at that moment of the arc while camera and wind keep moving |
| `at` | seconds | render a still at that time |
| `view` | `{cam, flakes, mask}` | close-up, snow layers on/off, show the storm mask |
| `wipeAt` / `wipeX` | `[start, end]` s / 0..1 | when the wipe runs / hold the wipe line |

To change the arc itself (other moods, other order, longer acts), edit `ORDER`, `MORPHS` and `TL_SEC` in
`weather.ts`; `LAG` sets which numbers lead and which follow inside each change.

## Lessons (avoid these)
- **Never multiply or dim the whole frame for a storm:** darkness travels far to near (`dark`), and the land's warm
  light dies with the clouds as they arrive (no bright orange mountain under a black sky).
- **Rain that starts before the clouds arrive looks wrong:** keep rain lagging the front.
- **A bolt that fades slowly reads as a neon sign:** two frames on, two off, one afterflash.
- **Halation above ~0.15** turns every edge into a red glow; **haze above ~0.9** erases the mountains.
- **Semi-transparent paint in WebGL must be premultiplied** (`rgb * a`) or soft fog turns into hard white strips.
- **Never add random calls to a seeded paint loop** just for a colour: it reshuffles the whole layout. Use a hash.
- **Never freeze a frame** in a video: render the scene moving, even when nothing important happens.

## What the moods can and cannot do
- **Night, moon and stars** exist only in the parts kit (mood `night`).
- **Storm brightness:** the storm is dark on purpose, and the bolt reads because of it. If a person finds it too dark, raise
  `exposure` to about 1.25 and lower `dark` to about 0.75 in `custom`.
- This weather file drives the Highland scene, and its presets are also the base of the kit's moods. `Hillside`, `AnimeForest` and `WindScene` have no rain, fog or snow. For
  rain, snow or night in a meadow, on a road or at a lake, use the parts kit: every mood works on every kit scene.

## Changes made to this copy of the engine
In `paintHighland.ts`, shapes that shared one blur or colour filter are now drawn on one layer and filtered once (the `soft`
helper), and the valley trees use small scratch canvases (`pads`). Without a graphics card the first frame used to take many
minutes; now it takes about one. The layout, seeds and colours are the original ones. When adding to this scene, never set
`g.filter` and then draw hundreds of shapes: use `soft(g, filter, draw)`.
