// Moods = the Highland weather presets plus a few more, usable on any kit scene. A mood is one object of numbers, so
// any two can be blended over time. Numbers are explained in references/weather.md; stars and moon are kit-only.
import {PRESETS, Weather} from '../highland/weather';

export type Mood = Weather & {stars: number; moon: number};
const N = {stars: 0, moon: 0};
const day: Mood = {...PRESETS.flat, ...N, skyTop: [38, 104, 190], skyMid: [108, 174, 222], skyHor: [222, 238, 226], sunCol: [255, 244, 210], glow: 0.55,
  rim: 0.7, rimCol: [246, 236, 160], haze: 0.35, hazeCol: [200, 222, 232], shadow: [26, 50, 82], shadowK: 0.5, sat: 1.04, warmth: 0.35, halation: 0.08, vignette: 0.8, grain: 0.9, wind: 0.5};
const golden: Mood = {...PRESETS.golden_hour, ...N};
const storm: Mood = {...PRESETS.storm, ...N};
export const MOODS = {
  day, golden_hour: golden, storm,
  cold_mist: {...PRESETS.cold_mist, ...N} as Mood,
  snow: {...PRESETS.snow, ...N} as Mood,
  // soft steady rain under a bright grey sky: wet greens, no drama
  monsoon: {...storm, skyTop: [98, 116, 136], skyMid: [140, 156, 170], skyHor: [186, 198, 202], deck: 0, overcast: 0.9, dark: 0.3, rain: 1, fog: 0.4, wind: 0.6,
    haze: 0.6, hazeCol: [168, 184, 192], sat: 0.95, warmth: -0.35, exposure: 1.0, vignette: 0.9} as Mood,
  // the rain scenes' own light: heavy slate sky, dark wet greens, one step before evening. Lamps read well in it
  downpour: {...storm, skyTop: [46, 58, 76], skyMid: [78, 94, 112], skyHor: [134, 150, 162], deck: 0, overcast: 0.95, cumulus: 0.12, dark: 0.62, rain: 1, fog: 0.5, wind: 0.6,
    haze: 0.62, hazeCol: [124, 144, 158], sat: 0.8, warmth: -0.5, exposure: 0.94, vignette: 1.15} as Mood,
  sunset: {...golden, skyTop: [56, 52, 112], skyMid: [214, 116, 112], skyHor: [255, 176, 96], sunCol: [255, 150, 84], rimCol: [255, 134, 74], hazeCol: [236, 150, 124],
    haze: 0.5, warmth: 1.7, exposure: 0.95, dark: 0.42, shadow: [58, 44, 110], wind: 0.25} as Mood,
  night: {...day, skyTop: [10, 18, 48], skyMid: [24, 42, 86], skyHor: [58, 84, 124], sunVis: 0, glow: 0, cumulus: 0.75, rim: 0.9, rimCol: [160, 190, 250], dark: 0.85,
    haze: 0.5, hazeCol: [52, 76, 116], exposure: 1.0, sat: 0.66, warmth: -1.2, shadow: [10, 18, 50], shadowK: 0.8, halation: 0.03, vignette: 1.2, wind: 0.25, stars: 1, moon: 1} as Mood,
};
export type MoodName = keyof typeof MOODS;
export type MoodSpec = MoodName | (Partial<Mood> & {base?: MoodName});
export const mood = (m: MoodSpec): Mood => typeof m === 'string' ? MOODS[m] : {...MOODS[m.base ?? 'day'], ...m} as Mood;
export function blend(a: Mood, b: Mood, k: number): Mood {
  const o: Record<string, unknown> = {}, f = (x: number, y: number) => x + (y - x) * k;
  for (const key of Object.keys(MOODS.day) as (keyof Mood)[]) { const x = a[key], y = b[key]; o[key] = Array.isArray(x) ? x.map((v, i) => f(v, (y as number[])[i])) : f(x as number, y as number); }
  return o as Mood;
}
// the mood at time t from keys [[seconds, mood], ...]: holds between two equal keys, eases between different ones
export function moodAt(keys: [number, MoodSpec][], t: number): Mood {
  let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= t) i++;
  if (i === keys.length - 1 || t <= keys[0][0]) return mood(keys[i][1]);
  const u = (t - keys[i][0]) / (keys[i + 1][0] - keys[i][0]);
  return blend(mood(keys[i][1]), mood(keys[i + 1][1]), u * u * (3 - 2 * u));
}
