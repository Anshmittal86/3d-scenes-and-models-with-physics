# Kaagaz: posters, notices, newspapers, hoardings, and how wind treats each of them

Printed things for a story: what they look like (drawn from code, Hindi included) and how they behave when pasted, half pasted, pinned, tied, hung or lying
on a road. Realistic 3D look, like the bargad scenes. Everything is in `engine/kaagaz/`.

| File | Job |
|---|---|
| `chhapai.mjs` | the print shop: every design as HTML/SVG -> `chhap/<id>.png` + `list.json` (true size in mm, weight in g/m2) |
| `purana.py` | weathering: faded ink, misprint, stains, folds, creases, torn white edges; also makes the back, with show-through |
| `kaagaz.py`, `kaagaz.c` | the paper physics (`World`) and the renderer (`Film`) |
| `drishya.py` | lights a set once in Blender Cycles, sky and sun apart, so moving paper throws a real shadow on it |
| `set_*.py` | five sets: `deewar` wall, `bord` notice board, `sadak` road, `hoarding`, `rassi` string between poles |
| `film_*.py` | the papers and wind for each set; `banao.py` renders the reel, its sound and the join |
| `namoona.py` | one picture of all prints, to choose from; a ready copy is `namoone.jpg` |
| `stills/` | one frame of each finished set |

## Prints ready to use
film poster, mela, dangal, jadugar show, job poster (naukri), typed notice (chowkidar), tuition with tear-off strips, missing parrot (tota), room to let (kamra),
blood donation (rakt), sale pamphlet, handwritten letter (chitthi), newspaper front page and classified page (akhbar, akhbar2), 20 x 10 ft flex, painted wall warning
(mana), board title (bord). For the story, **add or change a design in `chhapai.mjs`**: copy the nearest one, give `w,h` in mm, `px`, `gsm`, and the HTML.
Keep every name, brand and number invented (numbers like 00000-12345); no real film, party, company or person. Look at the print before using it.

## Setup
Copy `engine/kaagaz/` and, beside its files, `engine/bargad/kit.py` and `engine/bargad/grow.py` to a working folder. Needs the bargad setup (`bpy` venv, numpy, opencv, scipy, OpenEXR, gcc, ffmpeg) and
`npm i` (open licence fonts).
```
CHROME_PATH=/usr/bin/google-chrome node chhapai.mjs               # all prints, 10 s       (add ids to redo a few)
python set_bord.py 960 540 16                          # draft set, 1 min;  1920 1080 40 is 6 to 12 min
python film_bord.py 0 60 120                           # simulate and look at three frames -> /tmp/d0.png ...
python banao.py draw 0 2 & python banao.py draw 1 2 &  wait        # whole reel, two processes
python banao.py sound; python banao.py join awaaz.wav film.mp4
```

## Which situation, which call
`w = World(gust=[(time, m/s), ...], direction, wall=0 | None, ground=0 | None, poles=[(x, y, r, z0, z1)])`, then `w.sheet(design, top_left, right, down, ...)`.

| Situation | How |
|---|---|
| fully pasted | `glue=lambda u,v: 400` ; only wrinkles (`wr`) show; leave one corner at 0 for life |
| half pasted | glue 400 on the pasted part, 0 elsewhere: the loose part lifts, folds over and slaps back |
| weak paste, peels off in the gust | glue about 0.6 to 3 (J/m2), lowest at the windward corner, higher where it should hold longest; then it flies |
| taped corners | `pins=[(0,0),(1,0),(0,1),(1,1)], pinforce=.16` (newton): they let go one by one |
| drawing pins | `pins=[...]` with no force never lets go: one pin swings and twists, two pins flap from the top, four only drum |
| tear-off strips | `strips=(7, .735)` |
| rips | `split=(u, wobble, 0), splitforce=number or f(v)`, `tag='tear'`; weaker at the free edge so it runs along |
| lying on the road | `ground=0`, flat `right`/`down`; `curl` gives the wind an edge to get under; heavy or wet part: pin some nodes |
| newspaper, open | several sheets joined along the fold with `join`, ordered with `stack`; the loose half must face the wind for pages to turn |
| crumpled ball | `Gola` in `film_sadak.py` |
| round a pole | `poles=` and a few pins down the middle |
| hung on a string | a rope of `node` + `tie`, sheets tied to it (`film_rassi.py`); put the sun behind for glowing paper |
| hoarding | heavy `gsm`, laced to the frame with `tie(..., S=force)`; laces and vinyl break at their own strength |
| blown in from outside | pin all nodes, release at a time with `w.at(t, fn)` and give a speed |

## Wind numbers that look right
Paper is far lighter than people think: **1 m/s already lifts a hanging sheet to 45 degrees.** Readable calm: 0.4 to 0.8. Lively: 1.5 to 2.5. Papers horizontal and unreadable: 3+.
Pasted walls need 5 to 6 to peel, a hoarding 7 to 10 to tear. Let the first second be calm so the viewer can read, then the gust.

## The physics in short
Threads that hardly stretch (XPBD, 36 small steps a frame); bending stiffness rises steeply with weight, and sharp bends stay as creases; pressure on every triangle plus a
travelling wave for the flapping; glue lets go when pull per width x (1 - cos angle) passes its strength, the Rivlin peel rule, so a corner peels easily and a flat sheet does not;
wind is slower close to a wall or the ground. There is no full paper-against-paper collision: give overlapping sheets different `off`, use `stack` for piles.

## Traps
- No recordings are needed: the flutter sound is made from how fast the sheets bend. Music or voice: `sound.md`.
- The print's PNG must be exactly its own size; extra blank rows squash the paper and its shadow.
- A flap folded over its own pasted half can poke through it: sheets with `glue` draw their back side on top (`over`). Two flat things at one depth in a set render black: give each its own depth.
- A corner-pinned card hangs half its diagonal to one side: keep it that far from a frame.
- A compiled library may not share its name with a Python module (it is `libkaagaz.so`).
- Nothing peels or snaps during the 0.8 s of settling before frame 0.
