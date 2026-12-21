# Gehne: jewellery by code, with swing physics and its own sound

Jewellery from several cultures, modelled from numbers (no scans, no downloaded models), rendered in Blender Cycles with
physically based metals, stones, pearls and glass, and moved by a small physics engine. Everything is in `engine/gehne/`
(it uses the bargad `kit.py`).

| File | Job |
|---|---|
| `rupa.py` | shapes as arrays: spheres, tubes, rings, lathes, cut stones (brilliant and flat polki), cabochons, cable chain, catenary |
| `gehna.py` | the pieces (sizes in mm from real ones) |
| `sajja.py` | materials and a velvet studio: `python sajja.py 800 96` -> `out/<piece>.png` |
| `jhoola.py` | swing physics: point masses on stiff links (Verlet + averaged Jacobi), parts hung from parents, bells twist |
| `film_gehne.py` | a rosewood stand with jhumkas, maang tikka and paayal; two taps and a breeze. `sim`, then `W H SPP from to step` |
| `awaaz.py` | sound from the simulation: ghungroo rings, pearl ticks, clapper ting, knocks on wood |

## Pieces
| key | what | made of |
|---|---|---|
| `jhumka` | India: flower stud, dome-shaped bell with grain rows and a ruby/emerald band, 16 pearl drops on the rim, clapper pearl | `sona manik panna polki moti` |
| `tikka` | India: maang tikka, hook, 16 cm chain, round pendant (polki centre, emerald petals, ruby ring), 5 pearls | same |
| `choodiyan` | India: stack of glass bangles, lac bangle with gold flecks, two twisted gold kadas | `choodi_* lakh sona` |
| `paayal` | India: silver anklet chain with ghungroo (hollow split bells with a loose shot inside) | `chandi` |
| `squash_blossom` | Navajo (USA): round silver beads, blossoms that flare into three petals, a crescent naja with turquoise | `chandi firoza` |
| `maasai` | Maasai (Kenya/Tanzania): flat collar of glass seed beads in colour bands, fringe of bead strings | `kaanch_* dori` |
| `torc` | Celtic Europe: six gold strands twisted into a rope, open ring, round terminals | `sona` |

Materials (`sajja.mat`): `sona` 22k gold (polished, darker and rougher in the grooves where polish never reaches), `chandi`
oxidised silver (black in the recesses), `moti` pearl (subsurface, clear coat, thin-film iridescence), `manik` `panna` `polki`
(clear stones: IOR 1.76, 1.57, 2.42, set on gold so the foil shows through, as in kundan), `firoza` turquoise with matrix
veins, `kaanch_*` opaque seed beads, `choodi_*` clear coloured bangle glass, `lakh` lac with gold flecks, `makhmal` velvet.

## Physics, briefly
Every swinging part is a point mass on a stiff link to its pivot; the pivot is a fixed hook, a chain particle, or a point
carried by the parent part's frame (pearls on the bell rim, drops on the pendant). The part's orientation is the turn
from straight down to its link, plus a twist angle that rings like a torsion pendulum (jhumka bell 1.6 Hz, pendant 0.9 Hz).
A jhumka bell on a 2 cm link swings about 3.5 times a second, which is why real jhumkas shiver rather than sway. Chains are rows of
links; Jacobi corrections are averaged over each particle's links, which keeps 40 substeps per frame stable.
Excite with `move(t)` (the stand is tapped: a decaying 6-7 Hz shake of the bar) and `wind(t)` (air drag on every part).

## Commands
```
python sajja.py 800 96                      # stills of every piece (about 1 min each)
python film_gehne.py sim                    # 8 s of physics (1.5 s settle), about 4 min -> jhoola.pkl
python film_gehne.py 1280 720 16 0 195 2 & python film_gehne.py 1280 720 16 1 195 2 &   # frames (bpy venv), ~30 s each
python awaaz.py                             # awaaz.wav from the same simulation
ffmpeg -framerate 30 -i fr/%04d.png -i awaaz.wav -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -shortest gehne.mp4
```
To hang another piece: build it around its hanging point with `G` from `rupa.py`, then in `rig()` add particles
(`J.p`), links, `J.part(name, pivot, end)` and the geometry for that part.
