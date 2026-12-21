// How a bicycle is built and how it moves: numbers only, no drawing. Sources and checks: references/cycle.md.
// Metres, seconds, radians. Bike frame: x forward, y up, z to the rider's right, origin at the rear wheel's contact point.
export type V3 = [number, number, number];
export const G = 9.81;
const rad = (d: number) => d * Math.PI / 180;

// ---------- geometry ----------
export const GEO_RICKSHAW_X = 1.09;                        // pedals ahead of the rear axle
export type Geo = {R: number; w: number; head: V3; headLow: V3; steer: V3; rear: V3; front: V3; bb: V3; crown: V3; seatTop: V3; saddle: V3; bar: V3; trail: number; teeth: [number, number]; crank: number; tyre: number};
export type GeoSpec = {R: number; headAngle: number; seatAngle: number; chainstay: number; drop: number; frontCentre: number; rake: number; fork: number; headTube: number; seatTube: number; stem: number; teeth: [number, number]; crank: number; tyre: number};
export const GEO: Record<'city' | 'roadster', GeoSpec> = {
  // a production steel city bike (700C): head 70, seat 73, chainstay 448, drop 60, front-centre 629 (horizontal), rake 60 mm
  city: {R: 0.336, headAngle: 70, seatAngle: 73, chainstay: 0.448, drop: 0.06, frontCentre: 0.629, rake: 0.06, fork: 0.403, headTube: 0.15, seatTube: 0.44, stem: 0.13, teeth: [38, 18], crank: 0.165, tyre: 0.036},
  // the tall, slack classic roadster with 28 inch wheels (proportions by eye, not from one maker's chart)
  roadster: {R: 0.355, headAngle: 68, seatAngle: 69, chainstay: 0.475, drop: 0.055, frontCentre: 0.66, rake: 0.075, fork: 0.42, headTube: 0.17, seatTube: 0.56, stem: 0.08, teeth: [44, 20], crank: 0.17, tyre: 0.04},
};
export function geometry(s: GeoSpec, saddleHeight: number): Geo {
  const h = rad(s.headAngle), q = rad(s.seatAngle), cx = Math.sqrt(s.chainstay ** 2 - s.drop ** 2), w = cx + s.frontCentre, u: V3 = [-Math.cos(h), Math.sin(h), 0];
  const rear: V3 = [0, s.R, 0], front: V3 = [w, s.R, 0], bb: V3 = [cx, s.R - s.drop, 0], on = (d: number): V3 => [front[0] - s.rake * Math.sin(h) + u[0] * d, front[1] - s.rake * Math.cos(h) + u[1] * d, 0];
  const c = Math.sqrt(s.fork ** 2 - s.rake ** 2), up = (d: number): V3 => [bb[0] - Math.cos(q) * d, bb[1] + Math.sin(q) * d, 0];
  return {R: s.R, w, steer: u, rear, front, bb, crown: on(c), headLow: on(c + 0.015), head: on(c + 0.015 + s.headTube), bar: on(c + 0.015 + s.headTube + s.stem), seatTop: up(s.seatTube), saddle: up(saddleHeight), teeth: s.teeth, crank: s.crank, tyre: s.tyre,
    trail: (s.R * Math.cos(h) - s.rake) / Math.sin(h)};
}

// ---------- balance: the linear Whipple bicycle with its published benchmark matrices, plus a rider ----------
// M q'' + v C1 q' + (g K0 + v^2 K2) q = (0, T), q = (lean, steer), both positive to the right. T is the rider's hand torque
const M = [80.81722, 2.31941332208709, 0.29784188199686], K0 = [-80.95, -2.59951685249872, -0.80329488458618], K2 = [76.59734589573222, 2.65431523794604], C1 = [33.86641391492494, -0.85035641456978, 1.68540397397560];
const det = M[0] * M[2] - M[1] * M[1], LAM = Math.PI / 10, WB = 1.02, TRAIL = 0.08;
// the rider: feedback on lean, steer, their rates, heading and sideways drift (optimal gains per speed, m/s)
const GAIN: [number, number[]][] = [[1, [-588.17, -10.85, -188.17, 1.82, -54.4, -12.25]], [1.5, [-398.66, 0.32, -127.53, 3.42, -60.02, -12.25]], [2, [-308.1, 7.59, -98.45, 4.13, -65.79, -12.25]], [3, [-224.17, 17.59, -71.21, 4.69, -78.11, -12.25]],
  [4, [-186.99, 25.12, -58.8, 4.88, -91.47, -12.25]], [5, [-167.12, 31.62, -51.86, 4.94, -105.7, -12.25]], [6, [-155.16, 37.57, -47.42, 4.95, -120.57, -12.25]], [8, [-142.01, 48.31, -41.92, 4.9, -151.66, -12.25]], [10, [-135.42, 57.61, -38.5, 4.8, -184.01, -12.25]]];
const gains = (v: number) => { const c = Math.max(1, Math.min(10, v)); let i = 0; while (i < GAIN.length - 2 && GAIN[i + 1][0] < c) i++; const [a, A] = GAIN[i], [b, B] = GAIN[i + 1], k = (c - a) / (b - a); return A.map((x, j) => x + (B[j] - x) * k); };
// state: lean, steer, lean rate, steer rate, heading error, sideways error. push: a sideways gust as a lean torque (N m)
export function balanceStep(s: number[], v: number, push: number, dt: number, rider = true): number[] {
  const K = gains(v), f = (q: number[]) => {
    const T = rider ? -q.reduce((a, x, i) => a + K[i] * x, 0) : 0, [p, d, dp, dd, psi] = q;
    const r0 = push - v * C1[0] * dd - (G * K0[0] * p + (G * K0[1] + v * v * K2[0]) * d), r1 = T - v * (C1[1] * dp + C1[2] * dd) - (G * K0[1] * p + (G * K0[2] + v * v * K2[1]) * d);
    return [dp, dd, (M[2] * r0 - M[1] * r1) / det, (M[0] * r1 - M[1] * r0) / det, (v * d + TRAIL * dd) * Math.cos(LAM) / WB, v * psi];
  };
  const add = (a: number[], b: number[], k: number) => a.map((x, i) => x + b[i] * k), k1 = f(s), k2 = f(add(s, k1, dt / 2)), k3 = f(add(s, k2, dt / 2)), k4 = f(add(s, k3, dt));
  return s.map((x, i) => x + dt / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]));
}

// ---------- a ride: where the bike is and what every part does, for every moment ----------
export type Pose = {X: number; Z: number; yaw: number; lean: number; steer: number; wheel: number; front: number; crank: number; v: number; s: number; pitch: number; bump: number; pedalling: boolean; left?: number; right?: number; gait?: number; step?: number; spring?: number};
export type RideSpec = {route: [number, number][]; speed: number | [number, number][]; sec: number; coast?: [number, number][]; rough?: number; gust?: (t: number) => number; start?: number; crank0?: number; track?: number};   // track: three or four wheels this far apart: it cannot lean or wobble
const FPS = 120;
// the road under a wheel: the same bumps for both wheels, so the bike pitches as it really would
const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; };
const vn = (x: number) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return hash(i) * (1 - u) + hash(i + 1) * u; };
const road = (s: number, k: number) => k * (0.6 * vn(s * 1.3) + 0.4 * vn(s * 3.1 + 40));
// leaf springs under the load: 2.4 swings a second, dying away in two or three
export const SPRING = {w: 2 * Math.PI * 2.4, z: 0.16};
// walking: about 0.61 m a step at 1.3 m/s, shorter when slower
export const stepLength = (v: number) => 0.61 * Math.sqrt(Math.max(0.15, v) / 1.3);
export function rideTable(o: RideSpec, geo: Geo): (t: number) => Pose {
  // the route as a smooth curve, measured along its length every 4 cm
  const P = o.route, at = (u: number): [number, number] => { const n = P.length - 1, i = Math.min(n - 1, Math.max(0, Math.floor(u))), f = u - i, a = P[i - 1] ?? [2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1]], b = P[i], c = P[i + 1], d = P[i + 2] ?? [2 * P[n][0] - P[n - 1][0], 2 * P[n][1] - P[n - 1][1]]; return [0, 1].map((k) => 0.5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * f * f + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * f ** 3)) as [number, number]; };
  const L: [number, number][] = [at(0)]; let prev = L[0], left = 0.04; const fine = (P.length - 1) * 6000;
  for (let i = 1; i <= fine; i++) { const q = at(i * (P.length - 1) / fine); let d = Math.hypot(q[0] - prev[0], q[1] - prev[1]); while (d >= left && d > 0) { const k = left / d; prev = [prev[0] + (q[0] - prev[0]) * k, prev[1] + (q[1] - prev[1]) * k]; L.push(prev); d -= left; left = 0.04; } left -= d; prev = q; }
  const n = L.length - 1, spot = (s: number): [number, number] => { const f = s / 0.04; if (f <= 0) { const a = L[0], b = L[1]; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; } if (f >= n) { const a = L[n - 1], b = L[n]; return [b[0] + (b[0] - a[0]) * (f - n), b[1] + (b[1] - a[1]) * (f - n)]; } const i = Math.floor(f), k = f - i; return [L[i][0] + (L[i + 1][0] - L[i][0]) * k, L[i][1] + (L[i + 1][1] - L[i][1]) * k]; };
  const head = (s: number) => { const a = spot(s - 0.5), b = spot(s + 0.5); return Math.atan2(b[1] - a[1], b[0] - a[0]); };
  const speed = (t: number) => { const S = o.speed; if (typeof S === 'number') return S; let i = 0; while (i < S.length - 1 && S[i + 1][0] <= t) i++; if (i === S.length - 1) return S[i][1]; const u = Math.max(0, Math.min(1, (t - S[i][0]) / (S[i + 1][0] - S[i][0]))); return S[i][1] + (S[i + 1][1] - S[i][1]) * u * u * (3 - 2 * u); };
  let lastUp = 0; const ratio = geo.teeth[0] / geo.teeth[1], T: Pose[] = []; let s = o.start ?? 0, crank = o.crank0 ?? 0, cv = 0, st = [0, 0, 0, 0, 0, 0], front = 0, ph = 0, wl = 0, wr = 0, gait = 0, spring = 0, sv = 0, b0 = 0;
  for (let i = 0; i <= Math.ceil((o.sec + 1) * FPS); i++) {
    const t = i / FPS, v = speed(t), acc = (speed(t + 0.05) - speed(t - 0.05)) / 0.1, off = acc < -0.35 || v < 0.3 || (o.coast ?? []).some(([a, b]) => t >= a && t < b);
    let dh = head(s + 0.8) - head(s - 0.8); if (dh > Math.PI) dh -= 2 * Math.PI; if (dh < -Math.PI) dh += 2 * Math.PI;
    const turn = -dh / 1.6;                                                       // curvature, positive to the rider's right
    const target = off ? 0 : v / (geo.R * ratio); cv += (target - cv) * Math.min(1, 7 / FPS); if (!off && Math.abs(cv - target) < 0.05) cv = target;   // the freewheel lets the crank stop while the wheels roll on
    const [x, z] = spot(s), yaw = head(s), lat = st[5], a = road(s, o.rough ?? 0.004), b = road(s + geo.w, o.rough ?? 0.004);
    T.push({X: x + Math.sin(yaw) * lat, Z: z - Math.cos(yaw) * lat, yaw: yaw - st[4], lean: st[0] + Math.atan(v * v * turn / G), steer: st[1] + Math.atan(geo.w * turn), wheel: s / geo.R, front: front / geo.R, crank, v, s, pitch: Math.atan2(b - a, geo.w), bump: a, pedalling: !off});
    if (o.track) { // wheels either side of the axle: each rides its own bumps and, in a bend, covers its own distance; the load sits on springs
      const k = o.rough ?? 0.004, h1 = road(s + 31, k), p = T[T.length - 1], base = (a + h1) / 2; p.lean = Math.atan2(a - h1, o.track) - 0.35 * v * v * turn / G; p.steer = Math.atan(geo.w * turn); p.yaw = yaw; p.X = x; p.Z = z; p.bump = base; p.left = wl; p.right = wr; p.gait = gait; p.step = stepLength(v); p.spring = spring;
      const up = (base - b0) * FPS; b0 = base; const acc2 = -(SPRING.w ** 2) * spring - 2 * SPRING.z * SPRING.w * sv; sv += acc2 / FPS - (i ? up - lastUp : 0); lastUp = up; spring += sv / FPS;
      wl += v / FPS * (1 + turn * o.track / 2) / geo.R; wr += v / FPS * (1 - turn * o.track / 2) / geo.R; gait += v / FPS / (2 * stepLength(v)); }
    // small pushes keep any rider correcting: pedal strokes rock the bike, the air is never still
    ph += 1 / FPS; const push = (off ? 0 : 1.6 * Math.sin(crank)) + 4 * vn(ph * 1.1) + 14 * ((o.gust?.(t) ?? 0.3) - 0.3) * vn(ph * 0.7 + 9);
    if (v > 0.4) for (let k = 0; k < 2; k++) st = balanceStep(st, v, push, 0.5 / FPS); else st = st.map((q) => q * 0.96);
    const ds = v / FPS; s += ds; front += ds * Math.hypot(1, geo.w * turn); crank += cv / FPS;
  }
  return (t) => { const f = Math.max(0, Math.min(T.length - 1.001, t * FPS)), i = Math.floor(f), k = f - i, A = T[i], B = T[i + 1], o2 = {...A}; for (const q of ['X', 'Z', 'yaw', 'lean', 'steer', 'wheel', 'front', 'crank', 'v', 's', 'pitch', 'bump'] as const) o2[q] = A[q] + (B[q] - A[q]) * k; if (o.track) for (const q of ['left', 'right', 'gait', 'step', 'spring'] as const) o2[q] = A[q]! + (B[q]! - A[q]!) * k; return o2; };
}

// ---------- the rider's joints ----------
// two bones from a to c (lengths l1, l2), bending toward `hint`; returns the middle joint
export function twoBone(a: V3, c: V3, l1: number, l2: number, hint: V3): V3 {
  const d: V3 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], D = Math.hypot(...d) || 1e-6, L = Math.min(D, (l1 + l2) * 0.9995), u = d.map((x) => x / D), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
  const dot = hint[0] * u[0] + hint[1] * u[1] + hint[2] * u[2], n = hint.map((q, i) => q - dot * u[i]), N = Math.hypot(...n) || 1; return [0, 1, 2].map((i) => a[i] + u[i] * x + n[i] / N * h) as V3;
}
export type Body = {thigh: number; shank: number; footUp: number; footFwd: number; torso: number; arm: number; fore: number; hipW: number; shW: number; head: number};
export const BODY: Body = {thigh: 0.395, shank: 0.385, footUp: 0.085, footFwd: 0.115, torso: 0.44, arm: 0.27, fore: 0.245, hipW: 0.08, shW: 0.165, head: 0.122};   // about 1.62 m tall
// toe-down angle of the sole at crank angle a, fitted to the measured ankle swing (about 27 degrees)
export const toeAt = (a: number) => rad(20 + 18 * Math.cos(a - rad(280)));
// one leg at crank angle a (0 = this pedal at the top, growing as it turns forward): pedal, ankle, knee. Feet follow the ankle's
// measured swing: heel up most on the upstroke, flattest early in the downstroke
export function leg(geo: Geo, hip: V3, a: number, z: number, B: Body) {
  const pedal: V3 = [geo.bb[0] + Math.sin(a) * geo.crank, geo.bb[1] + Math.cos(a) * geo.crank, z], toe = toeAt(a);
  const ankle: V3 = [pedal[0] - B.footFwd * Math.cos(toe) + B.footUp * Math.sin(toe), pedal[1] + B.footFwd * Math.sin(toe) + B.footUp * Math.cos(toe), z], knee = twoBone(hip, ankle, B.thigh, B.shank, [1, 0.25, 0]);
  return {pedal, ankle, knee, toe};
}
// joint angles in degrees as the cycling studies define them (knee: 0 = straight; hip: 0 = thigh in line with the torso)
export function legAngles(geo: Geo, hip: V3, shoulder: V3, a: number, B: Body) {
  const l = leg(geo, hip, a, hip[2], B), ang = (p: V3, q: V3) => Math.acos(Math.max(-1, Math.min(1, (p[0] * q[0] + p[1] * q[1]) / Math.hypot(p[0], p[1]) / Math.hypot(q[0], q[1])))) * 180 / Math.PI, s = (p: V3, q: V3): V3 => [p[0] - q[0], p[1] - q[1], 0];
  return {knee: ang(s(l.knee, hip), s(l.ankle, l.knee)), hip: 180 - ang(s(shoulder, hip), s(l.knee, hip)), ankle: ang(s(l.knee, l.ankle), [Math.cos(l.toe), -Math.sin(l.toe), 0])};
}

// ---------- walking ----------
// one leg of a walker at stride phase p (0 = this heel lands), speed-free: on the ground for 60% of the stride, and while it is there the
// foot moves back exactly as fast as the body goes forward, so it never slides. step: step length. Feet land around x = 0
export function walkLeg(p: number, step: number, hip: V3, z: number, B: Body) {
  const u = ((p % 1) + 1) % 1, st = 0.6, half = st * step, ease = (a: number, b: number, x: number) => { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
  let x: number, y = 0, toe: number;
  if (u < st) { const q = u / st; x = half - 2 * half * q; toe = rad(-14 * (1 - ease(0, 0.16, q)) + 34 * ease(0.62, 1, q)); }
  else { const q = (u - st) / (1 - st), h = ease(0, 1, q); x = -half + 2 * half * (0.75 * h + 0.25 * q); y = 0.075 * Math.sin(Math.PI * Math.min(1, q * 1.08)) ** 1.3 * (1 - 0.45 * q); toe = rad(34 * (1 - ease(0, 0.5, q)) - 14 * ease(0.55, 1, q)); if (!Number.isFinite(y)) y = 0; }
  const ball: V3 = [x + 0.05, y + (toe < 0 ? B.footFwd * 1.3 * Math.sin(-toe) : 0), z], ankle: V3 = [ball[0] - B.footFwd * Math.cos(toe) + B.footUp * Math.sin(toe), ball[1] + B.footFwd * Math.sin(toe) + B.footUp * Math.cos(toe), z];
  return {ball, ankle, toe, knee: twoBone(hip, ankle, B.thigh, B.shank, [1, 0.1, 0]), down: u < st};
}
export const hipHeight = (p: number, step: number) => 0.862 - 0.14 * step * step + 0.026 * Math.cos(4 * Math.PI * (p - 0.3));   // highest over the standing leg

// ---------- a boat ----------
// small waves as a sum of deep-water waves: the longer, the faster (w^2 = g k). chop: height in metres. wind blows along +X
const WAVES = [[8, 0.3, 0.7], [2.6, 0.2, 0.5], [1.7, -0.5, 0.3], [1.15, 0.8, 0.2]].map(([L, dir, a], i) => { const k = 2 * Math.PI / L; return {kx: k * Math.cos(dir), kz: k * Math.sin(dir), w: Math.sqrt(G * k), a, p: i * 2.1}; });
export const waveAt = (X: number, Z: number, t: number, chop: number) => WAVES.reduce((s, q) => s + q.a * Math.sin(q.kx * X + q.kz * Z - q.w * t + q.p), 0) * chop;
export type BoatSpec = {length: number; beam: number; mass: number; rate: number; chop: number};
export type BoatPose = Pose & {phase: number; stroke: number};
// the stroke: phase 0..1. The pull takes 38% of it. Returns the oar's angle (0 = square to the boat, + toward the bow), blade depth and pull
export const DRIVE = 0.38;
export function stroke(p: number) {
  const u = ((p % 1) + 1) % 1, c = rad(42), e = rad(-34);
  if (u < DRIVE) { const q = u / DRIVE, k = q * q * (3 - 2 * q) * 0.6 + q * 0.4; return {angle: c + (e - c) * k, dip: Math.min(1, Math.min(q, 1 - q) / 0.12), pull: Math.sin(Math.PI * q), drive: true, swing: k}; }
  const q = (u - DRIVE) / (1 - DRIVE), k = q * q * (3 - 2 * q); return {angle: e + (c - e) * k, dip: -Math.sin(Math.PI * q), pull: 0, drive: false, swing: 1 - k};
}
// rowing along a route: every pull pushes, water drag (with the square of speed) slows, so the boat surges; hull rides the waves as a
// damped body with its own rhythm (heave 1.3 s, roll 1.9 s)
export function boatTable(o: {route: [number, number][]; speed: number; sec: number; rowing: boolean; heading: number; start?: number}, S: BoatSpec): (t: number) => BoatPose {
  const N = 60, T: BoatPose[] = [], moored = o.route.length < 2, ref = moored ? null : rideTable({route: o.route, speed: 0.5, sec: Math.max(4, o.sec * 4 * Math.max(0.5, o.speed)), rough: 0, track: 1}, {w: S.length * 0.6, R: 1, teeth: [1, 1]} as unknown as Geo);
  let mean = 0; for (let i = 0; i < 400; i++) { const q = stroke(i / 400); mean += q.pull * Math.cos(q.angle) / 400; } const drag = 26, peak = drag * o.speed ** 2 * 1.06 / mean;   // the pull that keeps this average speed
  let v = moored ? 0 : o.speed, s = o.start ?? 0, h = 0, hv = 0, pi = 0, pv = 0, ro = 0, rv = 0; const wh = 2 * Math.PI / 1.3, wr = 2 * Math.PI / 1.9;
  for (let i = 0; i <= (o.sec + 1) * N; i++) {
    const t = i / N, ph = t * S.rate / 60, q = stroke(ph), g = ref ? ref(s / 0.5) : null, yaw = g ? g.yaw : o.heading + 0.05 * Math.sin(t * 0.45) + 0.02 * Math.sin(t * 1.1 + 1), X = g ? g.X : o.route[0][0] + 0.06 * Math.sin(t * 0.37), Z = g ? g.Z : o.route[0][1] + 0.05 * Math.sin(t * 0.52 + 2);
    T.push({X, Z, yaw, lean: ro, steer: 0, wheel: 0, front: 0, crank: 0, v, s, pitch: pi, bump: h, pedalling: false, phase: ph, stroke: ph});
    // the hull feels the water averaged over its length and beam
    let mh = 0, mp = 0, mr = 0; for (let a = -2; a <= 2; a++) for (const b of [-1, 0, 1]) { const lx = a * S.length * 0.2, lz = b * S.beam * 0.4, w = waveAt(X + lx * Math.cos(yaw) + lz * Math.sin(yaw), Z + lx * Math.sin(yaw) - lz * Math.cos(yaw), t, S.chop); mh += w / 15; mp += w * lx; mr += w * lz; }
    mp /= 15 * (S.length * 0.2) ** 2 * 2; mr /= 15 * (S.beam * 0.4) ** 2 * 2 / 3;
    const row = o.rowing && !moored ? 1 : 0; for (let k = 0; k < 4; k++) { const d = 1 / N / 4; hv += (wh * wh * (mh - h) - 2 * 0.3 * wh * hv) * d; h += hv * d; pv += (wh * wh * (mp + row * rad(0.7) * (q.swing - 0.5) - pi) - 2 * 0.3 * wh * pv) * d; pi += pv * d; rv += (wr * wr * (-mr + row * rad(0.5) * Math.sin(ph * 6.28) - ro) - 2 * 0.12 * wr * rv) * d; ro += rv * d; }
    if (!moored) { v += ((row ? peak * q.pull * Math.cos(q.angle) : drag * o.speed ** 2) - drag * v * v) / S.mass / N; s += v / N; }
  }
  return (t) => { const f = Math.max(0, Math.min(T.length - 1.001, t * N)), i = Math.floor(f), k = f - i, A = T[i], B = T[i + 1], r = {...A}; for (const c of ['X', 'Z', 'yaw', 'lean', 'pitch', 'bump', 'v', 's', 'phase', 'stroke'] as const) r[c] = A[c] + (B[c] - A[c]) * k; return r; };
}
