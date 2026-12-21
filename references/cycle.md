# The bicycle: model, physics and use

`kit/cycle.ts` draws it with the shared rig (`kit/rig.ts`), `kit/cyclePhysics.ts` moves it. It is a real 3D model projected through the scene's own camera, so one model
serves every view: from the side, riding away, coming toward us, turning, parked. Never redraw it as a flat side picture.

## Use
```ts
cycle({route: [[760, 1070], [930, 905], [1000, 800], [1030, 702]], speed: 3.2, rider: true})   // rides along these ground points
cycle({route: [[800, 1000]], heading: 8})                                                      // one point: parked on its stand
cycleLamp(sameOptions)                                                                         // raw layer after it: lamp and light on the road
```
| Option | Meaning |
|---|---|
| `route` | `[x, y]` ground points, in riding order. Use the path's own points so it stays on the path |
| `speed` | m/s, or `[[second, m/s], ...]`. 2 slow, 4 easy, 6 brisk. Braking hard stops the pedals by itself |
| `coast` | `[[from, to]]` seconds without pedalling |
| `start` | metres already ridden at t = 0 |
| `heading` | parked: 0 faces right, 90 away from us, 180 left |
| `style`, `color` | `city` (step-through, basket, chain guard) or `roadster` (tall diamond frame, black) |
| `basket`, `carrier`, `lamp` | on or off |
| `rider` | `true` or `{shirt, trousers, hair, longHair, skin, shoes, scarf, bag}` |
| `rough` | road bumps in metres: 0.002 tar, 0.005 dirt, 0.012 rough |
| `eye` | camera height in metres (1.5 matches the kit's fences). Size follows from it; do not scale the bike by hand |

Finished shots to copy in `kit/scenes.ts`: `cycle_side`, `cycle_away`, `cycle_lake` (parked), `cycle_night`. Check a new colour or rider
on the sheet: `node film.cjs cycle_sheet out/cs 0 1 1 '{"o":{"color":"#b23a3a"}}'` (six headings), add `"page":1` for one pedal stroke.

## Layout
- Give the bike **its own layer** between the ground layer and the front grass (`air` about 0.1), with `cycleLamp` in a raw layer right after it.
- **Size and distance:** px per metre on row y = `(y - hor) / eye`. At hor 700, row 985 the bike is about 330 px long. It moves
  `speed * px per metre` a second, so a side-on bike at 4 m/s crosses the frame in under 3 s.
- **Travelling shot:** let the camera go along: `pan = px the bike covers / world.par(y)`, small `par` for far layers, `dirtLane(y0, y1)` for
  the road, trees spread over x = 0 ... 1920 + pan, and about 3 times the usual grass count.
- **Toward or away:** plan in metres. Row y is `1700 * eye / (y - hor)` m from the camera; stop the ride before 4 m.

## The physics, and where the numbers come from
- **Frame:** a production steel city bike from bikeinsights.com (State Bicycle Co. City Bike): head 70, seat 73 degrees, chainstay 448, bottom
  bracket drop 60, front-centre 629, rake 60, fork 403 mm. The model's trail comes out at 58.4 mm, the chart's own figure. The roadster is by eye.
- **Wheels** turn by distance / radius (no slip); the front one a little more in a bend. **Crank** = wheel x 18/38; the freewheel lets it stop.
  The chain moves at chainring radius x crank speed. 4 m/s is 54 turns of the pedals a minute.
- **Balance:** the linear Whipple bicycle of Meijaard, Papadopoulos, Ruina and Schwab (Proc. R. Soc. A, 2007) with its benchmark matrices.
  Our copy gives the paper's self-stable range, 4.292 to 6.024 m/s. A rider is added as feedback on the steering. So it wobbles
  more the slower it goes (steering about 1.9 degrees rms at 1.2 m/s, 0.2 at 4), and gusts push it. It steers into a fall; it never just tilts.
- **Bends:** lean = atan(v^2 x curvature / g), steer = atan(wheelbase x curvature).
- **Bumps:** both wheels run over the same road, the rear one a wheelbase later, so the bike pitches.
- **Legs:** two bones from hip to ankle; the foot stays on the pedal and the sole tips with the stroke. Ranges: ankle 27, knee 82, hip 48
  degrees, against 26.9 +/- 10.5, 75.2 +/- 7.2 and 43.9 +/- 3.7 measured (BMC Musculoskeletal Disorders, 2021). Knee at its straightest 38 degrees.
- **Spokes** are spread over the shutter time, or the wheel would seem to stand still or turn backwards at some speeds.

## The same technique for another machine (rickshaw, scooter, cart, boat)
1. Look up real measurements and how it moves; write them as data with the source.
2. Put motion in a file without drawing, and test it with numbers (no slip, known speeds, joint ranges).
3. Build it in metres from `Rig` pieces (`tube`, `path`, `poly`, `limb`, `ball`, `box`, `mesh` for curved skins): each is sorted by depth, so every view works.
4. `rideTable` gives place, heading, lean and wheel turn along a route for anything on wheels.
5. Look at a sheet of six headings before putting it in a scene. In a moving camera shift the object in the world, not its picture.

## Limits
The rider is a simple figure for mid and far shots (up to about 500 px tall): no close-ups, speech or getting on and off. One rider per bike.
