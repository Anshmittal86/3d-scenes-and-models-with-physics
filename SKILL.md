---
name: anime-scenes
description: Anime and realistic 3D scenes drawn entirely in code - trees, grass, clouds, mountains, lakes and paths in a layered wind, a bicycle, rickshaw, thela and naav with people, monsoon rain, any weather and light, realistic 3D weather (sun, dust storm, rain, fog, snow) with six kinds of trees and a lit 2.5D Radha, a village courtyard by day and by lamplight (diya, chulha), five 3D bargad (banyan) scenes with wind and water physics, papers in the wind (posters, job board, newspapers, hoarding, notices), cloth from around the world with its own physics (saree, dhoti, kente, tartan and more), and jewellery with swing physics and sound (jhumka, maang tikka, choodiyan, paayal, squash blossom, Maasai collar, torc). Use for any anime scene or background (Hinglish too, like "anime scene banao", "baarish wala scene", "bargad ka ped", "deewar par poster", "kapde sookh rahe", "jhumka", "gehne"), rain, a banyan, a vehicle, a paper, cloth, garment or jewellery prop, a landscape, sky or mood, or to change season or light.
---

# Anime scenes (Code Frames)

Everything here is drawn by code: no AI images or video, no stock footage, no downloaded textures. There are six engines: the painted
anime one (`engine/anime/`, most of this file), the realistic 3D banyans (`engine/bargad/`, see `references/bargad.md`) realistic papers in the wind (`engine/kaagaz/`, see `references/kaagaz.md`), realistic weather with a lit 2.5D character (`engine/mausam/`, `references/mausam.md`), cloth from around the world (`engine/kapda/`, `references/kapda.md`) and jewellery (`engine/gehne/`, `references/gehne.md`). The painted engine grows
every tree from numbers, paints it once, then moves it every frame with a wind that works in layers. Read this file
first, then the guide for whatever the scene has:

| Guide | Read it when the scene has |
|---|---|
| `references/aangan.md` | **a home or courtyard, anything at night with lamps or fire**: mud house, veranda, tulsi, rangoli, stove, diyas lit one by one, smoke, fireflies; also how to build the next place |
| `references/mausam.md` | **weather with real 3D trees (start here for sun, dust storm, rain, fog or snow, and whenever Radha or another character stands in a landscape)**: gulmohar, neem, date palm, kadamb, bamboo, deodar; character lit by the scene; paper in the wind |
| `references/bargad.md` | **a banyan (bargad, vat vriksh), or a realistic, photo-like tree scene**: five ready 3D scenes with stills, and how to grow a new one |
| `references/bargad-physics.md` | making a bargad scene move: wind in limbs, leaves and hanging roots, water, lotus, floating lamps |
| `references/kaagaz.md` | **a poster, notice, job board, newspaper, hoarding, banner, letter or any paper**, on a wall, board, pole, string or road, and how wind moves it |
| `references/kapda.md` | **clothes or fabric**: a saree, dupatta, dhoti, kente, tartan, keffiyeh, serape, batik or kanga, folded over or pegged on a line, and how each moves in wind |
| `references/gehne.md` | **jewellery**: jhumka, maang tikka, choodiyan, paayal, squash blossom, Maasai collar, torc; stills, swing physics, ghungroo sound |
| `references/parts-kit.md` | **anything new**: building a scene or a series from ready parts (read it first for every new scene) |
| `references/vehicles.md` | a cycle rickshaw, a thela (push cart with fruit and vegetables) or a naav (rowing boat) |
| `references/cycle.md` | a bicycle or cyclist, or building any other moving machine with the same technique |
| `references/trees.md` | trees, a forest edge, a new species, the wind on foliage |
| `references/grass.md` | a meadow, a lawn, grass in the foreground, a path |
| `references/bushes.md` | bushes, shrubs, a hedge, scrub along a fence |
| `references/clouds.md` | sky, clouds, the sun, cloud shadows on the land |
| `references/rain.md` | **rain**: falling rain in depth, wet road with reflections, puddles, rings on water, drips, a pond with koi, a veranda in the rain |
| `references/sound.md` | narration, effects, music (ElevenLabs), mixing sound under a film |
| `references/weather.md` | storm, lightning, fog, mist, snow, golden hour, sunset, any mood or time of day |
| `references/signature-scenes.md` | a request for the signature scene, or one of the two big scenes as designed |
| `references/cloud-workspace.md` | how to set up, film and make the mp4 in Claude's cloud workspace |
| `references/poles.md` | utility poles and wires, a wooden fence |

## Defaults
Use these unless the person's sentence says otherwise. The person can change them (or ask Claude to): every scene
after that follows the new defaults.

- time of day: afternoon (warm sun from the upper left, long soft light)
- season: summer (leaf species: oak, linden, poplar, birch, spread, gold, teal, pine, fir; bushes: shrub)
- wind: a steady breeze with one strong gust about 7 s in
- size: 1920 x 1080, 30 fps

For **autumn**, plant the species `autumn`, `rust` and `faded` (with `shrubDry` for bushes) and pass `warm: 1` to a
`WindClip`; for **spring** there is the cherry `sakura`; for
**winter-bare** there is no species yet: add one (see `references/trees.md`, "Adding a species"), check it on a species
sheet, then use it. In the kit, pass `season` to the parts instead.

## Setup (once per project)
In Claude's own cloud workspace there is no existing project: follow `references/cloud-workspace.md` instead of these steps
(create the project without asking). Never edit the skill's own copy of the engine.

1. **A Remotion project.** If the folder has no `remotion` in `package.json`, ask before creating one:
   `npx create-video@latest --blank` (needs Node 18+). Tested with Remotion 4.0 and React 19.
2. **Copy the engine.** Copy this skill's `engine/anime/` folder to the project's `src/anime/`.
3. **Register the compositions.** Merge `engine/Root.example.tsx` into `src/Root.tsx` (in a blank project it can
   replace it; fix the import paths from `./anime/...` if Root lives elsewhere).
4. **Check it.** `npx remotion still Hillside-still out/hillside.png` must give a sunny hillside with trees,
   grass, clouds and a dirt path. If it fails, fix that before building anything new.

The weather scene runs WebGL2 shaders: on a computer with a graphics card add `Config.setChromiumOpenGlRenderer('angle');` to `remotion.config.ts`, and pass
`--timeout=300000`, because each browser tab paints the scene once before its first frame.

The engine needs only `react` and `remotion`. Nothing is downloaded at render time.

## One sentence -> one scene
1. **Read the sentence for the parts:** where (hillside, meadow, forest edge), what stands in it (one old oak, a row
   of poplars, a fence), the weather (breeze, storm), anything special (a path, poles, a pond). Fill the rest from
   the Defaults.
2. **Pick the species mix.** A believable tree line is about 70% one main species, 20% a second, 10% accents
   (a faded or gold tree, a leaning one). Never a row of identical trees: vary seed, scale and spacing.
3. **Build it in layers, far to near:** sky and clouds, far hills (hazy, bluer, smaller), the tree line, the middle
   ground, the hero tree or the subject, bushes, then the near grass on top. Each layer moves less the farther it is
   (parallax) and gets more haze.
4. **Plant, don't place.** Trees go in with `plant(id, seed, x, base, scale, par, look)` (see `references/trees.md`), which
   grows and paints the tree once. Bushes are planted the same way and drawn as one piece of cloth (`references/bushes.md`),
   never split. Grass never covers a bush: cut the front grass at the bush's base.
5. **Wind in layers, not one warp.** Trunks lean stiffly, branches pivot, leaf clusters ripple, a few leaves flip,
   grass waves follow the same wind field, clouds drift downwind. A single "jelly" warp of the whole picture is the
   tell of fake wind; the `WindScene-jelly` composition shows the difference.
6. **Still first, then video.** Render one frame (`npx remotion still <id> out/scene.png`), look at it, fix colour,
   spacing and framing, and only then render the moving version (`npx remotion render <id> out/scene.mp4`).
   Look at stills from the start, middle and end of the move before calling it done.

## Ready-made scenes (in `Root.example.tsx`)
- `Hillside-move` / `Hillside-still`: the full windy hillside overlook (1920 x 1080, 24 s, slow camera glide; the
  still takes `at` in seconds). Its parts live in `anime/hillside/` and are the best example to copy from.
- `AnimeForest-still` / `AnimeForest-move`: a smaller meadow with a fence and poles (1280 x 720).
- `AnimeTreeSpecies-0` / `-1`: sheets of every species side by side, for checking a new one.
- `Weather-timelapse`: the Highland Overlook, golden hour -> storm -> mist -> snow in one shot (1920 x 1080, 20 s).
  `Weather-preset` holds one mood, `Weather-wipe` compares two, `Weather-autumn` shows a custom mood, `Weather-*-still` are stills.
- `Kit-<name>`: scenes built from parts (`anime/kit/scenes.ts`): a country road, a lake with a cherry tree, one road through
  golden hour, storm and night, and a four-part series of one place.
- `Kit-cycle-*`, `Kit-rickshaw-ride`, `Kit-thela-morning`, `Kit-naav-river`, `Kit-ghat-evening`: vehicles with people in kit places.
- `RainPond-*`, `RainCozy-*`: the creator's forest pond with koi and a stone lantern, and the veranda garden, both in the rain (20 s each).
- `Kit-rain-rickshaw`, `-naav`, `-thela`, `-garden`: our own places in the same rain.
- `WindScene-<key>`: single trees and small scenes in the wind: `oak`, `poplar`, `pine`, `trio`, `branch`, `jelly`
  (fake vs real wind), `layers` (the wind layers switched on one by one), `cloth` (a bush), `leafcloth`, `grass`,
  `autumn`. New small scenes are new entries in `WIND_CLIPS` in `anime/WindScene.tsx`.

## Which scene to start from
Pick by what the sentence asks for, decide the details yourself, and say in one line which scene was the base.

| The sentence has | Start from |
|---|---|
| rain as the subject: wet road, river or pond in the rain, puddles, a roof dripping | `references/rain.md`: `rain3d` and the rain parts in a kit scene, or a copy of the pond / engawa |
| a bargad / banyan; "realistic" tree, village square, root-covered temple, moonlit lotus pond | `references/bargad.md`: one of the five scenes, its still, or a new tree from the same parts |
| **anything new**, any place with any weather, a series | **the parts kit** (`anime/kit/`, `references/parts-kit.md`) |
| "the signature scene", "same scene" | `references/signature-scenes.md`: the code unchanged |
| a wide valley with a winding river seen from a bluff, the four-weather shot | **Highland** (`anime/highland/`): nearest preset + a `custom` object |
| "the signature scene but with ..." | **Hillside**: copy `anime/hillside/paintHillside.ts` to a new name, then change the tree lists, clouds and path |
| one to four trees on a plain meadow, a quick test | a new entry in `WIND_CLIPS` |

Do not answer a new request with one of the finished scenes slightly recoloured: take parts and lay out a new place. Read the
finished scenes to learn how something was drawn, and move it into a kit part when it is worth reusing. The vehicles are the
bicycle, rickshaw, thela and naav, and the only people are theirs; the only building is the Japanese veranda house of `rain/cozy/`, the only
animals the pond's koi; other buildings, animals and motor vehicles are not in the engine: say so,
and build them as a new part if wanted (`references/cycle.md` ends with the method).

## Rules
- Frames are pure functions of the frame number: no `Math.random()`, no clock. Use the seeds.
- Rendering is heavy (thousands of blades per frame): use `--concurrency=4` or lower on small machines (`Hillside` and `Weather` need `--concurrency=1` with 8 GB of memory), and
  `--scale=0.5` for quick drafts.
- No outlines on bushes or trees, no neon colours, no lens flares: soft painted light only.
- When the person changes the look ("make it autumn", "stronger wind"), change the scene; when they say "always" or
  "from now on", change the **Defaults** above so every later scene follows. Where the installed skill is read-only,
  propose the change to `SKILL.md` as a skill update for the person to save.
