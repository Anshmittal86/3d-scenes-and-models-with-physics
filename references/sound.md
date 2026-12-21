# Sound for a film (ElevenLabs)

The engine makes pictures only. Sound is made with ElevenLabs and mixed with `scripts/mix.py`.

## 1. Plan on the shot list
One line per shot: what is heard close, what is heard far, one voice line at most per 4 to 5 s of picture. Four groups:
- **beds**: the place itself, all through the film (rain, river, birds, crickets). Never silent between shots.
- **sfx**: things seen on screen (bell, oars, thunder), on the second they happen.
- **music**: one piece for the film, sparse, soft under the voice. **vo**: the narration.

## 2. Make the sounds
**With the ElevenLabs connector.** Make one flow, put everything in it:
- voice: `eleven_v4`, one line per generation, `generations_count: 1`. The voice id comes from the person's own voices
  (`voices_list_mine`) or `creative_list_voices`. Hindi lines in Devanagari, brand names too. Expression tags like `[warm]`, `[curious]`
  only where a line needs them; `…` makes a pause.
- effects: `eleven_text_to_sound_v3`, `prompt_influence: 0.65`, `loop: true` for beds (15 s is enough). Say what must not be there: "no voices, no music".
- music: `eleven_music_v2_5`, `instrumental: true`, length of the film, "sparse so a voice-over sits on top, starts right away, ends on one long chord".
- A 24 s film with three voice lines, five effects and music cost about 310 credits. Look at `account_get_usage` first.

**Downloading:** in the cloud workspace the files come from `elevenlabsusercontent.com`. If that address is refused, do not try other ways
round: ask the person to allow it (Settings, Capabilities) or to download the files from the cards and attach them.

**With the person's own scripts** (a project on their computer with `vo.mjs`, `sfx.mjs`, `mix.py`): follow their files, voice and settings.
Their API key stays in their `.env` file: never open, print or copy it. Finished sounds in their library (rain, thunder, river, calm music) can be reused free.

## 3. Mix
Write a cue sheet (a real one: `example-cues.json`) and run `python3 mix.py cues.json mix.wav silent.mp4 final.mp4` (needs numpy, scipy, ffmpeg):
```json
{"dur": 24, "master": -16,
 "vo": [["vo1.mp3", 1.0], ["vo2.mp3", 9.5]],
 "beds": [["rain.mp3", 0, 24, -29, 1.2, 1.8], ["oar.mp3", 7, 12.2, -31, 0.5, 0.6]],
 "music": [["music.mp3", 0, 24, -24, 1, 1.5, 0]],
 "sfx": [["thunder.mp3", 0.2, -15], ["rick.mp3", 1.0, -17, 6]]}
```
Beds and music are `file, from, to, LUFS, fade in, fade out`; effects `file, at, peak dB, seconds`. Beds loop without a bump, music drops 7 dB
under the voice, the whole ends at `master` LUFS (-16 for a film, -14 for shorts). Let the first voice line wait about a second, and let a bed start
0.3 s before its shot. Look inside each file first (loudness every quarter second):
an effect's hit may come a second after its start and music may open with silence: shift it, or use the start-in-file number. A negative start time works.
The naav pulls every 60 / rate s (2.73 s) from scene second 0. Cut the picture to the voice: read the word times in the generation's result and place the cut on the word.
