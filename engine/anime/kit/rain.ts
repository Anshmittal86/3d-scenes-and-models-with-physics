// Rain for the kit, made from the Code Frames rain engine (../rain): streaks in real depth bands, splash crowns, rings that bend
// a live mirror, a wet road that reflects the sky and whatever stands on it, drips, a stone lantern, rocks, hydrangeas.
// Guide: references/rain.md. The kit's ground (hor, eye 1.5 m) and the engine's pinhole camera are the same camera here.
import {W, H} from '../hillside/wind';
import {rng} from '../hillside/grass';
import {Cam, REST, setRest} from '../rain/cam';
import {ringGeom, ringAt, splashAt, drawDrips, hu, RING, RING_T, SPLASH_T, RGB} from '../rain/rain';
import {lantern as paintLantern, hydrangea as paintHydrangea} from '../rain/cozy/paintCozy';
import {rock as paintRock} from '../rain/pond/pond';
import {C2, Part, World, Frame, mk, clamp, rgba} from './scene';
import {Path, onPath} from './parts';
import {FOCAL, ppm} from './rig';

const EYE = 1.5, SPL: RGB = [214, 224, 230], HI: RGB = [214, 226, 232], LO: RGB = [10, 18, 22];
const cam = (hor: number): Cam => ({f: FOCAL, cx: W / 2, cy: hor, h: EYE, dx: 0, dz: 0});
const mix = (a: readonly number[], b: readonly number[], k: number) => a.map((v, i) => v + (b[i] - v) * k);
// a ground point (screen) as the engine wants it
const at = (x: number, y: number, hor: number): [number, number] => { const k = ppm(y, hor, EYE); return [(x - W / 2) / k, FOCAL / k]; };

// ---------- where drops land ----------
type Hit = {x: number; y: number; age: number; seed: number; s: number};
// landings spread evenly over the ground rows y0..y1, each fixed to its spot on the ground while the camera travels
function landings(S: World, f: Frame, y0: number, y1: number, perSec: number, fn: (h: Hit) => void) {
  const wide = S.width(1.25), rate = perSec * f.w.rain * (wide / W); if (rate < 0.5) return;
  const e1 = Math.floor(f.t * rate);
  for (let e = e1; e > e1 - Math.ceil(rate * RING_T) - 2; e--) {
    const age = f.t - (e + hu(e, 41) * 0.9) / rate; if (age < 0 || age >= RING_T) continue;
    const y = y0 + hu(e, 43) * (y1 - y0), x = hu(e, 42) * wide - S.pan * S.par(y) * f.p - (S.pan < 0 ? Math.abs(S.pan) : 0);
    if (x > -60 && x < W + 60) fn({x, y, age, seed: e * 7 + 3, s: 1});
  }
}
// splash crowns on open ground. Put it last in the layer of that ground
export const splashes = (o: {y0: number; y1: number; n?: number; size?: number; path?: Path}): Part => (S) => (g, f) => {
  const c = cam(S.hor);
  landings(S, f, o.y0, o.y1, (o.n ?? 260) * 4, (h) => { if (h.age >= SPLASH_T || (o.path && !onPath(o.path, h.x + S.pan * S.par(h.y) * f.p, h.y, 0.4))) return; const [X, Z] = at(h.x, h.y, S.hor); splashAt(g, c, X, Z, h.age, 1.5 * (o.size ?? 1), h.seed, SPL); });
};

// ---------- the mirror ----------
let DX = new Float32Array(0), DY = new Float32Array(0);
const CV: Record<string, HTMLCanvasElement> = {};
const buf = (k: string, h: number) => { let c = CV[k]; if (!c || c.height < h) c = CV[k] = mk(W, h); const x = c.getContext('2d', {willReadFrequently: k === 'mir'})!; x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.filter = 'none'; x.clearRect(0, 0, W, c.height); return x; };
// bend the picture in k (rows 0..h stand for screen rows a..a+h) by every ring's crest and trough, plus a small shimmer
function bend(k: C2, a: number, h: number, hits: Hit[], T: DOMMatrix, S: World, t: number, rough: number) {
  if (DX.length < W * h) { DX = new Float32Array(W * h); DY = new Float32Array(W * h); } else { DX.fill(0, 0, W * h); DY.fill(0, 0, W * h); }
  const c = cam(S.hor), z = T.a;
  for (const r of hits) for (let j = 0; j < 2; j++) {
    const [X, Z] = at(r.x, r.y, S.hor), q = ringGeom(c, X, Z, r.age, r.s, r.seed, j); if (!q) continue;
    const cx = q.x * z + T.e, cy = q.y * z + T.f - a, rad = q.rad * z, fs = Math.max(0.06, q.fs), w = Math.max(2.2, 2 + rad * 0.28), A = Math.min(22, 3 + rad * 0.45) * Math.sqrt(q.al) * (j ? 0.6 : 1), Rr = rad + 2.6 * w;
    const xa = Math.max(0, Math.floor(cx - Rr)), xb = Math.min(W - 1, Math.ceil(cx + Rr)), ya = Math.max(0, Math.floor(cy - Rr * fs)), yb = Math.min(h - 1, Math.ceil(cy + Rr * fs));
    for (let y = ya; y <= yb; y++) { const ny = (y - cy) / fs, row = y * W;
      for (let x = xa; x <= xb; x++) { const nx = x - cx, rho = Math.sqrt(nx * nx + ny * ny), d = (rho - rad) / w; if (d > 2.6 || d < -2.6) continue; const m = A * d * Math.exp(-d * d) * 1.7 / (rho + 0.6); DX[row + x] += m * nx; DY[row + x] += m * ny * fs; } }
  }
  const im = k.getImageData(0, 0, W, h), s = im.data.slice(), o = im.data;
  for (let y = 0; y < h; y++) {
    const u = y / h, jit = rough * (0.5 * Math.sin((y + a) * 0.41 + t * 3.1) + 0.5 * Math.sin((y + a) * 1.15 - t * 4.7) * (1 - u)), p1 = (y + a) * 0.22 - t * 2.4, p2 = (y + a) * 0.05 + t * 0.45, sh = rough * (0.35 + 1.1 * u), row = y * W;
    for (let x = 0; x < W; x++) {
      const sm = sh * Math.sin(x * 0.018 + p1 + 1.9 * Math.sin(x * 0.0043 + p2)), sx = clamp(x + DX[row + x] + jit + sm, 0, W - 1.001), sy = clamp(y + DY[row + x] + sm * 0.3, 0, h - 1.001);
      const ix = sx | 0, iy = sy | 0, fx = sx - ix, fy = sy - iy, p = (iy * W + ix) * 4, q = p + 4, e = iy + 1 < h ? p + W * 4 : p, n = e + 4, d = (row + x) * 4;
      for (let ch = 0; ch < 4; ch++) o[d + ch] = (s[p + ch] * (1 - fx) + s[q + ch] * fx) * (1 - fy) + (s[e + ch] * (1 - fx) + s[n + ch] * fx) * fy;
    }
  }
  k.putImageData(im, 0, 0);
}
const crisp = (g: C2, S: World, hits: Hit[], share = 0.55) => { const c = cam(S.hor); for (const h of hits) { const [X, Z] = at(h.x, h.y, S.hor); if (hu(h.seed, 31) < share) ringAt(g, c, X, Z, h.age, h.s, h.seed, HI, LO); if (h.age < SPLASH_T && hu(h.seed, 33) < 0.6) splashAt(g, c, X, Z, h.age, 2.1 * h.s, h.seed, SPL); } };
const withRings = (fn: () => void, size: number, alpha: number) => { const r0 = RING.size, a0 = RING.alpha; RING.size = size; RING.alpha = alpha; fn(); RING.size = r0; RING.alpha = a0; };

// a lake, river or pond in the rain: everything drawn before it, mirrored at the far shore y0 and bent by every ring.
// Use it like water() in its own raw layer. n: rings a second on screen at full rain. ring: size in metres
export const rainWater = (o: {y0: number; y1: number; n?: number; ring?: number; tint?: RGB; calm?: number}): Part => (S) => (g, f) => {
  const T = g.getTransform(), a = Math.round(T.transformPoint(new DOMPoint(0, o.y0)).y), b = Math.min(H, Math.round(T.transformPoint(new DOMPoint(0, o.y1 + 14)).y)), h = b - a, {w, t} = f; if (h < 4) return;
  const hits: Hit[] = []; landings(S, f, o.y0 + 3, o.y1, o.n ?? 260, (q) => hits.push(q));
  withRings(() => {
    const k = buf('mir', h); k.setTransform(1, 0, 0, -1.02, 0, a); k.filter = 'blur(1px)'; k.drawImage(f.out, 0, 0); k.filter = 'none'; k.setTransform(1, 0, 0, 1, 0, 0);
    const past = a / 1.02; if (h > past) { k.fillStyle = rgba(w.skyTop); k.fillRect(0, past - 1, W, h - past + 1); }
    bend(k, a, h, hits, T, S, t, (0.5 + 1.4 * f.wind(W / 2)) * (1.5 - (o.calm ?? 0.9)));
    k.globalCompositeOperation = 'multiply'; k.fillStyle = 'rgb(176,194,198)'; k.fillRect(0, 0, W, h); k.globalCompositeOperation = 'source-over';
    const deep = o.tint ?? [16, 34, 42], tg = k.createLinearGradient(0, 0, 0, h); tg.addColorStop(0, rgba(deep, 0.04)); tg.addColorStop(1, rgba(deep, 0.42)); k.fillStyle = tg; k.fillRect(0, 0, W, h);
    const sh = k.createLinearGradient(0, 0, 0, 12); sh.addColorStop(0, rgba([14, 24, 20], 0.42)); sh.addColorStop(1, rgba([14, 24, 20], 0)); k.fillStyle = sh; k.fillRect(0, 0, W, 12);
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(CV.mir, 0, 0, W, h, 0, a, W, h); g.restore();
    crisp(g, S, hits, 0.75);
  }, o.ring ?? 0.46, 1.5);
};

// ---------- a wet road ----------
// Lay it over a dirtLane (or any level ground) in its own raw layer right after that ground and before what stands on it.
// sheen: how much the whole road mirrors. puddles: how many on one screen width. of: [part, base row][]: things standing on
// the road whose reflection should show (the same part as in its own layer, and the row its wheels touch)
export type Reflected = [Part, number][];
export const wetRoad = (o: {y0: number; y1: number; puddles?: number; sheen?: number; of?: Reflected; seed?: number; n?: number}): Part => (S) => {
  const r = rng((o.seed ?? 4) * 619), wide = S.width(1.25), N = Math.round((o.puddles ?? 5) * wide / W), hh = o.y1 - o.y0;
  const P = Array.from({length: N}, (_, i) => { const y = o.y0 + hh * (0.16 + 0.7 * r()), u = (y - o.y0) / hh, rx = (170 + 260 * r()) * (0.7 + 0.5 * u), ry = Math.min((o.y1 - y) * 0.9, (y - o.y0) * 0.9, hh * (0.13 + 0.14 * r()));
    return {x: (i + 0.15 + 0.7 * r()) * wide / N, y, rx, ry, e: Array.from({length: 5}, () => r() * 6.28)}; });
  const edge = (p: (typeof P)[0], th: number) => 0.8 + 0.13 * Math.sin(2 * th + p.e[0]) + 0.1 * Math.sin(3 * th + p.e[1]) + 0.07 * Math.sin(5 * th + p.e[2]) + 0.04 * Math.sin(9 * th + p.e[3]);
  const parts = (o.of ?? []).map(([q, base]) => [q(S), base] as const), shift = S.pan < 0 ? Math.abs(S.pan) : 0;
  const trace = (k: C2, p: (typeof P)[0], cx: number, grow = 1) => { k.beginPath(); for (let i = 0; i < 72; i++) { const th = i / 72 * Math.PI * 2, e = edge(p, th) * grow, y = p.y + Math.sin(th) * p.ry * e; k.lineTo(W / 2 + (cx - W / 2 + Math.cos(th) * p.rx * e) * S.par(y) / S.par(p.y), y); } k.closePath(); };
  return (g, f) => {
    const T = g.getTransform(), sy = (y: number) => y * T.d + T.f, a = Math.round(sy(o.y0 - 4)), b = Math.min(H, Math.round(sy(o.y1 + 4))), h = b - a, {w, t} = f; if (h < 4) return;
    const seen = P.map((p) => ({p, cx: p.x - shift - S.pan * S.par(p.y) * f.p})).filter((q) => q.cx > -p0(q.p) && q.cx < W + p0(q.p));
    const wetAt = (x: number, y: number) => seen.some(({p, cx}) => { const dx = (W / 2 + (x - W / 2) * S.par(p.y) / S.par(y) - cx) / p.rx, dy = (y - p.y) / p.ry; return Math.hypot(dx, dy) < edge(p, Math.atan2(dy, dx)) * 0.92; });
    const rings: Hit[] = [], dry: Hit[] = [];
    landings(S, f, o.y0, o.y1, o.n ?? 520, (q) => { if (wetAt(q.x, q.y)) rings.push(q); else if (q.age < SPLASH_T) dry.push(q); });
    withRings(() => {
      // what the road sees: the sky and far bank turned over at the horizon, then everything standing on it
      const k = buf('mir', h), h0 = sy(S.hor); k.setTransform(1, 0, 0, -1, 0, 2 * h0 - a); k.drawImage(f.out, 0, 0);
      const pic = parts.length ? parts.map(([d, base], i) => { const q = buf('of' + i, H); q.setTransform(T); q.save(); d(q, f); q.restore(); return base; }) : [];
      pic.forEach((base, i) => { k.setTransform(1, 0, 0, -1, 0, 2 * sy(base) - a); k.globalAlpha = 0.9; k.drawImage(CV['of' + i], 0, 0); }); k.globalAlpha = 1; k.setTransform(1, 0, 0, 1, 0, 0);
      bend(k, a, h, rings, T, S, t, 0.5 + 0.7 * f.wind(W / 2));
      // where it shows: a soft sheen all over, stretched patches of more, and the puddles
      const m = buf('mask', h), sheen = (o.sheen ?? 0.34) * clamp(w.rain * 1.6); m.setTransform(T.a, 0, 0, T.d, T.e, T.f - a);
      const ed = m.createLinearGradient(0, o.y0 - 4, 0, o.y1 + 4); ed.addColorStop(0, 'rgba(0,0,0,0)'); ed.addColorStop(0.14, `rgba(0,0,0,${sheen})`); ed.addColorStop(0.86, `rgba(0,0,0,${sheen * 0.75})`); ed.addColorStop(1, 'rgba(0,0,0,0)'); m.fillStyle = ed; m.fillRect(-40, o.y0 - 4, W + 80, hh + 8);
      m.fillStyle = 'rgba(0,0,0,0.16)'; for (const q of seen) { trace(m, q.p, q.cx, 1.22); m.fill(); } m.fillStyle = `rgba(0,0,0,${0.92 * clamp(w.rain * 2 + 0.3)})`; for (const q of seen) { trace(m, q.p, q.cx); m.fill(); }
      k.globalCompositeOperation = 'multiply'; k.fillStyle = 'rgb(196,204,208)'; k.fillRect(0, 0, W, h);
      k.globalCompositeOperation = 'destination-in'; k.drawImage(CV.mask, 0, 0); k.globalCompositeOperation = 'source-over';
      // wet earth is darker; then the mirror on top, and a thin dark lip at each puddle's far edge
      g.save(); const wg = g.createLinearGradient(0, o.y0 - 4, 0, o.y1 + 4), wk = 0.36 * clamp(w.rain * 2); wg.addColorStop(0, 'rgba(34,28,26,0)'); wg.addColorStop(0.12, `rgba(34,28,26,${wk})`); wg.addColorStop(0.88, `rgba(34,28,26,${wk})`); wg.addColorStop(1, 'rgba(34,28,26,0)'); g.fillStyle = wg; g.fillRect(-40, o.y0 - 4, W + 80, hh + 8);

      for (const q of seen) { g.save(); g.beginPath(); g.rect(-40, 0, W + 80, q.p.y); g.clip(); trace(g, q.p, q.cx); g.strokeStyle = 'rgba(26,22,20,0.4)'; g.lineWidth = 2; g.stroke(); g.restore(); }
      g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(CV.mir, 0, 0, W, h, 0, a, W, h); g.restore();
      const c = cam(S.hor); for (const q of dry) { const [X, Z] = at(q.x, q.y, S.hor); splashAt(g, c, X, Z, q.age, 1.2, q.seed, SPL); }
      crisp(g, S, rings, 0.7);
    }, 0.3, 1);
  };
};
const p0 = (p: {rx: number}) => p.rx * 1.6 + 80;

// water running off an edge (an awning, a roof, a branch): [x, y of the edge, y of the ground below][]
export const drips = (list: [number, number, number][], o: {every?: number; size?: number} = {}): Part => (S) => (g, f) => {
  const c = cam(S.hor), r = rng(77), D = list.map(([x, y, gy]) => { const k = ppm(gy, S.hor, EYE), [X, Z] = at(x - S.pan * S.par(gy) * f.p, gy, S.hor); return {X, Y: (gy - y) / k, Z, per: (o.every ?? 0.9) * (0.7 + 0.6 * r()) / Math.max(0.25, f.w.rain), ph: r()}; });
  if (f.w.rain < 0.02) return;
  drawDrips(g, c, D, f.t, [226, 234, 240], (o.size ?? 1) * 2.2, (X, Z, age, seed) => { if (age < SPLASH_T) splashAt(g, c, X, Z, age, 2.2, seed, SPL); });
};

// ---------- props from the rain scenes: [x, ground row y, size][] (size 1 = life size at that row) ----------
// paint the engine's own prop so that 1 m there is k px here
const engineZ = (k: number, fn: (Z: number) => {c: HTMLCanvasElement; ox: number; oy: number}) => { const keep = {...REST}; setRest({f: 1250, cx: 960, cy: 430, h: 1.35, dx: 0, dz: 0}); const r = fn(1250 / k); setRest(keep); return r; };
const props = (list: [number, number, number][], make: (k: number, i: number) => {c: HTMLCanvasElement; ox: number; oy: number}): Part => (S) => { const P = list.map(([x, y, s], i) => ({x, y, ...make(ppm(y, S.hor, EYE) * s, i)})); return (g, f) => { for (const p of P) g.drawImage(p.c, p.x - p.ox - S.pan * S.par(p.y) * f.p, p.y - p.oy); }; };
export const stoneLantern = (list: [number, number, number][]): Part => props(list, (k) => engineZ(k, paintLantern));
export const hydrangeas = (list: [number, number, number][], seed = 1): Part => props(list, (k, i) => engineZ(k, (Z) => paintHydrangea(Z, 1.5, 1, 500 + seed * 10 + i, i % 3, false)));
export const boulders = (list: [number, number, number][], seed = 1): Part => props(list, (k, i) => { const q = engineZ(k, (Z) => paintRock(Z, 1.3, 0.5, 700 + seed * 10 + i)), c = mk(q.c.width, q.c.height), g = c.getContext('2d')!; g.filter = 'brightness(1.9)'; g.drawImage(q.c, 0, 0); return {...q, c}; });
// the lantern's flame and its glow: the same list, in a raw layer after it. Lit in dark or rainy moods
export const lanternFlame = (list: [number, number, number][]): Part => (S) => (g, f) => {
  const on = clamp(f.w.dark * 1.6 + f.w.stars * 0.6); if (on < 0.05) return;
  for (const [x0, y, s] of list) { const k = ppm(y, S.hor, EYE) * s, x = x0 - S.pan * S.par(y) * f.p, cy = y - 1.09 * k, fl = on * (0.84 + 0.08 * Math.sin(f.t * 11.3 + x0) + 0.05 * Math.sin(f.t * 23.1 + 1.3));
    g.save(); g.globalCompositeOperation = 'screen';
    for (const [rad, al, c] of [[2.4, 0.22, [255, 160, 70]], [0.7, 0.4, [255, 176, 88]], [0.14, 0.95, [255, 224, 160]]] as [number, number, RGB][]) { const q = g.createRadialGradient(x, cy, 0, x, cy, rad * k); q.addColorStop(0, rgba(c, al * fl)); q.addColorStop(0.4, rgba(c, al * 0.3 * fl)); q.addColorStop(1, rgba(c, 0)); g.fillStyle = q; g.fillRect(x - rad * k, cy - rad * k, 2 * rad * k, 2 * rad * k); }
    g.restore(); }
};
