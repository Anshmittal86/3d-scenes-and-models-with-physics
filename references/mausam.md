# Mausam: five weathers with real trees, real light, and a drawn Radha who belongs in them

The look between a photograph and a painting: 3D trees lit by Cycles, moved by one physical wind, soft animated-film colour, and a 2.5D
character lit by the same sky. **Use this for any weather shot, or whenever the character stands in a landscape.** The older painted
weather (`engine/anime/highland/`, `weather.md`) stays for flat anime shots only. Everything is in `engine/mausam/`.

| Scene | Tree | Weather | Paper |
|---|---|---|---|
| `dhoop` | gulmohar in flower | morning sun, ground mist, falling petals | string of tissue flags |
| `aandhi` | date palms, neem | dust storm, straw in the air | posters on a wall, loose newspapers |
| `baarish` | kadamb with its orange balls | monsoon, pond, lightning | a newspaper boat that floats |
| `kohra` | bamboo grove | winter fog, pale sun | wet notices on a post |
| `barf` | deodar (Himalayan cedar) | snowfall, mountains | string of plain coloured flags |

| File | Job |
|---|---|
| `ped.py` | grows the trees: `umbrella` (broad-leaf crown), `shanku` (conifer), `baans` (bamboo); sprigs: `tahni`, `phool`, `gend`. All share one skeleton T0 > T1 > T2 > T3 > sprigs |
| `drishya.py` | builds a scene, lights it once, writes 7 sheets + geometry to `parat/<name>/` |
| `mausam.py` | **the numbers of each weather**: wind, gusts, fog, exposure, Radha's place and light. Change these first |
| `hawa.py` | `prep` (colours of hidden leaves), `sim` (springs for limbs, twigs, leaves, grass, palms; pond waves, rain rings, boat), `still`, `draw` |
| `chitrakaar.py` | one frame: scene > water > paper > fog by true distance > Radha > what falls > camera and film curve |
| `raushni.py` | lights Radha from the scene's own sky, sun and lightning |
| `kagaz_ka_kaam.py` | paper and rope in every scene, simulated and drawn by `engine/kaagaz/` |
| `chitra.c` | the small renderer (the bargad one, with water colour and drifting sky as arguments) |
| `awaaz.py` | wind and leaves from the same gusts, rain, thunder after the flash, birds, paper |
| `../../kirdaar/rig25d/sundar.py` | turns flat rig parts into colour + surface normals |

## Making a shot
```
python drishya.py dhoop 640 360 12                   # look first: 40 s -> /tmp/dhoop.png
python drishya.py dhoop 1920 1080 20 parat           # sheets: 6 to 15 min. One at a time: it needs 3 GB of memory
python hawa.py dhoop prep; python hawa.py dhoop sim  # 10 s, 35 s
python hawa.py dhoop still 60 180                    # look: /tmp/v/dhoop60.jpg
python hawa.py dhoop draw 0 240 1                    # 4 to 10 s a frame; -> parat/dhoop/fr/
```
It runs straight from a clone: it finds `engine/bargad/` and `engine/kaagaz/` beside itself and compiles `chitra.c` on first use. First make the
posters once (`node chhapai.mjs` in `engine/kaagaz/`, see `kaagaz.md`). Use the Python that has bpy, OpenEXR, numpy, scipy and opencv.
`radha.sh` renders her frames (set `RIG` and `MAUSAM`), `khincho.sh dhoop aandhi ...` draws whole scenes, `jodo.sh film.mp4` joins them.

## Radha
1. `python sundar.py` in the rig folder: `radha3` (cel art) -> `radha4` (softer, coloured lines) and `radha4n` (the same parts as normals).
2. Render each shot **twice** with the same keys, once with each rig, transparent, to `radha/<scene>/c` and `/n`.
3. `raushni.shade()` does the rest: sky light by direction, a soft key, warm edge on skin, metal only on gold, sun through the veil, rim, flash.
`tej` (overall), `kg` (key strength) and `rim` in `mausam.py` tune her. If she looks pasted on: lower `tej`, raise `rim`, blur the far trees (`dof`).

## Seen and fixed, so avoid
- Fog colour taken from the sky beside the sun washes the frame out: it is capped by the brightness of the sky overhead.
- Never pass a temporary array's pointer to C for later use (`set_light` keeps it): white specks and NaN.
- Paper glued to a wall needs the wall pushed back 6 mm in depth, or it shows in patches.
- Thick limbs with few leaves look like dead wood: raise `dens` (leaves grow with its cube), keep limb radius near .15.
- Twigs that hang under the crown are pruned with `chhaant` (height in metres).
