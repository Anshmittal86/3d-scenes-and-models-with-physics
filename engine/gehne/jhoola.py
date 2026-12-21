"""Physics of hanging jewellery: every swinging part is a point mass on a stiff link (position-based Verlet), hung from a fixed
hook or from a point carried by its parent. Chains are rows of such links. A bell also twists about its own axis like a
torsion pendulum. Output per frame: for each part, where its pivot is and how it is turned (quaternion), for Blender.
    J = Jhoola(); J.hook(...); J.part(...); J.run(sec, tap=..., wind=...)"""
import numpy as np
from rupa import nrm
G = np.array([0, 0, -9.81])
def q_from_to(a, b):
    a = nrm(a); b = nrm(b); c = np.cross(a, b); w = 1 + (a * b).sum(-1)
    q = np.concatenate([w[..., None], c], -1); bad = w < 1e-6; q[bad] = [0, 1, 0, 0]; return nrm(q)
def q_axis(ax, ang): ax = nrm(np.asarray(ax, float)); return np.concatenate([[np.cos(ang / 2)], np.sin(ang / 2) * ax])
def q_mul(a, b):
    w1, x1, y1, z1 = np.moveaxis(a, -1, 0); w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2], -1)
def q_rot(q, v):
    w = q[..., :1]; u = q[..., 1:]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)
class Jhoola:
    """Particles x (with mass), links (i, j, L), pins (i fixed to a moving anchor), kinematic children (particle hung from a point
    fixed in a parent part's frame). A 'part' is a drawable piece = (pivot source, end particle, twist state)."""
    def __init__(s): s.x = []; s.m = []; s.drag = []; s.L = []; s.pin = []; s.kid = []; s.parts = []
    def p(s, pos, m, drag=1e-4): s.x.append(np.array(pos, float)); s.m.append(m); s.drag.append(drag); return len(s.x) - 1
    def link(s, i, j): s.L.append((i, j, np.linalg.norm(s.x[j] - s.x[i])))
    def fix(s, i): s.pin.append((i, s.x[i].copy()))
    def hang(s, parent, local, i, length):
        """Particle i hangs on a stiff link of `length` from a point `local` in part `parent`'s rest frame (pivot at its origin)."""
        s.kid.append((parent, np.array(local, float), i, length))
    def part(s, name, a, b, twist=None, rest=(0, 0, -1)):
        """A drawable piece whose pivot is particle a (or a kid pivot: ('kid', k)) and whose axis points to particle b.
        twist = (natural freq Hz, damping) gives it a turning oscillation about its axis."""
        s.parts.append(dict(name=name, a=a, b=b, tw=twist, ang=0., om=0., rest=np.array(rest, float))); return len(s.parts) - 1
    def run(s, sec, fps=30, sub=48, it=4, move=None, wind=None, seed=3):
        rng = np.random.default_rng(seed); X = np.array(s.x); P = X.copy(); m = np.array(s.m); w = 1 / m; w[[i for i, _ in s.pin]] = 0; dr = np.array(s.drag)
        L = np.array([(i, j) for i, j, _ in s.L], int).reshape(-1, 2); LL = np.array([l for *_, l in s.L]); dt = 1 / (fps * sub); n = int(sec * fps)
        s.Q = np.zeros((n, len(s.parts), 4)); s.T = np.zeros((n, len(s.parts), 3)); s.X = np.zeros((n, len(X), 3)); s.A = np.zeros((n, len(X)))
        pins = [(i, a) for i, a in s.pin]; cnt = np.bincount(L.ravel(), minlength=len(X)).astype(float); relax = (1.3 / np.maximum(cnt, 1))[:, None]; rest = {k: q for k, q in enumerate([None] * len(s.parts))}
        for f in range(n):
            for k in range(sub):
                t = (f * sub + k) * dt; off = move(t) if move else np.zeros(3); wv = wind(t) if wind else np.zeros(3)
                V = (X - P) / dt; F = G * m[:, None] + dr[:, None] * (wv - V) * np.abs(wv - V).sum(1, keepdims=True) * 40
                Xn = X + (X - P) * .9997 + F * w[:, None] * dt * dt; Xn[w == 0] = X[w == 0]; P = X; X = Xn
                for _ in range(it):
                    for i, a in pins: X[i] = a + off
                    d = X[L[:, 1]] - X[L[:, 0]]; l = np.linalg.norm(d, axis=1); c = ((l - LL) / np.maximum(l, 1e-9) / np.maximum(w[L[:, 0]] + w[L[:, 1]], 1e-9))[:, None] * d
                    dX = np.zeros_like(X); np.add.at(dX, L[:, 0], c * w[L[:, 0], None]); np.add.at(dX, L[:, 1], -c * w[L[:, 1], None]); X += dX * relax   # averaged Jacobi: stable
                    s._kids(X)
                for p_ in s.parts:                                                                                                 # bells and pendants twist (torsion pendulum, nudged by the wind and by swinging)
                    if p_['tw']:
                        fq, z = p_['tw']; om0 = 2 * np.pi * fq; p_['om'] += (-om0 * om0 * p_['ang'] - 2 * z * om0 * p_['om'] + (np.linalg.norm(wv) * 30 + np.linalg.norm(V[p_['b']]) * 60) * rng.normal() ) * dt; p_['ang'] += p_['om'] * dt
            s.X[f] = X; s.A[f] = np.linalg.norm((X - P) / dt, axis=1); s._pose(X, f)
        return s
    def _frame(s, X, k):
        p_ = s.parts[k]; a = s._piv(X, p_['a']); d = X[p_['b']] - a; q = q_from_to(p_['rest'], d); return a, q_mul(q, q_axis(p_['rest'], p_['ang']))
    def _piv(s, X, a):
        if isinstance(a, tuple): par, loc = a; pa, q = s._frame(X, par); return pa + q_rot(q, loc)
        return X[a]
    def _kids(s, X):
        for par, loc, i, l in s.kid:
            pa, q = s._frame(X, par); pv = pa + q_rot(q, loc); d = X[i] - pv; X[i] = pv + d * (l / max(np.linalg.norm(d), 1e-9))
    def _pose(s, X, f):
        for k in range(len(s.parts)): a, q = s._frame(X, k); s.T[f, k] = a; s.Q[f, k] = q
