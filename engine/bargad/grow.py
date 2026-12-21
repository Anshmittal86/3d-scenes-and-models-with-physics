"""Grow a banyan from numbers. Everything here is plain numpy: no Blender, no pictures.
Units are metres, z is up. A 'tube set' is (P[B,n,3], R[B,n]): B branches with n points each."""
import numpy as np
TAU = 2 * np.pi
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def waves(rng, B, n, amp, f0=.6, k=3):
    """B smooth random curves over 0..1 that start at 0: the crookedness of wood."""
    s = np.linspace(0, 1, n)[None]; y = np.zeros((B, n))
    for i in range(k):
        f = f0 * (1.9 ** i) * rng.uniform(.7, 1.4, (B, 1)); y += np.sin(TAU * (f * s + rng.random((B, 1)))) / (1.5 ** i)
    return (y - y[:, :1]) * np.broadcast_to(np.asarray(amp, float).reshape(-1, 1) if np.ndim(amp) else amp, (B, 1))

def grow(rng, P0, az, e0, e1, L, r0, r1, wa=.5, we=.35, n=14, f0=.6, taper=.8):
    """Branches steered by two angles: azimuth wanders, elevation goes from e0 to e1 and wanders."""
    B = len(P0); s = np.linspace(0, 1, n)[None]; c = lambda a: np.broadcast_to(np.asarray(a, float), (B,))[:, None]
    A = c(az) + waves(rng, B, n, wa, f0); Ee = c(e0) + (c(e1) - c(e0)) * s ** .8 + waves(rng, B, n, we, f0)
    Ee = np.clip(Ee, -1.1, 1.45)
    D = np.stack([np.cos(A) * np.cos(Ee), np.sin(A) * np.cos(Ee), np.sin(Ee)], -1)
    step = (c(L) / (n - 1))[..., None]
    P = P0[:, None] + np.concatenate([np.zeros((B, 1, 3)), np.cumsum(D[:, :-1] * step, 1)], 1)
    R = c(r0) + (c(r1) - c(r0)) * s ** taper
    return P, R, A, Ee

def at(T, b, t):
    """Point, radius, azimuth, elevation on branch b at t (0..1)."""
    P, R, A, Ee = T; x = t * (P.shape[1] - 1); i = np.minimum(x.astype(int), P.shape[1] - 2); f = x - i
    L = lambda Q: Q[b, i] * ((1 - f)[:, None] if Q.ndim == 3 else 1 - f) + Q[b, i + 1] * (f[:, None] if Q.ndim == 3 else f)
    return L(P), L(R), L(A), L(Ee)

def children(rng, T, per, t0=.15, tip=True):
    """Where the next generation sits: evenly spread along each parent, alternating sides, plus one at the tip."""
    B = len(T[0]); b, t, side = [], [], []
    for j in range(B):
        k = max(1, int(round(per[j] if np.ndim(per) else per))); u = (np.arange(k) + rng.uniform(.1, .9, k)) / k; u = t0 + (1 - t0) * u
        if tip: u[-1] = 1
        b += [j] * k; t += list(u); side += list(np.where((np.arange(k) + rng.integers(2)) % 2, 1, -1))
    return np.array(b), np.array(t), np.array(side, float)

def crown(rng, limbs, dens=1., up=.55, droop=0., leafy=1., detail=1., l1=.42, zmin=1.6, top=None):
    """limbs: list of dicts (p, az, e0, e1, L, r). Returns wood tube sets and sprig places (pos, dir, scale)."""
    g = lambda k: np.array([l[k] for l in limbs], float)
    T0 = grow(rng, g('p'), g('az'), g('e0'), g('e1'), g('L'), g('r'), g('r') * .34, wa=np.array([l.get('wa', .42) for l in limbs]), we=np.array([l.get('we', .22) for l in limbs]), n=40, f0=.75)
    out = [T0]; L0 = g('L')
    crown.links = []; b, t, s = children(rng, T0, L0 * .85 * dens, .2); crown.links.append((b, t)); p, r, a, e = at(T0, b, t); m = t > .999
    L = L0[b] * l1 * (1.15 - .62 * t) * rng.uniform(.75, 1.25, len(b)); hi = rng.random(len(b))
    T1 = grow(rng, p, a + np.where(m, 0, s * rng.uniform(.6, 1.25, len(b))), np.where(m, e, np.where(hi > .28, rng.uniform(.25, 1.0, len(b)), rng.uniform(-.35, .1, len(b)))), up * rng.uniform(.2, 1, len(b)) - droop, L, np.where(m, r, np.minimum(r * .62, .022 * L + .01)), .016, wa=.75, we=.4, n=20); out.append(T1)
    b, t, s = children(rng, T1, 2 + L * 1.5 * dens, .18); crown.links.append((b, t)); p, r, a, e = at(T1, b, t); m = t > .999; L2 = np.clip(L[b] * .42 * (1.2 - .6 * t), .7, 2.6) * rng.uniform(.7, 1.3, len(b))
    T2 = grow(rng, p, a + np.where(m, 0, s * rng.uniform(.5, 1.3, len(b))), e * .5 + rng.uniform(-.25, .95, len(b)), up * rng.uniform(0, 1.2, len(b)) - droop, L2, np.minimum(r * .7, .012 * L2 + .006), .007, wa=.8, we=.5, n=11); out.append(T2)
    b, t, s = children(rng, T2, 2 + L2 * 2.6 * dens * detail, .2); crown.links.append((b, t)); p, r, a, e = at(T2, b, t); m = t > .999; L3 = np.clip(L2[b] * .42, .32, .95) * rng.uniform(.7, 1.3, len(b))
    T3 = grow(rng, p, a + np.where(m, 0, s * rng.uniform(.5, 1.4, len(b))), e * .4 + rng.uniform(-.3, 1.0, len(b)), up * rng.uniform(0, 1.2, len(b)) - droop * 1.3, L3, np.minimum(r * .8, .007), .004, wa=.7, we=.5, n=6); out.append(T3)
    b, t, s = children(rng, T3, 2.6 * leafy + L3 * 2.2 * leafy, .3); p, r, a, e = at(T3, b, t)
    az = a + np.where(t > .999, 0, s * rng.uniform(.5, 1.5, len(b))); el = e * .5 + rng.uniform(-.35, .8, len(b))
    D = np.stack([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)], -1); S = rng.uniform(.75, 1.2, len(b))
    k = p[:, 2] > zmin
    if top is not None:                                              # press the whole crown under a soft dome, so no branch spikes out of it
        for X in out[0:1] + out[1:]: X[0][..., 2] = under(X[0], top)
        p[:, 2] = under(p, top)
    crown.links.append((b[k], t[k]))                                # who grows on whom (parent branch, place on it): the wind needs it
    return out, (p[k], D[k], S[k])

def under(P, top, soft=.9): d = top(P[..., 0], P[..., 1]) - P[..., 2]; return top(P[..., 0], P[..., 1]) - soft * np.logaddexp(0, d / soft)

# ---- roots --------------------------------------------------------------------------------------------------------
def resample(Q, n):
    """Even out the points along each path (keeps bends smooth where a root turns from the trunk to the ground)."""
    d = np.concatenate([np.zeros((len(Q), 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=-1), 1)], 1); out = np.empty((len(Q), n, 3)); fr = np.empty((len(Q), n))
    for i in range(len(Q)):
        u = np.linspace(0, d[i, -1], n); fr[i] = np.interp(u, d[i], np.linspace(0, 1, Q.shape[1]))
        for c in range(3): out[i, :, c] = np.interp(u, d[i], Q[i, :, c])
    return out, fr

def cords(rng, surf, c, th, z1, r, ground, run=(1, 4), wander=.5, n=44, sink=.45, f0=.7, zt=None, rgrow=.35, merge=0., part=None):
    """Roots that climb down a surface surf(theta, z) -> radius around centre c, then run out along the ground."""
    B = len(th); s = np.linspace(0, 1, n)[None]; z1 = np.broadcast_to(z1, (B,))[:, None]; r = np.asarray(r)[:, None]
    z0 = 0.; z = z1 + (z0 - z1) * s; T = th[:, None] + waves(rng, B, n, wander * .7, f0, 2)
    if part: d = T - part[0]; d = (d + np.pi) % TAU - np.pi; k = np.clip((part[2] - z) / 1.2, 0, 1); sg = np.sign(d[:, :1]); T = T + sg * np.maximum(0, part[1] - sg * d) * k
    if merge: T = T + merge * np.sin(T * rng.integers(4, 7) + 1.3) * s
    rad = surf(T, z); P = np.stack([c[0] + rad * np.cos(T), c[1] + rad * np.sin(T), z], -1)
    m = 16; q = np.linspace(0, 1, m + 1)[None, 1:]; run = rng.uniform(*run, (B, 1)) * (.5 + r / r.max()); out = T[:, -1:] + waves(rng, B, m, .75, .8)
    step = run / m; X = P[:, -1, 0:1] + np.cumsum(np.cos(out) * step, 1); Y = P[:, -1, 1:2] + np.cumsum(np.sin(out) * step, 1)
    P[:, :, 2] += ground(P[:, :, 0], P[:, :, 1]) * s ** 6; Z = ground(X, Y) + r * .35 * (1 - q) - r * 1.1 * q ** 2.2 + r * .5 * waves(rng, B, m, .5, 1.5)
    R1 = r * (1 - rgrow + rgrow * s) * (1 + .16 * waves(rng, B, n, .5, 2.)); R2 = r * (1 - .72 * q)
    Q, fr = resample(np.concatenate([P, np.stack([X, Y, Z], -1)], 1), 64); Ra = np.concatenate([R1, R2], 1); R = np.stack([np.interp(fr[i], np.linspace(0, 1, Ra.shape[1]), Ra[i]) for i in range(B)])
    return Q, np.maximum(R, .006)

def bundle(rng, top, foot, m, W, ground, along=None, r=None, n=30, flare=1.8, splay=.5, knot=.0):
    """A pillar: m hanging roots that reached the ground, thickened and grew into one another."""
    s = np.linspace(0, 1, n)[None]; th = rng.random(m) * TAU; rho = W * np.sqrt(rng.random(m)) * .8
    r = r if r is not None else W * rng.uniform(.24, .6, m) * (1.25 if m < 5 else 1)
    c = top + (foot - top) * s[..., None]; bow = waves(rng, 2, n, .18 * W + .012 * np.linalg.norm(top - foot), .4) * np.sin(np.pi * s); C = c[0] + np.stack([bow[0], bow[1], 0 * bow[0]], -1)
    T = th[:, None] + waves(rng, m, n, 1.0, .45); w = rho[:, None] * (1 + flare * .6 * s ** 5) * (1 + .5 * waves(rng, m, n, .4, 1.1))
    P = C[None] + np.stack([w * np.cos(T), w * np.sin(T), 0 * w], -1)
    if along is not None:                                            # the top spreads along the limb it hangs from
        d = along / (np.linalg.norm(along) + 1e-9); off = rng.uniform(-1, 1, m)[:, None] * splay * np.clip(1 - s / .4, 0, 1) ** 1.6; P += off[..., None] * d
    g = ground(P[:, -1, 0], P[:, -1, 1]); P[:, :, 2] += (g - foot[2])[:, None] * s ** 4
    q = np.linspace(0, 1, 9)[None, 1:]; o = T[:, -1:] + waves(rng, m, 8, .6, .7); run = rng.uniform(1.2, 4, (m, 1)) * W + .15; X = P[:, -1, :1] + np.cos(o) * run * q; Y = P[:, -1, 1:2] + np.sin(o) * run * q
    Z = ground(X, Y) - r[:, None] * 1.2 * q ** 1.6; R1 = r[:, None] * (.62 + .5 * s ** 2) * (1 + .12 * waves(rng, m, n, .5, 2.)); R2 = r[:, None] * 1.1 * (1 - .75 * q)
    Q, fr = resample(np.concatenate([P, np.stack([X, Y, Z], -1)], 1), 40); Ra = np.concatenate([R1, R2], 1)
    return Q, np.maximum(np.stack([np.interp(fr[i], np.linspace(0, 1, Ra.shape[1]), Ra[i]) for i in range(m)]), .005)

def strands(rng, top, L, r, spread=.12, n=22, sway=.035, wild=.0):
    """Free hanging roots: thin, a little crooked, gathering and parting on the way down."""
    B = len(top); s = np.linspace(0, 1, n)[None]; L = np.asarray(L)[:, None]; a = rng.random((B, 1)) * TAU; o = spread * rng.uniform(.2, 1, (B, 1)) * (1 - np.exp(-5 * s)) * (1 - .5 * s)
    wx, wy = waves(rng, B, n, sway, .8) * L ** .6, waves(rng, B, n, sway, .8) * L ** .6
    wx += waves(rng, B, n, .012, 3., 2); wy += waves(rng, B, n, .012, 3., 2)
    P = top[:, None] + np.stack([o * np.cos(a) + wx * (1 + wild * s), o * np.sin(a) + wy * (1 + wild * s), -L * s], -1)
    return P, np.asarray(r)[:, None] * (1 - .55 * s ** 1.5) * (1 + .25 * waves(rng, B, n, .5, 2.5))

# ---- mesh ---------------------------------------------------------------------------------------------------------
def tubes(P, R, k=8, rough=0., rng=None, cap=True, lobes=0.):
    """Tube set -> (verts, quads, uv in metres per corner, along 0..1 per vertex, random per vertex). Parallel-transport frames, so nothing twists."""
    B, n, _ = P.shape; T = nrm(np.gradient(P, axis=1)); N = np.empty_like(P); ref = np.where(np.abs(T[:, :1, 2:]) > .9, [[[1., 0, 0]]], [[[0, 0, 1.]]]); N[:, 0] = nrm(np.cross(T[:, 0], ref[:, 0]))
    for i in range(1, n): v = N[:, i - 1]; N[:, i] = nrm(v - (v * T[:, i]).sum(-1, keepdims=True) * T[:, i])
    M = np.cross(T, N); th = np.linspace(0, TAU, k, endpoint=False); rr = np.repeat(R[:, :, None], k, 2)
    if lobes or rough:
        rng = rng or np.random.default_rng(1); ph = rng.random((B, 1, 1)) * TAU; v = np.arange(n)[None, :, None]; f = rng.integers(2, 5, (B, 1, 1))
        rr = rr * (1 + lobes * np.sin(f * th + ph + 1.6 * np.sin(v * .13 + ph)) + lobes * .6 * np.sin((f + 3) * th - 2 * ph + v * .21)) * (1 + rough * np.sin(v * 1.7 + 3 * th + ph) * np.sin(v * .61 - 2 * th + 2 * ph) + rough * .6 * rng.normal(0, 1, (B, n, 1)).clip(-2, 2) * .5)
    V = P[:, :, None] + (np.cos(th)[None, None, :, None] * N[:, :, None] + np.sin(th)[None, None, :, None] * M[:, :, None]) * rr[..., None]
    b = np.arange(B)[:, None, None] * n * k; i = np.arange(n - 1)[None, :, None] * k; j = np.arange(k)[None, None]; j2 = (j + 1) % k
    F = np.stack(np.broadcast_arrays(b + i + j, b + i + j2, b + i + k + j2, b + i + k + j), -1).reshape(-1, 4)
    d = np.concatenate([np.zeros((B, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1); girth = TAU * R.mean(1)[:, None, None]
    off = (np.arange(B) * 7.31 % 50)[:, None, None]; u0, u1 = np.arange(k)[None, None] / k * girth + off, (np.arange(k)[None, None] + 1) / k * girth + off; a, c = d[:, :-1, None], d[:, 1:, None]
    UV = np.stack([np.stack(np.broadcast_arrays(u0, a), -1), np.stack(np.broadcast_arrays(u1, a), -1), np.stack(np.broadcast_arrays(u1, c), -1), np.stack(np.broadcast_arrays(u0, c), -1)], 3).reshape(-1, 2)
    al = np.broadcast_to(np.linspace(0, 1, n)[None, :, None], (B, n, k)).reshape(-1); rd = np.broadcast_to(((np.arange(B) * .61803) % 1)[:, None, None], (B, n, k)).reshape(-1)
    return V.reshape(-1, 3), F, UV, al, rd

def join(ms):
    V, F, U, A, D = [], [], [], [], []; o = 0
    for v, f, u, a, d in ms: V.append(v); F.append(f + o); U.append(u); A.append(a); D.append(d); o += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(U), np.concatenate(A), np.concatenate(D)

def shell(surf, c, z0, z1, k=220, n=120, rough=None):
    """The solid trunk inside the cords, from the same surface function."""
    th = np.linspace(0, TAU, k, endpoint=False)[None]; z = np.linspace(z0, z1, n)[:, None]; T, Z = np.broadcast_arrays(th, z); r = surf(T, Z)
    V = np.stack([c[0] + r * np.cos(T), c[1] + r * np.sin(T), Z], -1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * k; j = np.arange(k)[None]; j2 = (j + 1) % k
    F = np.stack(np.broadcast_arrays(i + j, i + j2, i + k + j2, i + k + j), -1).reshape(-1, 4); m = r.mean()
    u = lambda a, b: np.stack(np.broadcast_arrays(a * TAU / k * m, b), -1); zz0, zz1 = z[:-1], z[1:]; UV = np.stack([u(j, zz0), u(j + 1, zz0), u(j + 1, zz1), u(j, zz1)], 2).reshape(-1, 2)
    return V, F, UV, np.repeat(np.linspace(0, 1, n), k) * 0, np.zeros(len(V))
