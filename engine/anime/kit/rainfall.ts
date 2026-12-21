// The falling rain of a kit scene (SceneSpec.rain3d): streaks in real depth bands, drawn between the scene's layers.
import {W} from '../hillside/wind';
import {Cam, LENS} from '../rain/cam';
import {Rain, drawBand, setRainRest, RGB} from '../rain/rain';

const cam = (hor: number): Cam => ({f: 1700, cx: W / 2, cy: hor, h: 1.5, dx: 0, dz: 0});          // the kit's lens (rig.ts FOCAL)
const clamp = (x: number) => Math.max(0, Math.min(1, x)), mix = (a: number[], b: number[], k: number) => a.map((v, i) => v + (b[i] - v) * k);

// ---------- the falling rain: SceneSpec.rain3d ----------
// far = a grey veil, middle = thin fast streaks between the layers, near = a few soft blurred ones past the lens
export type Rain3D = {v?: number; shutter?: number; lean?: number; size?: number};
const BANDS = [
  {z0: 60, z1: 160, n: 1800, a: 0.19, w: 0.7}, {z0: 36, z1: 60, n: 1050, a: 0.23, w: 0.8}, {z0: 22, z1: 36, n: 760, a: 0.26, w: 0.9},
  {z0: 12, z1: 22, n: 640, a: 0.31, w: 1.05}, {z0: 6.5, z1: 12, n: 420, a: 0.39, w: 1.3},
  {z0: 4, z1: 6.5, n: 170, a: 0.43, w: 1.6}, {z0: 2.2, z1: 4, n: 70, a: 0.25, w: 2.2, soft: true}, {z0: 1, z1: 2.2, n: 24, a: 0.19, w: 4.5, soft: true, vm: 1.4, sm: 1.9},
];
export const RAIN_FAR = [0, 1, 2], RAIN_MID = [3, 4], RAIN_NEAR = [5, 6, 7];
// side: how fast the air moves across the picture, m/s (wind minus the camera's own travel: a moving camera tilts the rain)
export function rain3d(o: CanvasRenderingContext2D, which: number[], amt: number, t: number, hor: number, side: (t: number) => number, O: Rain3D, dark: number) {
  if (amt < 0.01) return;
  const c = cam(hor); setRainRest(c); LENS.s = 1;
  const col = mix([206, 216, 226], [150, 166, 186], clamp(dark)) as RGB;
  const R: Rain = {seed: 23, amount: amt, v: O.v ?? 6, shutter: O.shutter ?? 1 / 24, size: O.size ?? 1, air: side, col, bands: BANDS, cull: () => false, land: () => 0};
  for (const b of which) drawBand(o, R, c, b, t);
}

