# Running the engine in Claude's cloud workspace

Checked on 2 CPU cores, 8 GB of memory and no graphics card, with Remotion 4.0.550, React 19.3 and Node 22.
`SKILL_DIR` below is the folder that holds this skill's `SKILL.md`.

## 1. Project
```bash
mkdir -p anime-project/src && cd anime-project
cp -r "$SKILL_DIR/engine/anime" src/anime
cp "$SKILL_DIR/engine/Root.example.tsx" src/Root.tsx
cp "$SKILL_DIR/scripts/scenes.ts" src/scenes.ts
cp "$SKILL_DIR/scripts/film.cjs" "$SKILL_DIR/scripts/mix.py" .
printf '{"name":"anime-project","private":true,"version":"1.0.0"}' > package.json
printf "import {registerRoot} from 'remotion';\nimport {RemotionRoot} from './Root';\nregisterRoot(RemotionRoot);\n" > src/index.ts
npm i remotion@4 @remotion/cli@4 react@19 react-dom@19
export CHROME=$(find /opt/pw-browsers ~/.cache/ms-playwright -type f -name chrome-headless-shell 2>/dev/null | head -1)
```
Environment variables do not last between commands: set `CHROME` again in each one.

## 2. Film with film.cjs
It draws straight from the canvas and skips frames that already exist, so a stopped run carries on.

```bash
node film.cjs hillside out/hill 0 720 120                                   # 6 frames to look at first
node film.cjs highland out/mist 60 61 1 '{"preset":"cold_mist"}'            # one still of a mood
node film.cjs highland out/eve 0 150 1 '{"preset":"golden_hour","custom":{"rain":0.55,"wind":0.6}}'
node film.cjs highland out/close 45 46 1 '{"cam":{"z":2.2,"fx":620,"fy":330}}'
```

| Scene | Paint, once per run | Each 1080p frame | Whole shot |
|---|---|---|---|
| `hillside` | 40 s | 1.5-1.9 s | 20-25 min |
| `highland` | 45-60 s | 2.5-4 s | 25-40 min |
| `pond`, `engawa` (rain) | 25-45 s | about 1 s | 10-12 min |
| kit scenes | 12-18 s | about 2.5 s | a 6 s shot: 8 min |

- **One run at a time.** Two at once ran out of memory.
- A command may run for at most 10 minutes: use `timeout 580 node film.cjs ...` and repeat it until it says the frames are
  all there.
- A new idea: film 4-6 spread frames, look, fix, then film everything. 5-8 s is enough for most requests.
- New kit scenes in `src/anime/kit/scenes.ts` are found by their name: `node film.cjs lake_sunset out/lake 0 240`. Try any other
  mood on them with `'{"mood":"snow"}'`.
- Use a new output folder after changing code or props, or the old frames stay.

## 3. Make the mp4
```bash
ffmpeg -y -framerate 30 -i out/hill/%04d.jpg -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:v libx264 -preset medium -crf 25 -maxrate 16M -bufsize 32M -movflags +faststart Windy_Hillside.mp4
```
About 20 MB for 24 s. For frames that do not start at 0, add `-start_number N` before `-i`. The clips have no sound: add it with `sound.md`.

## Small scenes with Remotion
`WindScene-*`, `AnimeForest-*` and the species sheets render quickly:

```bash
npx remotion bundle src/index.ts --out-dir build --log=error
npx remotion render build WindScene-oak out/oak.mp4 --browser-executable="$CHROME" --timeout=300000 --concurrency=2 --log=error
```
If `$CHROME` is empty, leave out `--browser-executable`. A 4 s `WindScene` takes about 20 s. `Weather-*` and `Hillside-*`
need `--concurrency=1`. Do not pass any `--gl` option here: a `Weather` still took 83 s without it and timed out with
`--gl=swangle`. (`angle` is for a computer with a graphics card.)
