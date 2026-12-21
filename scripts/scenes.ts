// The scenes film.cjs can film. Each entry: paint once, then draw(canvas, seconds, props).
// Kit scenes (anime/kit/scenes.ts) are found by name without any change here. props for them: {mood}
import {paintHillside, compositeHill, HILL_DEFAULT} from './anime/hillside/paintHillside';
import {paintHighland, compositeHighland, VIEW} from './anime/highland/paintHighland';
import {weatherAt, PRESETS, flashAt, boltAt, PresetName, Weather} from './anime/highland/weather';
import {paintScene, drawScene} from './anime/kit/scene';
import {cycleSheet} from './anime/kit/cycle';
import {vehicleSheet} from './anime/kit/vehicles';
import {MOODS} from './anime/kit/moods';
import {SCENES as KIT} from './anime/kit/scenes';
import {paintPond, compositePond, POND_DEFAULT} from './anime/rain/pond/pond';
import {paintCozy} from './anime/rain/cozy/paintCozy';
import {compositeCozy, COZY_DEFAULT} from './anime/rain/cozy/compositeCozy';

type Scene = {paint: () => unknown; draw: (c: HTMLCanvasElement, s: any, t: number, p: any) => void};
const SCENES: Record<string, Scene> = {
  // the signature scene, 24 s. props: {opts} (see HillOpts)
  hillside: {paint: paintHillside, draw: (c, s, t, p) => compositeHill(c, s, t, {...HILL_DEFAULT, ...p.opts})},
  // weather: no props = the 20 s arc. props: {preset, custom, weather_t, cam}
  highland: {paint: paintHighland, draw: (c, s, t, p: {preset?: PresetName; custom?: Partial<Weather>; weather_t?: number; cam?: {z: number; fx: number; fy: number}}) => {
    const wt = p.weather_t ?? t, w = p.preset ? PRESETS[p.preset] : weatherAt(wt), storm = !p.preset || p.preset === 'storm';
    VIEW.cam = p.cam ?? null;
    compositeHighland(c, s, t, {...w, ...p.custom}, storm ? flashAt(p.preset ? t : wt) : 0, storm ? boltAt(p.preset ? t : wt) : 0, p.preset ? 0 : wt);
  }},
  // rain: the forest pond and the veranda, 20 s each. props: {opts} (PondOpts / CozyOpts), {at}: hold one moment
  pond: {paint: paintPond, draw: (c, s, t, p) => compositePond(c, s, p.at ?? t, {...POND_DEFAULT, ...p.opts})},
  engawa: {paint: paintCozy, draw: (c, s, t, p) => compositeCozy(c, s, p.at ?? t, {...COZY_DEFAULT, ...p.opts})},
  // the bicycle from every side and through one pedal stroke. props: {o: CycleOpts, page: 0 | 1}
  cycle_sheet: {paint: () => null, draw: (c, _s, t, p) => {
    const g = c.getContext('2d')!; g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#e6e4d8'; g.fillRect(0, 0, 1920, 1080);
    const o = {route: [], rider: true, ...p.o}, f = {t, w: MOODS.day, wind: () => 0.4} as any;
    cycleSheet(g, p.page === 1 ? [0, 1, 2, 3, 4, 5].map((i) => ({o, x: 340 + (i % 3) * 620, y: 480 + (i > 2 ? 530 : 0), deg: 0, crank: i * Math.PI / 3, v: 4})) : [0, 35, 90, 145, 180, 270].map((deg, i) => ({o, x: 340 + (i % 3) * 620, y: 480 + (i > 2 ? 530 : 0), deg, crank: 1.2 + t * 6, v: 4})), f, 1.25);
  }},
  // rickshaw, thela or naav from six sides. props: {kind, o}
  vehicle_sheet: {paint: () => null, draw: (c, _s, t, p) => { const g = c.getContext('2d')!; g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#dfe3dc'; g.fillRect(0, 0, 1920, 1080); vehicleSheet(g, p.kind ?? 'rickshaw', p.o ?? {}, {t, w: MOODS.day, wind: () => 0.5, snow: 0} as any); }},
};
for (const [name, spec] of Object.entries(KIT)) SCENES[name] = {paint: () => paintScene(spec), draw: (c, s, t, p) => drawScene(c, spec, s, t, p.mood)};
const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; document.body.appendChild(c);
const painted: Record<string, unknown> = {};
(window as any).shot = (name: string, t: number, props: any) => {
  const S = SCENES[name]; if (!S) throw new Error(`Unknown scene ${name}. Known: ${Object.keys(SCENES).join(', ')}`);
  painted[name] ??= S.paint(); S.draw(c, painted[name], t, props);
  return c.toDataURL('image/jpeg', 0.95);
};
