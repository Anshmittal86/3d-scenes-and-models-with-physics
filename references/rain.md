# Rain

The Code Frames rain engine, with two finished scenes, plus the same rain as kit parts for new places.

| You want | Use |
|---|---|
| a new place in the rain (road, river, garden, any kit scene) | **the kit parts below** |
| the creator's pond or veranda as designed | `pond` / `engawa` (films) or `RainPond-*` / `RainCozy-*` (Remotion), code unchanged |
| water that fills the frame, koi, close-ups of rings | copy `rain/pond/pond.ts`, as the second half of this file explains |
| a house, roof edge, veranda, garden with puddles | copy `rain/cozy/` |

## Rain in a kit scene (`kit/rain.ts`, `kit/rainfall.ts`)
Switch it on in the scene and use a rainy mood:
```ts
my_scene: {sec: 7, hor: 620, rain3d: true, mood: 'downpour', camera: {pan: 60}, layers: rainLane(onWater, onLane, of)}
```
- `rain3d: true` replaces the kit's flat rain with drops in real depth: a far veil, streaks between the layers, a few soft ones past the
  lens. Knobs: `rain3d: {v: 6, shutter: 1/24, lean: 1, size: 1}`. The amount is the mood's `rain` (0.3 drizzle, 1 steady, 1.6 pouring).
  Wind leans the rain; a travelling camera leans it backwards, as it should.
- Moods: `downpour` (heavy slate sky, dark wet greens) is made for it; `monsoon` is brighter, `storm` has lightning. For a wet dusk with
  lamps lit, see `DUSK` in `scenes.ts` (`stars` above 0 lights every lamp).

| Part | What it does |
|---|---|
| `rainWater({y0, y1})` | a river or lake in the rain, instead of `water()`: everything before it mirrored, every ring bends the mirror. `n` rings a second, `ring` size in m, `calm` |
| `wetRoad({y0, y1, puddles, sheen, of})` | over a `dirtLane`: the road darkens and shines, puddles mirror the sky. `of: [[part, base row]]` adds the reflection of what stands there: pass the same part (and its lamp) as in its own layer |
| `splashes({y0, y1, n, path})` | small crowns on open ground; last in that ground's layer |
| `drips([[x, y, groundY]])` | drops letting go of an awning, roof or branch |
| `stoneLantern`, `lanternFlame`, `boulders`, `hydrangeas` | `[[x, ground row, size]]`, from the creator's scenes. Put them before the grass of their layer; `lanternFlame` in a raw layer after |

Order: `rainWater` and `wetRoad` each alone in a `raw` layer. `wetRoad` right after the layer with the lane, before the vehicles.
`rainLane(onWater, onLane, of, w, puddles)` is the ready place: vehicles at base row 955 to 970, `w` = grass share (2.8 for a pan of 3950).
Finished shots: `rain_rickshaw`, `rain_naav`, `rain_thela`, `rain_garden`.

**Checked:** one 1080p frame takes 1.5 to 3.5 s in the cloud workspace (pond and engawa about 1 s after 45 s of painting).

**Limits:** the road mirrors only what is in `of`. Seen from this low eye the mirror on the road shows mostly sky and wheels. Rain does not
stop under an awning. People stay dry. Sound: `sound.md`.

## The creator's guide (pond and engawa)
Below, "this skill's engine" is the same `engine/` folder; its setup steps are already covered by `SKILL.md`. In the cloud workspace film
them with `node film.cjs pond out/p 0 600 1 '{"opts":{"amount":1.6}}'`; `{"at": 9}` holds one moment.

### Defaults
Use these unless the person's sentence says otherwise. The person can change them (or ask Claude to): every scene
after that follows the new defaults.

- time of day: overcast late afternoon, cool grey-teal light, one warm light source (a lantern)
- rain: steady medium rain (`amount: 1`), leaning about 9 degrees, one gust about 6 s in (15 degrees)
- camera: low, about 1.35 m above the ground, a slow 20 s push-in
- size: 1920 x 1080, 30 fps

### One sentence -> one scene
1. **Read the sentence for the parts:** the place (forest pond, street, temple yard, garden, a single puddle), what
   stands in it (trees, a roof, a lantern, rocks), the weather (drizzle, downpour, gusty), anything special (koi,
   a dripping branch, a warm window). Fill the rest from the Defaults.
2. **Copy, don't start empty.** Copy `pond/pond.ts` + `PondScene.tsx` (or the engawa files) to a new folder and give
   them a new name. Register `<Name>-move` (20 s) and `<Name>-still` like the examples.
3. **Keep the engine, change the world.** Leave the camera, the rain bands, the landings, the mirror (`water()`) and
   `post` alone. Change only what is painted: the sky (`paintSky`), the far ridges (`ridge`), the flat tree rows
   (`treeRow`), the shore shape (`shoreZ`), the live trees (`FRONT`), the props and the foreground.
4. **Build in layers, far to near, each at a real depth in metres** (X right, Y up, Z away): sky, ridges, misty
   conifers, the main tree line or buildings, the water or wet ground, then reeds, rocks and the branch up close.
   The push-in then moves near layers faster than far ones by itself.
5. **Set the mood with the knobs below**, then **still first**: render one frame, look at it, fix colour, spacing and
   framing, and only then render the moving version (`npx remotion render <Name>-move out/scene.mp4 --timeout=300000
   --concurrency=4`).

### How it works
1. **One camera, real depths.** Everything has a depth in metres. Flat layers painted once are moved each frame by
   the camera (`cam.ts`: `proj`, `xf`, `setXf`), so a push-in gives every layer its own parallax.
2. **Rain is a volume, not a texture.** Drops live in depth bands (`rain.ts`): far away thousands of fine, faint
   drops that read as a grey veil; in the middle thin fast streaks; in front of the lens a few big, soft, blurred
   streaks. Each drop falls at speed `v`; the camera shutter turns it into a streak `v x shutter` long; the wind
   `air(t)` tilts it. Bands are sorted with the scene layers, so rain falls *between* the trees.
3. **Landings.** Where a drop meets water: a splash crown for 2-3 frames, then a ring that spreads and fades
   (flat ellipses far away, rounder up close: perspective). A ring emitter spreads about 200 new rings a second
   evenly over the whole pond, so the near water never looks bare.
4. **The mirror.** Every layer is drawn a second time, flipped at its own waterline (the sky about the horizon),
   darkened with a little teal (real water never reflects at full brightness), then bent by a displacement warp:
   each ring pushes the reflection outward and pulls it back in. A soft shimmer keeps it alive between drops; koi
   are drawn under the surface and their wake bends it too.
5. **Wind in one field.** One gust envelope (`gustEnv`) drives the rain lean, the trees (stiff trunks, pivoting
   branches, fluttering leaves), the reeds, the branch, falling leaves and cat's-paw wavelets on the water, rolling
   left to right.
6. **Air and light.** Haze grows with depth, low mist lies on the water, the lantern's glow is stretched into a
   golden ribbon on the water. A light warm bloom, cool grade, vignette and grain at the end; never a whole-frame
   filter that hides the drawing.

### Knobs (pond.ts unless noted)
| Knob | Low | High | What changes |
|---|---|---|---|
| `PondOpts.amount` | 0.3 drizzle | 1.6 downpour | streaks in every band, rings, splashes |
| `AIR0` + the gust in `air(t)` | 0.9 (~9 deg) | +0.6 in the gust (~15 deg) | rain lean; trees, reeds and branch follow `gustEnv` |
| `gustEnv(t)` | starts 6 s | ends ~13 s | when the gust comes and how long it lasts |
| `PondOpts.ring` / `RING.size` (rain.ts) | 0.13 small, sharp | 0.45 big, lazy | ring size |
| `RAIN.v` | 4 (soft, almost snow) | 7 (harsh) | fall speed |
| `RAIN.shutter` | 1/60 (dotted drops) | 1/12 (long lines) | streak length |
| `PondOpts.warp` | `false` (frozen mirror) | `true` | rings bending the reflection |
| `PondOpts.shimmer` / `tint` | `false` | `true` | surface life between drops / darker, teal water |
| `PondOpts.bands` | `'far'` / `'mid'` / `'near'` / `'flat'` | `'all'` | show one rain layer alone (teaching) |
| `PondOpts.view` | `{s: 1}` | `{s: 2.5, ox, oy}` | a close-up rendered natively (sharp, not a zoomed video) |
| `PondOpts.knob` | | | ramp `amount` or `ring` during a clip, e.g. drizzle to downpour in one shot |

Pass options as props: `<RainPond at={9} opts={{amount: 1.6}} />` for a still, `<RainPond t0={2} rate={0.25} />` for
native slow motion starting at 2 s.

### Lessons (avoid these)
- **Too much rain reads as noise.** Keep the near bands soft and faint (alpha <= 0.17); if it looks like a white
  scratch screen, lower the counts, not the alpha of the far veil.
- **Rings drawn bright and crisp on top hide the warp** and look drawn on. Keep `RING.alpha` around 0.6; the bending
  of the reflection is what sells water.
- **A warp you can't see is no warp:** check with `warp: false` side by side, not by eye.
- **Shimmer too fast or too strong gives saw-tooth edges** on every reflection; keep it under 1 px.
- **Strong gusts tear trees apart** if the wood is cut coarsely: the pond plants trees with fine wood slices
  (`WOOD.rows = 4`) and a lean of `T.amp = 125`. Raise the lean slowly and look at the gust peak frame.
- **A pale, ruler-straight shoreline looks fake:** keep the lip dark and thin, with uneven wet grass along it.
- **Never add random calls to a seeded paint loop** just for a colour: it reshuffles the whole layout. Use a hash.
- **Never zoom a rendered video to make a close-up** (it goes soft): render the crop with `opts.view` instead.
- **Never freeze a frame** as a still in a video: render the scene moving, even when nothing important happens.
