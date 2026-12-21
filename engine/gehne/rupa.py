"""Jewellery shapes as plain arrays (no Blender here): spheres, tubes, rings, lathes, cut stones, chains.
Every piece is a Part list [(V, F, material name, smooth)], in metres, built around its own hanging point."""
import numpy as np
TAU = 2 * np.pi
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
class G:
    def __init__(s): s.P = []
    def add(s, V, F, mat, smooth=True): s.P.append([np.asarray(V, float), np.asarray(F, int), mat, smooth]); return s
    def put(s, o, R=np.eye(3), t=(0, 0, 0)):
        for V, F, m, sm in o.P: s.P.append([V @ np.asarray(R).T + t, F, m, sm])
        return s
    def xf(s, R=np.eye(3), t=(0, 0, 0)):
        for p in s.P: p[0] = p[0] @ np.asarray(R).T + t
        return s
    def copy(s): g = G(); g.P = [[V.copy(), F, m, sm] for V, F, m, sm in s.P]; return g
    def groups(s):
        out = {}
        for V, F, m, sm in s.P:
            k = (m, sm); o = out.setdefault(k, [[], [], 0]); o[0].append(V); o[1].append(F + o[2]); o[2] += len(V)
        return {k: (np.concatenate(v[0]), np.concatenate(v[1])) for k, v in out.items()}
def rot(axis, a):
    axis = nrm(np.asarray(axis, float)); x, y, z = axis; c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def look(d, up=(0, 0, 1)):
    """Rotation taking local -z (the hanging direction) to d."""
    z = -nrm(np.asarray(d, float)); x = np.cross(up, z); x = nrm(x) if np.linalg.norm(x) > 1e-6 else np.array([1., 0, 0]); y = np.cross(z, x); return np.stack([x, y, z], 1)

_S = {}
def sphere_t(n):
    if n not in _S:
        th = np.linspace(0, np.pi, n // 2 + 1)[1:-1]; ph = np.linspace(0, TAU, n, endpoint=False); m = len(th)
        V = np.concatenate([[[0, 0, 1]], np.stack([np.sin(th)[:, None] * np.cos(ph), np.sin(th)[:, None] * np.sin(ph), np.cos(th)[:, None] + 0 * ph], -1).reshape(-1, 3), [[0, 0, -1]]])
        F = []; j = np.arange(n); j2 = (j + 1) % n
        F += [[0, 1 + a, 1 + b, 1 + b] for a, b in zip(j, j2)]
        for i in range(m - 1): F += [[1 + i * n + a, 1 + (i + 1) * n + a, 1 + (i + 1) * n + b, 1 + i * n + b] for a, b in zip(j, j2)]
        L = len(V) - 1; F += [[1 + (m - 1) * n + a, L, L, 1 + (m - 1) * n + b] for a, b in zip(j, j2)]
        _S[n] = (V, np.array(F))
    return _S[n]
def balls(C, r, n=12, sq=(1, 1, 1)):
    """Many spheres at once: centres C (k,3), radius r (scalar or k)."""
    C = np.atleast_2d(C); r = np.broadcast_to(np.asarray(r, float), (len(C),)); V0, F0 = sphere_t(n)
    V = C[:, None] + V0[None] * np.asarray(sq) * r[:, None, None]; F = F0[None] + (np.arange(len(C)) * len(V0))[:, None, None]; return V.reshape(-1, 3), F.reshape(-1, 4)
def frames(P, closed=False):
    T = np.gradient(P, axis=0) if not closed else (np.roll(P, -1, 0) - np.roll(P, 1, 0)); T = nrm(T)
    a = np.array([0, 0, 1.]) if abs(T[0, 2]) < .9 else np.array([1., 0, 0]); N = [nrm(np.cross(T[0], a))]
    for i in range(1, len(P)):
        n = N[-1] - T[i] * (N[-1] @ T[i]); N.append(nrm(n))
    N = np.array(N); return T, N, np.cross(T, N)
def tube(P, r, k=10, closed=False, prof=None):
    """Sweep a circle (or profile prof(k)->(k,2) in units of r) along polyline P."""
    P = np.asarray(P, float); n = len(P); T, N, B = frames(P, closed); r = np.broadcast_to(np.asarray(r, float), (n,))
    a = np.linspace(0, TAU, k, endpoint=False); pr = np.stack([np.cos(a), np.sin(a)], -1) if prof is None else prof(k)
    V = P[:, None] + r[:, None, None] * (pr[None, :, :1] * N[:, None] + pr[None, :, 1:] * B[:, None]); i = np.arange(n if closed else n - 1)[:, None]; j = np.arange(k)[None]
    F = np.stack(np.broadcast_arrays(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j), -1).reshape(-1, 4)
    if not closed:
        c0 = len(V) * 0 + n * k; V = np.concatenate([V.reshape(-1, 3), [P[0], P[-1]]]); jj = np.arange(k)
        F = np.concatenate([F, np.stack([jj * 0 + n * k, (jj + 1) % k, jj, jj], -1), np.stack([jj * 0 + n * k + 1, (n - 1) * k + jj, (n - 1) * k + (jj + 1) % k, (n - 1) * k + (jj + 1) % k], -1)]); return V, F
    return V.reshape(-1, 3), F
def ring(R, r, k=10, m=40, rx=1., a0=0., a1=TAU):
    """Torus in the xz plane (hangs in the picture plane), centre at origin."""
    closed = abs(a1 - a0 - TAU) < 1e-6; a = np.linspace(a0, a1, m, endpoint=not closed); return tube(np.stack([R * rx * np.cos(a), 0 * a, R * np.sin(a)], -1), r, k, closed)
def lathe(prof, k=48, closed=True):
    prof = np.asarray(prof, float); n = len(prof); a = np.linspace(0, TAU, k, endpoint=False)
    V = np.stack([prof[:, :1] * np.cos(a), prof[:, :1] * np.sin(a), np.repeat(prof[:, 1:], k, 1)], -1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * k; j = np.arange(k)[None]
    return V, np.stack(np.broadcast_arrays(i + j, i + (j + 1) % k, i + k + (j + 1) % k, i + k + j), -1).reshape(-1, 4)
def stone(r, k=16, crown=.32, table=.56, pav=.86, flat=False):
    """A round brilliant (or a flat kundan 'polki' with flat=True), girdle in the xy plane, table up."""
    a = np.linspace(0, TAU, k, endpoint=False); a2 = a[::2] + np.pi / k * 0
    t = np.stack([table * r * np.cos(a2), table * r * np.sin(a2), 0 * a2 + crown * r * (.45 if flat else 1)], -1); g = np.stack([r * np.cos(a), r * np.sin(a), 0 * a], -1); g2 = g - [0, 0, .04 * r]
    V = np.concatenate([t, g, g2, [[0, 0, crown * r * (.45 if flat else 1)], [0, 0, -(.12 if flat else pav) * r]]]); h = k // 2; c0 = 2 * k + h; c1 = c0 + 1; F = []
    for i in range(h): F.append([c0, i, (i + 1) % h, (i + 1) % h]); F.append([i, 2 * i + h, 2 * i + 1 + h, (i + 1) % h]); F.append([(i + 1) % h, 2 * i + 1 + h, (2 * i + 2) % k + h, (2 * i + 2) % k + h])
    for i in range(k): F.append([h + i, h + k + i, h + k + (i + 1) % k, h + (i + 1) % k]); F.append([h + k + i, c1, c1, h + k + (i + 1) % k])
    return V, np.array(F)
def cab(r, h=.55, k=20, sq=(1, 1)):
    """Cabochon: a smooth dome, flat base at z=0."""
    t = np.linspace(0, 1, 7); return lathe(np.stack([np.r_[np.cos(t * np.pi / 2) * r, 0.], np.r_[np.sin(t * np.pi / 2) * r * h, r * h]], -1)[::-1][::-1], k)
def chain(P, link=.004, wire=.0006, k=6):
    """Cable chain along a path P: oval links, each turned 90 degrees to the last. Returns V, F and the link centres."""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.arange(link * .5, L[-1], link * .72)
    C = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], -1); T = nrm(np.gradient(C, axis=0)) if len(C) > 1 else np.array([[0, 0, -1.]]); Vs, Fs = [], []; o = 0
    a = np.linspace(0, TAU, 14, endpoint=False); loop = np.stack([np.cos(a) * link * .5, np.sin(a) * link * .3], -1)
    for i, (c, t) in enumerate(zip(C, T)):
        up = np.array([0, 0, 1.]) if abs(t[2]) < .95 else np.array([1., 0, 0]); n1 = nrm(np.cross(t, up)); n2 = np.cross(t, n1); n = n1 if i % 2 else n2
        Q = c + loop[:, :1] * t + loop[:, 1:] * n; v, f = tube(Q, wire, k, True); Vs.append(v); Fs.append(f + o); o += len(v)
    return np.concatenate(Vs), np.concatenate(Fs), C
def cat(a, b, L, n=40, sag_dir=(0, 0, -1)):
    """A hanging chain between a and b of length L (catenary, solved numerically) in the plane of a-b and sag_dir."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; D = np.linalg.norm(d); u = d / D; g = nrm(np.asarray(sag_dir, float) - u * (u @ sag_dir))
    if L <= D * 1.0005: t = np.linspace(0, 1, n)[:, None]; return a + t * d
    lo, hi = 1e-4, 50.
    for _ in range(80):
        c = (lo + hi) / 2; f = 2 * c * np.sinh(D / (2 * c)) - L
        if f > 0: lo = c
        else: hi = c
    x = np.linspace(-D / 2, D / 2, n); y = c * (np.cosh(x / c) - np.cosh(D / (2 * c))); return a + (x + D / 2)[:, None] * u - y[:, None] * g
