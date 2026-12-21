// A bicycle (and, if wanted, its rider) for any kit scene: a real 3D model, projected through the scene's own camera, so it
// is right from the side, riding away, coming closer, turning or parked. Physics: cyclePhysics.ts. Guide: references/cycle.md
import {W, H, noise1} from '../hillside/wind';
import {C2, Part, World, Frame, mk, clamp, rgba} from './scene';
import {geometry, GEO, Geo, rideTable, RideSpec, Pose, V3, leg, toeAt, BODY} from './cyclePhysics';
import {Rig, RiderLook, figure, wheel, guard, ring, add, mid, dark, hx, mixc, TAU, FOCAL, toWorld, Cam, screenY, seen} from './rig';

export type {RiderLook};
export type CycleOpts = {
  // the way, as points [x, y] on the scene's ground (x at p = 0), far or near. One point: parked there
  route: [number, number][];
  speed?: number | [number, number][];          // m/s, or [second, m/s] keys. 2 slow, 4 easy, 6 brisk. Under 1 m/s it wobbles
  coast?: [number, number][];                   // times when the rider stops pedalling: the wheels roll on, the cranks stay
  start?: number; crank0?: number;              // metres along the route at t = 0; crank angle
  heading?: number;                             // parked: degrees, 0 = facing right, 180 = left, 90 = away from us
  style?: 'city' | 'roadster'; color?: string; basket?: boolean; carrier?: boolean;
  rider?: boolean | RiderLook; lamp?: boolean;
  eye?: number;                                 // camera height in metres: 1.5 fits the kit's fences and poles. Bigger = smaller bike
  rough?: number;                               // road roughness in m: 0.002 tar, 0.005 dirt, 0.012 rough track
};

// chain, chainring, cranks and pedals between the rig's bottom bracket and its rear axle, however far apart
export function drive(R: Rig, o: {color: string; guard: boolean; feet: boolean}) {
  const G = R.geo, q = R.pose, steel = '#c3c8cd';
  // transmission on the right: the chain is as long and as fast as the teeth make it
  const r1 = G.teeth[0] * 0.0127 / TAU, r2 = G.teeth[1] * 0.0127 / TAU, zc = 0.045, B = G.bb, A = G.rear, D = Math.hypot(B[0] - A[0], B[1] - A[1]), al = Math.atan2(B[1] - A[1], B[0] - A[0]), be = Math.asin((r1 - r2) / D), tn = (c: V3, r: number, sg: number): V3 => { const a = al + sg * (Math.PI / 2 + be); return [c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r, zc]; };
  const ch = ring(B, r1, zc, 40), kB = R.p(B)[2]; { const Q = ch.map((p) => R.p(p)); R.put(R.depth([B[0], B[1], zc]), (g) => { if (R.flat) return; g.strokeStyle = '#9ba2aa'; g.lineWidth = 0.012 * kB; g.beginPath(); Q.forEach((p) => g.lineTo(p[0], p[1])); g.closePath(); g.stroke(); g.lineWidth = Math.max(0.5, 0.01 * kB); g.beginPath(); for (let i = 0; i < 5; i++) { const a = -q.crank + i * TAU / 5, p = R.p([B[0] + Math.cos(a) * r1, B[1] + Math.sin(a) * r1, zc]), c = R.p([B[0], B[1], zc]); g.moveTo(c[0], c[1]); g.lineTo(p[0], p[1]); } g.stroke(); }); }
  for (const sg of [1, -1]) { const a = R.p(tn(A, r2, sg)), b = R.p(tn(B, r1, sg)); R.put(R.depth([0.2, 0.3, zc]) - 0.002, (g) => { if (R.flat) return; g.lineCap = 'butt'; g.strokeStyle = '#3c3e46'; g.lineWidth = Math.max(0.7, 0.008 * kB); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); if (kB > 90) { g.strokeStyle = '#a9aeb6'; g.lineWidth = 0.0045 * kB; g.setLineDash([0.0127 * kB, 0.0127 * kB]); g.lineDashOffset = -sg * ((q.crank * r1) % 0.0254) * kB; g.stroke(); g.setLineDash([]); } g.lineCap = 'round'; }); }
  if (o.guard) { const cs = add([0, 0, 0.02], [0, 0, 0]), off = 0.028, up = (c: V3, r: number, e: number): V3 => { const a = al + Math.PI / 2 + be; return [c[0] + Math.cos(a) * (r + e), c[1] + Math.sin(a) * (r + e), zc + 0.016]; }; R.poly([up(A, r2, off), up(B, r1, off), ...ring(B, r1 + off, zc + 0.016, 10, al + Math.PI / 2, -0.35), [B[0] + (r1 - 0.012) * 0.95, B[1] - 0.02, zc + 0.016], ...ring(B, r1 - 0.014, zc + 0.016, 10, -0.2, al + Math.PI / 2), up(A, r2, -0.022)], rgba(mixc(hx(o.color), [255, 252, 236], 0.12)), R.depth([0.25, 0.35, zc + 0.02]) - 0.004, 0.006); void cs; }   // chain guard
  for (const [sd, a] of [[1, q.crank], [-1, q.crank + Math.PI]] as const) { // cranks half a turn apart; pedals stay under the feet
    const z0 = sd * 0.066, tip: V3 = [B[0] + Math.sin(a) * G.crank, B[1] + Math.cos(a) * G.crank, z0]; R.tube([B[0], B[1], z0], tip, 0.0105, steel, -0.005 * sd); const t = o.feet ? -toeAt(a) : 0, c = Math.cos(t), s2 = Math.sin(t), pd = (x: number, z: number): V3 => [tip[0] + x * c, tip[1] + x * s2, z0 + sd * z]; R.poly([pd(-0.045, 0.02), pd(0.045, 0.02), pd(0.045, 0.11), pd(-0.045, 0.11)], '#33353d', R.depth(pd(0, 0.06)), 0.02); }
}
function bike(R: Rig, o: CycleOpts, f: Frame, parked: boolean) {
  const G = R.geo, q = R.pose, city = (o.style ?? 'city') === 'city', col = o.color ?? (city ? '#4fa3a5' : '#23262e'), st = (p: V3) => R.st(p), id = (p: V3) => p, steel = '#c3c8cd', dS = q.v / G.R / 60;
  wheel(R, G.rear, q.wheel, id, dS, true); wheel(R, G.front, q.front, st, dS, false);
  guard(R, G.rear, 0.35, 3.5, id, city ? col : '#1c1e26'); guard(R, G.front, 0.25, 2.75, st, city ? col : '#1c1e26');
  // frame: stays in pairs, then the main tubes
  const top = G.seatTop, hL = G.headLow, hT = G.head;
  for (const z of [0.055, -0.055]) { const e: V3 = [G.rear[0], G.rear[1], z]; R.tube(e, [G.bb[0] - 0.03, G.bb[1], z * 0.75], 0.010, col); R.tube(e, [top[0], top[1] - 0.05, z * 0.35], 0.008, col); }
  R.tube(G.bb, top, 0.0155, col); R.tube(hL, hT, 0.020, col);
  const dn = mid(hL, hT, 0.2);
  if (city) { // step-through: a low curved twin of the down tube
    const bow = (a: V3, b: V3, sag: number) => Array.from({length: 13}, (_, i) => { const u = i / 12; return add(mid(a, b, u), [-0.45 * sag * 4 * u * (1 - u), -sag * 4 * u * (1 - u), 0]); });
    R.path(bow(dn, G.bb, 0.035), 0.0175, col); R.path(bow(mid(hL, hT, 0.75), mid(G.bb, top, 0.42), 0.06), 0.013, col);
  } else { R.tube(dn, G.bb, 0.0165, col); R.tube(mid(hL, hT, 0.85), mid(G.bb, top, 0.93), 0.014, col); }
  // saddle and its post
  R.tube(top, add(G.saddle, [0, -0.045, 0]), 0.0125, steel);
  const s = G.saddle, sad: V3[] = [[-0.13, 0, 0.03], [-0.125, 0.012, 0.085], [-0.05, 0.008, 0.09], [0.03, 0, 0.04], [0.14, 0, 0.018], [0.15, 0, 0], [0.14, 0, -0.018], [0.03, 0, -0.04], [-0.05, 0.008, -0.09], [-0.125, 0.012, -0.085], [-0.13, 0, -0.03]].map((v) => add(s, v as V3));
  R.poly(sad.map((v) => add(v, [0, -0.022, 0])), '#4a2f26', R.depth(s) - 0.001, 0.035); R.poly(sad, '#8a5a40', R.depth(s) - 0.002, 0.022);
  for (const z of [0.05, -0.05]) R.path([0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => add(s, [-0.1 + 0.008 * Math.sin(i * 1.6), -0.03 - 0.005 * i, z])), 0.004, '#8d9299');
  // fork, stem, bars: everything here turns with the steering
  const cr = G.crown;
  for (const z of [0.05, -0.05]) R.path([0, 0.35, 0.7, 0.88, 1].map((u) => { const a: V3 = add(cr, G.steer, -0.36 * u * 1.0); const e: V3 = [G.front[0], G.front[1], z]; const k = Math.pow(u, 2.6); return st([a[0] + (e[0] - a[0]) * k, cr[1] + (e[1] - cr[1]) * u, z]); }), 0.0095, city ? col : steel);
  R.tube(st([cr[0], cr[1], 0.055]), st([cr[0], cr[1], -0.055]), 0.014, col); R.tube(st(hT), st(G.bar), 0.0125, steel);
  const grip = GRIP(o.style ?? 'city'); for (const sd of [1, -1]) { const B = G.bar, pts = grip.map(([x, y, z]) => st(add(B, [x, y, z * sd]))); R.path(pts.slice(0, -1), 0.011, steel); R.tube(pts[pts.length - 2], pts[pts.length - 1], 0.017, '#5c3d30', -0.01); R.path([st(add(B, [grip[3][0] + 0.03, grip[3][1] - 0.01, grip[3][2] * sd])), st(add(B, [grip[4][0] + 0.035, grip[4][1] - 0.035, (grip[4][2] + 0.01) * sd]))], 0.005, steel, -0.01); }
  R.path([st(add(G.bar, [0.02, 0, 0.09])), st(add(G.bar, [0.1, -0.06, 0.06])), st(add(cr, [0.03, 0.1, 0.03])), st(add(cr, [0.01, 0, 0.03]))], 0.003, '#2c2e36');   // the brake cable
  // lamp on the crown, reflector on the rear guard
  const L = st(add(cr, [0.075, 0.03, 0])); R.tube(st(add(cr, [0.02, 0.02, 0])), L, 0.026, steel, -0.02); R.ball(st(add(cr, [0.098, 0.03, 0])), 0.025, o.lamp !== false && f.w.stars > 0.3 ? '#fff6cf' : '#eef2ee', -0.03); R.ball([G.rear[0] - G.R * 0.93, G.rear[1] + G.R * 0.48, 0], 0.02, '#d2362c', -0.02);
  if (o.basket ?? city) { // wire basket hung in front of the bars
    const b0 = add(hT, [0.06, -0.03, 0]), hN = 0.23, ct = (x: number, y: number, z: number) => st(add(b0, [x + 0.05 * y / hN, y, z * (1 + 0.16 * y / hN)])), rimAt = (y: number): V3[] => [[0, y, -0.15], [0.24, y, -0.15], [0.24, y, 0.15], [0, y, 0.15], [0, y, -0.15]].map(([x, yy, z]) => ct(x, yy, z)), wire = '#9a7b54';
    const faces: V3[][] = [[ct(0, 0, 0.15), ct(0.24, 0, 0.15), ct(0.24, hN, 0.15), ct(0, hN, 0.15)], [ct(0, 0, -0.15), ct(0.24, 0, -0.15), ct(0.24, hN, -0.15), ct(0, hN, -0.15)], [ct(0.24, 0, 0.15), ct(0.24, 0, -0.15), ct(0.24, hN, -0.15), ct(0.24, hN, 0.15)], [ct(0, 0, 0.15), ct(0, 0, -0.15), ct(0, hN, -0.15), ct(0, hN, 0.15)]];
    for (const F of faces) { const c = mid(F[0], F[2]); R.poly(F, 'rgba(176,138,88,0.62)', R.depth(c)); for (let i = 0; i <= 6; i++) R.tube(mid(F[0], F[1], i / 6), mid(F[3], F[2], i / 6), 0.0026, wire, -0.004); for (let i = 1; i < 5; i++) R.tube(mid(F[0], F[3], i / 5), mid(F[1], F[2], i / 5), 0.0026, wire, -0.004); }
    R.path(rimAt(hN), 0.007, '#b9935f', -0.01); R.path(rimAt(0), 0.005, wire);
  }
  if (o.carrier ?? true) { const y = 2 * G.R + 0.055; for (const z of [0.065, -0.065]) { R.path([[0.14, y, z], [-0.24, y, z], [-0.27, y, z * 0.6]], 0.0055, steel); R.tube([0.02, G.rear[1] + 0.02, z * 0.9], [-0.1, y, z], 0.0045, steel); R.tube([0.02, G.rear[1] + 0.02, z * 0.9], [0.1, y, z], 0.0045, steel); } for (const x of [-0.2, -0.08, 0.05]) R.tube([x, y, 0.065], [x, y, -0.065], 0.0045, steel); }
  drive(R, {color: col, guard: city, feet: !!o.rider && !parked});
  if (!parked) R.tube([0.05, G.R - 0.02, -0.07], [-0.2, G.R + 0.02, -0.075], 0.008, steel); else R.tube([0.05, G.R - 0.02, -0.07], [0.1, 0.0 + 0.02, -0.16], 0.009, steel);
}
// half of a handlebar from the stem out, in the steered frame; the last two points are the grip
export const GRIP = (s: string): V3[] => s === 'city' ? [[0, 0, 0], [0.03, 0.03, 0.09], [0.0, 0.065, 0.19], [-0.09, 0.07, 0.255], [-0.21, 0.06, 0.285]] : [[0, 0, 0], [0.06, 0.005, 0.07], [0.05, 0.03, 0.19], [-0.05, 0.035, 0.245], [-0.17, 0.03, 0.26]];

export function rider(R: Rig, o: CycleOpts, f: Frame, sun: number) {
  const L: RiderLook = typeof o.rider === 'object' ? o.rider : {}, G = R.geo, q = R.pose, B = BODY, S = G.saddle;
  const rock = 0.012 * Math.sin(q.crank) * (q.pedalling ? 1 : 0.2), hip: V3 = [S[0] + 0.02, S[1] + 0.075 + 0.004 * Math.cos(2 * q.crank), rock], grips = [1, -1].map((s) => { const g = GRIP(o.style ?? 'city'), m = mid(g[3], g[4], 0.65); return R.st(add(G.bar, [m[0], m[1] + 0.02, m[2] * s])); });
  // lean the back until the arms are almost, never quite, straight
  let ln = 0.05, sh: V3 = hip; for (; ln < 0.9; ln += 0.02) { sh = [hip[0] + Math.sin(ln) * B.torso, hip[1] + Math.cos(ln) * B.torso, -rock * 0.6]; const m = mid(grips[0], grips[1]); if (Math.hypot(m[0] - sh[0], m[1] - sh[1], 0.1) < (B.arm + B.fore) * 0.93) break; }
  void sh;
  const legs = [[1, q.crank], [-1, q.crank + Math.PI]].map(([sd, a]) => { const l = leg(G, [hip[0], hip[1], hip[2] + sd * B.hipW], a, sd * 0.125, B); return {knee: l.knee, ankle: l.ankle, ball: l.pedal, toe: l.toe}; });
  figure(R, L, {hip, ln, rock, legs, hands: grips, look: q.steer * 1.4, v: q.v}, f, sun);
}
// where the bike is at each moment, shared by the part, its lamp and anything that should follow it
export function cycleRide(o: CycleOpts, S: {hor: number}, sec = 60, wind?: (t: number) => number) {
  const geo = geometry(GEO[o.style ?? 'city'], o.style === 'roadster' ? 0.64 : 0.63), cam = {hor: S.hor, eye: o.eye ?? 1.5, dx: 0}, parked = o.route.length < 2;
  if (parked) { const [X, Z] = toWorld(o.route[0][0], o.route[0][1], cam), yaw = (o.heading ?? 0) * Math.PI / 180; const P: Pose = {X: X - geo.w / 2 * Math.cos(yaw), Z: Z - geo.w / 2 * Math.sin(yaw), yaw, lean: -0.09, steer: -0.35, wheel: 0.3, front: 1.1, crank: o.crank0 ?? 2.2, v: 0, s: 0, pitch: 0, bump: 0, pedalling: false}; return {geo, cam, parked, at: (_: number) => P}; }
  const spec: RideSpec = {route: o.route.map(([x, y]) => toWorld(x, y, cam)), speed: o.speed ?? 4, sec, coast: o.coast, rough: o.rough, start: o.start, crank0: o.crank0, gust: wind};
  return {geo, cam, parked, at: rideTable(spec, geo)};
}
export const cycle = (o: CycleOpts): Part => (S) => {
  const ride = cycleRide(o, S), SH = mk(W, H), sk = SH.getContext('2d')!, sun = S.sun.x < W / 2 ? 1 : -1;
  return (g, f) => {
    const pose = seen(ride.at(f.t), ride.cam, f, S), cam = ride.cam; if (pose.Z < 1.5) return;
    const build = (flat: boolean) => { const R = new Rig(pose, ride.geo, cam); if (flat) { const sx = 0.9 * sun, sz = -0.35; R.flat = (p) => { const w = R.world(p); return R.see([w[0] + w[1] * sx, 0, Math.max(0.8, w[2] + w[1] * sz)]); }; } bike(R, o, f, ride.parked); if (o.rider && !ride.parked) rider(R, o, f, sun); return R; };
    // the real shadow: the same model pressed flat on the ground along the light, plus a soft dark touch under the tyres
    const a = 0.12 + 0.38 * Math.max(f.w.sunVis, f.w.moon * 0.6) * (1 - 0.6 * f.w.overcast);
    sk.setTransform(1, 0, 0, 1, 0, 0); sk.clearRect(0, 0, W, H); sk.setTransform(g.getTransform()); build(true).draw(sk); sk.setTransform(1, 0, 0, 1, 0, 0); sk.globalCompositeOperation = 'source-in'; sk.fillStyle = '#1f2d4c'; sk.fillRect(0, 0, W, H); sk.globalCompositeOperation = 'source-over';
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = a; g.filter = 'blur(1.6px)'; g.drawImage(SH, 0, 0); g.restore();
    const R = build(false); for (const x of [0, ride.geo.w]) { const c = R.see(R.world([x, -pose.bump, 0])), q = 0.2 * c[2]; g.fillStyle = 'rgba(22,28,44,0.34)'; g.beginPath(); g.ellipse(c[0], c[1], q, q * 0.16, 0, 0, TAU); g.fill(); }
    R.draw(g);
  };
};
// the head lamp's glow and the pool of light on the road. A raw layer of its own after the bike; lights up only in night moods
export const cycleLamp = (o: CycleOpts): Part => (S) => { const ride = cycleRide(o, S); return (g, f) => { const on = clamp(f.w.stars * 1.4) * (o.lamp === false || ride.parked ? 0 : 1); if (on < 0.02) return; const pose = seen(ride.at(f.t), ride.cam, f, S), cam = ride.cam, R = new Rig(pose, ride.geo, cam), G = ride.geo, L = R.st(add(G.crown, [0.11, 0.03, 0])), c = R.p(L), fl = 0.9 + 0.1 * noise1(f.t * 9); g.globalCompositeOperation = 'screen';
  for (let i = 0; i < 7; i++) { const u = 1.0 + i * 0.75, q = R.see([...R.world(R.st([G.w + u, 0, 0]))].map((v, k) => k === 1 ? 0 : v) as V3), r = (0.3 + 0.16 * i) * q[2], gr = g.createRadialGradient(0, 0, 0, 0, 0, r); gr.addColorStop(0, `rgba(255,232,170,${0.24 * on * fl * (1 - i / 8)})`); gr.addColorStop(1, 'rgba(255,220,150,0)'); g.save(); g.translate(q[0], q[1]); g.scale(1.5, 0.35); g.fillStyle = gr; g.fillRect(-r, -r, 2 * r, 2 * r); g.restore(); }
  const r = 0.34 * c[2], gr = g.createRadialGradient(c[0], c[1], 0, c[0], c[1], r); gr.addColorStop(0, `rgba(255,246,206,${0.95 * on * fl})`); gr.addColorStop(0.16, `rgba(255,230,160,${0.5 * on})`); gr.addColorStop(1, 'rgba(255,214,130,0)'); g.fillStyle = gr; g.fillRect(c[0] - r, c[1] - r, 2 * r, 2 * r); }; };
// the study sheet: one bike at any heading on a plain ground (no scene), for checking a new colour, style or pose
export function cycleSheet(g: C2, list: {o: CycleOpts; x: number; y: number; deg: number; crank: number; lean?: number; steer?: number; v?: number}[], f: Frame, size = 1) {
  for (const c of list) { const geo = geometry(GEO[c.o.style ?? 'city'], 0.63), k = 190 * size, eye = 1.1, hor = c.y - eye * k, Z = FOCAL / k, yaw = c.deg * Math.PI / 180, X = (c.x - W / 2) / k; const R = new Rig({X: X - geo.w / 2 * Math.cos(yaw), Z: Z - geo.w / 2 * Math.sin(yaw), yaw, lean: c.lean ?? 0, steer: c.steer ?? 0, wheel: c.crank * 2.1, front: c.crank * 2.1, crank: c.crank, v: c.v ?? 0, s: 0, pitch: 0, bump: 0, pedalling: true}, geo, {hor, eye, dx: 0}); bike(R, c.o, f, false); if (c.o.rider) rider(R, c.o, f, 1); R.draw(g); }
}
export type {World};
