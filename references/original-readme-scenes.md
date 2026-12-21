# Code Frames anime scenes (free Claude skill)

Type one sentence, get an anime-style landscape that is drawn entirely in code: painted trees from 15 species,
thousands of grass blades, bushes that move like cloth, cumulus clouds, poles and fences, all in a layered wind.
From the Code Frames video "How to Make Anime Scenes with Claude Code".

No AI images, no stock footage, no downloaded textures: every pixel comes from the code in `engine/`.

## You need
Claude Code, Node 18+ and a Remotion project (the skill offers to create one with `npx create-video@latest`).
Rendering is heavy; any recent computer works, it just takes a few minutes per clip.

## Install (Claude Code)
1. Download this repository (green **Code** button, **Download ZIP**) and unzip it.
2. Put the folder in your project at `.claude/skills/anime-scenes/` (create the folders if they don't exist), so the
   file `.claude/skills/anime-scenes/SKILL.md` exists.
3. Start Claude Code in that project and type one sentence, for example:
   "Use the anime-scenes skill: a windy hillside, one old oak, a dirt path."

The first time, Claude copies `engine/anime/` into your project's `src/anime/` and registers the scenes.

## Change the skill itself
Open Claude Code and say what you want every scene to have, for example
"make the skill's default season autumn". Claude edits the **Defaults** in `SKILL.md`, and every scene after that
follows.

## What's inside
- `SKILL.md`: the one-sentence-to-scene method and the defaults
- `anime-trees/`, `anime-grass/`, `anime-bushes/`, `anime-clouds/`, `anime-poles/`: one guide per part of the scene
- `engine/anime/`: the drawing and wind code (TypeScript, needs only `react` and `remotion`)
- `engine/Root.example.tsx`: the ready-made scenes to register

Licence: MIT. Made by Code Frames (youtube.com/@codeframes).
