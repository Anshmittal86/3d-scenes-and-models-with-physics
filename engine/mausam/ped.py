"""Trees of five seasons, grown from numbers with one shared skeleton (T0 limbs > T1 > T2 > T3 > sprigs) so one wind moves them all.
gulmohar (flat umbrella in flower), neem, kadamb (round crown, orange balls), baans (bamboo), deodar (Himalayan cedar, snow)."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bargad'))      # kit.py, grow.py
from kit import *

# ---- leaves -----------------------------------------------------------------------------------------------------------
def patta(name, cols, gloss=.42, trans=.45, tcol=(.34, .46, .05), old=None, barf=0., sheen=0.):
    """Leaf: colour differs from sprig to sprig and leaf to leaf, light passes through, optional snow on what faces up."""
    m = M(name); uv = m.n('TexCoord').outputs['UV']; x, y, _ = m.n('SeparateXYZ', {0: uv}).outputs; r = m.math('FRACT', m.math('ADD', m.math('MULTIPLY', m.n('ObjectInfo').outputs['Random'], .75), m.math('MULTIPLY', m.attr('lr'), .55)))
    st = [(i / (len(cols) - 1) * (.93 if old else 1.), c) for i, c in enumerate(cols)] + ([(1., old)] if old else []); c = m.ramp(r, *st)
    mid = m.math('ABSOLUTE', m.math('SUBTRACT', x, .5)); rib = m.ramp(mid, (.015, 1.), (.05, 0.)); c = m.mix(m.math('MULTIPLY', rib, .35), c, tuple(min(1, v * 1.9 + .02) for v in cols[-1]))
    b = m.bsdf(c, gloss, .5, m.bump(rib, .003, -.4)); t = m.n('BsdfTranslucent', {'Color': m.mix(.55, c, tcol)}).outputs[0]; sh = m.n('MixShader', {0: trans, 1: b, 2: t}).outputs[0]
    if barf:
        g = m.n('NewGeometry'); nz = m.math('ABSOLUTE', m.n('SeparateXYZ', {0: g.outputs['Normal']}).outputs[2]); n = m.noise(g.outputs['Position'], 2.2, 5, .6); k = m.ramp(m.math('ADD', m.math('MULTIPLY', nz, .75), m.math('MULTIPLY', n, .7)), (1.12 - .45 * barf, 0.), (1.30 - .45 * barf, 1.))
        sh = m.n('MixShader', {0: k, 1: sh, 2: m.bsdf((.86, .89, .95), .75, .25)}).outputs[0]
    return m.out(sh)

def tahni(name, rng, mat, tw, k=12, L=.10, W=.035, length=.35, side=1.05, up=.25, curl=(.1, .8), fold=(.1, .4), taper=.35, tw_r=.005, both=True, shed=0., extra=None):
    """A sprig: leaflets on both sides of a stem (20 stem vertices, then 21 per leaf: the renderer counts on it)."""
    V, F, U, R, MI = [], [], [], [], []; a = np.linspace(0, 1, 5); T = tubes(np.stack([0 * a, a * length, .05 * length * np.sin(a * 3) - shed * length * a ** 2], -1)[None], np.linspace(tw_r, tw_r * .5, 5)[None], 4)
    V.append(T[0]); F.append(T[1]); U.append(T[2]); R.append(np.zeros(len(T[1]))); MI.append(np.ones(len(T[1]), int)); o = len(T[0])
    for i in range(k):
        q = (i // 2 + .5) / (k / 2) if both else (i + .5) / k; s = L * rng.uniform(.8, 1.15) * (1 - taper * abs(2 * q - .9) ** 1.5); v, f, u = leafgeo(s, s * W / L * rng.uniform(.9, 1.1), rng.uniform(*fold), rng.uniform(*curl)); sg = 1 if i % 2 else -1
        if both: v = rotv(v, sg * side * (1.15 - .55 * q) + rng.normal(0, .10), rng.normal(up * .4, .22), sg * .25 + rng.normal(0, .2))
        else: th = i * 2.39 + rng.uniform(-.3, .3); v = rotv(v, math.sin(th) * side * (1.3 - .7 * q), math.cos(th) * .6 + up, rng.uniform(-.5, .5))
        v = v + [0, length * (.10 + .90 * q), .05 * length * math.sin(q * 3) - shed * length * q * q]; V.append(v); F.append(f + o); U.append(u); R.append(np.full(len(f), rng.random())); MI.append(np.zeros(len(f), int)); o += len(v)
    return mesh(name, np.concatenate(V), np.concatenate(F), None, np.concatenate(U), {'lr': np.concatenate(R)}, link=False, mats=[mat, tw], mi=np.concatenate(MI))
def phool(name, rng, mat, tw, n=7, r=.055, R=.13):
    """Flower cluster: n five-petal flowers on a short stem."""
    V, F, U, RR, MI = [], [], [], [], []; a = np.linspace(0, 1, 5); T = tubes(np.stack([0 * a, a * .18, 0 * a], -1)[None], np.full((1, 5), .004), 4); V.append(T[0]); F.append(T[1]); U.append(T[2]); RR.append(np.zeros(len(T[1]))); MI.append(np.ones(len(T[1]), int)); o = len(T[0])
    for i in range(n):
        d = nrm(rng.normal(size=3) + [0, .5, .9]); c = np.array([0, .16, 0]) + d * R * rng.uniform(.4, 1); az0 = rng.random() * TAU; tl = rng.uniform(-.4, .4)
        for j in range(5): v, f, u = leafgeo(r * rng.uniform(.85, 1.15), r * .72, .3, -.5); v = rotv(v, az0 + j * TAU / 5, rng.uniform(.15, .6)); v[:, 2] += v[:, 0] * tl; V.append(v + c); F.append(f + o); U.append(u); RR.append(np.full(len(f), rng.random())); MI.append(np.zeros(len(f), int)); o += len(v)
    return mesh(name, np.concatenate(V), np.concatenate(F), None, np.concatenate(U), {'lr': np.concatenate(RR)}, link=False, mats=[mat, tw], mi=np.concatenate(MI))
def gend(name, mat, r=.032, k=14):
    """Kadamb flower: an orange ball covered in fine pale spikes, on a stalk."""
    rng = np.random.default_rng(5); t = np.arccos(1 - 2 * (np.arange(260) + .5) / 260); p = np.pi * (1 + 5 ** .5) * np.arange(260); D = np.stack([np.sin(t) * np.cos(p), np.sin(t) * np.sin(p), np.cos(t)], -1); V, F = [], []; th = np.linspace(0, np.pi, 9); ph = np.linspace(0, TAU, k, endpoint=False)
    S = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.sin(th), np.sin(ph)), np.outer(np.cos(th), 0 * ph + 1)], -1).reshape(-1, 3) * r * .82; V.append(S); i = np.arange(8)[:, None] * k; j = np.arange(k)[None]; F.append(np.stack(np.broadcast_arrays(i + j, i + k + j, i + k + (j + 1) % k, i + (j + 1) % k), -1).reshape(-1, 4)); o = len(S)
    x = nrm(np.cross(D, [0.3, .5, .8])); y = np.cross(D, x); w = r * .05
    q = np.stack([D * r * .8 + x * w, D * r * .8 - x * w, D * r * 1.18 - y * w * .8, D * r * 1.18 + y * w * .8], 1).reshape(-1, 3); V.append(q); F.append(np.arange(len(q)).reshape(-1, 4) + o); lr = np.concatenate([np.zeros(len(F[0])), np.ones(len(F[1]))]); vv = np.concatenate(V) + [0, r * 1.2, 0]
    return mesh(name, vv, np.concatenate(F), mat, attrs={'lr': lr}, link=False)

# ---- skeleton bookkeeping: several trees share one set of arrays ---------------------------------------------------------
class Van:
    """Collects trees. add(crown(...), kids) keeps parent links right; done() makes the Blender objects."""
    def __init__(s): s.T = [[], [], [], []]; s.R = [[], [], [], []]; s.L = [([], []) for _ in range(4)]; s.S = []; s.still = []
    def add(s, out, spr, links, ch, f=1.):
        off = [sum(len(x) for x in s.T[i]) for i in range(4)]
        for i in range(4): s.T[i].append(out[i][0]); s.R[i].append(out[i][1])
        for i, (b, t) in enumerate(links): s.L[i][0].append(np.asarray(b) + off[i]); s.L[i][1].append(t)
        n = len(spr[0]); s.S.append((*spr, np.asarray(ch) if np.ndim(ch) else np.full(n, ch)))
    def done(s, mats, sprigs, tw, rng, k=(18, 9, 6, 4), rough=.03):
        s.T = [np.concatenate(x) for x in s.T]; s.R = [np.concatenate(x) for x in s.R]; s.L = [(np.concatenate(a), np.concatenate(b)) for a, b in s.L]; P, D, S, C = (np.concatenate([q[i] for q in s.S]) for i in range(4)); s.spr = (P, D, S, C.astype(int)); s.k = k
        for i in range(4): wood(f'T{i}', [tubes(s.T[i], s.R[i], k[i], rough if i < 2 else 0., rng, lobes=.05 if i == 0 else 0.)], mats if i < 2 else tw)
        if s.still: wood('tana', s.still, mats)
        s.sprigs = sprigs; return s

def tanaa(c, z1, r, gr, rng, flare=1.7, lob=4, k=70, n=60, amp=.16):
    """A plain trunk with buttress flare: returns a tube-like mesh (as from tubes) and its radius function."""
    ph = rng.random() * 6
    def surf(th, z): z = np.maximum(z - gr(*c), 0); return r * (1 + (flare - 1) * np.exp(-z / (r * 1.6))) * (1 - .10 * z / max(z1, 1)) * (1 + (amp + .35 * np.exp(-z / (r * 2.2))) * .5 * np.sin(th * lob + ph + .5 * np.sin(z * .8)) + .04 * np.sin(th * 9 + z * 2.1))
    return shell(surf, c, gr(*c) - .3, gr(*c) + z1, k, n)
def umbrella(rng, c, zc, gr, n=8, L=6.5, r=.26, H=6.5, R=7.5, dens=1., up=.35, droop=0., e0=(.75, 1.15), e1=(.02, .2), l1=.42, detail=1., leafy=1., zmin=2.4, flat=.9, hy=0.):
    """Broad-leaf crown from n limbs that leave the trunk near height zc; H, R: dome height and radius."""
    z = zc + gr(*c); a0 = rng.random() * TAU; lim = [dict(p=(c[0] + .1 * math.cos(a0 + i * TAU / n), c[1] + .1 * math.sin(a0 + i * TAU / n), z - .35 + rng.uniform(-.25, .25)), az=a0 + i * TAU / n + rng.normal(0, .15), e0=rng.uniform(*e0), e1=rng.uniform(*e1), L=L * rng.uniform(.82, 1.15), r=r * rng.uniform(.8, 1.1), wa=.4, we=.18) for i in range(n)]
    sd = int(rng.integers(1e6)); top = lambda x, y: gr(*c) + zc + (H - zc) * np.sqrt(np.clip(1 - ((x - c[0]) ** 2 + (y - c[1]) ** 2) / R ** 2, 0, 1)) + flat * .5 * noise2(x, y, sd, 2, .16)
    out, spr = crown(rng, lim, dens=dens, up=up, droop=droop, top=top, l1=l1, detail=detail, leafy=leafy, zmin=zmin + gr(*c)); return out, spr, list(crown.links)

def shanku(rng, c, H, gr, R=.24, r=.22, nb=95, z0=.10, e=(.10, -.28), dens=1.):
    """Conifer: one leader, tiers of long level branches that droop at the tip, short side shoots, needle sprays."""
    g = gr(*c); T0 = grow(rng, np.array([[c[0], c[1], g - .3]]), 0., 1.545, 1.55, H, r, .012, wa=.3, we=.012, n=40, f0=.6, taper=.9); T0[0][..., :2] = c + (T0[0][..., :2] - c) * .6
    t = np.sort(1 - (1 - z0) * np.sqrt(rng.random(nb))); t = np.linspace(z0, .985, nb) ** .92 + rng.normal(0, .004, nb); t = np.clip(t, z0, .99); b = np.zeros(nb, int); p, rr, a, _ = at(T0, b, t); az = np.arange(nb) * 2.39 + rng.normal(0, .25, nb)
    L = R * H * (1 - t) ** .85 * rng.uniform(.78, 1.12, nb) + .22; e0 = e[0] + .75 * t ** 3 + rng.normal(0, .07, nb); L1 = (b, t); T1 = grow(rng, p, az, e0, e0 + e[1] - .1 * rng.random(nb), L, .010 * L + .006, .005, wa=.12, we=.07, n=20)
    b, t, s = children(rng, T1, np.maximum(4, L * 6.5 * dens), .10); p, rr, a, ee = at(T1, b, t); m = t > .999; l2 = np.clip(L[b] * .30 * (1.1 - .75 * t), .14, .75) * rng.uniform(.8, 1.2, len(b)); T2 = grow(rng, p, a + np.where(m, 0, s * rng.uniform(.7, 1.1, len(b))), ee * .7, ee * .7 - .25, l2, .006, .003, wa=.12, we=.08, n=11); L2_ = (b, t)
    b, t, s = children(rng, T2, np.maximum(2, l2 * 6 * dens), .15); p, rr, a, ee = at(T2, b, t); m = t > .999; l3 = np.clip(l2[b] * .35, .06, .22); T3 = grow(rng, p, a + np.where(m, 0, s * rng.uniform(.6, 1.1, len(b))), ee, ee - .15, l3, .003, .002, wa=.1, we=.05, n=6); L3 = (b, t)
    bb = np.arange(len(l3)); tt = np.full(len(l3), .35); p, rr, a, ee = at(T3, bb, tt); D = np.stack([np.cos(a) * np.cos(ee), np.sin(a) * np.cos(ee), np.sin(ee) - .05], -1); S = rng.uniform(.8, 1.15, len(bb)) * np.clip(.55 + l3 / .2 * .5, .5, 1.1)
    return [T0, T1, T2, T3], (p, D, S), [L1, L2_, L3, (bb, tt)]
def baans(rng, C, gr, H=(8, 12), r=(.035, .055), dens=1.):
    """Bamboo: culms rise, then arch over; thin branches in the upper two thirds with hanging leaves. C: (x, y) of every culm."""
    n = len(C); P = np.column_stack([C, gr(C[:, 0], C[:, 1]) - .1]); L = rng.uniform(*H, n); T0 = grow(rng, P, rng.random(n) * TAU, rng.uniform(1.40, 1.55, n), rng.uniform(.45, 1.05, n), L, rng.uniform(*r, n), .007, wa=.25, we=.05, n=40, f0=.4, taper=1.6)
    b, t, s = children(rng, T0, L * 1.9 * dens, .26); p, rr, a, e = at(T0, b, t); m = t > .999; l1 = np.where(m, .8, rng.uniform(.7, 1.7, len(b)) * (1.25 - .7 * t)); T1 = grow(rng, p, np.where(m, a, rng.random(len(b)) * TAU), np.where(m, e, rng.uniform(.35, .95, len(b))), rng.uniform(-.55, .0, len(b)), l1, .007, .003, wa=.3, we=.1, n=20); K1 = (b, t)
    b, t, s = children(rng, T1, 2.6 * l1 + 1, .2); p, rr, a, e = at(T1, b, t); l2 = np.clip(l1[b] * .4, .2, .7) * rng.uniform(.7, 1.2, len(b)); T2 = grow(rng, p, a + s * rng.uniform(.4, 1, len(b)), e * .6, e * .6 - .5, l2, .004, .002, wa=.3, we=.1, n=11); K2 = (b, t)
    b, t, s = children(rng, T2, 1.4 + l2 * 2, .25); p, rr, a, e = at(T2, b, t); T3 = grow(rng, p, a + s * rng.uniform(.3, .9, len(b)), e, e - .4, np.full(len(b), .16), .003, .002, wa=.2, we=.1, n=6); K3 = (b, t)
    bb = np.repeat(np.arange(len(T3[0])), 2); tt = np.tile([.55, 1.], len(T3[0])); p, rr, a, e = at(T3, bb, tt); a = a + rng.normal(0, .5, len(a)); e = e - rng.uniform(.1, .7, len(e)); return [T0, T1, T2, T3], (p, np.stack([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)], -1), rng.uniform(.75, 1.2, len(p))), [K1, K2, K3, (bb, tt)]
