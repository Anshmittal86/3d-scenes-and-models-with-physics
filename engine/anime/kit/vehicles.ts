// Cycle rickshaw, thela (street vendor's push cart) and naav (rowing boat) for any kit scene. Same pattern as the trees, the weather
// and the bicycle: numbers describe the thing, physics (cyclePhysics.ts) moves it, the rig (rig.ts) paints it through the scene's
// camera, and light and weather come from the mood. Guide: references/vehicles.md
import {W, H, noise1} from '../hillside/wind';
import {C2, Part, World, Frame, mk, clamp, rgba} from './scene';
import {rng} from '../hillside/grass';
import {geometry, GEO, GEO_RICKSHAW_X, Geo, GeoSpec, rideTable, boatTable, stroke, DRIVE, Pose, BoatPose, V3, twoBone, walkLeg, hipHeight, stepLength, BODY, G} from './cyclePhysics';
import {Rig, RiderLook, figure, shoulderOf, wheel, guard, ring, add, mid, dark, lite, hx, mixc, TAU, toWorld, Cam, screenY, seen, P2} from './rig';
import {drive, rider, GRIP, CycleOpts} from './cycle';

// ---------- what every vehicle shares ----------
type Common = {
  route: [number, number][];                    // ground (or water) points [x, y] in order; a single point = standing there
  speed?: number | [number, number][]; start?: number; heading?: number; eye?: number; rough?: number;
};
type Vehicle = {cam: Cam; geo: Geo; at: (t: number) => Pose; build: (R: Rig, f: Frame, sun: number) => void; lamps: (R: Rig, f: Frame) => {p: P2; r: number; ground: P2 | null}[]; feet: V3[]; water?: boolean};
const person = (p: boolean | RiderLook | undefined, d: RiderLook): RiderLook | null => p === false ? null : typeof p === 'object' ? {...d, ...p} : d;
// land vehicles: the true shadow (the model pressed flat along the light), dark touches under the wheels, then the model
const onLand = (make: (S: World) => Vehicle): Part => (S) => {
  const V = make(S), SH = mk(W, H), sk = SH.getContext('2d')!, sun = S.sun.x < W / 2 ? 1 : -1;
  return (g, f) => {
    const pose = seen(V.at(f.t), V.cam, f, S); if (pose.Z < 2.2) return; const R = new Rig(pose, V.geo, V.cam), F = new Rig(pose, V.geo, V.cam);
    F.flat = (p) => { const w = F.world(p); return F.see([w[0] + w[1] * 0.9 * sun, 0, Math.max(0.8, w[2] - w[1] * 0.35)]); }; V.build(F, f, sun);
    sk.setTransform(1, 0, 0, 1, 0, 0); sk.clearRect(0, 0, W, H); sk.setTransform(g.getTransform()); F.draw(sk); sk.setTransform(1, 0, 0, 1, 0, 0); sk.globalCompositeOperation = 'source-in'; sk.fillStyle = '#1f2d4c'; sk.fillRect(0, 0, W, H); sk.globalCompositeOperation = 'source-over';
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.14 + 0.38 * Math.max(f.w.sunVis, f.w.moon * 0.6) * (1 - 0.6 * f.w.overcast); g.filter = 'blur(1.8px)'; g.drawImage(SH, 0, 0); g.restore();
    for (const q of V.feet) { const w = R.world(q), c = R.see([w[0], 0, w[2]]), r = 0.2 * c[2]; g.fillStyle = 'rgba(22,28,44,0.34)'; g.beginPath(); g.ellipse(c[0], c[1], r, r * 0.17, 0, 0, TAU); g.fill(); }
    V.build(R, f, sun); R.draw(g);
  };
};
// lanterns and head lamps: a raw layer after the vehicle's; they light up only in moods with stars (night)
const lampPart = (make: (S: World) => Vehicle): Part => (S) => { const V = make(S); return (g, f) => {
  const on = clamp(f.w.stars * 1.4); if (on < 0.02) return; const R = new Rig(seen(V.at(f.t), V.cam, f, S), V.geo, V.cam); if (R.pose.Z < 2.2) return; g.globalCompositeOperation = 'screen';
  V.lamps(R, f).forEach(({p, r, ground}, i) => { const fl = on * (0.9 + 0.1 * noise1(f.t * 7 + i * 9)), k = p[2];
    if (ground) { const q = 1.7 * ground[2], gr = g.createRadialGradient(0, 0, 0, 0, 0, q); gr.addColorStop(0, `rgba(255,214,140,${0.34 * fl})`); gr.addColorStop(1, 'rgba(255,200,120,0)'); g.save(); g.translate(ground[0], ground[1]); g.scale(1.25, 0.3); g.fillStyle = gr; g.fillRect(-q, -q, 2 * q, 2 * q); g.restore(); }
    const q = r * k, gr = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], q); gr.addColorStop(0, `rgba(255,244,204,${0.95 * fl})`); gr.addColorStop(0.1, `rgba(255,222,146,${0.55 * fl})`); gr.addColorStop(0.4, `rgba(255,190,104,${0.16 * fl})`); gr.addColorStop(1, 'rgba(255,170,90,0)'); g.fillStyle = gr; g.fillRect(p[0] - q, p[1] - q, 2 * q, 2 * q); }); }; };
const camOf = (o: Common, S: {hor: number}): Cam => ({hor: S.hor, eye: o.eye ?? 1.5, dx: 0});
const still = (o: Common, cam: Cam, mid0: number): Pose => { const [X, Z] = toWorld(o.route[0][0], o.route[0][1], cam), yaw = (o.heading ?? 0) * Math.PI / 180; return {X: X - mid0 * Math.cos(yaw), Z: Z - mid0 * Math.sin(yaw), yaw, lean: 0, steer: 0, wheel: 0.4, front: 1, crank: 2, v: 0, s: 0, pitch: 0, bump: 0, pedalling: false, left: 0.4, right: 0.9, gait: 0, step: 0, spring: 0}; };
// a leg of someone sitting: thigh forward, foot flat at `foot`
const sitLeg = (hip: V3, foot: V3, sd: number) => { const ankle: V3 = [foot[0] - BODY.footFwd, foot[1] + BODY.footUp, foot[2]]; return {ball: foot, ankle, toe: 0, knee: twoBone([hip[0], hip[1], hip[2] + sd * BODY.hipW], ankle, BODY.thigh, BODY.shank, [0.6, 1, 0.1 * sd])}; };
// cloth that hangs and flutters along an edge
const hang = (R: Rig, a: V3, b: V3, n: number, drop: number, cols: string[], f: Frame, bias = -0.01) => { const P: V3[][] = [0, 1].map((r) => Array.from({length: n * 2 + 1}, (_, i) => { const p = mid(a, b, i / (n * 2)); return r ? add(p, [0.02 * Math.sin(f.t * 5 + i * 0.9) * (0.4 + f.wind(W / 2)), -drop * (i % 2 ? 1 : 0.55), 0.015 * Math.sin(f.t * 4 + i)]) : p; })); R.mesh(P, (_i, j) => cols[(j >> 1) % cols.length], 1, {bias}); };

// =====================================================================================================================
// the cycle rickshaw: a bicycle's front half, a sprung seat for two over the rear axle, a folding hood of cloth on bows
// =====================================================================================================================
export type RickshawOpts = Common & {
  color?: string; hood?: string; hood2?: string; seat?: string;      // body, the hood's two cloths, the seat
  hoodUp?: boolean; coast?: [number, number][]; driver?: boolean | RiderLook; passenger?: boolean | RiderLook; passenger2?: RiderLook | null; lamp?: boolean;
};
const RK: GeoSpec = {...GEO.roadster, chainstay: Math.hypot(GEO_RICKSHAW_X, GEO.roadster.drop), teeth: [44, 22], seatTube: 0.52};
const RTRACK = 0.93;
const rickshawOf = (o: RickshawOpts) => (S: World): Vehicle => {
  const geo = geometry(RK, 0.64), cam = camOf(o, S), parked = o.route.length < 2, P = parked ? still(o, cam, geo.w / 2) : null;
  const at = P ? () => P : rideTable({route: o.route.map(([x, y]) => toWorld(x, y, cam)), speed: o.speed ?? 2.8, sec: 60, coast: o.coast, rough: o.rough ?? 0.006, start: o.start, track: RTRACK}, geo);
  return {geo, cam, at, feet: [[0, 0, RTRACK / 2], [0, 0, -RTRACK / 2], [geo.w, 0, 0]], build: (R, f, sun) => rickshawBody(R, o, f, sun, parked),
    lamps: (R) => o.lamp === false ? [] : [0.41, -0.41].map((z) => ({p: R.p([0.42, 0.86 + (R.pose.spring ?? 0), z]), r: 0.42, ground: R.see(flatTo(R, [1.0, 0, z * 1.6]))}))};
};
const flatTo = (R: Rig, p: V3): V3 => { const w = R.world(p); return [w[0], 0, w[2]]; };
function rickshawBody(R: Rig, o: RickshawOpts, f: Frame, sun: number, parked: boolean) {
  const G0 = R.geo, q = R.pose, st = (p: V3) => R.st(p), col = o.color ?? '#1f7a5c', steel = '#c3c8cd', dS = q.v / G0.R / 60, r = G0.R, seatC = o.seat ?? '#b8322f', h1 = o.hood ?? '#c9443c', h2 = o.hood2 ?? '#f0c14b';
  for (const [sd, spin] of [[1, q.right ?? q.wheel], [-1, q.left ?? q.wheel]] as const) { const z = sd * RTRACK / 2, off = (p: V3): V3 => [p[0], p[1], p[2] + z]; wheel(R, G0.rear, spin, off, dS, true); guard(R, G0.rear, 0.2, 2.95, off, col); }
  wheel(R, G0.front, q.front, st, dS, false); guard(R, G0.front, 0.25, 2.75, st, col);
  // the front half of a roadster, and two long rails back to the axle
  const top = G0.seatTop, hL = G0.headLow, hT = G0.head, bb = G0.bb; R.tube(hL, hT, 0.021, col); R.tube(mid(hL, hT, 0.2), bb, 0.018, col); R.tube(mid(hL, hT, 0.85), mid(bb, top, 0.94), 0.015, col); R.tube(bb, top, 0.017, col); R.tube(top, add(G0.saddle, [0, -0.045, 0]), 0.0125, steel);
  const sad: V3[] = [[-0.13, 0, 0.03], [-0.125, 0.012, 0.09], [-0.05, 0.008, 0.09], [0.03, 0, 0.04], [0.15, 0, 0.012], [0.15, 0, -0.012], [0.03, 0, -0.04], [-0.05, 0.008, -0.09], [-0.125, 0.012, -0.09], [-0.13, 0, -0.03]].map((v) => add(G0.saddle, v as V3)); R.poly(sad.map((v) => add(v, [0, -0.025, 0])), '#2c1d1a', R.depth(G0.saddle), 0.035); R.poly(sad, '#5a3a2c', R.depth(G0.saddle) - 0.002, 0.022);
  for (const z of [0.3, -0.3]) { R.tube([0.02, r + 0.03, z], [0.62, r + 0.02, z], 0.017, col); R.tube([0.62, r + 0.02, z], [bb[0], bb[1] + 0.02, z * 0.12], 0.016, col); R.tube([0.45, r + 0.05, z], [top[0], top[1] - 0.06, z * 0.1], 0.011, col); }
  R.tube([0, r, RTRACK / 2], [0, r, -RTRACK / 2], 0.019, '#6b7078'); R.tube([0.62, r + 0.02, 0.3], [0.62, r + 0.02, -0.3], 0.016, col);
  // fork, bars, bell, lamp bracket
  const cr = G0.crown; for (const z of [0.05, -0.05]) R.path([0, 0.35, 0.7, 0.88, 1].map((u) => { const a: V3 = add(cr, G0.steer, -0.36 * u), e: V3 = [G0.front[0], G0.front[1], z], k = Math.pow(u, 2.6); return st([a[0] + (e[0] - a[0]) * k, cr[1] + (e[1] - cr[1]) * u, z]); }), 0.0105, col); R.tube(st([cr[0], cr[1], 0.055]), st([cr[0], cr[1], -0.055]), 0.015, col); R.tube(st(hT), st(G0.bar), 0.0125, steel);
  const grip = GRIP('roadster'); for (const sd of [1, -1]) { const pts = grip.map(([x, y, z]) => st(add(G0.bar, [x, y, z * sd]))); R.path(pts.slice(0, -1), 0.0115, steel); R.tube(pts[3], pts[4], 0.017, '#26232a', -0.01); } R.ball(st(add(G0.bar, [0.02, 0.045, -0.1])), 0.032, steel, -0.02); R.ball(st(add(cr, [0.085, 0.05, 0])), 0.036, '#eef0ea', -0.03);
  drive(R, {color: col, guard: false, feet: o.driver !== false && !parked});
  // everything on the springs: seat box, foot board, cushions, hood, passengers
  const sp = q.spring ?? 0, B = R.sub(([x, y, z]) => [x, y + sp, z]);
  for (const z of [0.33, -0.33]) { const leaf = (k: number): V3[] => [-0.3, -0.15, 0, 0.15, 0.3].map((x) => [x * k, r + 0.055 + (1 - k) * 0.05 + (0.1 + sp) * (x / 0.3) ** 2 * k, z]); for (const k of [1, 0.75, 0.5]) R.path(leaf(k), 0.008, '#4b4f58'); }
  const hb = 0.375, bodyM = (p: V3[][], c: (i: number, j: number, out: boolean) => string | null, bias = 0) => B.mesh(p, c, sun, {bias});
  // side panels: a curved armrest line, with a painted diamond border
  for (const z of [hb, -hb]) { const line: [number, number][] = [[-0.36, 1.0], [-0.2, 1.02], [0.0, 1.0], [0.16, 0.93], [0.28, 0.78], [0.33, 0.6]], lo: [number, number][] = [[-0.33, 0.52], [-0.2, 0.5], [0, 0.5], [0.14, 0.5], [0.26, 0.5], [0.34, 0.5]]; bodyM([line.map(([x, y]): V3 => [x, y, z]), line.map(([x, y], i): V3 => [x * 0.5 + lo[i][0] * 0.5, (y + lo[i][1]) / 2, z]), lo.map(([x, y]): V3 => [x, y, z])], () => col); B.path(line.map(([x, y]): V3 => [x, y, z]), 0.014, h2, -0.02);
    for (let i = 0; i < 5; i++) { const x = -0.26 + i * 0.115, y = 0.64, d = 0.036; B.poly([[x - d, y, z * 1.005], [x, y + d * 1.4, z * 1.005], [x + d, y, z * 1.005], [x, y - d * 1.4, z * 1.005]], i % 2 ? '#f3e6c8' : h2, B.depth([x, y, z]) - 0.012); } }
  bodyM([[[-0.35, 1.0, hb], [-0.33, 0.5, hb]], [[-0.35, 1.0, -hb], [-0.33, 0.5, -hb]]], () => col, -0.03); for (let i = 0; i < 6; i++) { const z = -0.3 + i * 0.12, y = 0.72, d = 0.036; if (B.depth([-1, 0, 0]) < B.depth([0, 0, 0])) B.poly([[-0.352, y, z - d], [-0.352, y + d * 1.4, z], [-0.352, y, z + d], [-0.352, y - d * 1.4, z]], i % 2 ? '#f3e6c8' : h2, B.depth([-0.36, y, z]) - 0.05); }
  B.box([0.2, 0.5, -hb * 0.97], [0.24, 0.76, hb * 0.97], '#7c4a30', sun); B.box([0.28, 0.4, -hb], [0.72, 0.44, hb], '#8a5a3a', sun); for (const z of [hb - 0.03, 0.03 - hb]) B.tube([0.3, 0.5, z], [0.3, 0.42, z], 0.012, col);
  // quilted cushions: seat and back
  const puff = (u: number, n: number) => 0.018 * Math.abs(Math.sin(u * Math.PI * n)); B.mesh(Array.from({length: 5}, (_, i) => Array.from({length: 13}, (_, j): V3 => { const u = i / 4, v = j / 12; return [-0.3 + 0.56 * u, 0.80 + 0.055 * Math.sin(Math.PI * Math.min(1, u * 1.05)) ** 0.4 + puff(v, 4), hb * 0.96 * (1 - 2 * v)]; })), () => seatC, sun, {bias: -0.01}); B.box([0.2, 0.74, -hb * 0.96], [0.265, 0.815, hb * 0.96], seatC, sun, -0.01);
  B.mesh(Array.from({length: 5}, (_, i) => Array.from({length: 13}, (_, j): V3 => { const u = i / 4, v = j / 12; return [-0.21 - 0.1 * u + 0.05 * Math.sin(Math.PI * u) + puff(v, 4), 0.84 + 0.46 * u, hb * 0.94 * (2 * v - 1)]; })), (_i, _j, out) => out ? seatC : h1, sun, {flip: true, bias: 0.02});
  // the hood: cloth stretched on bows that swing about one pivot each side
  const up = o.hoodUp !== false, piv: V3 = [-0.2, 0.98, 0], Rb = 0.83, bow = (a: number): V3[] => Array.from({length: 13}, (_, j): V3 => { const ph = Math.PI * j / 12, c = Math.cos(ph), s = Math.sin(ph), sq = (x: number, n: number) => Math.sign(x) * Math.abs(x) ** n, h = sq(s, 0.62) * Rb, z = sq(c, 0.62) * (hb + 0.03); return [piv[0] + Math.cos(a) * h * (up ? 0.92 : 0.8), piv[1] + Math.sin(a) * h, z]; });
  const A = (up ? [2.74, 2.45, 2.15, 1.85, 1.55, 1.25] : [3.0, 2.94, 2.88, 2.82, 2.76, 2.7]), bil = 0.02 * f.wind(W / 2); const grid: V3[][] = []; A.forEach((a, i) => { grid.push(bow(a)); if (i < A.length - 1) grid.push(bow((a + A[i + 1]) / 2).map((p, j) => add(p, [0, (up ? -0.022 : 0.03) + bil * Math.sin(f.t * 6 + i + j * 0.5) * Math.sin(Math.PI * j / 12), 0]))); });
  B.mesh(grid, (i, _j, out) => out ? ((i >> 1) % 2 ? h2 : h1) : '#7d4a3c', sun, {bias: -0.004, flip: true}); if (up) { A.forEach((a) => B.path(bow(a), 0.009, '#3f3a3c', 0.004)); const lip = bow(A[5]); for (let j = 1; j < 11; j++) hang(B, lip[j], lip[j + 1], 2, 0.07, [h2, '#f6ecd4'], f); B.path(lip, 0.014, h2, -0.012); }
  B.tube([-0.2, 0.98, hb + 0.03], [-0.2, 0.9, hb], 0.016, steel); B.tube([-0.2, 0.98, -hb - 0.03], [-0.2, 0.9, -hb], 0.016, steel); if (o.lamp !== false) for (const z of [0.41, -0.41]) { B.tube([0.36, 0.78, z * 0.94], [0.42, 0.82, z], 0.008, steel); B.ball([0.42, 0.86, z], 0.034, f.w.stars > 0.3 ? '#fff3c4' : '#e9e2cf', -0.03); }
  const seatP = (L: RiderLook, z: number, k: number) => { const hip: V3 = [-0.06, 0.93, z], ln = -0.1 + 0.012 * Math.sin(f.t * 1.3 + k); figure(B, L, {hip, ln, legs: [1, -1].map((s) => sitLeg(hip, [0.44, 0.465, z + s * 0.085], s)), hands: [1, -1].map((s): V3 => [0.2, 1.0, z + s * 0.075]), look: 0.5 * Math.sin(f.t * 0.5 + k * 2), v: q.v * 0.5, elbow: [-0.4, -1, 0.25]}, f, sun); };
  const p1 = o.passenger ? person(o.passenger, {shirt: '#e8a33d', trousers: '#7a2f4a', hair: '#231c22', longHair: true, shoes: '#7a4a35'}) : null; if (p1) seatP(p1, o.passenger2 ? 0.2 : 0.02, 0); if (o.passenger2) seatP(o.passenger2, -0.21, 1.7);
  const d = person(o.driver, {shirt: '#dfe3e6', trousers: '#5b5348', hair: '#2a2326', turban: '#c94f3a', shoes: '#6a4a38'}); if (d && !parked) rider(R, {route: [], rider: d, style: 'roadster'} as CycleOpts, f, sun);
}
export const rickshaw = (o: RickshawOpts): Part => onLand(rickshawOf(o));
export const rickshawLamp = (o: RickshawOpts): Part => lampPart(rickshawOf(o));

// =====================================================================================================================
// the thela: a plank deck on four cycle wheels, heaps of fruit and vegetables, a striped awning, and the vendor who pushes it
// =====================================================================================================================
export type Goods = 'tomato' | 'orange' | 'mango' | 'greens' | 'brinjal' | 'banana' | 'onion' | 'flowers';
export type ThelaOpts = Common & {goods?: Goods[]; awning?: [string, string] | false; color?: string; vendor?: boolean | RiderLook; lantern?: boolean; seed?: number};
const TG: Geo = {...geometry({...GEO.city, R: 0.33, tyre: 0.034}, 0.6), w: 1.2}, TTRACK = 0.92, DECK = 0.80;
const GOOD: Record<Goods, {c: string[]; r: number; h: number; stretch?: number; leaf?: string}> = {
  tomato: {c: ['#d8402f', '#e2563a', '#c93528'], r: 0.034, h: 0.17}, orange: {c: ['#f08a24', '#f59b35', '#e57a1c'], r: 0.038, h: 0.19}, mango: {c: ['#f2b632', '#eaa02a', '#d9b84a', '#c9b046'], r: 0.044, h: 0.17, stretch: 1.3},
  greens: {c: ['#4f9a3c', '#64ad48', '#3d8234', '#7fbf58'], r: 0.05, h: 0.17, stretch: 1.5}, brinjal: {c: ['#4b2a63', '#5a3476', '#3d2352'], r: 0.04, h: 0.14, stretch: 1.7, leaf: '#5f9a45'}, banana: {c: ['#f0cf3e', '#e8c234', '#d8b02c'], r: 0.032, h: 0.15, stretch: 2.4},
  onion: {c: ['#b5566b', '#c46a7a', '#a04a60'], r: 0.034, h: 0.15}, flowers: {c: ['#f39a1f', '#f7b733', '#e8632b', '#f4f0e4'], r: 0.03, h: 0.2},
};
const thelaOf = (o: ThelaOpts) => (S: World): Vehicle => {
  const cam = camOf(o, S), parked = o.route.length < 2, P = parked ? still(o, cam, 0.6) : null, rd = rng((o.seed ?? 7) * 613), goods = o.goods ?? ['tomato', 'greens', 'orange', 'brinjal', 'mango', 'onion', 'greens', 'banana'];
  const at = P ? () => P : rideTable({route: o.route.map(([x, y]) => toWorld(x, y, cam)), speed: o.speed ?? 1.0, sec: 60, rough: o.rough ?? 0.005, start: o.start, track: TTRACK}, TG);
  // heaps: laid once by seed, rows of baskets on the deck; each piece sits on a dome
  const heaps = goods.map((k, i) => { const n = Math.ceil(goods.length / 2), x = -0.22 + (i % n + 0.5) * 1.64 / n, z = i < n ? 0.25 : -0.25, g = GOOD[k], rx = 0.76 / n, rz = 0.21, list: {p: V3; c: string; a: number; s: number}[] = []; for (let j = 0, m = Math.round(52 * Math.min(1.3, 0.04 / g.r)); j < m; j++) { const a = rd() * TAU, d = Math.sqrt(rd()), h = g.h * Math.sqrt(Math.max(0, 1 - d * d * 0.94)) * (0.86 + 0.14 * rd()); list.push({p: [x + Math.cos(a) * d * rx, DECK + 0.06 + h, z + Math.sin(a) * d * rz], c: g.c[(rd() * g.c.length) | 0], a: rd() * 3.14, s: 0.85 + 0.3 * rd()}); } return {k, x, z, rx, rz, g, list}; });
  return {cam, geo: TG, at, feet: [[0, 0, 0.46], [0, 0, -0.46], [1.2, 0, 0.46], [1.2, 0, -0.46]], build: (R, f, sun) => thelaBody(R, o, f, sun, heaps, parked), lamps: (R) => o.lantern === false ? [] : [{p: R.p([1.1, o.awning === false ? 1.5 : 1.72, 0.1]), r: 1.0, ground: R.see(flatTo(R, [0.7, 0, 0.7]))}]};
};
type Heap = {k: Goods; x: number; z: number; rx: number; rz: number; g: typeof GOOD[Goods]; list: {p: V3; c: string; a: number; s: number}[]};
function thelaBody(R: Rig, o: ThelaOpts, f: Frame, sun: number, heaps: Heap[], parked: boolean) {
  const q = R.pose, col = o.color ?? '#2f7fa8', wood = '#a8784c', r = TG.R, dS = q.v / r / 60, x0 = -0.32, x1 = 1.52, zb = 0.54;
  for (const c of [TG.rear, [1.2, r, 0] as V3]) { for (const [sd, sp] of [[1, q.right ?? 0], [-1, q.left ?? 0]] as const) wheel(R, c, sp + c[0], (p) => [p[0], p[1], p[2] + sd * TTRACK / 2], dS, false); R.tube([c[0], r, TTRACK / 2 + 0.03], [c[0], r, -TTRACK / 2 - 0.03], 0.016, '#6b6f77');
    for (const z of [0.36, -0.36]) { R.tube([c[0], r, z], [c[0] - 0.16, DECK - 0.07, z], 0.014, '#4d525b'); R.tube([c[0], r, z], [c[0] + 0.16, DECK - 0.07, z], 0.014, '#4d525b'); } }
  // deck: planks, painted side boards with a stripe and dots
  R.box([x0, DECK - 0.075, -zb + 0.06], [x1, DECK - 0.03, zb - 0.06], '#7d5636', sun, 0.05); R.mesh([0, 1].map((i) => Array.from({length: 10}, (_, j): V3 => [i ? x1 : x0, DECK, zb - j * 2 * zb / 9])), (_i, j) => j % 2 ? wood : '#b98a5a', sun, {bias: 0.03});
  const board = (a: V3, b: V3) => { R.mesh([[a, add(a, [0, 0.115, 0])], [b, add(b, [0, 0.115, 0])]], () => col, sun, {bias: -0.015}); R.tube(add(a, [0, 0.112, 0]), add(b, [0, 0.112, 0]), 0.012, '#f0c654', -0.02); for (let i = 1; i < 12; i++) { const p = mid(a, b, i / 12); R.ball(add(p, [0, 0.05, 0]), 0.014, i % 2 ? '#f6ecd4' : '#e2563a', -0.03); } };
  for (const z of [zb, -zb]) board([x0, DECK - 0.03, z], [x1, DECK - 0.03, z]); board([x0, DECK - 0.03, zb], [x0, DECK - 0.03, -zb]); board([x1, DECK - 0.03, zb], [x1, DECK - 0.03, -zb]);
  // the push bar behind
  for (const z of [0.4, -0.4]) R.path([[x0 + 0.1, DECK - 0.05, z], [x0 - 0.12, DECK + 0.03, z], [x0 - 0.3, DECK + 0.2, z]], 0.015, '#5a5f68'); R.tube([x0 - 0.3, DECK + 0.2, 0.44], [x0 - 0.3, DECK + 0.2, -0.44], 0.018, '#6d4630');
  // the goods, trembling a little with the load
  const jig = (q.spring ?? 0) * 0.5; for (const h of heaps) { const cen: V3 = [h.x, DECK + 0.05, h.z], dp = R.depth(cen); R.path(Array.from({length: 17}, (_, i): V3 => [h.x + Math.cos(i / 16 * TAU) * h.rx * 1.08, DECK + 0.05, h.z + Math.sin(i / 16 * TAU) * h.rz * 1.1]), 0.03, '#b98d55', -0.02, true);
    const pts = h.list.map((b) => { const p: V3 = [b.p[0], b.p[1] + jig, b.p[2]]; return {b, p: R.p(p), d: R.depth(p), y: p[1]}; }).sort((a, b) => b.d - a.d + (a.y - b.y) * 0.9); R.put(dp - 0.04, (g) => { for (const {b, p} of pts) { const rr = h.g.r * b.s * p[2], e = h.g.stretch ?? 1, el = (dx: number, dy: number, k: number, c: string) => { g.fillStyle = c; g.beginPath(); g.ellipse(p[0] + dx, p[1] + dy, Math.max(0.6, rr * e * k), Math.max(0.5, rr * k), e > 1 ? b.a * 0.6 - 0.9 : 0, 0, TAU); g.fill(); }; if (R.flat) { el(0, 0, 1.1, '#000'); continue; } el(0, 0, 1, dark(b.c, 0.3)); el(-rr * 0.14 * sun, -rr * 0.18, 0.78, b.c); if (rr > 2.2) el(-rr * 0.34 * sun, -rr * 0.4, 0.22, lite(b.c, 0.6)); if (h.g.leaf && rr > 2.5) { g.fillStyle = h.g.leaf; g.beginPath(); g.arc(p[0] + rr * e * 0.7 * Math.cos(b.a * 0.6 - 0.9), p[1] + rr * e * 0.7 * Math.sin(b.a * 0.6 - 0.9), rr * 0.42, 0, TAU); g.fill(); } } }); }
  // awning on four poles: it sags between them and the wind lifts it
  if (o.awning !== false) { const [c1, c2] = o.awning ?? ['#e7e2d2', '#cf4a3c'], hT = 2.02, g0 = f.wind(W / 2), sway = 0.012 * Math.sin(f.t * 1.7) * g0; for (const x of [x0 + 0.08, x1 - 0.08]) for (const z of [zb - 0.04, 0.04 - zb]) R.tube([x, DECK, z], [x + sway * 2, hT - 0.1, z], 0.013, '#8a6a48');
    const nx = 12, nz = 6, top = (i: number, j: number): V3 => { const u = i / nx, v = j / nz; return [x0 - 0.12 + (x1 - x0 + 0.24) * u + sway * 2, hT + 0.13 * Math.sin(Math.PI * v) - 0.04 * Math.sin(Math.PI * u) - 0.1 + 0.018 * g0 * Math.sin(f.t * 5.2 - u * 8 + v * 3), (zb + 0.14) * (1 - 2 * v)]; }; R.mesh(Array.from({length: nx + 1}, (_, i) => Array.from({length: nz + 1}, (_, j) => top(i, j))), (i, _j, out) => i % 2 ? c2 : c1, sun, {bias: -0.02});
    for (const j of [0, nz]) for (let i = 0; i < nx; i++) hang(R, top(i, j), top(i + 1, j), 1, 0.1, [i % 2 ? c2 : c1], f, -0.03); for (const i of [0, nx]) for (let j = 0; j < nz; j++) hang(R, top(i, j), top(i, j + 1), 1, 0.1, [j % 2 ? c2 : c1], f, -0.03); }
  // weighing scale and lantern hang from the front, and swing
  const hk = o.awning === false ? 1.62 : 1.9; if (o.awning === false) R.path([[x1 - 0.1, DECK, 0.1], [x1 - 0.1, hk - 0.1, 0.1], [1.1, hk, 0.1]], 0.012, '#5a5f68');
  const sw = 0.1 * Math.sin(f.t * 2.6) * (0.3 + f.wind(W / 2)) - 0.4 * (q.spring ?? 0) * 8; if (o.lantern !== false) { const L: V3 = [1.1 + 0.18 * sw, hk - 0.18, 0.1]; R.tube([1.1, hk, 0.1], L, 0.004, '#3c3a40'); R.tube(add(L, [0, 0.03, 0]), add(L, [0, -0.05, 0]), 0.034, f.w.stars > 0.3 ? '#ffe9a8' : '#dfe3da', -0.01); R.ball(add(L, [0, 0.045, 0]), 0.026, '#4b4f58', -0.012); }
  if (o.awning !== false) { const P: V3 = [0.3 + 0.14 * sw, 1.72, 0.3]; R.tube([0.3, hk, 0.3], P, 0.006, '#3c3a40', -0.3); const b = 0.16, t2 = 0.1 * Math.sin(f.t * 1.9); for (const s of [1, -1]) { const e: V3 = [P[0] + s * b, P[1] + s * b * t2, P[2]], pan = add(e, [0, -0.25, 0]); R.tube(P, e, 0.011, '#4a4e57', -0.3); for (const k of [-0.07, 0.07]) R.tube(e, add(pan, [k, 0, 0]), 0.0035, '#4a4e57', -0.3); R.path(ring([0, 0, 0], 0.085, 0, 12).map((p) => add(pan, [p[0], 0, p[1]])), 0.014, '#c08a3e', -0.3, true); } }
  // the vendor: leans into the push, feet planted step by step
  const vd = person(o.vendor, {shirt: '#f1ead8', trousers: '#d9d2c0', hair: '#2a2326', turban: '#e08a2e', shoes: '#6a4a38'}); if (vd) {
    const st = q.step ?? 0.5, g0 = q.gait ?? 0, hipY = parked ? 0.85 : hipHeight(g0 % 1, st), lean = parked ? 0.06 : 0.2, reach = 0.4, hip: V3 = [x0 - 0.3 - reach - Math.sin(lean) * BODY.torso, hipY, parked ? 0 : 0.015 * Math.sin(g0 * TAU)], M = R.sub((p) => [p[0], p[1] - q.bump, p[2]]);
    const legs = [1, -1].map((sd, i) => { if (parked) { const foot: V3 = [hip[0] + 0.06 + 0.05 * sd, 0, sd * 0.1], ankle: V3 = [foot[0] - BODY.footFwd, BODY.footUp, foot[2]]; return {ball: foot, ankle, toe: 0, knee: twoBone([hip[0], hip[1], hip[2] + sd * BODY.hipW], ankle, BODY.thigh, BODY.shank, [1, 0, 0])}; }
      const l = walkLeg(g0 + i * 0.5, st, [0, hipY, 0], sd * 0.085, BODY), mv = (p: V3): V3 => [p[0] + hip[0] + 0.02, p[1], p[2]]; return {ball: mv(l.ball), ankle: mv(l.ankle), knee: twoBone([hip[0], hip[1], hip[2] + sd * BODY.hipW], mv(l.ankle), BODY.thigh, BODY.shank, [1, 0.1, 0]), toe: l.toe}; });
    figure(M, vd, {hip, ln: lean, rock: 0, legs, hands: [1, -1].map((s): V3 => [x0 - 0.3, DECK + 0.22 + q.bump, s * 0.2]), v: q.v, look: parked ? 0.5 * Math.sin(f.t * 0.6) : 0.15 * Math.sin(f.t * 0.7), kurta: 0.3}, f, sun); }
}
export const thela = (o: ThelaOpts): Part => onLand(thelaOf(o));
export const thelaLamp = (o: ThelaOpts): Part => lampPart(thelaOf(o));

// =====================================================================================================================
// the naav: a wooden river boat with upswept ends, rowed with two oars; it rides the waves, surges with each pull, leaves a wake
// =====================================================================================================================
export type NaavOpts = Common & {
  length?: number; beam?: number; hull?: string; band?: string; band2?: string; inside?: string;     // metres; tarred bottom, painted bands, inner wood
  speed?: number; rate?: number; chop?: number;                                                         // m/s, strokes a minute, wave height in m
  rower?: boolean | RiderLook; passenger?: boolean | RiderLook; lantern?: boolean;
};
const naavOf = (o: NaavOpts) => (S: World): Vehicle & {rowing: boolean; L: number; B: number; chop: number; rate: number} => {
  const cam = camOf(o, S), L = o.length ?? 5, B = o.beam ?? 1.3, parked = o.route.length < 2, rowing = o.rower !== false && !parked, chop = o.chop ?? 0.05, rate = o.rate ?? 22;
  const tab = boatTable({route: o.route.map(([x, y]) => toWorld(x, y, cam)), speed: o.speed ?? 1.1, sec: 60, rowing, heading: (o.heading ?? 0) * Math.PI / 180, start: o.start}, {length: L, beam: B, mass: 65 * L, rate, chop}); const geo = {...TG, w: L * 0.6, steer: [0, 1, 0] as V3, head: [0, 0, 0] as V3};
  return {cam, geo, at: tab, feet: [], water: true, rowing, L, B, chop, rate, build: (R, f, sun) => naavBody(R, o, f, sun, L, B, rowing), lamps: (R) => o.lantern === false ? [] : [{p: R.p([L * 0.36, 1.02, 0]), r: 0.85, ground: null}]};
};
function naavBody(R: Rig, o: NaavOpts, f: Frame, sun: number, L: number, B: number, rowing: boolean) {
  const q = R.pose as BoatPose, tar = o.hull ?? '#3a3034', b1 = o.band ?? '#2f7fa8', b2 = o.band2 ?? '#f0ead8', inn = o.inside ?? '#a5774c', N = 22, K = 8;
  // sections from stern (-x) to bow: fullness, sheer line and keel line, then a rounded section from keel to gunwale
  const half = (u: number) => B / 2 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * u - 1), 2.3)), 0.72) + 0.012, sheer = (u: number) => 0.36 + 0.5 * Math.pow(Math.abs(2 * u - 1), 2.8) * (u > 0.5 ? 1.15 : 0.8), keel = (u: number) => -0.17 + 0.62 * Math.pow(Math.abs(2 * u - 1), 3.6);
  const pt = (u: number, v: number, sd: number, inset = 0): V3 => { const h = half(u) - inset, k = keel(u) + inset * 1.2, s = sheer(u), a = v * Math.PI / 2, z = h * Math.pow(Math.sin(a), 0.62), y = k + (s - k) * (1 - Math.pow(Math.cos(a), 0.85)); return [L * (u - 0.5) * (1 + 0.035 * v * Math.abs(2 * u - 1)), y, sd * Math.max(0, z)]; };
  for (const sd of [1, -1]) { const grid = Array.from({length: N + 1}, (_, i) => Array.from({length: K + 1}, (_, j) => pt(i / N, sd > 0 ? j / K : 1 - j / K, sd))); R.mesh(grid, (i, j, out) => { const v = sd > 0 ? j : K - 1 - j; if (!out) return v % 2 ? inn : '#93683f'; return v >= K - 1 ? b2 : v >= K - 3 ? b1 : v === K - 4 ? '#c9493b' : tar; }, sun, {floor: 0, flip: true});
    R.path(Array.from({length: N + 1}, (_, i) => pt(i / N, 1, sd)), 0.02, '#7a5232', -0.02); for (let i = 3; i < N - 2; i += 2) { const rib = Array.from({length: 5}, (_, j) => pt(i / N, 0.5 + 0.12 * j, sd, 0.02)); const near = R.depth([0, 0, sd]) < R.depth([0, 0, -sd]); if (!near && !R.flat) R.path(rib, 0.012, '#7f5a38', -0.02); } }
  // floor boards and three seats
  R.mesh(Array.from({length: 9}, (_, i) => { const u = 0.16 + 0.68 * i / 8; return [1, 0.33, -0.33, -1].map((k): V3 => [L * (u - 0.5), 0.02, k * half(u) * 0.72]); }), (i) => i % 2 ? '#8a6240' : '#9a7048', sun, {bias: 0.15}); for (const u of [0.24, 0.52, 0.74]) { const h = half(u) * 0.94, x = L * (u - 0.5); R.box([x - 0.12, 0.29, -h], [x + 0.12, 0.32, h], '#b98a58', sun); }
  for (const e of [0, 1]) R.tube(pt(e, 0.75, 1), add(pt(e, 1, 1), [0, 0.07, 0]), 0.026, '#6b4730', -0.03);
  if (o.lantern !== false) { const x = L * 0.36; R.path([[x - 0.16, 0.3, 0], [x - 0.12, 1.08, 0], [x, 1.14, 0]], 0.012, '#5c4432'); const sw = 0.05 * Math.sin(f.t * 2.2) + q.pitch; R.tube([x, 1.14, 0], [x + sw, 1.04, 0], 0.004, '#3c3a40'); R.tube([x + sw, 1.05, 0], [x + sw, 0.97, 0], 0.036, f.w.stars > 0.3 ? '#ffe9a8' : '#e4e2d4', -0.01); R.ball([x + sw, 1.07, 0], 0.028, '#4b4f58', -0.012); }
  // rower: sits with his back to the bow, so in his own frame he faces the stern
  const xs = 0.1, sk = stroke(q.phase), M = R.sub((p) => [xs - p[0], p[1], -p[2]]), inb = 0.52, outb = Math.max(1.5, B * 1.25), xp = xs - 0.3, hp = half(0.5 + xp / L), yp = sheer(0.5 + xp / L) + 0.05;
  const rest = !rowing, ang = rest ? 1.25 : sk.angle, hands: V3[] = [];
  if (o.rower !== false) for (const sd of [1, -1]) { // blade side: angle toward the bow is positive; the loom comes back inboard
    const dp = rest ? -0.35 : sk.dip, piv: V3 = [xp, yp, sd * hp], out: V3 = [Math.sin(ang), 0, Math.cos(ang) * sd], drop = rest ? 0.02 : dp > 0 ? (yp + 0.12 * dp) / outb : (yp - 0.2 * -dp) / outb, tip = add(add(piv, out, outb), [0, 1, 0], -drop * outb), han = add(add(piv, out, -inb), [0, 1, 0], drop * inb + 0.03); hands.push(han);
    const nk = mid(piv, tip, 0.68), sub = (p: V3) => R.world(p)[1]; const cut = (a: V3, b: V3): V3 => { const A = sub(a), C = sub(b); return C >= 0 ? b : mid(a, b, clamp(A / (A - C), 0.02, 1)); };
    R.tube(han, piv, 0.02, '#c79a62', -0.02); R.tube(piv, cut(piv, nk), 0.019, '#b98a52'); if (sub(nk) > 0) { const e = cut(nk, tip), wv: V3 = sk.drive && !rest ? [0, 0.095, 0] : [0.095 * Math.cos(ang), 0.014, -0.095 * Math.sin(ang) * sd]; R.poly([add(nk, wv, 0.3), add(mid(nk, e, 0.35), wv), add(e, wv), add(e, wv, -1), add(mid(nk, e, 0.35), wv, -1), add(nk, wv, -0.3)], '#d8b075', R.depth(mid(nk, e)), 0.008); }
    R.tube(add(piv, [0, -0.05, 0]), add(piv, [0, 0.045, 0]), 0.016, '#4b4f58', -0.02); }
  const rw = person(o.rower, {shirt: '#d9dde0', trousers: '#4d5a6b', hair: '#2a2326', turban: '#c94f3a', shoes: '#b98a62'}); if (rw) {
    const hip: V3 = [0, 0.42, 0], ln = rest ? 0.05 : 0.62 - 0.86 * sk.swing, toM = (p: V3): V3 => [xs - p[0], p[1], -p[2]], hd = hands.map(toM), sh = shoulderOf(hip, ln), fix = hd.map((h) => { const d = Math.hypot(h[0] - sh[0], h[1] - sh[1], h[2] - sh[2]), m = (BODY.arm + BODY.fore) * 1.12; return d > m ? mid(sh, h, m / d) : h; });
    figure(M, rw, {hip, ln, legs: [1, -1].map((s) => sitLeg(hip, [0.62, 0.05, s * 0.12], s)), hands: rest ? [1, -1].map((s): V3 => [0.28, 0.57, s * 0.1]) : [fix[1], fix[0]], v: q.v * 0.6, look: 0.25 * Math.sin(f.t * 0.4), elbow: [-0.6, -0.8, 0.7]}, f, sun); }
  const ps = o.passenger ? person(o.passenger, {shirt: '#e8a33d', trousers: '#7a2f4a', hair: '#231c22', longHair: true, shoes: '#7a4a35'}) : null; if (ps) { const xq = L * 0.24, hip: V3 = [xq, 0.42, 0]; figure(R, ps, {hip, ln: -0.02 + 0.02 * Math.sin(f.t), legs: [1, -1].map((s) => sitLeg(hip, [xq + 0.45, 0.08, s * 0.1], s)), hands: [1, -1].map((s): V3 => [xq + 0.26, 0.56, s * 0.09]), v: q.v * 0.5, look: 0.5 * Math.sin(f.t * 0.45), elbow: [-0.4, -1, 0.25]}, f, sun); }
}
// the boat on the water: broken reflection, dark water under the hull, wake, the rings each blade leaves, then the boat. Put it in
// its own layer right after the water's raw layer
export const naav = (o: NaavOpts): Part => (S) => {
  const V = naavOf(o)(S), M = mk(W, H), m = M.getContext('2d')!, sun = S.sun.x < W / 2 ? 1 : -1, hist = Array.from({length: 26}, (_, i) => i * 0.32);
  return (g, f) => {
    const pose = seen(V.at(f.t), V.cam, f, S), R = new Rig(pose, V.geo, V.cam), {t, w} = f; if (pose.Z < 3) return; const dxW = pose.X - V.at(t).X, frozen = f.snow > 0.6;
    const water = (X: number, Z: number): P2 => R.see([X + dxW, 0, Z]), bright = rgba(mixc(w.skyHor as [number, number, number], [255, 255, 255], 0.45), 1), pale = (a: number) => bright.replace(/,1\)$/, `,${a})`);
    // reflection: the same model upside down, torn into strips that wander with the ripples
    const F = new Rig(pose, V.geo, V.cam); F.mirror = true; V.build(F, f, sun); m.setTransform(1, 0, 0, 1, 0, 0); m.clearRect(0, 0, W, H); m.setTransform(g.getTransform()); F.draw(m); const c0 = R.see([pose.X, 0, pose.Z]), k = c0[2], T = g.getTransform(), yb = T.transformPoint(new DOMPoint(0, c0[1])).y, y0 = Math.max(0, Math.floor(yb - V.L * k * 0.12)), y1 = Math.min(H, Math.ceil(yb + 2.0 * k));
    if (!frozen) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); for (let y = y0; y < y1; y += 2) { const d = Math.max(0, (y - yb) / k), a = (0.6 + 14 * d) * (0.5 + f.wind(W / 2) * 0.7 + w.rain) * k / 120; g.globalAlpha = 0.6 * clamp(1.15 - d * 0.5) * (1 - 0.8 * f.snow); g.drawImage(M, 0, y, W, 2, a * (Math.sin(y * 0.45 + t * 2.3) * 0.6 + noise1(y * 0.19 + t) * 0.8), y, W, 2); } g.restore(); }
    // dark water hugging the hull
    g.fillStyle = 'rgba(14,26,40,0.34)'; g.beginPath(); for (let i = 0; i <= 24; i++) { const a = i / 24 * TAU, p = R.see(flatTo(R, [Math.cos(a) * V.L * 0.44, 0, Math.sin(a) * (V.B / 2 + 0.06)])); g.lineTo(p[0], p[1] + 1); } g.fill();
    if (V.rowing && !frozen) {
      // wake: two arms that open at Kelvin's angle (19.5 degrees) behind the stern, made of short feathered crests
      g.lineCap = 'round'; for (const sd of [1, -1]) hist.forEach((h, i) => { if (i < 1) return; const p = V.at(Math.max(0, t - h)), back = p.s === 0 ? null : (V.at(t).s - p.s); if (back === null || t - h < 0) return; const off = (0.36 * V.B + back * 0.354) * sd, cx = p.X - Math.cos(p.yaw) * V.L * 0.4, cz = p.Z - Math.sin(p.yaw) * V.L * 0.4, nx = Math.sin(p.yaw), nz = -Math.cos(p.yaw), l = 0.16 + 0.05 * back, e = 0.5 * Math.sin(i * 1.9 + t * 1.2), A = water(cx + nx * off - Math.cos(p.yaw) * l, cz + nz * off - Math.sin(p.yaw) * l), B2 = water(cx + nx * (off + sd * l * (0.6 + 0.2 * e)) + Math.cos(p.yaw) * l, cz + nz * (off + sd * l * 0.4) + Math.sin(p.yaw) * l); g.strokeStyle = pale(0.55 * Math.pow(1 - i / hist.length, 1.4)); g.lineWidth = Math.max(0.7, 0.03 * k * (1 - 0.5 * i / hist.length)); g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B2[0], B2[1]); g.stroke(); });
      // two curls peeling off the bow
      for (const sd of [1, -1]) { g.strokeStyle = pale(0.5 * clamp(pose.v)); g.lineWidth = Math.max(0.7, 0.022 * k); g.beginPath(); for (let i = 0; i <= 6; i++) { const u = i / 6, p = R.see(flatTo(R, [V.L * (0.44 - 0.5 * u), 0, sd * (0.05 + V.B * 0.62 * Math.sqrt(u) + 0.03 * Math.sin(t * 5 + i))])); g.lineTo(p[0], p[1]); } g.stroke(); }
      // puddles: where each blade came out, a ring widens and fades
      const ph = (pose as BoatPose).phase, per = 60 / V.rate, n0 = Math.floor(ph - DRIVE); for (let n = n0; n > n0 - 4 && n >= 0; n--) { const te = (n + DRIVE) * per, age = t - te; if (age < 0 || age > 7) continue; const p = V.at(te), a = stroke(DRIVE - 1e-4).angle, xo = 0.1 - 0.3 + Math.sin(a) * 1.35; for (const sd of [1, -1]) { const zo = sd * (V.B * 0.48 + Math.cos(a) * 1.35), X = p.X + xo * Math.cos(p.yaw) + zo * Math.sin(p.yaw), Z = p.Z + xo * Math.sin(p.yaw) - zo * Math.cos(p.yaw), c = water(X, Z); for (const z of [0, 0.4]) { const rr = (0.12 + 0.2 * Math.max(0, age - z)) * c[2]; if (age < z) continue; g.strokeStyle = pale(0.5 * Math.pow(1 - age / 7, 1.6)); g.lineWidth = Math.max(0.6, 0.016 * k); g.beginPath(); g.ellipse(c[0], c[1], rr, rr * 0.22 + 0.5, 0, 0, TAU); g.stroke(); } } }
      // drops falling from the blades as they swing back
      const u = ((ph % 1) + 1) % 1; if (u > DRIVE) { const r = rng(n0 + 77); for (const sd of [1, -1]) for (let i = 0; i < 7; i++) { const t0 = DRIVE + 0.3 * r(), fall = (u - t0) * per; if (fall < 0 || fall > 0.26) continue; const at0 = stroke(t0).angle; const w2 = R.world([-0.2 + Math.sin(at0) * (1.3 + 0.4 * r()), 0.3, sd * (V.B * 0.48 + Math.cos(at0) * 1.4)]), p = R.see([w2[0], Math.max(0, w2[1] - G / 2 * fall * fall), w2[2]]); g.fillStyle = pale(0.8); g.beginPath(); g.ellipse(p[0], p[1], Math.max(0.6, 0.008 * k), Math.max(0.9, 0.02 * k), 0, 0, TAU); g.fill(); } }
    } else if (!frozen) for (let i = 0; i < 3; i++) { const u = (t * 0.22 + i / 3) % 1; g.strokeStyle = pale(0.3 * (1 - u)); g.lineWidth = Math.max(0.6, 0.014 * k); g.beginPath(); for (let j = 0; j <= 30; j++) { const a = j / 30 * TAU, p = R.see(flatTo(R, [Math.cos(a) * (V.L * 0.45 + u * 0.9), 0, Math.sin(a) * (V.B / 2 + 0.05 + u * 0.8)])); g.lineTo(p[0], p[1]); } g.stroke(); }
    V.build(R, f, sun); R.draw(g);
    // a thin bright line where water meets wood
    if (!frozen) { g.strokeStyle = pale(0.4); g.lineWidth = Math.max(0.6, 0.012 * k); g.beginPath(); const near = R.depth([0, 0, 1]) < R.depth([0, 0, -1]) ? 1 : -1; for (let i = 0; i <= 16; i++) { const x = V.L * (-0.4 + 0.8 * i / 16), p = R.see(flatTo(R, [x, 0, near * (V.B / 2 * Math.pow(1 - Math.pow(Math.abs(2 * x / V.L), 2.3), 0.72) * 0.93 + 0.01 * Math.sin(t * 3 + i))])); g.lineTo(p[0], p[1]); } g.stroke(); }
    
  };
};
// the bow lantern and its long light on the water
export const naavLamp = (o: NaavOpts): Part => (S) => { const base = lampPart(naavOf(o))(S), V = naavOf(o)(S); return (g, f) => { g.save(); base(g, f); g.restore(); const on = clamp(f.w.stars * 1.4); if (on < 0.02 || o.lantern === false) return; const R = new Rig(seen(V.at(f.t), V.cam, f, S), V.geo, V.cam), p = R.world([V.L * 0.36, 1, 0]), k = R.see(p)[2]; g.globalCompositeOperation = 'screen'; for (let i = 0; i < 22; i++) { const d = i / 22, c = R.see([p[0] + 0.05 * Math.sin(f.t * 2.4 + i * 1.7) * (1 + 3 * d), -0.35 - 1.5 * d, p[2]]); g.fillStyle = `rgba(255,206,128,${0.5 * on * (1 - d) * (0.55 + 0.45 * Math.sin(f.t * 3 + i * 2.3))})`; g.beginPath(); g.ellipse(c[0], c[1], (0.07 + 0.1 * d) * k, 0.012 * k + 0.6, 0, 0, TAU); g.fill(); } }; };

// ---------- the study sheet: one vehicle from six sides ----------
export function vehicleSheet(g: C2, kind: 'rickshaw' | 'thela' | 'naav', o: Record<string, unknown>, f: Frame, degs = [0, 35, 90, 145, 180, 270]) {
  degs.forEach((deg, i) => { const x = 340 + (i % 3) * 620, y = 470 + (i > 2 ? 530 : 0), k = kind === 'naav' ? 92 : 150, eye = 1.5, hor = y - eye * k, S = {hor} as World, com = {route: [[x, y]] as [number, number][], heading: deg, ...o}, V = (kind === 'rickshaw' ? rickshawOf(com as RickshawOpts) : kind === 'thela' ? thelaOf(com as ThelaOpts) : naavOf(com as NaavOpts))(S), p = {...V.at(f.t)}; const t = f.t; p.v = 2; p.crank = 1 + t * 5; p.gait = t * 0.9; p.step = stepLength(1); (p as BoatPose).phase = t * 0.37; const R = new Rig(p, V.geo, V.cam);
    if (kind === 'rickshaw') rickshawBody(R, com as RickshawOpts, f, 1, false); else if (kind === 'thela') thelaBodyLive(R, com as ThelaOpts, f, S); else naavBody(R, com as NaavOpts, f, 1, 5, 1.3, true); R.draw(g); });
}
function thelaBodyLive(R: Rig, o: ThelaOpts, f: Frame, S: World) { const V = thelaOf({...o, route: [[300, S.hor + 200], [900, S.hor + 200]]})(S); V.build(R, f, 1); }
