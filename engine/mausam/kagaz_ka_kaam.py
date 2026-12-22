"""Paper in each weather, simulated by the kaagaz engine and drawn into the same picture as the trees."""
import os, sys, numpy as np, cv2, ctypes
from kaagaz import World, texture, normals, cont, C as KC, pp, F_, f4, TAU
import kaagaz as KG
def rang(h): h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.; return (c ** 2.2).astype(f4)
def pataka(col, kind, seed):
    """Tissue flag: swallow-tail or toothed edge, cut-out circles, fold lines."""
    r = np.random.default_rng(seed); h, w = 300, 240; a = np.ones((h, w, 4), f4); n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(f4), (0, 0), 3); y, x = np.mgrid[0:h, 0:w].astype(f4); a[..., :3] = rang(col) * (1 + .5 * n[..., None]) ; cx = np.abs(x - w / 2) / (w / 2)
    if kind == 0: al = y < h - 90 * (1 - cx)
    elif kind == 1: al = y < h - 30 * (1 - np.abs(((x / w * 6) % 1) * 2 - 1))
    else: al = (y < h) 
    if kind == 1: al &= ~(np.hypot(x - w / 2, y - 120) < 30) & ~((np.abs(np.hypot(x - w / 2, y - 120) - 58) < 9) & (np.sin(np.arctan2(y - 120, x - w / 2) * 8) > 0))
    a[..., :3] *= (1 - .18 * np.exp(-((x - w / 2) / 1.6) ** 2) - .15 * np.exp(-((y - 150) / 1.6) ** 2))[..., None]; a[..., 3] = al; return a, a[:, ::-1].copy()
def dori(w, A, B, sag, n):
    s = np.linspace(0, 1, n); P = np.asarray(A)[None] * (1 - s[:, None]) + np.asarray(B)[None] * s[:, None]; P[:, 2] -= sag * 4 * s * (1 - s); R = [w.node(p, .003) for p in P]
    for i in range(n - 1): w.tie(R[i], R[i + 1], float(np.linalg.norm(P[i + 1] - P[i])), 0, 1e-6)
    w.pin(R[0]); w.pin(R[-1]); return R, P
class Kaam:
    """world(s) + where they sit + ropes, posts, boat. draw() paints them with the scene's own sky and sun."""
    def __init__(s, name, Q, G, probe, D):
        s.name, s.Q, s.G, s.D = name, Q, G, D; s.W = []; s.rope = []; s.post = []; s.still = []; s.wallshadow = None; s.sunk = 1.; g = Q['jhonke']; ts = np.arange(0, 9.01, .1); gust = lambda k=1., m=0.: [(t, k * (Q['hawa'] + sum(a * np.exp(-((t - t0) / w) ** 2) for t0, a, w in g)) + m) for t in ts]
        F = s.F = object.__new__(KG.Film); F.W = []; getattr(s, 'k_' + name)(gust); s.pr = cont(probe[..., :3])
        c = np.array(s.centre, float); half = s.half
        def frame(d): r = np.cross([0, 0, 1.], d); r = np.array([1., 0, 0]) if np.linalg.norm(r) < .05 else r / np.linalg.norm(r); u = np.cross(d, r); return np.concatenate([r / half, u / half, d, c]).astype(f4)
        s.L = cont(G['sun'][:3]); s.LC = cont(G['sun'][3:]); s.sb = frame(G['sun'][:3].astype(float)); s.ab = frame(np.array(s.nrm, float)); s.SN = 2048; s.SM, s.SS, s.SA = (np.empty((2048, 2048), f4) for _ in range(3)); s.SS[:] = -1e9
    centre, half, nrm = (0, 3.5, 2), 4., (0, -1, 0)
    def k_dhoop(s, gust):
        w = World(gust(.8), (1, .12), seed=5, trav=.5, drag=.32); cols = ['#e8467c', '#f7b32b', '#2aa198', '#f26b38', '#8e5bd0', '#f4f1e4', '#3f9b4f']; s.w = w
        for k, (A, B, sag, n) in enumerate((((-4.6, 4.6, 2.95), (.55, 3.7, 3.02), .34, 60), ((.55, 3.7, 3.02), (5.2, 4.9, 3.0), .30, 54))):
            R, P = dori(w, A, B, sag, n); s.rope.append((w, R)); m = len(R); d = nrm_(np.asarray(B) - np.asarray(A)); j = 3
            while j < m - 5:
                c = cols[(j // 5 + k * 3) % 7]; kd = (j // 5) % 2; wd = .26; I = w.grid(('k', pataka(c, kd, j), f'pt{c}{kd}{j}'), P[j] - [0, 0, .004], d, (0, 0, -1), wd, .33, 9, 11, gsm=26, B=1.2e-5, trans=.62, gloss=.02, curl=.6, wr=.0008, por=.25, tag='pataka')
                for u in (0, 4, 9): i = int(I[0, u]); q = int(np.argmin(np.linalg.norm(P - (P[j] + d * wd * u / 9), axis=1))); w.tie(i, R[q], .006, 0, 1e-7)
                j += 5
        s.post = [((-4.6, 4.6), 3.05, .028), ((.55, 3.7), 3.12, .028), ((5.2, 4.9), 3.1, .028)]; w.run(8.1, warm=1.2, log=False, sweeps=7); s.W = [(w, np.zeros(3))]; s.centre = (.3, 4.2, 2.6); s.half = 5.2
    def k_barf(s, gust):
        w = World(gust(.9), (1, -.1), seed=9, trav=.45, drag=.4); cols = ['#2f63b8', '#e9e6dc', '#c22f33', '#2f8a4c', '#e6b32a']; A, B = (-4.15, 6.4, 3.1), (4.25, 7.6, 3.3); R, P = dori(w, A, B, .55, 92); s.rope.append((w, R)); d = nrm_(np.array(B) - np.array(A)); j = 3; k = 0
        while j < 92 - 5:
            c = cols[k % 5]; I = w.grid(('k', pataka(c, 2, k), f'dh{c}{k}'), P[j] - [0, 0, .004], d, (0, 0, -1), .33, .36, 9, 10, gsm=70, B=2.5e-6, cs=1.5e-6, csh=4e-5, trans=.45, gloss=.01, wr=.0009, yield_=95., tag='dhwaj')
            for u in (0, 3, 6, 9): i = int(I[0, u]); q = int(np.argmin(np.linalg.norm(P - (P[j] + d * .33 * u / 9), axis=1))); w.tie(i, R[q], .006, 0, 1e-7)
            j += 4; k += 1
        w.run(8.1, warm=1.2, log=False, sweeps=7); s.W = [(w, np.zeros(3))]; s.centre = (0, 7, 2.8); s.half = 5.2
    def k_aandhi(s, gust):
        w = World(gust(.38), (1, .05), wall=0, ground=0, seed=4)
        w.sheet('film', (-3.72, 0, 1.86), glue=lambda u, v: np.where(u + (1 - v) < .16, 0, 400.), age=.35, fold=(4, 2), torn=.12, seed=3, wr=.0011, tilt=.012, curl=1.)
        w.sheet('dangal', (-3.10, 0, 1.84), glue=lambda u, v: np.where(v < .36, 400., 0.), age=.55, fold=(4, 2), torn=.35, seed=5, tilt=-.02, curl=lambda u, v, d: (2.2 if d == 0 else .6) * np.clip(v - .5, 0, 1), off=.002)
        w.sheet('mela', (-2.50, 0, 1.86), glue=lambda u, v: np.where(u + v < .14, 0, .62 + 1.5 * u * u + 1.2 * (v < .10) * (u > .45)), age=.45, fold=(2, 2), torn=.22, seed=4, tilt=.015, curl=2.0, off=.003)
        w.sheet('jadu', (-1.86, 0, 1.84), glue=lambda u, v: np.where(v < .30, 400., 0.), age=.5, seed=6, torn=.2, off=.002, curl=1.4); w.sheet('tota', (-1.30, 0, 1.74), pins=[(0, 0), (1, 0)], pinforce=0, age=.3, seed=8, tilt=.03, off=.004, curl=.8); w.sheet('kamra', (-1.26, 0, 1.24), glue=lambda u, v: np.where(u < .3, 400., 0.), age=.4, seed=9, tilt=-.04, off=.003, curl=2.)
        w.run(8.1, log=False)
        v = World(gust(.75), (1, .02), ground=.01, seed=12, trav=.5); fly = []
        for des, p, t0, vel, sz, sd in (('akhbar', (-3.4, 1.55, .9), .9, (5.2, -.25, 3.3), (.40, .55), 41), ('pamphlet', (-3.9, 2.4, .5), 2.3, (4.6, .1, 3.6), (.21, .29), 42), ('akhbar2', (-4.2, 1.9, 1.3), 4.1, (5.4, -.1, 2.9), (.38, .54), 43), ('naukri', (-4.0, 2.7, .8), 5.6, (5., -.1, 3.2), (.30, .42), 44)):
            I = v.sheet(des, p, (.2, .95, .15), (.3, -.1, -.95), size=sz, age=.5, seed=sd, cell=.034, gsm=45, off=.003, curl=2.); q = [int(i) for i in I[0].ravel()]; fly.append((q, t0, vel)); [v.pin(i) for i in q]
        def jaao(q, vel):
            def go(s_, a): a['im'][q] = 1 / a['m'][q]; a['v'].reshape(-1, 3)[q] = vel
            return go
        def uthao(a, t):                                                     # rising air in the gust keeps loose sheets up, as dust devils do
            V = a['v'].reshape(-1, 3); X = a['x'].reshape(-1, 3)
            for q, t0, _ in fly:
                if t > t0: V[q, 2] += (6.6 + 2.6 * np.sin(t * 2.1 + t0 * 5) - .6 * X[q, 2].mean()) / 30; V[q, 0] += (6.5 - V[q, 0].mean()) * .04
        for q, t0, vel in fly: v.at(t0, jaao(q, vel))
        v.moves.append(uthao); v.run(8.1, log=False); s.hide = [(q, t0) for q, t0, _ in fly]
        s.W = [(w, np.array([0, 3.4, 0.])), (v, np.zeros(3))]; s.wallshadow = 0; s.centre = (-2.4, 3., 1.1); s.half = 4.2; s.sunk = .8
    def k_kohra(s, gust):
        w = World(gust(1.4), (1, -.1), wall=0, seed=6, trav=.5, drag=.5); w.sheet('tota', (-1.70, 0, 1.86), pins=[(.05, .04), (.95, .04)], age=.6, seed=9, off=.003, curl=2.4, size=(.25, .35)); w.sheet('mela', (-1.41, 0, 1.85), pins=[(.05, .03), (.95, .03), (.05, .97)], age=.8, seed=10, off=.003, curl=2., size=(.24, .36)); w.sheet('chitthi', (-1.66, 0, 1.44), pins=[(.5, .04)], age=.7, seed=11, off=.003, curl=3.); w.run(8.1, log=False); s.W = [(w, np.array([0, 2.9175, 0]))]; s.wallshadow = 0; s.centre = (-1.45, 2.8, 1.5); s.half = 1.2; s.sunk = .5
    def k_baarish(s, gust):
        a = .13; E = [(-a, 0, .066), (a, 0, .066)]; Kp = [(-.066, 0, 0), (.066, 0, 0)]; T = []
        for sg in (-1, 1): R = (0, sg * .042, .055); m = (0, sg * .030, .0); T += [(E[0], Kp[0], R), (Kp[0], (0, sg * .022, .004), R), ((0, sg * .022, .004), Kp[1], R), (Kp[1], E[1], R)]
        for sg in (-1, 1): T += [((-.075, sg * .003, .040), (.075, sg * .003, .040), (0, sg * .003, .112))]
        V = np.array(T, float).reshape(-1, 3) * 1.75; s.nV = V; s.nF = np.arange(len(V)).reshape(-1, 3).astype(np.int32); s.nUV = np.stack([.5 + V[:, 0] * 1.7 + .25 * (V[:, 1] > 0), .15 + V[:, 2] * 2.4 + .3 * (V[:, 1] > 0)], -1).astype(f4) % 1.; s.nT = texture(('p', 'akhbar', .15, 61, None, 0.)); s.boat = np.load(s.D + '/naav.npy'); s.centre = (0, 2.4, .1); s.half = 1.5; s.sunk = 1.
    def toran(s, w, A, B, sag, n, wd=.15, ht=.17, gap=1):
        """Little paper flags under the eave, as put up for a festival."""
        cols = ['#f39a1c', '#c8102e', '#f7c531', '#2f8f4e', '#e8467c']; R, P = dori(w, A, B, sag, n); s.rope.append((w, R)); st = np.linalg.norm(P[1] - P[0]); m = max(2, int(round(wd / st))); d = nrm_(np.asarray(B, float) - np.asarray(A)); k = 0
        for j in range(1, n - m, m + gap):
            I = w.grid(('k', pataka(cols[k % 5], 0 if k % 2 else 1, k), f'tr{k % 10}'), P[j] - [0, 0, .003], d, (0, 0, -1), wd, ht, 6, 7, gsm=30, B=1.4e-5, trans=.5, gloss=.02, curl=.5, wr=.0006, por=.3, tag='toran'); k += 1
            for u in (0, 3, 6): i = int(I[0, u]); q = int(np.argmin(np.linalg.norm(P - (P[j] + d * wd * u / 6), axis=1))); w.tie(i, R[q], .005, 0, 1e-7)
    def aangan(s, gust, saree=True):
        w = World(gust(.7), (1, .1), seed=5, trav=.45, drag=.35)
        for A, B in (((-5.02, 4.44, 2.35), (-2.62, 4.44, 2.36)), ((-2.62, 4.44, 2.36), (1.35, 4.44, 2.36)), ((1.35, 4.44, 2.36), (4.35, 4.44, 2.35))): L = B[0] - A[0]; s.toran(w, A, B, .07 * L ** .5, int(L / .05))
        if saree:                                                            # a washed saree folded over a rope on the right
            sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../kapda'); from bunai import KAPDE; K = KAPDE['saree'](); ph = K.phys; A, B = np.array([1.42, 4.86, 2.10]), np.array([5.55, 3.1, 2.02]); R, P = dori(w, A, B, .10, 90); s.rope.append((w, R)); d = nrm_(B - A); Lr = np.linalg.norm(B - A); u0 = 1.75; nx, ny = 72, 32; side = np.array([-d[1], d[0], 0.])
            def shape(U, V, X): c = A + d * (u0 + U[..., None] * K.w); z = np.interp(u0 + U * K.w, np.linspace(0, Lr, 90), P[:, 2]); q = c + side * np.where(V <= .5, .007, -.007)[..., None]; q[..., 2] = z - .004 - np.abs(V - .5) * K.h; return q
            I = w.grid(('k', (K.front, K.back), 'saree'), tuple(A + d * u0), tuple(d), (0, 0, -1), K.w, K.h, nx, ny, shape=shape, gsm=ph['gsm'], B=ph['B'], cs=ph['cs'], csh=ph['csh'], por=ph['por'], trans=ph['trans'], gloss=ph['gloss'], wr=ph['wr'], yield_=95., off=.0015, tag='saree')
            for i in range(nx + 1): c = A + d * (u0 + K.w * i / nx); j = int(np.argmin(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]))); w.tie(int(I[ny // 2, i]), R[j], float(np.hypot(np.hypot(P[j, 0] - c[0], P[j, 1] - c[1]), .004)), 0, 1e-6)
            w.apart(I[:ny // 2].ravel(), I[::-1][:ny // 2].ravel(), .010)
        w.run(8.1, warm=1.2, log=False, sweeps=7); s.W = [(w, np.zeros(3))]; s.centre = (0, 4.2, 1.8); s.half = 6.; s.sunk = .8
    def k_aangan_subah(s, g): s.aangan(g)
    def k_aangan_raat(s, g): s.aangan(g)
    def k_chulha_subah(s, g): s.aangan(g, False)
    def k_chulha_raat(s, g): s.aangan(g, False)
    def items(s, f):
        """(V, N, UV, F, front mip, back mip, translucency, gloss, over) of everything made of paper, rope or pole at frame f."""
        o = []; F = s.F
        for w, off in s.W:
            F.W = [w]
            for p, V, n, l in KG.Film.geo(F, f):
                if hasattr(s, 'hide') and any(t0 > f / 30 + .02 and p['idx'].ravel()[0] == q[0] and w is s.W[1][0] for q, t0 in s.hide): continue
                a, b = texture(p['tex'], l); o.append((cont(V + off), n, p['UV'], p['F'], a, b, p['trans'], p['gloss'], 1. + p['over']))
        def ex(e): V, n, UV, Fc, tx, tr, gl = e; o.append((V, n, UV, Fc, tx[0], tx[1], tr, gl, 1.))
        for w, R in s.rope: ex(F.tube(w.H[min(f, len(w.H) - 1)][R].astype(float), .0045, F.solid((.30, .22, .13)), 5))
        for (x, y), h, r in s.post: z = np.linspace(-.1, h, 26); e = F.tube(np.stack([x + .02 * np.sin(z * 2), 0 * z + y, z], -1), r, F.solid((.34, .22, .10)), 9); ex(e)
        if s.name == 'baarish':
            x, y, z, a, tx_, ty_ = s.boat[f].astype(float); V = s.nV.copy(); ca, sa = np.cos(a), np.sin(a); V = np.c_[V[:, 0] * ca - V[:, 1] * sa, V[:, 0] * sa + V[:, 1] * ca, V[:, 2]]; V[:, 2] += -V[:, 0] * tx_ - V[:, 1] * ty_; V += [x, y, z - .012]; n = normals(V, s.nF); o.append((cont(V), cont(n), s.nUV, s.nF, s.nT[0], s.nT[1], .25, .02, 1.))
        return o
    def draw(s, f, R0, p, fx, w, h, rgb, z, E=None, amb=1., flash=0., mir=None):
        """Into a picture that already has the scene: first the papers' shadow on the wall behind, then the papers."""
        s.pk = cont(s.pr * amb + flash); s.lk = cont(s.LC * s.sunk); KC.set_light(pp(s.L), pp(s.lk), s.SN, pp(s.SM), pp(s.SS), pp(s.SA), pp(s.sb), pp(s.ab), pp(s.pk), s.pr.shape[0]); s.SM[:] = -1e9; s.SA[:] = -1e9; I = s.items(f)
        for i in I: KC.cast(0, pp(i[0]), len(i[0]), pp(i[3]), len(i[3])); KC.cast(2, pp(i[0]), len(i[0]), pp(i[3]), len(i[3]))
        y0 = mir or 0; KC.set_cam(pp(np.concatenate([R0.ravel(), p, [fx, w / 2, (h + y0 if mir is None else s.fullh) / 2 - y0]]).astype(f4))); KC.set_target(w, h, pp(rgb), pp(z))
        if s.wallshadow is not None and mir is None:
            k = np.zeros(z.shape, bool); xs = [q for i in I for q in ()]; u = s.wallrect(R0, p, fx, w, h); sl = (slice(max(0, u[1]), min(h, u[3])), slice(max(0, u[0]), min(w, u[2]))); zz = z.copy(); yw = s.W[0][1][1]; Y, X = np.mgrid[sl]; d0 = (X + .5 - w / 2) / fx; d1 = -(Y + .5 - h / 2) / fx; dy = R0[0][1] * d0 + R0[1][1] * d1 - R0[2][1]; on = np.abs(p[1] + zz[sl] * dy - yw) < .05; q = z[sl]; q[on] = 1e9; other = z < 1e8; keep = z.copy(); z[~np.isfinite(z)] = 1e9
            m = np.zeros_like(z, bool); m[sl] = on; bak = z.copy(); bak[~m] = 0; z[~m] = 0; a = cont(rgb * .62); b = cont(rgb * .38 / 1.); KC.ground(pp(a), pp(b), pp(cont(zz)), w, h, 1); z[:] = zz; z[m] += .006
        for V, n, UV, F, a, b, tr, gl, ov in I:
            if mir is not None: V = V * np.array([1, 1, -1], f4); n = n * np.array([1, 1, -1], f4); ov = -ov
            KC.sheet(pp(V), pp(cont(n)), pp(UV), len(V), pp(F), len(F), pp(a[0]), a[1], a[2], pp(b[0]), b[1], b[2], F_(tr), F_(gl), F_(ov))
    def wallrect(s, R0, p, fx, w, h):
        c = [(-6., s.W[0][1][1], 0.), (.2, s.W[0][1][1], 2.2)]; o = []
        for x in (c[0][0], c[1][0]):
            for z in (c[0][2], c[1][2]): q = R0 @ (np.array([x, c[0][1], z]) - p); o.append((w / 2 + fx * q[0] / -q[2], h / 2 - fx * q[1] / -q[2]))
        o = np.array(o); return int(o[:, 0].min()), int(o[:, 1].min()), int(o[:, 0].max()) + 1, int(o[:, 1].max()) + 1
nrm_ = lambda v: v / np.linalg.norm(v)
