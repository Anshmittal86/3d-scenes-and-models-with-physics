// The parts. Each one paints itself once, from numbers and a seed, and returns a function that draws it every frame.
// Use them in any order in any layer: see scene.ts for layers and scenes.ts for finished examples.
//   sky clouds | mountains hills treeline | ground water | grass flowers | trees bushes | fence poles | drift fireflies
// To make a new part, copy the closest one. Rules: seeded rng only; x on screen = x - pan * par * p; when hundreds of
// shapes share a blur use soft(), never g.filter per shape.
import {W, H, noise1, wind} from '../hillside/wind';
import {plant, drawTree, leafColours, HTree, Look} from '../hillside/trees';
import {makeBlades, drawBlades, GrassOpts, rng} from '../hillside/grass';
import {cloudDeck} from '../hillside/clouds';
import {poolShadowTex} from '../hillside/paintHillside';
import {alpLayer, Alp, stormDeck, stratusCanvas, boltCanvas, crownShade, edgeLight, soft} from '../highland/paintHighland';
import {buildTree} from '../tree/paintTree2';
import {SPECIES} from '../tree/species';
import {Flower, FlowerKind, makeFlower, drawFlowers} from '../env/vegetation';
import {C2, Part, World, Frame, mk, clamp, sstep, rgba} from './scene';

type RGB = [number, number, number];
const hx = (c: string): RGB => { const n = parseInt(c.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const mix = (a: readonly number[], b: readonly number[], k: number): RGB => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];

// ---------- sky ----------
// colours, sun, moon, stars, grey lid, storm deck and lightning all come from the mood. Put it alone in a raw layer
export const sky = (o: {boltX?: number} = {}): Part => (S) => {
  const lid = stratusCanvas(), bolt = boltCanvas(), r = rng(S.seed * 31 + 5); let deck: HTMLCanvasElement | null = null;
  const stars = Array.from({length: 620}, () => [r() * W, Math.pow(r(), 1.25) * S.hor, 0.65 + 1.5 * Math.pow(r(), 4), r() * 6.28, r()]);
  return (g, f) => {
    const {w, t, p} = f, {x, y} = S.sun, gr = g.createLinearGradient(0, 0, 0, S.hor);
    gr.addColorStop(0, rgba(w.skyTop)); gr.addColorStop(0.55, rgba(w.skyMid)); gr.addColorStop(1, rgba(w.skyHor));
    g.fillStyle = gr; g.fillRect(-300, -300, W + 600, H + 600);
    const clear = 1 - clamp(w.overcast + w.deck);
    if (w.stars * clear > 0.01) for (const [sx, sy, s, ph, k] of stars) {
      g.fillStyle = `rgba(${k < 0.2 ? '255,226,200' : '226,236,255'},${w.stars * clear * (0.6 + 0.4 * k) * (0.75 + 0.25 * Math.sin(t * (1 + 2 * k) + ph)) * (1 - 0.8 * sy / S.hor)})`;
      g.beginPath(); g.arc(sx, sy, s, 0, 6.283); g.fill(); if (s > 1.45) { g.fillRect(sx - s * 3, sy - 0.4, s * 6, 0.8); g.fillRect(sx - 0.4, sy - s * 3, 0.8, s * 6); }
    }
    const disc = (a: number, col: RGB, glow: number, rad: number, core: RGB) => {
      if (a < 0.01) return; g.save(); g.globalCompositeOperation = 'screen';
      for (const [q, b] of [[760, 0.34], [300, 0.5], [100, 0.9]] as const) { const sg = g.createRadialGradient(x, y, 0, x, y, q); sg.addColorStop(0, rgba(col, a * b * glow)); sg.addColorStop(1, rgba(col, 0)); g.fillStyle = sg; g.fillRect(-300, -300, W + 600, H + 300); }
      g.restore(); g.fillStyle = rgba(core, a); g.beginPath(); g.arc(x, y, rad, 0, 6.283); g.fill();
    };
    disc(w.sunVis, w.sunCol, 0.35 + 0.65 * w.glow, 34, mix([255, 252, 240], w.sunCol, clamp(w.warmth - 1.1) * 0.8));
    disc(w.moon * clear, [150, 180, 240], 0.5, 40, [244, 246, 250]);
    if (w.moon * clear > 0.01) { g.fillStyle = `rgba(190,204,228,${0.5 * w.moon * clear})`; for (const [a, b, q] of [[-12, -8, 9], [10, 6, 12], [-6, 16, 6], [16, -14, 5]]) { g.beginPath(); g.ellipse(x + a, y + b, q, q * 0.85, 0.4, 0, 6.283); g.fill(); } }
    const lidK = (S.hor + 90) / lid.height;
    if (w.overcast > 0.01) { g.globalAlpha = w.overcast; g.drawImage(lid, -400 + t * 8 - f.pan * 0.04 * p, 0, lid.width, lid.height * lidK); g.globalAlpha = 1; }
    if (w.deck > 0.01) { deck ??= stormDeck(); g.globalAlpha = Math.min(1, w.deck * 1.2); g.drawImage(deck, -500 + t * 14 - f.pan * 0.05 * p - (1 - w.deck) * 300, -20, deck.width, (S.hor + 90)); g.globalAlpha = 1; }
    if (f.flash > 0.01) {
      const bx = (o.boltX ?? 0.73) * W, cg = g.createRadialGradient(bx, S.hor * 0.25, 0, bx, S.hor * 0.25, 900); g.save(); g.globalCompositeOperation = 'screen';
      cg.addColorStop(0, `rgba(190,206,255,${0.7 * f.flash})`); cg.addColorStop(1, 'rgba(190,206,255,0)'); g.fillStyle = cg; g.fillRect(-300, -300, W + 600, H + 600);
      if (f.flash > 0.9) for (const b of [10, 3, 0]) { g.filter = b ? `blur(${b}px)` : 'none'; g.drawImage(bolt, bx - 300, 0); }
      g.restore();
    }
  };
};
// fair-weather cumulus; fades with the mood's cumulus number. list: [x, height above the horizon, size, haze, tallness]
// (sizes 0.8..2.6; tall 0.8 flat .. 1.35 tower). Keep them off the sun
export const clouds = (o: {list?: [number, number, number, number, number][]; speed?: number} = {}): Part => (S) => {
  const c = cloudDeck(W + 1000, S.hor + 60, (o.list ?? [[500, 62, 1.35, 0.05, 0.85], [1660, 55, 1.6, 0.04, 1], [1000, 40, 2.45, 0.02, 1.35]]).map(([x, up, s, h, k]) => [x + 380, S.hor - up, s, h, k]), S.sun, 900 + S.seed);
  return (g, f) => { const a = f.w.cumulus * (1 - clamp(f.w.deck * 1.3)); if (a < 0.01) return; g.globalAlpha = Math.min(1, a); g.drawImage(c, -380 + f.t * (o.speed ?? 9) - f.pan * 0.05 * f.p, 0);
    const warm = clamp(f.w.warmth); if (warm > 0.5 || f.w.stars > 0.1) { /* tint the clouds with the sky's own light */ const T = tintOf(c, f.w.stars > 0.1 ? [34, 50, 92] : [f.w.sunCol[0], f.w.sunCol[1], f.w.sunCol[2]], f.w.stars > 0.1 ? 0.8 * clamp(f.w.stars) : 0.3 * warm); g.drawImage(T, -380 + f.t * (o.speed ?? 9) - f.pan * 0.05 * f.p, 0); } g.globalAlpha = 1; };
};
const TINT = new WeakMap<HTMLCanvasElement, {key: string; c: HTMLCanvasElement}>();
function tintOf(c: HTMLCanvasElement, col: RGB, a: number) {
  const key = `${col.map((v) => v >> 3)}|${Math.round(a * 24)}`, had = TINT.get(c); if (had?.key === key) return had.c;
  const T = had?.c ?? mk(c.width, c.height), k = T.getContext('2d')!; k.globalCompositeOperation = 'copy'; k.drawImage(c, 0, 0); k.globalCompositeOperation = 'source-in'; k.fillStyle = rgba(col, a); k.fillRect(0, 0, T.width, T.height);
  TINT.set(c, {key, c: T}); return T;
}

// ---------- far land ----------
// a mountain range. height: of its peaks above the horizon in px; n: peaks; sharp 0.3 soft .. 0.8 crags; forest 0..1 on
// the lower slopes; snowcap: px of permanent snow from the top. Snow moods whiten it. Use 2-3, each lower and nearer
export const mountains = (o: {seed: number; height: number; n?: number; sharp?: number; par?: number; lit?: RGB; shade?: RGB; haze?: RGB; forest?: number; snowcap?: number; drop?: number; peaks?: [number, number][]} ): Part => (S) => {
  const par = o.par ?? 0.08, h = o.height, base = S.hor + (o.drop ?? 14);
  const A = (winter: boolean): Alp => ({seed: o.seed, base, amp: h, freq: 1 / 430, notch: 0, lit: winter ? [236, 226, 222] : o.lit ?? [132, 160, 130], shade: winter ? [118, 132, 176] : o.shade ?? [82, 112, 104], haze: o.haze ?? [176, 198, 206],
    hk: 0.14, snow: winter ? Math.max(130, h * 0.6) : o.snowcap ?? 0, forest: o.forest ?? 0.5, mist: 0.5, tree: 4.4, tsnow: winter ? 1 : 0, soft: 0.04, spur: 0.7,
    ms: {n: o.n ?? 8, h: [h * 0.4, h], hw: [1.0, 1.8], sharp: o.sharp ?? 0.5, rough: 0.1, fix: o.peaks}});
  const c = alpLayer(A(false)); let cw: HTMLCanvasElement | null = null;
  return (g, f) => { const x = -f.pan * par * f.p - 20; g.drawImage(c, x, 0); if (f.snow > 0.01) { cw ??= alpLayer(A(true)); g.globalAlpha = f.snow; g.drawImage(cw, x, 0); g.globalAlpha = 1; } };
};
// soft rolling hills (no detail): a cheap far layer. rise: px above the horizon
export const hills = (o: {rise: number; amp?: number; col?: string; par?: number; seed?: number; freq?: number; trees?: boolean}): Part => (S) => {
  const par = o.par ?? 0.1, w = S.width(par), c = mk(w, H), g = c.getContext('2d')!, r = rng((o.seed ?? 3) * 77), q = o.freq ?? 1, sd = (o.seed ?? 3) * 2.1, a = o.amp ?? 26;
  const top = (x: number) => S.hor - o.rise - a * (0.6 * Math.sin(x * 0.0024 * q + sd) + 0.4 * Math.sin(x * 0.0063 * q + sd * 2)); const col = hx(o.col ?? '#8fb0b0');
  const gr = g.createLinearGradient(0, S.hor - o.rise - a, 0, S.hor + 60); gr.addColorStop(0, rgba(mix(col, [240, 244, 214], 0.2))); gr.addColorStop(1, rgba(col));
  g.fillStyle = gr; g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= w + 6; x += 6) g.lineTo(x, top(x)); g.lineTo(w, H); g.closePath(); g.fill();
  if (o.trees !== false) for (let i = 0; i < w / 5; i++) { const x = r() * w, y = top(x) + r() * r() * 70, s = 3 + r() * 6; g.fillStyle = rgba(mix(col, r() < 0.6 ? [30, 66, 66] : [220, 230, 180], 0.16 + 0.16 * r())); g.beginPath(); g.ellipse(x, y, s * 1.4, s, 0, 0, 6.283); g.fill(); }
  return (k, f) => { k.drawImage(c, -f.pan * par * f.p, 0); };
};
// a still row of real trees far away. scale 0.15-0.35 (bigger reads as a wall); gap: [x0, x1] stays open; step: spacing
export const treeline = (o: {ids: string[]; y?: number; scale?: [number, number]; step?: number; seed?: number; gap?: [number, number]; tint?: [string, number]; par?: number; foot?: string}): Part => (S) => {
  const y = o.y ?? S.hor + 6, par = o.par ?? S.par(y), w = S.width(par), c = mk(w, H), g = c.getContext('2d')!, r = rng((o.seed ?? 1) * 4241), [s0, s1] = o.scale ?? [0.18, 0.28], flats = new Map<string, HTMLCanvasElement>();
  const step = o.step ?? 34; g.imageSmoothingQuality = 'high';
  for (let x = -40; x < w + 40; x += step * (0.6 + 0.8 * r())) {
    const id = o.ids[(r() * o.ids.length) | 0], v = 1 + ((r() * 3) | 0), m = 620 * lerp(s0, s1, r()) * (id === 'pine' || id === 'fir' ? 0.85 : 1) / 818, b = y + r() * 12; if (o.gap && x > o.gap[0] && x < o.gap[1]) continue;
    if (!flats.has(id + v)) { const F = buildTree(v, SPECIES[id]), q = mk(F.width / 4, F.height / 4), k = q.getContext('2d')!; k.imageSmoothingQuality = 'high'; k.drawImage(F, 0, 0, q.width, q.height); flats.set(id + v, q); }
    g.drawImage(flats.get(id + v)!, x - 337 * m, b - 1066 * m, 720 * m, 1280 * m);
  }
  if (o.tint) { g.globalCompositeOperation = 'source-atop'; g.globalAlpha = o.tint[1]; g.fillStyle = o.tint[0]; g.fillRect(0, 0, w, H); }
  return (k, f) => { k.drawImage(c, -f.pan * par * f.p, 0); };
};

// ---------- ground ----------
// a path is a list of [y, x, half-width], far to near (3-5 points). Give the same list to ground, grass and flowers
export type Path = [number, number, number][];
export function pathAt(P: Path, y: number): [number, number] | null {
  if (y < P[0][0] || y > P[P.length - 1][0]) return null;
  let i = 0; while (i < P.length - 2 && P[i + 1][0] < y) i++;
  const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)], u = (y - b[0]) / (c[0] - b[0]);
  const cr = (k: 1 | 2) => { const m0 = (c[k] - a[k]) / Math.max(1, c[0] - a[0]) * (c[0] - b[0]), m1 = (d[k] - b[k]) / Math.max(1, d[0] - b[0]) * (c[0] - b[0]), u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * b[k] + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * c[k] + (u3 - u2) * m1; };
  return [cr(1), Math.max(1, cr(2))];
}
export const onPath = (P: Path | undefined, x: number, y: number, r: number) => { if (!P) return false; const q = pathAt(P, y); return !!q && Math.abs(x - q[0]) < q[1] * (0.78 + 0.42 * r); };
export type Season = 'summer' | 'spring' | 'autumn' | 'dry';
const LAND: Record<Season, [string, string, string, string]> = {summer: ['#a9cf6e', '#8cc25a', '#69a446', '#3d7534'], spring: ['#c0dc84', '#a2cf6a', '#7cb552', '#4b8840'], autumn: ['#d2b76a', '#bd9c52', '#957a40', '#5f5430'], dry: ['#dccb90', '#c9b274', '#a58e56', '#6d6140']};
const BLADE: Record<Season, [string, number] | null> = {summer: null, spring: ['#b8e070', 0.2], autumn: ['#b8863c', 0.55], dry: ['#c8ae6a', 0.6]};
// the ground plane. y0: where it starts (default: the horizon); bump: px of waviness along its far edge; y1: where it ends
// (a bank above water). Snow moods cover it in soft drifts
export const ground = (o: {season?: Season; y0?: number; y1?: number; bump?: number; path?: Path; seed?: number} = {}): Part => (S) => {
  const y0 = o.y0 ?? S.hor, y1 = o.y1 ?? H + 4, w = S.width(1.35), sd = o.seed ?? 8, r = rng(sd * 101), col = LAND[o.season ?? 'summer'], bump = o.bump ?? 8;
  const top = (x: number) => y0 + bump * (0.7 * Math.sin(x * 0.0041 + sd) + 0.3 * Math.sin(x * 0.013 + sd * 2)), bot = (x: number) => y1 + (y1 < H ? 7 * Math.sin(x * 0.007 + sd) + 4 * noise1(x * 0.03) : 0);
  const shape = (g: C2) => { g.beginPath(); for (let x = 0; x <= w + 8; x += 8) g.lineTo(x, top(x)); for (let x = w + 8; x >= 0; x -= 8) g.lineTo(x, bot(x)); g.closePath(); };
  const c = mk(w, H), g = c.getContext('2d')!, gr = g.createLinearGradient(0, S.hor - 30, 0, H); col.forEach((q, i) => gr.addColorStop([0, 0.18, 0.5, 1][i], q));
  g.fillStyle = gr; shape(g); g.fill(); g.save(); shape(g); g.clip();
  soft(g, 'blur(14px)', (k) => { for (let i = 0; i < 80; i++) { const y = y0 + Math.pow(r(), 1.3) * (y1 - y0), q = 0.3 + clamp((y - S.hor) / (H - S.hor)), rx = (90 + r() * 260) * q; k.fillStyle = r() < 0.55 ? 'rgba(30,70,60,0.22)' : 'rgba(236,240,150,0.2)'; k.beginPath(); k.ellipse(r() * w, y, rx, rx * (0.1 + r() * 0.08), 0, 0, 6.283); k.fill(); } });
  const P = o.path;
  if (P) {
    const a = P[0][0], b = P[P.length - 1][0], poly = (k: C2, s: number) => { k.beginPath(); for (let y = a; y <= b; y += 3) { const q = pathAt(P, y)!; k.lineTo(q[0] - q[1] * s * (1 + 0.07 * noise1(y * 0.035)), y); } for (let y = b; y >= a; y -= 3) { const q = pathAt(P, y)!; k.lineTo(q[0] + q[1] * s * (1 + 0.07 * noise1(y * 0.03 + 5)), y); } k.closePath(); };
    g.filter = 'blur(1.2px)'; g.fillStyle = '#a8966a'; poly(g, 1.08); g.fill(); const pc = g.createLinearGradient(0, a, 0, H); pc.addColorStop(0, '#e2d6b0'); pc.addColorStop(0.5, '#d4c294'); pc.addColorStop(1, '#bfa877'); g.fillStyle = pc; poly(g, 0.92); g.fill();
    g.filter = 'none'; soft(g, 'blur(2.5px)', (k) => { for (const off of [-0.42, 0.38]) { k.fillStyle = 'rgba(140,116,76,0.4)'; for (let y = a + 8; y < b; y += 2) { const q = pathAt(P, y)!; k.fillRect(q[0] + q[1] * (off - 0.06), y, q[1] * 0.12, 2.4); } } });
    for (let i = 0; i < 800; i++) { const y = a + Math.pow(r(), 0.7) * (b - a), q = pathAt(P, y); if (!q) continue; const s = 0.5 + q[1] * 0.02 * r(); g.fillStyle = r() < 0.5 ? 'rgba(120,100,70,0.35)' : 'rgba(248,240,214,0.5)'; g.beginPath(); g.ellipse(q[0] + (r() * 2 - 1) * q[1] * 0.85, y, s * 1.6, s, 0, 0, 6.283); g.fill(); }
  }
  g.lineCap = 'round'; const [lt, dk] = [mix(hx(col[0]), [255, 255, 230], 0.15), mix(hx(col[3]), [20, 60, 50], 0.35)];
  for (let i = 0; i < 9000; i++) { const y = y0 + Math.pow(r(), 1.2) * (y1 - y0), q = 0.25 + clamp((y - S.hor) / (H - S.hor)), x = r() * w; if (onPath(P, x, y, r())) continue; g.strokeStyle = rgba(r() < 0.5 ? lt : dk, 0.25 + r() * 0.3); g.lineWidth = (0.8 + r() * 1.8) * q; const len = (4 + r() * 10) * q, a = -1.4 + (r() - 0.5) * 0.6; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * len, y + Math.sin(a) * len); g.stroke(); }
  g.restore();
  // a thin dark lip of earth where the bank meets water
  if (y1 < H) { g.strokeStyle = 'rgba(58,48,36,0.75)'; g.lineWidth = 5; g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, bot(x) - 1); g.stroke(); }
  let sn: HTMLCanvasElement | null = null;
  const snowy = () => { const q = mk(w, H), k = q.getContext('2d')!; k.drawImage(c, 0, 0); k.globalCompositeOperation = 'source-in'; const sg = k.createLinearGradient(0, y0, 0, H); sg.addColorStop(0, '#dfe6f0'); sg.addColorStop(1, '#f4f7fb'); k.fillStyle = sg; k.fillRect(0, 0, w, H);
    k.globalCompositeOperation = 'source-atop'; k.globalAlpha = 0.26; const sh = rng(sd * 7); soft(k, 'blur(12px)', (z) => { z.fillStyle = '#8fa2c4'; for (let i = 0; i < 60; i++) { const y = y0 + Math.pow(sh(), 1.2) * (y1 - y0), e = 0.3 + clamp((y - S.hor) / (H - S.hor)), rx = (80 + 240 * sh()) * e; z.beginPath(); z.ellipse(sh() * w, y, rx, rx * 0.09, -0.04, 0, 6.283); z.fill(); } });
    k.globalAlpha = 1; return q; };
  return (k, f) => {
    const draw = (q: HTMLCanvasElement) => { for (let y = Math.floor(y0 - bump); y < H; y += 12) { const h = Math.min(13, H - y); k.drawImage(q, 0, y, w, h, -f.pan * S.par(y + 6) * f.p, y, w, h); } };
    draw(c); if (f.snow > 0.01) { sn ??= snowy(); k.globalAlpha = 0.93 * f.snow; draw(sn); k.globalAlpha = 1; }
    if (P && f.w.rain > 0.05) { k.globalCompositeOperation = 'source-atop'; k.globalAlpha = 0.35 * f.w.rain; k.fillStyle = '#3a3a3c'; for (let y = P[0][0]; y < P[P.length - 1][0]; y += 4) { const q = pathAt(P, y)!; k.fillRect(q[0] - q[1] * 0.9 - f.pan * S.par(y) * f.p, y, q[1] * 1.8, 4); } k.globalAlpha = 1; }   // a wet path is darker
  };
};

// a level dirt lane running straight across the frame between two ground rows (for side-on travelling shots), any pan length
export const dirtLane = (y0: number, y1: number, o: {col?: string; seed?: number} = {}): Part => (S) => {
  const TW = 2400, c = mk(TW, y1 - y0 + 24), g = c.getContext('2d')!, r = rng((o.seed ?? 3) * 71), h = y1 - y0, a = hx(o.col ?? '#d0bd8e'), gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, rgba(mix(a, [255, 246, 214], 0.3))); gr.addColorStop(1, rgba(mix(a, [120, 92, 60], 0.28)));
  const e = (x: number, s: number) => 5 * Math.sin(x * TAU2 / TW * 7 + s) + 3 * Math.sin(x * TAU2 / TW * 23 + s * 2), poly = (d: number) => { g.beginPath(); for (let x = 0; x <= TW; x += 6) g.lineTo(x, 12 - d + e(x, 1)); for (let x = TW; x >= 0; x -= 6) g.lineTo(x, 12 + h + d + e(x, 4)); g.closePath(); };
  g.fillStyle = 'rgba(122,104,70,0.55)'; poly(3); g.fill(); g.fillStyle = gr; poly(0); g.fill(); g.save(); g.clip();
  for (const u of [0.3, 0.68]) { g.fillStyle = 'rgba(140,114,76,0.3)'; g.beginPath(); for (let x = 0; x <= TW; x += 12) g.lineTo(x, 12 + h * u + 2 * Math.sin(x * TAU2 / TW * 5)); for (let x = TW; x >= 0; x -= 12) g.lineTo(x, 12 + h * (u + 0.1) + 2 * Math.sin(x * TAU2 / TW * 4)); g.fill(); }
  for (let i = 0; i < 1500; i++) { const v = r(), s = 0.6 + 2.2 * r() * (0.4 + v); g.fillStyle = r() < 0.5 ? 'rgba(112,92,62,0.35)' : 'rgba(252,242,214,0.5)'; g.beginPath(); g.ellipse(12 + r() * (TW - 24), 12 + v * h, s * 2, s * 0.8, 0, 0, TAU2); g.fill(); } g.restore();
  return (k, f) => { const rows = 14; for (let i = 0; i < rows; i++) { const sy = i * c.height / rows, sh = c.height / rows, y = y0 - 12 + sy, off = (((f.pan * S.par(y + sh / 2) * f.p) % TW) + TW) % TW; for (let x = -off - 60 - TW; x < W + 60; x += TW) if (x + TW > -60) k.drawImage(c, 0, sy, TW, Math.min(sh + 1, c.height - sy), x, y, TW, sh + 1); } };
};
const TAU2 = Math.PI * 2;

// ---------- water ----------
// still water across the frame between y0 (far shore) and y1 (near shore): a mirror of everything drawn before it, with
// moving ripples, sun or moon glitter, rain rings, ice in snow. Put it alone in a raw layer; the near bank comes
// after it. Overlap: let the far bank run ~30 px below y0 and let y1 reach ~40 px below the near bank's top edge
export const water = (o: {y0: number; y1: number; tint?: RGB; calm?: number; seed?: number}): Part => (S) => {
  const r = rng((o.seed ?? 5) * 313), rings = Array.from({length: 260}, () => [r(), r(), r(), r()]), glit = Array.from({length: 260}, () => [r(), r() + r() - 1, r(), r()]);
  const M = mk(W, H), m = M.getContext('2d')!;
  return (g, f) => {
    const T = g.getTransform(), a = T.transformPoint(new DOMPoint(0, o.y0)).y, b = Math.min(H, T.transformPoint(new DOMPoint(0, o.y1 + 14)).y), {t, w} = f, G = f.wind(W / 2), rough = (1.6 - (o.calm ?? 0.8)) * (0.5 + G) + w.rain;
    m.globalCompositeOperation = 'copy'; m.drawImage(f.out, 0, 0); m.globalCompositeOperation = 'source-over';
    g.setTransform(1, 0, 0, 1, 0, 0); g.save(); g.beginPath(); g.rect(0, a, W, b - a); g.clip();
    for (let y = Math.floor(a); y < b; y += 2) {                       // the mirror, strip by strip, broken more toward the lens
      const d = y - a, u = d / Math.max(1, b - a), amp = (0.6 + 9 * u) * rough, dx = amp * (Math.sin(y * (0.9 - 0.62 * u) + t * 2.1) * 0.6 + noise1(y * 0.23 + t * 0.9) * 0.8), dy = (0.5 + 5 * u) * rough * Math.sin(y * (0.5 - 0.3 * u) - t * 1.6);
      g.drawImage(M, 0, clamp(a - d * 1.02 + dy, 0, a - 2), W, 2, dx - 12, y, W + 24, 2.4);
    }
    const tg = g.createLinearGradient(0, a, 0, b), deep = o.tint ?? [22, 58, 74]; tg.addColorStop(0, rgba(mix(w.skyHor, deep, 0.4), 0.16)); tg.addColorStop(1, rgba(mix(w.skyTop, deep, 0.6), 0.62)); g.fillStyle = tg; g.fillRect(0, a, W, b - a);
    // long soft wind streaks
    for (let i = 0; i < 46; i++) { const q = rings[i], u = Math.pow(q[0], 1.4), y = a + u * (b - a), len = (60 + 260 * q[1]) * (0.3 + u), x = ((q[2] * (W + 600) + t * (10 + 26 * u)) % (W + 600)) - 300; g.fillStyle = rgba(mix(w.skyHor, [255, 255, 255], 0.3), 0.16 * (0.5 + 0.5 * Math.sin(t * 0.8 + i)) * (1 - 0.6 * w.dark)); g.beginPath(); g.ellipse(x, y, len, 0.7 + 2 * u, 0, 0, 6.283); g.fill(); }
    const light = Math.max(w.sunVis * (0.3 + 0.7 * w.glow), w.moon * (1 - w.overcast) * 0.8);
    if (light > 0.05) { const sx = T.transformPoint(new DOMPoint(S.sun.x, 0)).x, col = w.sunVis > 0.05 ? mix(w.sunCol, [255, 255, 240], 0.4) : [214, 228, 255]; g.globalCompositeOperation = 'screen'; for (const [u0, v, ph, s] of glit) { const u = Math.pow(u0, 1.2), y = a + u * (b - a), tw = Math.max(0, Math.sin(t * (1.6 + 2 * s) + ph * 6.28)); g.fillStyle = rgba(col, light * tw * 0.75); g.beginPath(); g.ellipse(sx + v * (36 + 190 * u), y, (4 + 16 * s) * (0.35 + u), 0.8 + 1.8 * u, 0, 0, 6.283); g.fill(); } g.globalCompositeOperation = 'source-over'; }
    if (w.rain > 0.02) for (let i = 0; i < rings.length * Math.min(1, w.rain * 1.2); i++) { const q = rings[i], ph = (t * 1.5 + q[3]) % 1, u = Math.pow(q[0], 0.8), rad = (3 + 24 * u) * ph; g.strokeStyle = `rgba(226,236,246,${0.5 * (1 - ph)})`; g.lineWidth = 0.7 + 0.7 * u; g.beginPath(); g.ellipse((q[1] * W + Math.floor(t * 1.5 + q[3]) * 377) % W, a + u * (b - a), rad, rad * 0.28, 0, 0, 6.283); g.stroke(); }
    if (f.snow > 0.01) { const ig = g.createLinearGradient(0, a, 0, b); ig.addColorStop(0, 'rgba(206,220,236,0.75)'); ig.addColorStop(1, 'rgba(150,180,210,0.5)'); g.globalAlpha = f.snow; g.fillStyle = ig; g.fillRect(0, a, W, b - a); g.globalAlpha = 1; }
    g.fillStyle = rgba(mix(w.skyHor, [255, 255, 255], 0.4), 0.4 * (1 - 0.6 * w.dark)); g.fillRect(0, a, W, 1.6);   // the bright line at the far shore
    g.restore();
  };
};

// ---------- grass and flowers ----------
// a band of grass between two ground rows. Keep total n under ~12000. In snow the blades sink into it
export const grass = (o: {y0: number; y1: number; n: number; size: [number, number]; season?: Season; path?: Path; seed?: number; clumps?: number; plain?: boolean; haze?: number; par?: number; skip?: GrassOpts['skip']}): Part => (S) => {
  const w = S.width(o.par ?? 1.35), B = makeBlades({seed: (o.seed ?? 20) + S.seed, w, y0: o.y0, y1: o.y1, n: o.n, size0: o.size[0], size1: o.size[1], par: o.par !== undefined ? () => o.par! : S.par, hz: o.haze ?? 0, plain: o.plain, clumps: o.clumps, skip: (x, y, r) => onPath(o.path, x, y, r) || !!o.skip?.(x, y, r)}), tn = BLADE[o.season ?? 'summer'];
  if (tn) { const c = hx(tn[0]), f = (s: string) => rgba(mix(s.match(/[\d.]+/g)!.slice(0, 3).map(Number), c, tn[1])); for (const b of B) { b.c0 = f(b.c0); b.c1 = f(b.c1); b.t1 = mix(b.t1, c, tn[1]); } }
  const h0 = B.map((b) => b.h), w0 = B.map((b) => b.w);
  return (g, f) => { const k = 1 - 0.62 * f.snow; B.forEach((b, i) => { const q = b.kind === 3 ? Math.max(0.001, 1 - 1.6 * f.snow) : 1; b.h = h0[i] * k * q; b.w = w0[i] * q; }); drawBlades(g, f.snow > 0.62 ? B.filter((b) => b.kind !== 3) : B, f.t, f.p, f.pan); };
};
// wildflowers in drifts. kinds: daisy buttercup cosmos bell coral. Gone in snow
export const flowers = (o: {y0: number; y1: number; n: number; size?: [number, number]; kinds?: FlowerKind[]; path?: Path; seed?: number; x?: [number, number]}): Part => (S) => {
  const r = rng((o.seed ?? 6) * 911), w = S.width(1.35), F: Flower[] = [], ks = o.kinds ?? ['daisy', 'buttercup', 'cosmos', 'bell'], [s0, s1] = o.size ?? [3, 12], [xa, xb] = o.x ?? [0, w];
  for (let i = 0; i < o.n * 4 && F.length < o.n; i++) { const x = xa + r() * (xb - xa), u = r(), y = lerp(o.y0, o.y1, u), q = r(); if (onPath(o.path, x, y, 1) || noise1(x * 0.006 + y * 0.02 + 3) < 0.05 * q) continue; const kd = ks[Math.min(ks.length - 1, ((0.5 + 0.5 * noise1(x * 0.004 + 9)) * ks.length + (r() - 0.5)) | 0)] ?? ks[0]; F.push(makeFlower(r, x, y, lerp(s0, s1, u), kd, S.par(y))); }
  F.sort((a, b) => a.y - b.y);
  return (g, f) => { if (f.snow < 0.6) drawFlowers(g, F, f.t, f.p, f.pan, f.snow, wind); };
};

// ---------- trees and bushes ----------
// [species, seed, x, base y, scale, girth?]. x is the place on screen at p = 0. scale 1 = 620 px tall. To fill the end of
// a pan, plant past the right edge: x = screen x at the end + pan * par(y)
export type TreeAt = [id: string, seed: number, x: number, y: number, scale: number, girth?: number];
let POOL: HTMLCanvasElement | null = null;
export const trees = (list: TreeAt[], o: {look?: Partial<Look>; par?: number; shadow?: number; core?: number; detail?: number} = {}): Part => (S) => {
  const L: Look = {filter: 'brightness(0.97)', hz: 0, hzCol: '#d3e8e6', blur: 0, ...o.look}; POOL ??= poolShadowTex();
  const T: HTree[] = list.map(([id, seed, x, y, sc, girth]) => plant(id, seed, x, y, sc, o.par ?? S.par(y), L, o.detail ?? 1, girth ? {girth} : undefined)).sort((a, b) => a.base - b.base);
  const B = mk(W, H), b = B.getContext('2d')!, sd = S.sun.x < W / 2 ? 1 : -1;
  return (g, f) => {
    const sh = (o.shadow ?? 0.5) * clamp(0.25 + 0.75 * Math.max(f.w.sunVis, f.w.moon * 0.6)) * (1 - 0.4 * f.snow);
    b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, W, H); b.setTransform(g.getTransform());
    for (const q of T) { const x = q.x - f.pan * q.par * f.p; if (x < -900 || x > W + 900) continue; const R = q.cr * q.m * (q.flat ? 0.7 : 1); b.save(); b.translate(x, q.base + 2); b.scale(sd, 1); b.rotate(0.2); b.globalAlpha = 0.9; b.drawImage(POOL!, -R * 0.35 + R * 0.03 * f.wind(x), -R * 0.2, R * 2.7, R * 0.46); b.restore(); }
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = sh; g.globalCompositeOperation = 'source-atop'; g.drawImage(B, 0, 0); g.restore();   // on this layer's own ground only
    b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, W, H); b.setTransform(g.getTransform());
    for (const q of T) drawTree(b, q, f.t, f.p, f.pan);
    if (f.w.shadowK > 0.01) for (const q of T) if (!q.flat && q.m > 0.25) crownShade(B, q, q.x - f.pan * q.par * f.p, f.w.shadow, f.w.shadowK * (o.core ?? 0.6));
    if (f.snow > 0.01) {                                                 // snow on the crowns' upper leaves, then on every top edge
      b.globalCompositeOperation = 'source-atop';
      for (const q of T) { const x = q.x - f.pan * q.par * f.p + (q.ccx - 337) * q.m, R = q.cr * q.m * 1.3, y0 = q.base + (q.top - 1066) * q.m, ky = (q.ry * 1.5 + 30) * q.m / R;
        b.save(); b.translate(x, y0); b.scale(1, ky); const sg = b.createRadialGradient(0, 0, 0, 0, 0, R); sg.addColorStop(0, `rgba(240,245,252,${0.8 * f.snow})`); sg.addColorStop(0.5, `rgba(232,239,250,${0.45 * f.snow})`); sg.addColorStop(1, 'rgba(226,234,248,0)'); b.fillStyle = sg; b.fillRect(-R, -R, R * 2, R * 2); b.restore(); }
      b.globalCompositeOperation = 'source-over';
      edgeLight(B, 0, 5, [244, 248, 253], f.snow, 0.6); edgeLight(B, 0, 13, [247, 250, 254], f.snow * 0.75, 1.1);
    }
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(B, 0, 0); g.restore();
  };
};
// the same for shrubs (they sway as one piece of cloth): [seed, x, base y, scale], dry = olive
export const bushes = (list: [number, number, number, number][], o: {dry?: boolean; look?: Partial<Look>} = {}): Part => trees(list.map(([s, x, y, sc]) => [o.dry ? 'shrubDry' : 'shrub', s, x, y, sc] as TreeAt), {look: o.look, shadow: 0.35});

// ---------- fence and poles ----------
// a wooden fence from near to far; h: post height in px at each end; n: posts. One rail hangs loose, a red rag shows the wind
export const fence = (o: {near: [number, number]; far: [number, number]; h?: [number, number]; n?: number; rag?: number; seed?: number}): Part => (S) => {
  const n = o.n ?? 9, [h0, h1] = o.h ?? [150, 22], q = 0.78, sum = (k: number) => (1 - Math.pow(q, k)) / (1 - Math.pow(q, n - 1)), rd = (i: number, s: number) => { const v = Math.sin(i * 12.9898 + s * 78.233 + (o.seed ?? 0)) * 43758.5453; return v - Math.floor(v); };
  return (g, f) => {
    const t = f.t, P = Array.from({length: n}, (_, i) => { const u = sum(i), y = lerp(o.near[1], o.far[1], u), x = lerp(o.near[0], o.far[0], u) - f.pan * S.par(y) * f.p, G = f.wind(x), h = lerp(h0, h1, u), loose = rd(i, 7.7) < 0.4 ? 1 : 0.25; return {x, y, h, w: Math.max(1, h * 0.085), G, a: (rd(i, 3.3) - 0.5) * 0.14 + loose * (0.012 * (G - 0.22) + 0.01 * G * Math.sin(t * (2.6 + rd(i, 1.1)) + i * 1.7))}; });
    const top = (p: typeof P[0], k: number): [number, number] => [p.x + Math.sin(p.a) * p.h * k, p.y - p.h * k]; g.lineCap = 'round';
    for (let i = n - 1; i >= 0; i--) {
      const A = P[i], B = P[i + 1];
      if (B) for (const k of [0.42, 0.8]) { const [ax, ay] = top(A, k); let [bx, by] = top(B, k); const hang = i === Math.floor(n * 0.45) && k === 0.8;
        if (hang) { const mx = lerp(ax, bx, 0.6) - ax, L = Math.hypot(mx, A.h * 0.45), a0 = Math.atan2(A.h * 0.45, mx) - 0.16 * (A.G - 0.22) + 0.14 * A.G * Math.sin(t * 2.3 + 0.6); bx = ax + Math.cos(a0) * L; by = ay + Math.sin(a0) * L; }
        const th = Math.max(0.8, (A.w + B.w) * 0.22); for (const [c, w, d] of [['#6e6254', th, 0.3], ['#a99880', th * 0.55, -0.15]] as const) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(ax, ay + th * d); g.lineTo(bx, by + th * d); g.stroke(); } }
      g.save(); g.translate(A.x, A.y); g.rotate(A.a); g.fillStyle = '#5f554a'; g.fillRect(-A.w / 2, -A.h, A.w, A.h); g.fillStyle = '#a3957f'; g.fillRect(S.sun.x < W / 2 ? -A.w / 2 : A.w * 0.05, -A.h, A.w * 0.45, A.h); g.fillStyle = '#4c443b'; g.fillRect(-A.w / 2, -A.h, A.w, Math.max(0.8, A.w * 0.25));
      if (i === (o.rag ?? 2)) rag(g, A, t); g.restore();
    }
  };
};
function rag(g: C2, P: {h: number; w: number; G: number}, t: number) {
  const y0 = -P.h * 0.86, len = P.h * 0.5, n = 14, wd = P.w * 0.6, lift = clamp((P.G - 0.3) / 0.9), a = lerp(1.35, 0.12, lift) + 0.12 * Math.sin(t * 1.7), top: [number, number][] = [], bot: [number, number][] = []; let x = P.w * 0.5, y = y0;
  for (let k = 0; k <= n; k++) { const u = k / n, v = (0.25 + 0.55 * P.G) * Math.sin(t * 7 - u * 7) * u, ww = wd * (1 - 0.55 * u), nx = -Math.sin(a + v), ny = Math.cos(a + v); top.push([x - nx * ww / 2, y - ny * ww / 2]); bot.push([x + nx * ww / 2, y + ny * ww / 2]); x += Math.cos(a + v) * len / n; y += Math.sin(a + v) * len / n; }
  g.fillStyle = '#a24a3e'; g.beginPath(); top.forEach((q) => g.lineTo(...q)); [...bot].reverse().forEach((q) => g.lineTo(...q)); g.closePath(); g.fill(); g.fillStyle = '#6e2f28'; g.fillRect(-P.w / 2 - 0.3, y0 - wd * 0.35, P.w + 0.6, wd * 0.7);
}
// utility poles with galloping wires, near to far; the near wires run out of the frame. Keep them off tree crowns
export const poles = (o: {near: [number, number]; far: [number, number]; h?: [number, number]; n?: number; out?: number}): Part => (S) => {
  const n = o.n ?? 6, [h0, h1] = o.h ?? [430, 60];
  return (g, f) => {
    const t = f.t, P = Array.from({length: n}, (_, i) => { const d = 1 - Math.pow(1 - i / (n - 1), 1.8), y = lerp(o.near[1], o.far[1], d), x = lerp(o.near[0], o.far[0], d) - f.pan * S.par(y) * f.p, h = lerp(h0, h1, d), G = f.wind(x); return {x, y, h, w: Math.max(1.4, h * 0.024), G, a: 0.006 * (G - 0.22) + 0.004 * G * Math.sin(t * 1.9 + i * 0.8)}; });
    const arm = (q: typeof P[0], k: number): [number, number] => [q.x + Math.sin(q.a) * q.h * 0.9 + k * q.h * 0.14, q.y - q.h * 0.9], wire = (a: [number, number], b: [number, number], G: number, ph: number, w: number) => { const span = Math.hypot(b[0] - a[0], b[1] - a[1]), s = 4 + span * 0.07, v = (q: number) => s * (2 + 0.5 * G * Math.sin(t * 1.5 + ph - q)), d = (q: number) => span * 0.03 * G * Math.sin(t * 1.1 + ph - q); g.lineWidth = w; g.beginPath(); g.moveTo(...a); g.bezierCurveTo(lerp(a[0], b[0], 0.33) + d(0), lerp(a[1], b[1], 0.33) + v(0), lerp(a[0], b[0], 0.67) + d(0.9), lerp(a[1], b[1], 0.67) + v(1.2), ...b); g.stroke(); };
    g.strokeStyle = 'rgba(52,56,66,0.85)'; const dir = o.out ?? (o.near[0] < o.far[0] ? -1 : 1);
    for (const k of [-1, 0.15, 1]) { for (let i = 0; i < n - 1; i++) wire(arm(P[i], k), arm(P[i + 1], k), (P[i].G + P[i + 1].G) / 2, i * 1.3 + k * 2.1, Math.max(0.7, P[i].w * 0.2)); const a = arm(P[0], k); wire(a, [a[0] + dir * 900, a[1] - 120], P[0].G, k * 2.3, Math.max(1, P[0].w * 0.22)); }
    for (const q of P) { g.save(); g.translate(q.x, q.y); g.rotate(q.a); g.fillStyle = '#4b4a50'; g.fillRect(-q.w / 2, -q.h, q.w, q.h); g.fillStyle = 'rgba(200,196,186,0.5)'; g.fillRect(S.sun.x < W / 2 ? -q.w / 2 : q.w * 0.1, -q.h, q.w * 0.4, q.h); const aw = q.h * 0.165, ah = Math.max(1.2, q.w * 0.6); g.fillStyle = '#45444a'; g.fillRect(-aw, -q.h * 0.9 - ah / 2, aw * 2, ah); g.fillStyle = '#d9dcd6'; for (const k of [-1, 0.15, 1]) g.fillRect(k * q.h * 0.14 - ah * 0.4, -q.h * 0.9 - ah * 1.4, ah * 0.8, ah); g.restore(); }
  };
};

// ---------- things in the air ----------
// leaves or petals carried by the wind across the frame. of: a species id (its leaf colours) or a list of colours
export const drift = (o: {of: string | string[]; n?: number; size?: [number, number]; seed?: number; y?: [number, number]; from?: number}): Part => () => {
  const r = rng((o.seed ?? 12) * 517), cols = typeof o.of === 'string' ? leafColours(o.of) : o.of, [s0, s1] = o.size ?? [5, 13], [ya, yb] = o.y ?? [120, H - 60];
  const L = Array.from({length: o.n ?? 40}, () => { const d = r(); return {x: r() * (W + 400), y: lerp(ya, yb, r()), d, s: lerp(s0, s1, d * d), v: 70 + 150 * d, fr: 1.4 + 2 * r(), ph: r() * 6.28, c: cols[(r() * cols.length) | 0]}; });
  return (g, f) => { const t = f.t, fade = clamp(1 - f.snow * 1.5) * (o.from ? sstep(o.from, o.from + 2, t) : 1); if (fade < 0.01) return;
    for (const q of L) { const x = ((q.x + t * q.v + 26 * Math.sin(t * q.fr * 0.6 + q.ph) - f.pan * (0.3 + q.d) * f.p) % (W + 400) + W + 400) % (W + 400) - 200, span = yb - ya + 120, y = ya + (((q.y - ya + t * (14 + 22 * q.d)) % span) + span) % span + 16 * Math.sin(t * q.fr + q.ph), fl = Math.cos(t * q.fr * 1.5 + q.ph), s = q.s;
      g.save(); g.globalAlpha = fade * (0.65 + 0.35 * q.d); g.translate(x, y); g.rotate(t * q.fr * 0.8 + q.ph); g.scale(1, Math.max(0.15, Math.abs(fl))); g.fillStyle = fl < 0 ? rgba(mix(hx(q.c), [30, 20, 40], 0.22)) : q.c; g.beginPath(); g.moveTo(-s, 0); g.quadraticCurveTo(-s * 0.2, -s * 0.8, s, 0); g.quadraticCurveTo(-s * 0.2, s * 0.7, -s, 0); g.fill(); g.restore(); } };
};
// fireflies: slow blinking lights low over the grass. They show only in moods with stars. Put them in a
// raw layer near the end, or the night grade dulls them
export const fireflies = (o: {n?: number; y?: [number, number]; seed?: number} = {}): Part => (S) => {
  const r = rng((o.seed ?? 4) * 739), [ya, yb] = o.y ?? [S.hor + 20, H - 80], L = Array.from({length: o.n ?? 60}, () => [r() * W, lerp(ya, yb, r()), r(), r() * 6.28, 0.4 + r()]);
  return (g, f) => { const on = clamp(f.w.stars * 1.3 - 0.3) * (1 - f.snow) * (1 - f.w.rain); if (on < 0.01) return; g.globalCompositeOperation = 'screen';
    for (const [x0, y0, d, ph, v] of L) { const x = x0 + 40 * Math.sin(f.t * 0.3 * v + ph) + 18 * Math.sin(f.t * 0.9 * v + ph * 2) - f.pan * S.par(y0) * f.p, y = y0 + 16 * Math.sin(f.t * 0.5 * v + ph * 1.7), a = on * Math.pow(0.5 + 0.5 * Math.sin(f.t * 1.5 * v + ph * 3), 2), R = 10 + 16 * d, q = g.createRadialGradient(x, y, 0, x, y, R); q.addColorStop(0, `rgba(250,255,170,${a})`); q.addColorStop(0.2, `rgba(220,244,110,${0.5 * a})`); q.addColorStop(1, 'rgba(190,230,80,0)'); g.fillStyle = q; g.fillRect(x - R, y - R, R * 2, R * 2); } };
};
export type {World, Frame};
