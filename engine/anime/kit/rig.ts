// The 3D rig every moving thing in the kit is drawn with: a model in metres, seen through the scene's own camera, painted back to
// front as tubes, patches, skins and limbs. cycle.ts, rickshaw.ts, thela.ts and boat.ts are built from it. Guide: references/cycle.md
import {W} from '../hillside/wind';
import {C2, World, Frame, clamp, rgba} from './scene';
import {Geo, Pose, V3, twoBone, BODY} from './cyclePhysics';

export type RGB = [number, number, number];
export const hx = (c: string): RGB => { const n = parseInt(c.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
export const mixc = (a: RGB, b: RGB, k: number): RGB => [0, 1, 2].map((i) => a[i] + (b[i] - a[i]) * k) as RGB;
export const dark = (c: string, k = 0.45) => rgba(mixc(hx(c), [22, 26, 52], k)), lite = (c: string, k = 0.45) => rgba(mixc(hx(c), [255, 250, 228], k));
export const TAU = Math.PI * 2;
export const add = (a: V3, b: V3, k = 1): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], mid = (a: V3, b: V3, k = 0.5): V3 => add(a, add(b, a, -1), k);

export type RiderLook = {shirt?: string; trousers?: string; hair?: string; skin?: string; shoes?: string; scarf?: string | null; bag?: string | null; longHair?: boolean; turban?: string | null};
export const FOCAL = 1700;                                        // the lens, in px: how strong the perspective is
export type P2 = [number, number, number];                        // screen x, y, and px per metre there
export type Item = {d: number; f: (g: C2) => void};
export type Cam = {hor: number; eye: number; dx: number};
// px per metre on a ground row, and between a screen point on the ground and the world (X right, Z away from us)
export const ppm = (y: number, hor: number, eye = 1.5) => Math.max(0.5, (y - hor) / eye);
export const toWorld = (x: number, y: number, c: Cam): [number, number] => { const k = ppm(y, c.hor, c.eye); return [(x - W / 2) / k, FOCAL / k]; };
export const rowOf = (Z: number, hor: number, eye = 1.5) => hor + eye * FOCAL / Z;

export class Rig {
  items: Item[] = []; flat: ((p: V3) => P2) | null = null;
  mirror = false;                                          // draw the reflection in level water instead
  pre: ((p: V3) => V3) | null = null;                      // a part with its own frame (a sprung seat, a person facing the other way)
  // the same drawing, but points are first moved by m
  sub(m: (p: V3) => V3): Rig { const r = new Rig(this.pose, this.geo, this.cam), up = this.pre; r.items = this.items; r.flat = this.flat; r.mirror = this.mirror; r.pre = up ? (p) => up(m(p)) : m; return r; }
  constructor(public pose: Pose, public geo: Geo, public cam: Cam) {}
  // bike frame -> world: bumps and pitch, lean about the line where the tyres touch, heading, place
  world(p0: V3): V3 {
    const p = this.pre ? this.pre(p0) : p0;
    const q = this.pose, cp = Math.cos(q.pitch), sp = Math.sin(q.pitch), x = p[0] * cp - p[1] * sp, y0 = p[0] * sp + p[1] * cp + q.bump, cl = Math.cos(q.lean), sl = Math.sin(q.lean), y = y0 * cl - p[2] * sl, z = p[2] * cl + y0 * sl, c = Math.cos(q.yaw), s = Math.sin(q.yaw);
    return [q.X + x * c + z * s, y, q.Z + x * s - z * c];
  }
  see(w: V3): P2 { const k = FOCAL / Math.max(0.6, w[2]); return [W / 2 + w[0] * k + this.cam.dx, this.cam.hor + (this.cam.eye - (this.mirror ? -w[1] : w[1])) * k, k]; }
  p(p: V3): P2 { return this.flat ? this.flat(p) : this.see(this.world(p)); }
  depth(p: V3) { return this.world(p)[2]; }
  // steered parts: turn about the (tilted) steering axis
  st(p: V3): V3 {
    const a = this.geo.steer, o = this.geo.head, v = add(p, o, -1), th = -this.pose.steer, c = Math.cos(th), s = Math.sin(th), d = (v[0] * a[0] + v[1] * a[1]) * (1 - c);
    return add(o, [v[0] * c + a[1] * v[2] * s + a[0] * d, v[1] * c - a[0] * v[2] * s + a[1] * d, v[2] * c + (a[0] * v[1] - a[1] * v[0]) * s]);
  }
  put(d: number, f: (g: C2) => void) { this.items.push({d, f}); }
  // a painted tube: shaded below, its colour, a thin light along the top
  tube(a: V3, b: V3, r: number, col: string, bias = 0) {
    const A = this.p(a), B = this.p(b);
    this.put(this.depth(mid(a, b)) + bias, (g) => { const w = Math.max(0.7, r * (A[2] + B[2])), L = (dx: number, dy: number, lw: number, c: string) => { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); g.moveTo(A[0] + dx, A[1] + dy); g.lineTo(B[0] + dx, B[1] + dy); g.stroke(); };
      L(0, 0, w, this.flat ? '#000' : dark(col)); if (w > 1.6 && !this.flat) { L(-w * 0.1, -w * 0.14, w * 0.66, col); L(-w * 0.16, -w * 0.24, w * 0.2, lite(col)); } });
  }
  path(ps: V3[], r: number, col: string, bias = 0, closed = false) {
    const Q = ps.map((q) => this.p(q)), k = Q.reduce((s, q) => s + q[2], 0) / Q.length;
    this.put(this.depth(ps[ps.length >> 1]) + bias, (g) => { const w = Math.max(0.6, 2 * r * k), L = (dy: number, lw: number, c: string) => { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); Q.forEach((q) => g.lineTo(q[0] + dy * 0.6, q[1] + dy)); if (closed) g.closePath(); g.stroke(); }; L(0, w, this.flat ? '#000' : dark(col)); if (w > 1.6 && !this.flat) { L(-w * 0.14, w * 0.64, col); L(-w * 0.24, w * 0.2, lite(col)); } });
  }
  poly(ps: V3[], col: string, d: number, round = 0) { const Q = ps.map((q) => this.p(q)), k = Q[0][2]; this.put(d, (g) => { g.fillStyle = this.flat ? '#000' : col; g.beginPath(); Q.forEach((q) => g.lineTo(q[0], q[1])); g.closePath(); g.fill(); if (round) { g.strokeStyle = g.fillStyle; g.lineWidth = round * k; g.stroke(); } }); }
  ball(c: V3, r: number, col: string, bias = 0) { const C = this.p(c); this.put(this.depth(c) + bias, (g) => { g.fillStyle = this.flat ? '#000' : col; g.beginPath(); g.arc(C[0], C[1], Math.max(0.5, r * C[2]), 0, TAU); g.fill(); }); }
  // a soft limb: two rounds joined, thicker at one end, shaded on the side away from the light
  limb(a: V3, b: V3, ra: number, rb: number, col: string, bias = 0, sun = 1) {
    const A = this.p(a), B = this.p(b);
    this.put(this.depth(mid(a, b)) + bias, (g) => {
      const cap = (ox: number, oy: number, s: number, c: string) => { const r0 = ra * A[2] * s, r1 = rb * B[2] * s, an = Math.atan2(B[1] - A[1], B[0] - A[0]); g.fillStyle = c; g.beginPath(); g.arc(A[0] + ox, A[1] + oy, r0, an + Math.PI / 2, an + Math.PI * 1.5); g.arc(B[0] + ox, B[1] + oy, r1, an - Math.PI / 2, an + Math.PI / 2); g.closePath(); g.fill(); };
      cap(0, 0, 1, this.flat ? '#000' : dark(col, 0.38)); if (!this.flat) { const o = ra * A[2] * 0.16; cap(-o * sun, -o * 0.9, 0.82, col); } });
  }
  // a curved skin from a grid of points (hulls, hoods, awnings): each patch lit by the way it faces, in soft steps. `col` gets the
  // row, the column and whether we see the outside (flip if inside and outside come out swapped); null leaves a gap
  mesh(P: V3[][], col: (i: number, j: number, out: boolean) => string | null, sun = 1, o: {bias?: number; floor?: number; seam?: number; flip?: boolean} = {}) {
    const Wd = P.map((r) => r.map((p) => { const w = this.world(p); return o.floor !== undefined && w[1] < o.floor ? [w[0], o.floor, w[2]] as V3 : w; })), Q = Wd.map((r, i) => r.map((w, j) => this.flat ? this.flat(P[i][j]) : this.see(w)));
    for (let i = 0; i < P.length - 1; i++) for (let j = 0; j < P[0].length - 1; j++) {
      const a = Wd[i][j], b = Wd[i + 1][j], c = Wd[i + 1][j + 1], d = Wd[i][j + 1], u = add(c, a, -1), v = add(d, b, -1), n: V3 = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], N = Math.hypot(...n); if (N < 1e-7) continue;
      const m: V3 = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2 - this.cam.eye, (a[2] + c[2]) / 2], out = n[0] * m[0] + n[1] * m[1] + n[2] * m[2] < 0, sg = out ? 1 : -1, l = (sg * (-0.45 * sun * n[0] + 0.78 * n[1] - 0.44 * n[2])) / N, base = col(i, j, o.flip ? !out : out); if (!base) continue;
      const st = clamp(Math.round((l * 0.5 + 0.5) * 6) / 6, 0, 1), fill = this.flat ? '#000' : st > 0.62 ? lite(base, (st - 0.62) * 0.5) : dark(base, (0.62 - st) * 0.85), K = [Q[i][j], Q[i + 1][j], Q[i + 1][j + 1], Q[i][j + 1]];
      this.put((a[2] + b[2] + c[2] + d[2]) / 4 + (o.bias ?? 0), (g) => { g.fillStyle = fill; g.beginPath(); K.forEach((p) => g.lineTo(p[0], p[1])); g.closePath(); g.fill(); g.strokeStyle = fill; g.lineWidth = o.seam ?? 0.9; g.stroke(); });
    }
  }
  // a box with lit and shaded faces, corners given by two opposite points
  box(a: V3, b: V3, col: string, sun = 1, bias = 0) { const p = (x: number, y: number, z: number): V3 => [x ? b[0] : a[0], y ? b[1] : a[1], z ? b[2] : a[2]]; for (const f of [[[0,0,1],[1,0,1],[1,1,1],[0,1,1]], [[1,0,0],[0,0,0],[0,1,0],[1,1,0]], [[1,0,1],[1,0,0],[1,1,0],[1,1,1]], [[0,0,0],[0,0,1],[0,1,1],[0,1,0]], [[0,1,1],[1,1,1],[1,1,0],[0,1,0]], [[0,0,0],[1,0,0],[1,0,1],[0,0,1]]]) { const [A, B, C, D] = f.map(([x, y, z]) => p(x, y, z)); this.mesh([[A, D], [B, C]], (_i, _j, out) => out ? col : null, sun, {bias}); } }
  draw(g: C2) { g.lineCap = 'round'; g.lineJoin = 'round'; this.items.sort((a, b) => b.d - a.d); for (const i of this.items) i.f(g); }
}
export const ring = (c: V3, r: number, z: number, n = 48, a0 = 0, a1 = TAU): V3[] => Array.from({length: n + 1}, (_, i) => { const a = a0 + (a1 - a0) * i / n; return [c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r, z]; });

export function wheel(R: Rig, c: V3, spin: number, turn: (p: V3) => V3, dSpin: number, dynamo: boolean) {
  const r = R.geo.R, t = R.geo.tyre, d = R.depth(turn(c)), big = R.p(turn(c))[2] * r, q = (rr: number, z = 0) => ring(c, rr, z).map((p) => R.p(turn(p)));
  const T = q(r - t / 2), rim = q(r - t - 0.008), k = R.p(turn(c))[2];
  R.put(d, (g) => {
    const line = (Q: P2[], w: number, col: string, a = 1) => { g.globalAlpha = a; g.strokeStyle = col; g.lineWidth = Math.max(0.5, w * k); g.beginPath(); Q.forEach((p) => g.lineTo(p[0], p[1])); g.closePath(); g.stroke(); g.globalAlpha = 1; };
    if (!R.flat && big > 12) {
      // 36 spokes, crossed from two hub flanges; spread over the shutter time, so a fast wheel shows a shimmer, not a strobe
      const n = 36, sub = clamp(Math.ceil(Math.abs(dSpin) / 0.05), 1, 7);
      for (let s = 0; s < sub; s++) { const a0 = -(spin - dSpin * s / sub); g.strokeStyle = s % 2 ? `rgba(236,240,244,${0.9 / Math.pow(sub, 0.6)})` : `rgba(120,130,142,${0.9 / Math.pow(sub, 0.6)})`; g.lineWidth = Math.max(0.5, 0.0036 * k); g.beginPath();
        for (let i = 0; i < n; i++) { const a = a0 + i * TAU / n, side = i % 2 ? 1 : -1, h = a + (i % 4 < 2 ? 1.15 : -1.15), A = R.p(turn([c[0] + Math.cos(h) * 0.028, c[1] + Math.sin(h) * 0.028, side * 0.032])), B = R.p(turn([c[0] + Math.cos(a) * (r - t - 0.012), c[1] + Math.sin(a) * (r - t - 0.012), 0])); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); } g.stroke(); }
      // the valve and an orange reflector: the eye reads the turning from these
      const v = -spin + 0.4, A = R.p(turn([c[0] + Math.cos(v) * (r - 0.075), c[1] + Math.sin(v) * (r - 0.075), 0])), B = R.p(turn([c[0] + Math.cos(v) * (r - 0.15), c[1] + Math.sin(v) * (r - 0.15), 0])); g.strokeStyle = `rgba(242,140,44,${sub > 3 ? 0.6 : 0.95})`; g.lineWidth = Math.max(0.8, 0.02 * k); g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.stroke();
    }
    line(T, t, R.flat ? '#000' : '#26262e'); if (R.flat) return;
    line(q0(T), t * 0.3, '#5a5860', 0.8); line(rim, 0.02, '#8f979f'); line(q0(rim), 0.007, '#f2f4f2', 0.9);
  });
  const q0 = (Q: P2[]) => Q.map((p) => [p[0] - 0.0025 * k, p[1] - 0.004 * k, p[2]] as P2);
  const A = turn([c[0], c[1], -0.05]), B = turn([c[0], c[1], 0.05]); R.tube(A, B, dynamo ? 0.03 : 0.018, '#b9bfc6');
}
// a mudguard: a curved strip over the tyre with a small lip on each side
export function guard(R: Rig, c: V3, a0: number, a1: number, turn: (p: V3) => V3, col: string) {
  const r = R.geo.R + 0.02, n = 26, d = R.depth(turn(add(c, [0, r, 0]))), arc = (rr: number, z: number) => ring(c, rr, z, n, a0, a1).map(turn), near = R.depth(turn(add(c, [0, r, 0.1]))) < R.depth(turn(add(c, [0, r, -0.1]))) ? 1 : -1;
  R.poly([...arc(r, 0.028), ...arc(r, -0.028).reverse()], dark(col, 0.15), d - 0.005); R.poly([...arc(r + 0.003, 0.028 * near), ...arc(r - 0.02, 0.028 * near).reverse()], col, d - 0.06); R.path(arc(r + 0.002, 0.026 * near), 0.0025, '#f4f2ea', -0.07);
  for (const a of [a0 + 0.35 * (a1 - a0), a1 - 0.12 * (a1 - a0)]) for (const z of [0.032, -0.032]) R.tube(turn([c[0], c[1], z * 1.5]), turn([c[0] + Math.cos(a) * (r - 0.01), c[1] + Math.sin(a) * (r - 0.01), z]), 0.0025, '#aeb4ba');
}

// ---------- a simple person ----------
// the joints come from outside (pedalling, walking, rowing, sitting); this only paints. Own frame: x where the person faces, y up, z right
export type Joints = {hip: V3; ln: number; rock?: number; legs: {knee: V3; ankle: V3; ball: V3; toe: number}[]; hands: V3[]; look?: number; v: number; kurta?: number; elbow?: V3};
export const shoulderOf = (hip: V3, ln: number, rock = 0): V3 => [hip[0] + Math.sin(ln) * BODY.torso, hip[1] + Math.cos(ln) * BODY.torso, hip[2] - rock * 1.6];
export function figure(R: Rig, L: RiderLook, J: Joints, f: Frame, sun: number) {
  const B = BODY, skin = L.skin ?? '#d9a077', shirt = L.shirt ?? '#f2efe6', tr = L.trousers ?? '#2f3f63', hair = L.hair ?? '#2a2024', shoe = L.shoes ?? '#e9e6de', hip = J.hip, ln = J.ln, rock = J.rock ?? 0, sh = shoulderOf(hip, ln, rock);
  const gust = f.wind(W / 2), t = f.t, body = R.depth(mid(hip, sh));
  [1, -1].forEach((sd, n) => {
    const H: V3 = [hip[0], hip[1], hip[2] + sd * B.hipW], l = J.legs[n], b = sd * -0.02, toe: V3 = [l.ball[0] + 0.05 * Math.cos(l.toe), l.ball[1] + 0.03 - 0.05 * Math.sin(l.toe), l.ball[2]], heel: V3 = [l.ankle[0] - 0.035, l.ankle[1] - B.footUp * 0.62, l.ankle[2]], cuff = mid(l.knee, l.ankle, 0.86);
    R.limb(heel, toe, 0.034, 0.03, shoe, -0.004, sun); R.limb(cuff, l.ankle, 0.034, 0.032, skin, 0.002, sun); R.limb(l.knee, cuff, 0.058, 0.046, tr, 0, sun); R.limb(H, l.knee, 0.083, 0.06, tr, b * 0.2, sun);
    const A: V3 = [sh[0], sh[1] - 0.035, sh[2] + sd * B.shW], g = J.hands[n], eh = J.elbow ?? [-0.25, -1, 0.55], e = twoBone(A, g, B.arm, B.fore, [eh[0], eh[1], eh[2] * sd]); R.limb(e, g, 0.034, 0.026, skin, 0, sun); R.ball(g, 0.034, skin, -0.006); R.limb(A, mid(A, e, 0.82), 0.056, 0.05, shirt, -0.004, sun); R.limb(mid(A, e, 0.8), e, 0.036, 0.035, skin, 0, sun);
  });
  // torso: hips, waist, chest, shoulders as a closed shape seen from any side; the shirt's back fills with air
  const air = 0.012 + 0.016 * clamp(J.v / 6) + 0.01 * gust, ax: V3 = [Math.sin(ln), Math.cos(ln), 0], nb: V3 = [-Math.cos(ln), Math.sin(ln), 0], at = (u: number, w: number, b: number): V3 => add(add(add(hip, ax, u * B.torso), nb, b), [0, 0, w - rock * u]);
  R.limb(at(-0.02, 0, 0), at(0.15, 0, 0), 0.112, 0.112, tr, 0.07, sun);
  const rows: [number, number, number, number][] = [...(J.kurta ? [[-J.kurta / B.torso, 0.175, 0.14 + air * 1.5 + 0.012 * Math.sin(t * 7), 0.15], [-J.kurta * 0.5 / B.torso, 0.155, 0.13 + air, 0.125]] as [number, number, number, number][] : []), [0.0, 0.135, 0.12 + air, 0.105], [0.25, 0.125, 0.115 + air * 1.6 + 0.008 * Math.sin(t * 9), 0.095], [0.55, 0.14, 0.125 + air, 0.1], [0.85, 0.165, 0.105, 0.085], [1.0, 0.12, 0.06, 0.05]];
  const sil = (k: number) => { const pts: P2[] = []; for (const [u, hw, bk, fr] of rows) for (let i = 0; i < 12; i++) { const a = i * TAU / 12, b = Math.cos(a); pts.push(R.p(at(u, Math.sin(a) * hw * k, b > 0 ? b * bk * k : b * fr * k))); } return hull(pts); }, full = sil(1), inner = sil(0.93), off = 0.014 * R.p(sh)[2];
  R.put(body - 0.001, (g) => { const sp = (Q: P2[], c: string, dx = 0, dy = 0) => { g.fillStyle = c; g.beginPath(); Q.forEach((p) => g.lineTo(p[0] + dx, p[1] + dy)); g.closePath(); g.fill(); }; g.lineJoin = 'round'; sp(full, R.flat ? '#000' : dark(shirt, 0.3)); if (!R.flat) sp(inner, shirt, -off * sun, -off * 0.6); });
  if (L.bag) { const c = at(0.62, 0, 0.15 + air * 0.5); R.limb(add(c, ax, -0.1), add(c, ax, 0.12), 0.105, 0.09, L.bag, 0.02 * (R.depth(at(0.6, 0, 0.3)) < body ? -1 : 1), sun); for (const s of [1, -1]) R.path([at(0.95, s * 0.1, 0.07), at(1.0, s * 0.1, -0.01), at(0.8, s * 0.11, -0.085), at(0.55, s * 0.12, -0.03)], 0.011, L.bag, -0.03); }
  // head: looks where the road goes
  const look = clamp(J.look ?? 0, -0.6, 0.6), F: V3 = [Math.cos(look), 0.02, Math.sin(look)], Rt: V3 = [-Math.sin(look), 0, Math.cos(look)], neck: V3 = at(1.0, 0, 0), hc = add(neck, [0.055, 0.165, 0]), hp = (x: number, y: number, z: number): V3 => add(add(add(hc, F, x), [0, 1, 0], y), Rt, z), hr = B.head;
  R.limb(neck, add(hc, [-0.01, -0.06, 0]), 0.042, 0.04, skin, 0.004, sun);
  const toUs = R.depth(hp(1, 0, 0)) < R.depth(hc) ? 1 : -1, fd = R.depth(hc), face = R.p(hp(0.012, -0.012, 0)), kh = face[2], nose = R.p(hp(hr * 0.98, -0.03, 0)), chin = R.p(hp(0.044, -0.092, 0));
  // painter's order: hair behind, the face, then the hair on our side of the head
  const jaw = (g: C2, gr: number, dx: number, c: string) => { const r0 = (hr * 0.93 + gr) * kh, r1 = (0.052 + gr) * kh, L0 = Math.hypot(chin[0] - face[0], chin[1] - face[1]) || 1, an = Math.atan2(chin[1] - face[1], chin[0] - face[0]), t0 = Math.acos(clamp((r0 - r1) / L0, -1, 1)); g.fillStyle = c; g.beginPath(); g.arc(face[0] + dx, face[1], r0, an + t0, an - t0 + TAU); g.arc(chin[0] + dx, chin[1], r1, an - t0, an + t0); g.closePath(); g.fill(); };
  R.put(fd - 0.02, (g) => {
    jaw(g, 0, 0, R.flat ? '#000' : dark(skin, 0.2)); if (!R.flat) jaw(g, -0.009, -0.004 * kh * sun, skin); g.fillStyle = R.flat ? '#000' : skin; g.beginPath(); g.ellipse(nose[0], nose[1], 0.015 * kh, 0.011 * kh, 0, 0, TAU); g.fill(); if (R.flat) return;
    if (toUs > 0 && kh > 60) { const a = R.p(hp(hr * 0.86, -0.072, 0.014)), b = R.p(hp(hr * 0.86, -0.072, -0.014)); g.strokeStyle = dark(skin, 0.5); g.lineWidth = 0.005 * kh; g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.006 * kh, b[0], b[1]); g.stroke(); }
    if (kh > 40) for (const s of [1, -1]) { const e = hp(hr * 0.83, -0.005, s * 0.042), n = R.depth(e) - fd; if (n > 0.02) continue; const E = R.p(e), w = clamp(-n / hr + 0.25, 0.3, 1); g.fillStyle = '#2b2026'; g.beginPath(); g.ellipse(E[0], E[1], 0.0125 * w * kh, 0.021 * kh, 0, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(E[0] - 0.003 * kh, E[1] - 0.008 * kh, 0.0045 * kh, 0, TAU); g.fill(); g.strokeStyle = hair; g.lineWidth = 0.007 * kh; g.beginPath(); g.moveTo(E[0] - 0.018 * w * kh, E[1] - 0.036 * kh); g.lineTo(E[0] + 0.018 * w * kh, E[1] - 0.038 * kh); g.stroke(); }
  });
  // hair: a cap over the top and back of the head, and locks that trail in the ride's own wind
  const ahead = fd - R.depth(hp(1, 0, 0)), flow = clamp(J.v / 5, 0, 1.2) + gust * 0.4, cap: P2[] = [], behind: P2[] = []; for (let i = 0; i <= 14; i++) for (let j = 0; j < 24; j++) { const th = i / 14 * Math.PI, ph2 = j / 24 * TAU, x = Math.sin(th) * Math.cos(ph2), y = Math.cos(th), z = Math.sin(th) * Math.sin(ph2); if (y < 0.42 * x + (x > 0.1 ? 0.34 : -0.62 - 0.4 * x)) continue; const P = hp(x * hr * 1.07 - 0.008, y * hr * 1.1 + 0.004, z * hr * 1.06), Q = R.p(P); behind.push(Q); if (R.depth(P) < fd + 0.012 && !(ahead > 0.6 && y < 0.3 + 0.12 * Math.abs(z))) cap.push(Q); }
  { const hb = hull(behind); R.put(fd + 0.05, (g) => { g.fillStyle = R.flat ? '#000' : dark(hair, 0.3); g.beginPath(); hb.forEach((p) => g.lineTo(p[0], p[1])); g.closePath(); g.fill(); }); }
  const strands = (n: number, len: number, root: (i: number) => V3): void => { for (let i = 0; i < n; i++) { const a = root(i), pts: V3[] = [a]; let an = -0.35 - 0.15 * i / n; for (let k = 1; k <= 6; k++) { const u = k / 6; an += (1 - clamp(flow)) * -0.22 + 0.1 * flow * Math.sin(t * 8 - u * 4 + i * 1.3); const p = pts[k - 1]; pts.push([p[0] + (-Math.cos(an) * F[0]) * len / 6, p[1] + Math.sin(an) * len / 6 * (1.15 - 0.5 * clamp(flow)), p[2] - Math.cos(an) * F[2] * len / 6 + 0.003 * Math.sin(t * 5 + i)]); } const Q = pts.map((p) => R.p(p)); R.put(fd + (toUs < 0 ? -0.06 : 0.06), (g) => { g.fillStyle = R.flat ? '#000' : i % 2 ? hair : lite(hair, 0.08); g.beginPath(); const w = (k: number) => 0.026 * kh * (1 - k / 6.2); Q.forEach((p, k) => g.lineTo(p[0], p[1] - w(k))); for (let k = 6; k >= 0; k--) g.lineTo(Q[k][0], Q[k][1] + w(k)); g.closePath(); g.fill(); }); } };
  strands(L.longHair ? 7 : 4, L.longHair ? 0.34 : 0.085, (i) => hp(-hr * 0.82, 0.05 - 0.03 * i * (L.longHair ? 0.6 : 1), (i % 2 ? 1 : -1) * 0.035));
  const hl = hull(cap); R.put(fd - (toUs > 0 ? 0.03 : 0.05), (g) => { g.fillStyle = R.flat ? '#000' : hair; g.beginPath(); hl.forEach((p) => g.lineTo(p[0], p[1])); g.closePath(); g.fill(); if (R.flat) return; const T = R.p(hp(-0.02, hr * 0.72, 0)); g.strokeStyle = lite(hair, 0.28); g.lineWidth = 0.012 * kh; g.beginPath(); g.ellipse(T[0] - 0.02 * kh * sun, T[1], 0.06 * kh, 0.026 * kh, 0, Math.PI * 1.1, Math.PI * 1.75); g.stroke(); });
  if (Math.abs(R.depth(hp(0, 0, 0.1)) - fd) > 0.03) { const s = R.depth(hp(0, 0, 1)) < fd ? 1 : -1, E = R.p(hp(-0.012, -0.022, s * hr * 0.95)); R.put(fd - 0.09, (g) => { g.fillStyle = R.flat ? '#000' : skin; g.beginPath(); g.ellipse(E[0], E[1], 0.017 * kh, 0.027 * kh, 0, 0, TAU); g.fill(); }); }
  if (L.scarf) { const sc = L.scarf; R.path(ring([0, 0, 0], 0.062, 0, 10).map((p) => add(add(neck, [0.02, 0.045, 0]), [p[0], p[0] * -0.25, p[1]])), 0.026, sc, -0.012); const tail: V3[] = [add(neck, [-0.05, 0.05, 0.02])]; for (let k = 1; k <= 10; k++) { const u = k / 10, p = tail[k - 1], an = (1 - clamp(flow)) * 1.1 + 0.45 * Math.sin(t * 9 - u * 6) * u; tail.push([p[0] - 0.048 * Math.cos(an), p[1] - 0.048 * Math.sin(an), p[2] + 0.01 * Math.sin(t * 6 - u * 5)]); } R.path(tail, 0.024, sc, 0.01); }
  if (L.turban) { const T = L.turban, c = hp(-0.016, hr * 0.74, 0), up = (k: number, y: number) => ring([0, 0, 0], k, 0, 16).map((p) => hp(p[0] - 0.012, hr * y, p[1])); R.ball(c, hr * 0.8, dark(T, 0.12), -0.07); [[1.08, 0.46], [1.14, 0.64], [1.06, 0.84], [0.84, 1.06]].forEach(([k, y], i) => R.path(up(hr * k, y + 0.05 * Math.sin(i * 2)), 0.02, T, -0.075 - 0.004 * i, true)); }
}
export function hull(P: P2[]): P2[] { const S = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]), cr = (o: P2, a: P2, b: P2) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), h = (Q: P2[]) => { const r: P2[] = []; for (const p of Q) { while (r.length > 1 && cr(r[r.length - 2], r[r.length - 1], p) <= 0) r.pop(); r.push(p); } r.pop(); return r; }; return [...h(S), ...h(S.reverse())]; }

export const screenY = (Z: number, c: Cam) => rowOf(Z, c.hor, c.eye);
// a travelling camera really moves past the thing: shift it in the world, not its finished picture, or it would be seen askew
export const seen = (q: Pose, c: Cam, f: Frame, S: World): Pose => { const row = screenY(q.Z, c); return {...q, X: q.X - f.pan * S.par(row) * f.p / ppm(row, c.hor, c.eye)}; };
