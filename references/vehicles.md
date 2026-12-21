# Cycle rickshaw, thela and naav

`kit/vehicles.ts`, built the way the trees, the weather and the bicycle are: numbers describe the thing, physics moves it
(`cyclePhysics.ts`), the shared 3D rig paints it through the scene's camera (`rig.ts`), and light and weather come from the mood.
The bicycle has its own guide, `cycle.md`; read that for routes, sizes, the travelling shot and building another machine.

## Use
```ts
rickshaw({route: [[-700, 985], [3000, 985]], speed: 2.8, passenger: true})      rickshawLamp(same)
thela({route: [[-200, 990], [2600, 990]], speed: 0.95})                         thelaLamp(same)
naav({route: [[260, 850], [1000, 835], [1800, 800]], speed: 1.1})               naavLamp(same)      // points on the water
```
One route point = standing or moored there, with `heading` (0 right, 90 away, 180 left). Each goes in **its own layer**; its lamp in a
raw layer right after (it lights only in moods with stars). The naav's layer comes right after the water's raw layer, the others after the
ground or lane. `riverLane(onWater, onLane, season, w)` in `scenes.ts` is a ready place with slots for all three.

| | Options besides `route speed start heading eye` |
|---|---|
| `rickshaw` | `color hood hood2 seat hoodUp coast driver passenger passenger2 lamp rough` |
| `thela` | `goods` (tomato orange mango greens brinjal banana onion flowers, 2 to 10 heaps), `awning: [colour, colour]` or `false`, `color vendor lantern seed` |
| `naav` | `length beam hull band band2 inside rate` (strokes a minute) `chop` (wave height, m) `rower passenger lantern` |

People take `true`, `false` or `{shirt, trousers, hair, longHair, skin, shoes, turban, scarf, bag}`.
Finished shots: `rickshaw_ride`, `thela_morning`, `naav_river`, `ghat_evening` (all three at night). Check colours from six sides:
`node film.cjs vehicle_sheet out/v 10 11 1 '{"kind":"thela","o":{"color":"#b23a3a"}}'`.

## How each one moves
**Rickshaw.** Three wheels, so it never leans into a bend or wobbles; it rolls a little outward. In a bend the outer wheel covers more
ground than the inner one (track x angle). The seat, hood and passengers ride on leaf springs: 2.4 swings a second, dying away.
Each back wheel meets its own bumps. The driver pedals with the bicycle's leg model; one long chain to the rear axle.
Size from a published figure (2.5 m long, 1 m wide, 1.8 m high with the hood); the shapes are by eye.

**Thela.** Four cycle wheels, pushed at walking pace, 0.7 to 1.2 m/s (faster looks like running). The vendor leans into the bar. Steps: about
0.61 m at 1.3 m/s, shorter when slower; each foot is on the ground for 60% of the stride and, while there, stays exactly in place. The heaps
tremble with the load, scale and lantern swing, the awning flutters in the scene's wind. Deck size is by eye.

**Naav.** The hull floats: it answers small deep-water waves (long ones travel faster) averaged over its length, with its own slow heave and roll.
The rower faces the stern. The pull takes 38% of each stroke, about 22 strokes a minute; every pull pushes and water drag, growing with the square of
speed, slows, so the boat surges (1.13 to 1.37 m/s around 1.2). Blades go in and out of the water, drip, and leave rings; the wake opens at
Kelvin's 19.5 degrees. The reflection is the same model upside down, broken by the ripples. Keep speed at 0.6 to 1.6 m/s.

## Notes
- `rickshaw` and `thela` need a lane: `dirtLane(925, 1048)` with the route at y 985 to 990.
- Let the naav's route stay at least 50 px inside the water's two edges.
- The hood hides passengers from some sides; `hoodUp: false` shows them.
- In a snow mood the water freezes: leave the naav out or moored.
- The people are simple figures for mid and far shots. They do not get on or off, stop and sell, or talk.
- New machine: copy the nearest of the three and follow the last part of `cycle.md`. `rig.ts` gives `tube path poly limb ball box mesh` and
  `figure` (a person from joint positions); `sub` gives a part its own frame (a sprung seat, a person facing the other way).
