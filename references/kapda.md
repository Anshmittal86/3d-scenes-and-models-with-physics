# Kapda: cloth from around the world, woven by code, moving by its own numbers

Garments and fabrics for a story, made the same way as the kaagaz kit: the weave or print is drawn by code (`bunai.py`), and
the cloth is simulated with the kaagaz engine (XPBD: stretch, shear and bending links, wind pressure, gusts). Each fabric
carries its **own physics numbers**, so a chiffon dupatta lifts and flutters at 0.5 m/s while a wool tartan only sways.
Everything is in `engine/kapda/` (it uses `engine/kaagaz/kaagaz.py`, `kaagaz.c` and the bargad `kit.py`, `grow.py`).

| File | Job |
|---|---|
| `bunai.py` | the loom: every fabric as a function -> `Kapda` (front, back, size, and physics). `python bunai.py` -> `out/bunai_namoone.jpg` |
| `set_chhat.py` | a city rooftop at evening: cement floor, parapets, stair room, black water tank, four GI-pipe washing lines, neem trees |
| `film_kapde.py` | hangs the fabrics: folded over a line (two layers kept apart) or pegged by the top edge; rope and plastic pegs drawn |
| `banao.py` | the reel: `draw K N`, `sound`, `join out.mp4` |

## Fabrics ready to use (`KAPDE`)
| key | from | size (m) | g/m2 | bending B (N m) | notes |
|---|---|---|---|---|---|
| `saree` | India, bandhani | 2.6 x 1.1 (part of 5.5-6.5 m) | 60 | 6e-7 | red with tie-dye dots, green borders, pallu; air passes 30% |
| `dhoti` | India, mulmul | 2.2 x 1.1 | 70 | 1.2e-6 | off-white, thin border |
| `dupatta` | India, georgette | 2.25 x 1.0 | 50 | 5e-7 | pink, gold buti and gota edge; the lightest, flies first |
| `kente` | Ghana, Asante/Ewe | 1.6 x 2.4 | 260 | 2.5e-5 | 10 cm strips sewn edge to edge, blocks offset like a checkerboard |
| `kanga` | East Africa | 1.5 x 1.1 | 110 | 4e-6 | printed border and centre motif |
| `tartan` | Scotland | 1.4 x 2.6 | 380 | 4.5e-5 | invented sett, 2/2 twill; heavy, barely lifts |
| `keffiyeh` | Levant | 1.2 x 1.2 | 150 | 7e-6 | net pattern, borders, knotted fringe |
| `serape` | Mexico | 1.0 x 2.0 | 300 | 3.5e-5 | mirrored stripes, central diamond, fringe |
| `batik` | Java | 1.1 x 2.0 | 115 | 4e-6 | kawung (four petals) with wax crackle |

To add one: copy the nearest function, draw front (and back: print bleeds through, woven is the same both sides), and set
the numbers. Bending from fabric tests (Kawabata KES, gf cm2/cm) converts as 1 gf cm2/cm = 9.8e-5 N m. Rough guide:
sheer silk/chiffon 2-6e-7, cotton lawn 1-2e-6, printed cotton 3-5e-6, shirting 5-10e-6, wool suiting 1-3e-5, heavy wool and
handwoven 3-6e-5. Paper newsprint is about 4e-5 for comparison: cloth is light **and** soft, paper is light but stiff.
`por` (0-0.5) is how much wind blows through an open weave; `cs`, `csh` are stretch and shear compliance; `wr` wrinkle depth.

## Hanging
```
from film_kapde import duniya          # TANGA lists (design, line, centre x, 'over' | peg positions along the top edge)
w = duniya(); w.run(12, sweeps=8)      # 20k nodes, about 6 min on 2 cores for 12 s
```
- **folded over a line** (`'over'`): the middle row is tied to the rope; front half and back half are kept 1 cm apart with
  `World.apart(A, B, d)` (new in the engine), so the two layers slide on each other and never pass through.
- **pegged** (list of u positions): the top edge is tied at those points; light fabrics belly out between pegs.
- the rope itself is simulated (70 nodes per line, pinned at the pipes) and sags under the wet weight.
- put heavy fabrics near the camera and light ones farther, against the sky: the light ones move most and read best there.
- wind for cloth is gentle: 0.4-1.7 m/s gusts already make chiffon fly. Paper scenes use 2-4 m/s.

## Setup and commands
Needs the kaagaz setup (bpy venv with OpenEXR, numpy, opencv, scipy, gcc, ffmpeg). Copy `engine/kapda/`, then beside it
the kaagaz files (`kaagaz.py kaagaz.c drishya.py kit.py grow.py plate.py purana.py`). Use the **bpy venv python** for
anything that reads the plates.
```
python bunai.py                                    # fabric sheet
python set_chhat.py 640 360 12                     # draft plates, 30 s;  1920 1080 40 is about 11 min
SEC=4 python film_kapde.py 60 115                  # simulate 4 s, look at frames 60 and 115 -> /tmp/k60.png
python banao.py draw 0 2 & python banao.py draw 1 2 & wait
python banao.py sound; python banao.py join kapde.mp4
```
