// The kit: a scene is a list of layers, far to near; a layer is a list of parts (parts.ts). Any part works in any scene
// and every mood (moods.ts) works on every scene, because light and weather are added here, per layer, not in the parts.
import {W, H, setWindField, RIPPLE, noise1} from '../hillside/wind';
import {rng} from '../hillside/grass';
import {clearBases} from '../hillside/trees';
import {grade, edgeLight, drawRain, drawSnow, RAIN, SNOW, fogCanvas, bokeh} from '../highland/paintHighland';
import {shade, POST} from '../highland/glPaint';
import {Mood, MoodSpec, moodAt} from './moods';
import {rain3d, Rain3D, RAIN_FAR, RAIN_MID, RAIN_NEAR} from './rainfall';

export type C2 = CanvasRenderingContext2D;
export const mk = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const sstep = (a: number, b: number, x: number) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };
export const rgba = (c: readonly number[], a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;

// what a part knows while it paints (once)
export type World = {hor: number; pan: number; sun: {x: number; y: number}; seed: number; par: (y: number) => number; width: (par: number) => number};
// what a part knows while it draws (every frame). p: camera 0..1. snow: how much snow lies 0..1. out: the picture so far
export type Frame = {t: number; p: number; pan: number; w: Mood; snow: number; flash: number; wind: (x: number) => number; out: HTMLCanvasElement; world: World};
export type Draw = (g: C2, f: Frame) => void;
export type Part = (world: World) => Draw;
// air: 1 = at the horizon, 0 = at the lens (haze, storm darkness and fog follow it). cap: snow on top edges (px).
// rim: share of the sun's edge light. raw: no grading (sky, water). blur: out-of-focus foreground
export type Layer = {air: number; parts: Part[]; cap?: number; rim?: number; raw?: boolean; blur?: number; fog?: number};
export type SceneSpec = {
  sec: number; seed?: number;
  hor?: number;                                   // y of the horizon (default 690)
  sun?: {x: number; y: number};                   // also the moon's place at night
  camera?: {pan?: number; zoom?: [number, number]; focus?: [number, number]; move?: [number, number]};  // pan: px at parallax 1 (over move[0]..move[1] s)
  mood: MoodSpec | [number, MoodSpec][];          // one mood, or [seconds, mood] keys
  gusts?: [number, number][];                     // [second, strength 0.3..1.2]
  rain3d?: true | Rain3D;                         // rain as a volume of drops in depth (rain.ts) instead of flat bands
  strikes?: number[];                             // lightning, seconds
  layers: Layer[];                                // far to near
};
export type Painted = {world: World; draws: Draw[][]; fog: HTMLCanvasElement; flake: HTMLCanvasElement};

const worldOf = (s: SceneSpec): World => {
  const hor = s.hor ?? 690, pan = s.camera?.pan ?? 0;
  // parallax of a ground row: 0.15 at the horizon, 1.25 at the bottom edge. Plant with par(y) so nothing slides
  const par = (y: number) => 0.15 + 1.1 * Math.pow(clamp((y - hor) / (H - hor), 0, 1.3), 0.8);
  return {hor, pan, sun: s.sun ?? {x: 330, y: 150}, seed: s.seed ?? 1, par, width: (q) => W + Math.abs(pan) * q + 80};
};
export function paintScene(s: SceneSpec): Painted {
  const world = worldOf(s);
  setWindField(null); RIPPLE.on = false;
  const draws = s.layers.map((L) => L.parts.map((P) => P(world)));
  clearBases();
  return {world, draws, fog: fogCanvas(71, W + 900, 420), flake: bokeh()};
}

const strikeAt = (ts: number[], t: number) => {            // flash and bolt of a double strike (the Highland's timing)
  for (const s of ts) { const d = t - s; if (d < 0 || d > 1) continue;
    return {flash: d < 0.067 ? 1 : d < 0.133 ? 0.25 : d < 0.2 ? 1 : Math.exp(-(d - 0.2) * 16), since: d}; }
  return {flash: 0, since: -1};
};
let BUF: HTMLCanvasElement | null = null, BUF2: HTMLCanvasElement | null = null, GRAIN: HTMLCanvasElement | null = null, HAL: HTMLCanvasElement | null = null;
const wipe = (c: HTMLCanvasElement) => { const k = c.getContext('2d')!; k.setTransform(1, 0, 0, 1, 0, 0); k.globalCompositeOperation = 'source-over'; k.globalAlpha = 1; k.filter = 'none'; k.clearRect(0, 0, W, H); return k; };
const SLATE = [0.4, 0.46, 0.58];

export function drawScene(out: HTMLCanvasElement, s: SceneSpec, S: Painted, t: number, over?: MoodSpec) {
  const {world} = S, keys: [number, MoodSpec][] = over ? [[0, over]] : Array.isArray(s.mood) ? s.mood : [[0, s.mood]], w = moodAt(keys, t);
  const cam = s.camera ?? {}, [m0, m1] = cam.move ?? [0, s.sec], u = clamp((t - m0) / (m1 - m0)), p = u * 0.6 + 0.4 * u * u * (3 - 2 * u) - (world.pan < 0 ? 1 : 0);   // a pan to the left ends on the layout, so no edge shows
  const [z0, z1] = cam.zoom ?? [1, 1.04], z = z0 + (z1 - z0) * clamp(t / s.sec), [fx, fy] = cam.focus ?? [W / 2, world.hor];
  const cam2 = new DOMMatrix().translate(fx, fy).scale(z, z).translate(-fx, -fy);
  // wind: the mood's strength (read at the moment asked for, so lagging trunks stay smooth) plus the scene's gusts
  const kOf = (tt: number) => keys.length > 1 ? moodAt(keys, tt).wind : w.wind;
  const memo = new Map<number, number>(), kAt = (tt: number) => { const q = Math.round(tt * 60); let v = memo.get(q); if (v === undefined) { v = kOf(q / 60); memo.set(q, v); } return v; };
  const air = (x: number, tt: number) => {
    let g = 0; for (const [t0, a] of s.gusts ?? []) { const d = tt - t0 - (x / W) * 0.7; if (d > 0 && d < 7) g += a * (d < 0.45 ? (d / 0.45) ** 2 * (3 - 2 * d / 0.45) : Math.exp(-(d - 0.45) / 1.3)); }
    return (kAt(tt) * (0.75 + 0.18 * Math.sin(tt * 0.7 - x * 0.002)) + g) * (1 + 0.12 * noise1(tt * 2.2 + x * 0.006));
  };
  setWindField(air); RIPPLE.on = false;
  const {flash} = strikeAt(s.strikes ?? [], t), snow = clamp((w.frost - 0.3) / 0.55);
  const f: Frame = {t, p, pan: world.pan, w, snow, flash, wind: (x) => air(x, t), out, world};
  BUF ??= mk(W, H); BUF2 ??= mk(W, H);
  const o = out.getContext('2d')!; o.setTransform(1, 0, 0, 1, 0, 0); o.globalCompositeOperation = 'source-over'; o.globalAlpha = 1; o.filter = 'none'; o.clearRect(0, 0, W, H);
  const V = s.rain3d === true ? {} : s.rain3d, pOf = (tt: number) => { const q = clamp((tt - m0) / (m1 - m0)); return q * 0.6 + 0.4 * q * q * (3 - 2 * q); };
  // the air as the lens sees it, m/s: the wind, less the camera's own travel over the near ground
  const travel = (tt: number) => world.pan * world.par(985) * (pOf(tt + 0.25) - pOf(tt - 0.25)) * 2 / ((985 - world.hor) / 1.5), side = (tt: number) => 0.5 + (V?.lean ?? 1) * 1.1 * air(W / 2, tt) - 1.25 * travel(tt);
  const sx = world.sun.x < W / 2 ? 1 : -1, wm = [1 + 0.08 * w.warmth, 1 + 0.01 * w.warmth, 1 - 0.15 * w.warmth], lean = 0.12 + 0.12 * Math.min(1.5, air(W / 2, t));
  const firstMid = s.layers.findIndex((L, i) => i > 0 && L.air < 0.6), firstNear = s.layers.findIndex((L, i) => i > 0 && L.air < 0.3);
  s.layers.forEach((L, i) => {
    // weather between the layers: fine rain and snow far away, coarser ones nearer
    if (i === firstMid) { if (V) rain3d(o, RAIN_FAR, w.rain, t, world.hor, side, V, w.dark); else drawRain(o, RAIN[0], w.rain, t, p, lean, [196, 206, 222]); drawSnow(o, SNOW[0], w.snow, t, p, w.wind); }
    if (i === firstNear) { if (V) rain3d(o, RAIN_MID, w.rain, t, world.hor, side, V, w.dark); else drawRain(o, RAIN[1], w.rain, t, p, lean + 0.02, [204, 214, 228]); drawSnow(o, SNOW[1], w.snow, t, p, w.wind); }
    const k = wipe(BUF!); k.setTransform(cam2);
    S.draws[i].forEach((d) => { k.save(); d(k, f); k.restore(); });
    k.setTransform(1, 0, 0, 1, 0, 0);
    if (!L.raw) {
      if (snow > 0.01 && L.cap !== 0) { const c = L.cap ?? 5; edgeLight(BUF!, 0, c * z, [242, 246, 252], snow, 0.6); edgeLight(BUF!, 0, c * 2.2 * z, [246, 249, 253], snow * 0.7, 1); }
      edgeLight(BUF!, sx * 2.4, 1.6, w.rimCol, w.rim * 0.4 * (L.rim ?? 1));
      const dk = clamp(w.dark * (0.8 + 0.2 * L.air)), hk = clamp(w.haze * (0.06 + 0.8 * L.air * L.air) + 0.12 * snow * L.air), fl = flash * 46;
      grade(BUF!, SLATE.map((v, j) => (1 - dk * (1 - v)) * w.exposure * wm[j]), w.sat * (1 - 0.35 * snow), w.hazeCol, hk, [fl * 0.8, fl * 0.88, fl]);
      if (flash > 0.05) edgeLight(BUF!, 0, 3, [226, 236, 255], flash, 1.4);
    } else if (w.exposure !== 1 && i === 0) grade(BUF!, [w.exposure, w.exposure, w.exposure], 1, [0, 0, 0], 0, [0, 0, 0]);
    let src = BUF!; if (L.blur) { const q = wipe(BUF2!); q.filter = `blur(${L.blur}px)`; q.drawImage(BUF!, 0, 0); q.filter = 'none'; src = BUF2!; }
    o.drawImage(src, 0, 0);
    // low mist lies at the feet of every far layer
    const fog = w.fog * (L.fog ?? (i > 0 && L.air > 0.12 && !L.raw ? 0.35 + 0.65 * L.air : 0));
    if (fog > 0.01) { o.save(); o.setTransform(cam2); o.globalAlpha = Math.min(1, fog); let fx0 = -480 + ((t * (8 + 6 * (1 - L.air)) + i * 170) % 440) - world.pan * 0.4 * p, n = 0; const fy0 = world.hor - 225 + 130 * (1 - L.air), FW = S.fog.width;
      while (fx0 < -FW - 40) { fx0 += FW; n++; }                        // a long travelling shot: the mist goes on, every other sheet turned over so the ends meet
      for (; fx0 < W + 40; fx0 += FW, n++) { if (n % 2) { o.save(); o.translate(fx0 + FW, fy0); o.scale(-1, 1); o.drawImage(S.fog, 0, 0); o.restore(); } else o.drawImage(S.fog, fx0, fy0); } o.restore(); }
  });
  if (V) rain3d(o, RAIN_NEAR, w.rain, t, world.hor, side, V, w.dark); else drawRain(o, RAIN[2], w.rain, t, p, lean + 0.04, [214, 222, 234]); drawSnow(o, SNOW[2], w.snow, t, p, w.wind, S.flake);
  // the edge light also catches the frame's own border: cover that strip with the picture just inside it
  const bx = sx > 0 ? 0 : W - 5; o.drawImage(out, sx > 0 ? 5 : W - 6, 0, 1, H, bx, 0, 5, H);
  finish(o, out, w, t, {x: (world.sun.x - fx) * z + fx, y: (world.sun.y - fy) * z + fy}, flash);
}

// the lens: sun bloom, warm halation, vignette, grain, then the brush-like paint pass (the Highland's finish)
function finish(o: C2, out: HTMLCanvasElement, w: Mood, t: number, sun: {x: number; y: number}, flash: number) {
  const glow = w.sunVis * w.glow;
  if (glow > 0.01) { o.save(); o.globalCompositeOperation = 'screen'; const g = o.createRadialGradient(sun.x, sun.y, 0, sun.x, sun.y, 520); g.addColorStop(0, rgba(w.sunCol, 0.32 * glow)); g.addColorStop(1, rgba(w.sunCol, 0)); o.fillStyle = g; o.fillRect(0, 0, W, H); o.restore(); }
  if (w.halation > 0.005) {
    HAL ??= mk(384, 216); const h = HAL.getContext('2d')!; h.globalCompositeOperation = 'source-over'; h.clearRect(0, 0, 384, 216);
    h.filter = 'brightness(0.95) contrast(4.5) saturate(0.6) blur(6px)'; h.drawImage(out, 0, 0, 384, 216); h.filter = 'none';
    h.globalCompositeOperation = 'multiply'; h.fillStyle = 'rgb(255,190,120)'; h.fillRect(0, 0, 384, 216);
    o.save(); o.globalCompositeOperation = 'screen'; o.globalAlpha = Math.min(0.15, w.halation); o.drawImage(HAL, 0, 0, W, H); o.restore();
  }
  const v = o.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.08); v.addColorStop(0, 'rgba(10,18,26,0)'); v.addColorStop(1, `rgba(10,18,26,${Math.min(0.6, 0.28 * w.vignette)})`); o.fillStyle = v; o.fillRect(0, 0, W, H);
  if (!GRAIN) { GRAIN = mk(W + 64, H + 64); const gk = GRAIN.getContext('2d')!, id = gk.createImageData(GRAIN.width, GRAIN.height), q = rng(2468); for (let i = 0; i < id.data.length; i += 4) { const n = 128 + (q() + q() + q() - 1.5) * 90; id.data[i] = id.data[i + 1] = id.data[i + 2] = n; id.data[i + 3] = 255; } gk.putImageData(id, 0, 0); }
  const fr = Math.floor(t * 12); o.save(); o.globalCompositeOperation = 'overlay'; o.globalAlpha = Math.min(0.1, 0.055 * w.grain); o.drawImage(GRAIN, -((fr * 37) % 64), -((fr * 23) % 64)); o.restore();
  const G = shade(POST, W, H, {uBloom: 0.05 + 0.08 * glow + 0.6 * flash}, {uI: out}); o.save(); o.globalCompositeOperation = 'copy'; o.drawImage(G, 0, 0); o.restore();
}
