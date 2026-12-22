"""Fire: clay-lamp flames, a wood fire in the stove, its smoke, fireflies. Shapes come from hot gas rising through a turbulent field, not from
pictures. The same flicker that bends a flame also dims and brightens the light it throws (weights -> hawa's light sheets, Radha, papers)."""
from hawa import *
def jhilmil(n, sec, seed, slow=1.3, fast=9.):
    """n flicker curves around 1: slow breathing + quick shiver, as measured flames have (falling spectrum with a bump near 10 Hz)."""
    r = np.random.default_rng(seed); m = int(sec * 60) + 4; f = np.fft.rfftfreq(m, 1 / 60); A = 1 / (1 + (f / slow) ** 2) ** .7 + .35 * np.exp(-((f - fast) / 2.) ** 2); A[0] = 0
    y = np.fft.irfft(np.fft.rfft(r.normal(size=(n, m)), axis=1) * A, m, axis=1); return y / y.std(1, keepdims=True)
def phuhaar(h, w, seed, oct=(4, 9, 20)):
    r = np.random.default_rng(seed); o = np.zeros((h, w), f4)
    for i, k in enumerate(oct): n = r.random((max(2, k * h // w) + 1, k)).astype(f4); n[:, -1] = n[:, 0]; n[-1] = n[0]; o += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * .55 ** i
    return (o - o.mean()) / o.std()
class Aag:
    def __init__(s, F):
        s.F = F; L = G['lamps']; s.D_ = L[L[:, 4] == 0]; s.C_ = L[L[:, 4] == 1]; s.q = LAU; T = SEC + .5; s.jd = jhilmil(max(1, len(s.D_)), T, 3); s.jl = jhilmil(len(s.D_) + 1, T, 4, .9, 6.); s.jb = jhilmil(3, T, 5, .8, 7.); s.nz = phuhaar(512, 256, 9); s.nz2 = phuhaar(512, 256, 10, (3, 7, 15)); r = np.random.default_rng(31)
        s.np_ = 150; s.pr_ = r.random((s.np_, 7)); s.puff = []                                        # smoke puffs: soft clumps cut from the same turbulence
        for i in range(6): y, x = np.mgrid[-1:1:128j, -1:1:128j]; n = phuhaar(128, 128, 40 + i, (3, 6, 12, 25)); s.puff.append(np.clip(np.exp(-(x * x + y * y) * 2.6) * (1 + .55 * n) - .06, 0, 1).astype(f4) * (np.hypot(x, y) < 1))
        s.jn = s.q.get('jugnu', 0); s.jp = np.c_[r.uniform(-6.5, 6, s.jn), r.uniform(1.5, 9, s.jn), r.uniform(.3, 2.9, s.jn)]; s.jr = r.random((s.jn, 8))
    def j(s, A, t): return A[:, min(int(t * 60), A.shape[1] - 1)]
    def jala(s, t):
        """0..1 for every lamp: when it was lit, and how it caught."""
        a, b = s.q.get('jalna', (-9, -9)); t0 = a + (b - a) * s.D_[:, 5]; u = np.clip((t - t0) / .55, 0, 1); return u * u * (3 - 2 * u) * (1 + .35 * np.exp(-((t - t0 - .5) / .2) ** 2) * (t > t0))
    def weights(s, t):
        o = {}
        if s.q.get('diye'): k = s.jala(t); o['_b'] = float(s.q['diye'] * (k * (1 + .055 * s.j(s.jd, t))).mean() * (1 + .012 * s.j(s.jb, t)[2]))
        if s.q.get('chulha'): b = s.j(s.jb, t); o['_c'] = float(s.q['chulha'] * np.clip(1 + .085 * b[0] + .04 * b[1], .6, 1.5))
        return o
    def lau(s, a, z, f, p):
        """Lamp flames (a teardrop that leans with the wind) and the stove fire (tongues of a rising noise field), added as light."""
        t = f / FPS; g = np.zeros((H // 2, W // 2, 3), f4); F = s.F; k = s.jala(t) if s.q.get('diye') else np.zeros(len(s.D_)); jd, jl = s.j(s.jd, t), s.j(s.jl, t); gain = s.q.get('lau_tej', 1.)
        x, y, d, ok = F.px(s.D_[:, :3], p); wx = np.array([wind(s.D_[i:i + 1, 0], s.D_[i:i + 1, 1], np.array([.3]), t)[0][0] for i in range(len(s.D_))]) if len(s.D_) else np.zeros(0)
        for i in np.where(ok & (k > .01) & (x > -60) & (x < W + 60) & (y > -60) & (y < H + 90))[0]:
            h = 1.2 * FX * s.D_[i, 3] * k[i] * (1 + .10 * jd[i]) / d[i]
            if h < 1.5: continue
            R = int(h * 1.5) + 4; X0, Y0 = int(x[i]) - R, int(y[i] - h * .5) - R; ys, xs = np.mgrid[Y0:Y0 + 2 * R, X0:X0 + 2 * R]; v = (y[i] + h * .06 - ys - .5) / h; lean = (np.clip(wx[i] * .22, -.55, .55) + .05 * jl[i]) * h; u = (xs + .5 - x[i] - lean * np.clip(v, 0, 1.2) ** 1.6) / h; vv = np.clip(v, 0, 1); wd = .185 * np.sin(np.pi * vv ** .62) ** .85 * (1 - .25 * vv) + 1e-4; q = np.clip(1.25 - (u / wd) ** 2, 0, 1) * (v > 0) * (v < 1); q = np.minimum(q * 1.6, 1) if h > 6 else q
            core = np.exp(-(u / (wd * .62)) ** 2) * np.exp(-((v - .42) / .30) ** 2); base_ = np.exp(-((v - .06) / .09) ** 2) * q; c = q[..., None] * (np.array([5.2, 2.05, .42]) * (.35 + .75 * vv[..., None] ** .5)) + core[..., None] * q[..., None] * np.array([7.5, 5.2, 2.2]); c *= (1 - .75 * base_[..., None]); c += base_[..., None] * np.array([.10, .22, .9])
            x0, y0, x1, y1 = max(X0, 0), max(Y0, 0), min(X0 + 2 * R, W), min(Y0 + 2 * R, H)
            if x1 <= x0 or y1 <= y0: continue
            sl = (slice(y0, y1), slice(x0, x1)); cc = c[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]; qq = q[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]; vis = (z[sl] > d[i] - .07); a[sl] = a[sl] * (1 - (qq * vis * .85)[..., None]) + (cc * vis[..., None] * gain).astype(f4)
            yc, xc = int(y[i] - h * .4), int(x[i])
            if 0 <= yc < H and 0 <= xc < W and z[yc, xc] > d[i] - .07: cv2.circle(g, (xc // 2, yc // 2), max(1, int(h * .22)), tuple(float(v) for v in np.array([1., .42, .10]) * k[i] * (1 + .1 * jd[i])), -1, cv2.LINE_AA)
        for i, (X, Y, Z_, h0, *_ ) in enumerate(s.C_):
            if not s.q.get('aag'): continue
            x_, y_, d_, ok = (v[0] for v in F.px(np.array([[X, Y, Z_]]), p)); b = s.j(s.jb, t); h = FX * h0 / d_ * s.q['aag']; w = h * .95; n, m = int(h * 1.25), int(w * 1.3); X0, Y0 = int(x_ - m / 2), int(y_ - h * 1.12); ys, xs = np.mgrid[0:n, 0:m].astype(f4); v = 1 - ys / (h * 1.12); u = (xs - m / 2) / (w / 2); sp = 1.55
            N = lambda A, su, sv, vel: cv2.remap(A, ((u * su + 1.3) * 60 % 255).astype(f4), (((1 - v) * sv * 90 + t * vel * 90) % 511).astype(f4), cv2.INTER_LINEAR); n1 = N(s.nz, .9, 1.1, sp); n2 = N(s.nz2, 1.7, 1.6, sp * 1.45); u2 = u + (.20 * n2 + .06 * b[1]) * np.clip(v, 0, 1) ** .8
            sh = 1.32 - (np.abs(u2) / (.95 * (1 - np.clip(v, 0, 1)) ** .5 + .03)) ** 2. - 1.05 * np.clip(v, 0, 1) + .62 * n1 * (.25 + 1.1 * v); T_ = np.clip(sh, 0, 1.2) * np.clip((v + .02) / .26, 0, 1) ** .8 * (v < 1); c = np.stack([T_ ** 1.1 * 3.4, T_ ** 1.6 * 1.32, T_ ** 4.2 * .16], -1) * (1 + .12 * b[0]); x0, y0, x1, y1 = max(X0, 0), max(Y0, 0), min(X0 + m, W), min(Y0 + n, H)
            if x1 <= x0 or y1 <= y0: continue
            sl = (slice(y0, y1), slice(x0, x1)); cc = cv2.GaussianBlur(c.astype(f4), (0, 0), max(.6, h * .008))[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]; vis = (z[sl] > d_ - .16).astype(f4)[..., None]; al_ = np.clip(cv2.GaussianBlur(T_.astype(f4), (0, 0), max(.6, h * .010))[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] * 1.7, 0, 1)[..., None] * vis * s.q.get('aag_ghana', .85); a[sl] = a[sl] * (1 - al_) + cc * vis * s.q.get('aag_tej', 1.); g[y0 // 2:y0 // 2 + (y1 - y0) // 2, x0 // 2:x0 // 2 + (x1 - x0) // 2] += (cc * vis)[::2, ::2][:(y1 - y0) // 2, :(x1 - x0) // 2] * .035
            r = np.random.default_rng(90 + i); q = r.random((26, 6))                                        # sparks
            for e in q: u_ = (t * (.35 + .5 * e[0]) + e[1]) % 1; P = np.array([[X + .10 * (e[2] - .5) + .16 * np.sin(u_ * 9 + e[3] * 6) * u_, Y - .1 + .1 * e[4], Z_ + .12 + 1.5 * u_ ** .9]]); xx, yy, dd, _ = (v[0] for v in F.px(P, p)); I = (1 - u_) ** 1.5 * (e[5] > .45) * s.q.get('chingari', 1.); 0 <= xx < W - 2 and 0 <= yy < H - 2 and z[int(yy), int(xx)] > dd - .4 and a.__setitem__((slice(int(yy), int(yy) + 2), slice(int(xx), int(xx) + 2)), a[int(yy):int(yy) + 2, int(xx):int(xx) + 2] + np.array([5., 1.8, .3], f4) * I)
        if s.jn:                                                             # fireflies: a slow double blink, a wandering path
            e = s.jr; P = s.jp + np.c_[.6 * np.sin(t * (.25 + .4 * e[:, 0]) + e[:, 1] * 6.3), .4 * np.sin(t * (.2 + .3 * e[:, 2]) + e[:, 3] * 6.3), .25 * np.sin(t * (.5 + .5 * e[:, 4]) + e[:, 5] * 6.3)]; ph = (t / (2.2 + 1.6 * e[:, 6]) + e[:, 7]) % 1; I = np.exp(-((ph - .3) / .09) ** 2) + .6 * np.exp(-((ph - .52) / .07) ** 2); x, y, d, ok = F.px(P, p)
            for i in np.where(ok & (I > .03) & (x > 2) & (x < W - 3) & (y > 2) & (y < H - 3))[0]:
                if z[int(y[i]), int(x[i])] > d[i]: r_ = max(1.1, FX * .0045 / d[i]); cv2.circle(g, (int(x[i] / 2), int(y[i] / 2)), 2, (.5 * I[i], .8 * I[i], .12 * I[i]), -1, cv2.LINE_AA); lay = np.zeros((15, 15), f4); yy, xx = np.mgrid[-7:8, -7:8]; m = np.exp(-(xx ** 2 + yy ** 2) / (2 * r_ ** 2)); Y_, X_ = int(y[i]), int(x[i]); sl = (slice(max(0, Y_ - 7), Y_ + 8), slice(max(0, X_ - 7), X_ + 8)); q = a[sl]; a[sl] = q + (m[:q.shape[0], :q.shape[1], None] * np.array([1.6, 2.6, .35]) * I[i]).astype(f4)
        far = cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(g, (0, 0), 3), (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 9); gl = cv2.GaussianBlur(g, (0, 0), 5) + cv2.resize(far, (W // 2, H // 2), interpolation=cv2.INTER_CUBIC) * 3.2; return a + np.maximum(cv2.resize(gl, (W, H)), 0) * s.q.get('halo', .5)
    def dhuaan(s, a, z, f, p, Q):
        """Smoke from the stove: puffs that rise, widen, slow down and drift with the wind; lit by the sky, and from below by the fire."""
        if not s.q.get('dhuaan') or not len(s.C_): return a
        t = f / FPS; F = s.F; X, Y, Z_ = s.C_[0, :3]; life = 5.2; e = s.pr_; u = ((t / life) + e[:, 0]) % 1; born = t - u * life; dr = np.array([(F.drift(max(t, 0)) - F.drift(max(b, 0)))[0] + min(b, 0) * -Q['hawa'] * .9 for b in born]); P = np.c_[X + .30 * (e[:, 1] - .5) + dr * .30 * u ** .6 + .22 * np.sin(u * 5 + e[:, 2] * 6.3 + t * .4) * u, Y + .05 + .25 * (e[:, 3] - .5) + .15 * np.sin(u * 4 + e[:, 4] * 6.3) * u, Z_ + .30 + 3.1 * u ** .72]; R = .10 + .62 * u ** .8; al = s.q['dhuaan'] * np.clip(u / .08, 0, 1) * (1 - u) ** 1.3 * (.5 + .5 * e[:, 5]); x, y, d, ok = F.px(P, p); w_ = s.weights(t).get('_c', 0.); lay = np.zeros((H // 2, W // 2, 4), f4); up = F.pr[10:36, 34:62].mean((0, 1)) * .62; zz = z[::2, ::2]
        for i in np.argsort(-d):
            r = FX * R[i] / d[i] / 2
            if not ok[i] or r < 2: continue
            n = int(2 * r) + 2; m = cv2.warpAffine(s.puff[int(e[i, 6] * 5.99)], cv2.getRotationMatrix2D((64, 64), 360 * e[i, 2] + 50 * (e[i, 4] - .5) * t, 1.), (128, 128)); m = cv2.resize(m, (n, n), interpolation=cv2.INTER_LINEAR); x0, y0 = int(x[i] / 2 - r), int(y[i] / 2 - r); a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W // 2, x0 + n), min(H // 2, y0 + n)
            if a1 <= a0 or b1 <= b0: continue
            sl = (slice(b0, b1), slice(a0, a1)); q = m[b0 - y0:b1 - y0, a0 - x0:a1 - x0] * al[i] * np.clip((zz[sl] - d[i] + .5) / .8, 0, 1); q = q[..., None]; c = up + (SUNC * s.q.get('dhoop', .30)) * (P[i, 2] > 1.4) + np.array([1.1, .42, .12]) * w_ * .30 * np.exp(-(P[i, 2] - .3) / .55); lay[sl] = lay[sl] * (1 - q) + np.concatenate([c * np.ones_like(q), np.ones_like(q)], -1) * q
        lay = cv2.resize(lay, (W, H)); return a * (1 - lay[..., 3:]) + lay[..., :3]
