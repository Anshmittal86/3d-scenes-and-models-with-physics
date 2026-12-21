# Moving a Cycles-lit scene with real physics

One HD frame in Cycles takes 8 minutes, so a film that way takes days. Instead: **light the scene once, move the real geometry.**
1. `parat.py` renders the scene once in 12 sheets (ground and sky, far trees, grass, wood, roots x2, leaves x5, pond things) and saves every mesh, instance and branch.
2. `hawa.py prep` finds, for every leaf, root and blade, where it was in its picture; hidden ones borrow the colour of their nearest visible neighbours.
3. `hawa.py sim` runs the physics (about 2 min for 14 s).
4. `hawa.py draw` draws the moved 3D geometry with a small C renderer (`raster.c`), taking each point's colour from where it was at rest. About 5 s a frame at 1920x1080 with 2x2 smoothing. The camera can move, because it is all 3D.

```
python parat.py talaab 1920 1080 40          # geometry, colour table and 12 sheets: 45 to 60 min, run in the background
python hawa.py prep && python hawa.py sim
python hawa.py still 160                      # look at a few frames first -> /tmp/st160.png
python hawa.py draw 0 420 2 &  python hawa.py draw 1 420 2 &  wait      # two processes, every second frame each -> parat_talaab/fr/
mkdir -p au; python awaaz.py 14 au            # crickets and leaf rustle that follow the same gusts
# then scripts/mix.py with raat-cues.json (put river, wind and flute recordings beside it, or drop those lines; see sound.md) -> au/mix.wav
ffmpeg -framerate 30 -i parat_talaab/fr/%04d.jpg -i au/mix.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac film.mp4
```
To test quickly run `parat.py talaab 480 270 4` first (2 min): everything works, only blurred.

## The models (all driven by one `wind(x, y, z, t)`)
| Thing | Model |
|---|---|
| wind | gusts that travel left to right at 6 m/s, with eddies; weaker near the ground. Edit `gust()` for when and how strong; keep `awaaz.py` the same |
| limbs, branches, twigs | damped springs, 0.4 Hz for a limb to 2.4 Hz for a twig; each is carried by its parent |
| leaves | flutter round their own stalk at 2 to 5 Hz, more in the gust; the twig also turns |
| hanging roots | a chain hung from its moving limb: tension is the weight below, wind drag by thickness, strong drag under water |
| grass, reeds, far trees, palms | springs with their own speed; far trees share a slow field so neighbours move together |
| pond | a wave equation on a 5 cm grid (rings from drips, leaves, roots, lamps) plus wind waves with true deep-water speed that grow in the gust; mirror image, Fresnel, moon glitter |
| pads, lotus, lamps | float: height and tilt from the water, pads on a stem-spring, lamps drift with the wind and bump off pads |
| falling leaves, flames, fireflies | tumbling plates with drag; flames lean and flicker; fireflies wander and blink |

Amplitudes that looked right: limb 9 cm, twig tip 30 cm, longest root 1.5 m in the strongest gust, rings 1 to 1.5 cm. More looks like rubber.

## Connecting another scene
`parat.py` expects the names used in `talaab.py`: crown `T`, sprigs `spr`, free roots `st`, limb centre `c0` and `zc`, shore function `gr`, moon direction `md`, and the object names in its
`LAY` table. Give a scene those names, list its objects in `LAY`, and in `hawa.py` set the layer of each mesh (`MESH`), the size of the first three tube sets in `verts()` and, with no water, skip
`C.water`. Things that never move (huts, shrine, platform) only need a layer. Expect an hour of wiring for a new scene.

## Traps
- Arrays passed to C must be float32 and contiguous (`cont(a, f4)`): a float64 array gives black bands, not an error.
- A push on the water must go into **both** time levels (`h0` and `h1`), or it becomes a kick and a hump grows.
- Look up a picture only where its alpha is above .88, or pale fringes appear round leaves and roots.
