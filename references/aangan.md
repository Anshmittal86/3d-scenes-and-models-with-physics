# Aangan aur diya: a village courtyard, by day and by lamplight

One place, built once, lit twice, seen by two cameras: four shots from one model. **Use it for any home scene** (morning work, talk, evening
prayer, festival, night), and as the pattern for the next places: ghaat, bazaar, mandir. Runs on the mausam engine (`references/mausam.md`).

| Scene name | Camera | Light |
|---|---|---|
| `aangan_subah` | whole courtyard, tulsi in the middle | morning sun from the left through neem, stove smoke |
| `aangan_raat` | the same | moon and stars, stove; **40 lamps are lit one by one** outwards from the tulsi |
| `chulha_subah` | close to the stove, pots behind | morning |
| `chulha_raat` | the same | firelight, lamps, fireflies |

| File in `engine/mausam/` | Job |
|---|---|
| `aangan.py` | the model: tiled mud house, veranda, carved door, niches, folk painting, tulsi stand, rangoli, stove, pots, rope cot, lamps |
| `aag.py` | flames, stove fire, sparks, smoke, fireflies, and the flicker that also moves the light |
| `drishya.py` | the `aangan_*` / `chulha_*` branch: cameras and light |
| `kagaz_ka_kaam.py` | `toran` (paper flags under the eave), the washed saree (needs `engine/kapda/`) |
| `awaaz_aangan.py` | sparrows, far bell, crackle, crickets, every lamp catching |

Commands are the same as for weather: `drishya.py NAME 1920 1080 18 parat`, then `hawa.py NAME prep`, `sim`, `draw`.

## Light at night
- Three lit copies of every sheet: moon (`.exr`), lamps alone (`_b`), stove and rooms alone (`_c`). A frame is moon + lamps x flicker + fire x
  flicker, so lamps can be lit, blown out or dimmed **without rendering again**. Change `lau=dict(...)` in `mausam.py`:
  `diye`, `chulha` strength; `jalna=(from, to)` seconds in which lamps catch; `dhuaan` smoke; `jugnu` number of fireflies; `halo` glow.
- Radha and paper take the same mixture from the probes. With `jalna`, her key light grows as the lamps catch.
- To add lamps to another scene: append `(x, y, z, flame height, 0, order 0..1)` to `LAMPS`, add a point light named `jyoti_b` there.

## Building a new place
1. Name objects by depth: `saman` (walls, ground things), `beech` (what stands before them), `aage` (near). What a post hides is then painted too.
2. Big flat faces are split automatically (`baareek` in `hawa.py`); without it a wall loses its texture where its corners are out of sight.
3. Paint on walls with `Rang` (petals, dots, lines, flowers) instead of picture textures: sharp at any distance.
4. One light from the side shows the relief of clay; a sun behind the house leaves everything flat grey.
