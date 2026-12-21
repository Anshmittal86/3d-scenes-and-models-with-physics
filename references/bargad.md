# Bargad (banyan): five realistic 3D scenes, and a night scene that moves by physics

This part is different from the rest of the skill. The painted engine (`engine/anime/`) is 2D and fast; the banyans are
**real 3D geometry grown from numbers, lit by Blender's Cycles**, and look like photographs. Use it when the person asks for a bargad /
banyan / vat vriksh, for "realistic" trees, or names one of the five scenes. Finished stills are in `engine/bargad/stills/`: look
at them first, and if a still is all that is needed (a background, a thumbnail), use the file as it is.

| File | Scene | Built on |
|---|---|---|
| `khet.py` | 1. a lone umbrella-shaped tree in a field at sunset | the general form |
| `gaon.py` | 2. village square: one pale fluted trunk, round stone platform, sacred thread, huts | Chhindwara village tree |
| `van.py` | 3. inside an old banyan: level limbs on dozens of root pillars, a path, sunbeams | Big Banyan Tree, Bangalore |
| `mandir.py` | 4. a brick shrine swallowed by roots, misty morning | shrine at Itonda, Birbhum |
| `talaab.py` | 5. moonlit pond: root curtains over the water, lotus, floating lamps, fireflies | imagined |

Photos were only looked at; nothing from them is in the pictures.

## Setup
Copy `engine/bargad/` to a working folder and run there (never inside the skill). Needs Python with `bpy` (`pip download bpy --no-deps`, then install
the wheel in a venv made with `--system-site-packages`; tested with 5.x), `numpy`, `opencv-python`, `scipy`, `OpenEXR`; `gcc` and `ffmpeg` for the film.

```
python khet.py 960 540 16        # draft, about a minute -> khet.png
python khet.py 1920 1080 48      # final, 8 to 13 min on 2 cores -> hd/khet.png
python fin.py khet               # bloom, contrast, colour, vignette -> hd/Bargad_khet.png
```
Always draft, look, fix, then render in HD, in the background (one render at a time).

## Making a new banyan (do not just recolour one of the five)
Parts are in `grow.py` (pure numpy) and `kit.py` (Blender side). Change the **structure**, not the seed:
- `limbs`: list of dicts: start point, azimuth, start and end elevation, length, radius, wander. This is the tree's character.
- `top(x, y)`: the soft dome the crown is pressed under (wide and low, or tall). `crown()` grows four levels of branches and the sprigs.
- `surf(theta, z)`: the trunk's radius as a function; lobes give the fluting. `trunk()` / `cords()` run roots over any such surface, also a building (`mandir.py`), with `part=` to keep a doorway clear.
- `pillars()`: hanging roots that reached the ground and fused; `curtains()`: free roots. Few pillars = a young tree, many = an ancient one.
- `grove`, `palm`, `field` (grass), `litter`, `boxes` (bricks, stones), `lathe` (pots, lamps), `stone`, `bark`, `leafmat`, `dirt`.
- `world()` sky and sun, `haze()` mist and sunbeams (.002 clear to .006 thick; more turns it white), `camera()`.

Seen and fixed, so avoid: an open flat trunk top (close it with the `sqrt(clip(1-...))` factor), a limb end in view (hang a bundle on it),
bark lighter than about .35 (looks like plastic), wavy `sway` on roots above .04 (looks curly), colour ramps for anything tiny like the moon's disc (they have
256 steps: use math nodes).

## Physics
Read `references/bargad-physics.md`. `talaab.py` moves today: limbs, leaves, hanging roots, grass, far trees, palms, water, pads, lotus, lamps, falling
leaves, fireflies. The other four are stills; the same method works for them, and the guide says what to connect.
