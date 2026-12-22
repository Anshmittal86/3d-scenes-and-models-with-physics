"""Puts one frame together, all in scene-linear light: trees and ground (moved by hawa.py) > water > paper > air (fog by real distance) >
Radha (lit by this sky and sun) > what falls (petals, straw, rain, snow) > camera (depth of field, bloom, film curve)."""
from hawa import *
from raushni import shade
import kagaz_ka_kaam as KK
import aag
def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
class Film:
    def __init__(s, radha=True):
        from scipy.spatial import cKDTree
        s.o = {n[:-4]: np.load(f'{D}/{n}', mmap_mode='r') for n in os.listdir(D) if n.endswith('.npy')}; s.c = dict(np.load(D + '/col.npz')); s.L = cont(cv2.imread(D + '/lut.png', -1)[..., ::-1].astype(f4) / 65535); s.L = cont(s.L[::-1].reshape(40, 40, 40, 3)); s.pr0 = s.pr = cont(exr(D + '/probe.exr')[..., :3]); s.prt = {t: cont(exr(f'{D}/probe{t}.exr')[..., :3]) for t in TAGS if os.path.exists(f'{D}/probe{t}.exr')}
        s.gof = {}; a = 0
        for k in IM:
            if base(k.split('|')[1]) in ('ghaas', 'sarkanda'): s.gof[k] = a; a += len(IM[k])
        s.kof = {}; a = 0
        for k in IM:
            if 'kamalpatte' in k: s.kof[k] = a; a += len(IM[k])
        s.cell = np.array([[x, y] for x in np.arange(-66, 67, 6) for y in np.arange(28, 78, 6)], float); t = cKDTree(s.cell); s.cw = {}
        def near(P): d, i = t.query(P, k=4); w = 1 / (d + .5) ** 2; return i, w / w.sum(1, keepdims=True)
        for k in IM:
            if '|grove|' in k: s.cw[k] = near(IM[k].reshape(-1, 3, 4)[:, :2, 3])
        if 'grovewood' in MV: s.cw['w'] = near(MV['grovewood'][:, :2])
        s.palm = [n for l, n in MESH if base(n) == 'palm']; s.pw = [n for l, n in MESH if base(n) == 'palmwood']; s.sid = {k: G['idx|' + k.split('|')[1]] for k in IM if '|patte' in k}; s.tk = G['Tk']
        s.rgb = np.empty((H * SS, W * SS, 3), f4); s.z = np.empty((H * SS, W * SS), f4); s.e = np.zeros((H * SS, W * SS), f4); s.wet = Q.get('paani')
        if s.wet: s.my = int(H * .46); s.mr = np.empty(((H - s.my) * SS, W * SS, 3), f4); s.mz = np.empty(((H - s.my) * SS, W * SS), f4); s.me = np.zeros_like(s.mz)
        r = np.random.default_rng(8); s.waves = []
        for l in np.geomspace(.10, 1.3, 26): k = TAU / l; a = r.normal(.12, .75); s.waves.append((k * np.cos(a), k * np.sin(a), .0040 * l ** .95 * r.uniform(.5, 1.4), r.random() * TAU, np.sqrt(9.81 * k + 7.3e-5 * k ** 3)))
        pl = sheet('plate'); s.pl = pl; hy = int(H / 2 - FX * (R0[1] @ [0, 1, 0]) / max(1e-3, -(R0[2] @ [0, 1, 0]))); s.hy = hy; s.hor = pl[max(0, hy - 60):max(4, hy - 8), :, :3].mean((0, 1)); s.lit = float(s.pr[38:58, 38:58].mean()); top = s.pr[6:30, 34:62].mean((0, 1)); m_ = s.hor.mean(); s.hor = (s.hor / m_ * min(m_, 1.15 * float(top.mean()))).astype(f4)      # air never glows brighter than the open sky overhead
        S_ = R0 @ SUN; s.Lc = np.array([S_[0], S_[1], S_[2]]); s.sunpx = (W / 2 + FX * S_[0] / -S_[2], H / 2 - FX * S_[1] / -S_[2]) if S_[2] < -.05 else None
        Y, X = np.mgrid[0:H, 0:W].astype(f4); s.dx, s.dy = (X + .5 - W / 2) / FX, -(Y + .5 - H / 2) / FX; dl = np.sqrt(1 + s.dx ** 2 + s.dy ** 2); s.dl = dl; s.wz = (R0[0][2] * s.dx + R0[1][2] * s.dy - R0[2][2]); s.wx = (R0[0][0] * s.dx + R0[1][0] * s.dy - R0[2][0]); cs = np.clip((s.dx * s.Lc[0] + s.dy * s.Lc[1] - s.Lc[2]) / dl, 0, 1); s.phase = (.35 * cs ** 5 + .65 * cs ** 26).astype(f4)
        s.fn = [s.badal(r) for i in range(3)]
        rr = np.hypot((X - W / 2) / W, (Y - H / 2) / H * .8); s.vig = (1 - .62 * np.clip(rr - .33, 0, 1) ** 1.3)[..., None].astype(f4); s.K = KK.Kaam(name, Q, G, s.pr, D); s.K.fullh = H * SS; s.radha = radha and os.path.isdir(f'{HERE}/radha/{name}/c'); s.rng = np.random.default_rng(77); s.parts(); s.aag = aag.Aag(s) if LAU else None
    @staticmethod
    def badal(r):
        """Soft drifting patches of every size, seamless from left to right."""
        F = np.fft.rfft2(r.normal(size=(1024, 2048))); ky = np.fft.fftfreq(1024)[:, None] * 1.7; kx = np.fft.rfftfreq(2048)[None]; k = np.hypot(kx, ky); k[0, 0] = 1; n = np.fft.irfft2(F * k ** -1.75 * (k > .0012), (1024, 2048)); return (.5 + n / n.std() * .16).astype(f4)
    def fl(s, t): return sum(a * np.exp(-np.maximum(t - t0, 0) / .055) * (t >= t0 - 1e-6) for t0, a in Q.get('bijli', ())) if FL else 0.
    def weights(s, t):
        """How bright each extra light is right now: lightning, or lamps and fire with their own flicker."""
        if LAU: return {k: v for k, v in s.aag.weights(t).items() if k in TAGS and v > .002}
        fl = s.fl(t); return {'_b': fl} if fl > .01 else {}
    # ---- the scene geometry ----
    def verts(s, n, f):
        V = MV[n]; o = s.o; b = base(n)
        if b in ('T0', 'T1', 'T2', 'T3'): return cont(V + np.repeat(o['d' + b][f].astype(f4).reshape(-1, 3), int(s.tk[int(b[1])]), 0))
        if b == 'grovewood': i, w = s.cw['w']; q = (o['dC'][f][i] * w[..., None]).sum(1); a = V.copy(); a[:, :2] += q * np.clip(V[:, 2:] / 7, 0, 2) ** 1.5; return a
        def sway(q): a = V.copy(); a[:, :2] += q * np.clip((V[:, 2:] - .5) / 7., 0, 2) ** 1.7; return a
        if n in s.pw: return sway(o['dP'][f][s.pw.index(n)])
        if n in s.palm: j = s.palm.index(n); a = sway(o['dP'][f][j]); c = V.reshape(34, -1, 3); ct = c[:, :2].mean((0, 1)); r = np.linalg.norm(c - ct, axis=-1, keepdims=True); q = o['dF'][f][j * 34:j * 34 + 34][:, None]; k = (r / 2.2) ** 2; b2 = np.concatenate([q * k * .5, -.22 * np.abs(q[..., :1]) * k * (.4 + np.sin(np.arange(34) * 1.7)[:, None, None])], -1); return cont(a + b2.reshape(-1, 3))
        return V
    def scene(s, f, tag=''):
        t = f / FPS; o = s.o; wt = s.weights(t)
        for ly in LAYERS:
            tx = sheet(ly)
            for tg, g in wt.items(): tx = cv2.scaleAdd(sheet(ly + tg), g, tx); tx[..., 3] = sheet(ly)[..., 3]
            C.set_tex(p_(tx), W, H); s.keep = tx
            def col(k):
                c = s.c['c' + k]
                for tg, g in wt.items(): c = c + g * s.c[f'c{tg}' + k] if f'c{tg}' + k in s.c else c
                return cont(c)
            for l, n in MESH:
                if l == ly: mesh(n, s.verts(n, f), col('m|' + n), s.c['vm|' + n], 1 if s.wet else 0)
            for l, a, c, kd, nt, n1 in INST:
                if l != ly: continue
                k = f'inst|{a}|{c}'; N = len(IM[k]); b = base(a)
                if b.startswith('patte'): d = o['dS'][f][s.sid[k]].astype(f4)
                elif b in ('ghaas', 'sarkanda'): g = o['dG'][f][s.gof[k]:s.gof[k] + N].astype(f4); hh = .30 if b == 'ghaas' else 1.; sc = np.linalg.norm(IM[k][:, [2, 6, 10]], axis=1) * hh; d = np.c_[np.zeros((N, 3), f4), g * .8, 0 * sc, 1 / np.maximum(sc, .1) * (1 if b == 'ghaas' else .7)]
                elif b == 'grove': i, w = s.cw[k]; z = IM[k][:, 11:12]; q = (o['dC'][f][i] * w[..., None]).sum(1) * np.clip(z / 7, 0, 2) ** 1.5; d = np.c_[q, -.2 * np.abs(q[:, :1]), -q[:, 1] * .3, q[:, 0] * .3, 0 * z, .05 + .4 * np.abs(q[:, :1])]
                elif b == 'kamalpatte': d = o['dK'][f][s.kof[k]:s.kof[k] + N]
                else: d = np.zeros((N, 7), f4)
                inst(kd, nt, n1, c, IM[k], cont(d), t, len(a) * 31 + ord(c[-1]), col('i|' + a + '|' + c), s.c['vi|' + a + '|' + c], 0 if (b == 'kamalpatte' or not s.wet) else 1)
    # ---- what falls ----
    def parts(s):
        r = s.rng; box = np.array([[-9, 9], [-1.9, 15], [0, 7.]]); s.box = box; U = lambda n: r.random((n, 3)) * (box[:, 1] - box[:, 0]) + box[:, 0]; g = Q.get('girta')
        if g: s.g0 = U(g[1]); s.ga = r.random((g[1], 6))
        if Q.get('barsaat'): s.b0 = U(5200) ; s.b0[:, 1] = -1.9 + 17 * r.random(5200) ** 1.8; s.ba = r.random(5200)
        if Q.get('himpaat'): s.h0 = U(15000); s.h0[:, 1] = -1.9 + 17 * r.random(15000) ** 1.25; s.ha = r.random((15000, 5))
        ts = np.arange(0, SEC + .01, .02); u = np.array([wind(np.array([0.]), np.array([4.]), np.array([2.]), t) for t in ts])[:, :, 0]; s.ti, s.wi = ts, np.cumsum(u, 0) * .02
    def drift(s, t): return np.array([np.interp(t, s.ti, s.wi[:, 0]), np.interp(t, s.ti, s.wi[:, 1])])
    def wrap(s, P): b = s.box; q = P.copy(); q[:, 0] = (q[:, 0] - b[0, 0]) % (b[0, 1] - b[0, 0]) + b[0, 0]; q[:, 2] = (q[:, 2] - b[2, 0]) % (b[2, 1] - b[2, 0]) + b[2, 0]; return q
    def px(s, P, p): c = (P - p) @ R0.T; d = -c[:, 2]; k = d > .25; dd = np.maximum(d, .25); return W / 2 + FX * c[:, 0] / dd, H / 2 - FX * c[:, 1] / dd, d, k
    def rain(s, f, p, zm, d0=0., d1=99.):
        """Streaks as long as the shutter saw them; three layers: far veil, middle, soft drops at the lens. Returns one mask per light."""
        t = f / FPS; lay = [np.zeros((H, W), np.uint8) for _ in range(3)]; v = 7.5 + 2 * s.ba; wn = s.drift(t); wv = (s.drift(t + .02) - s.drift(t - .02)) / .04 if t > .02 else np.array([Q['hawa'], 0]); q = s.b0.copy(); q[:, 0] += wn[0] * .8; q[:, 1] += 0; q[:, 2] -= v * t; q = s.wrap(q); sh = 1 / 42.; q2 = q + np.c_[0 * v + wv[0] * .8 * sh, 0 * v, -v * sh]; x, y, d, k = s.px(q, p); x2, y2, d2, k2 = s.px(q2, p); k = k & k2 & (d >= d0) & (d < d1) & (x > -80) & (x < W + 80) & (y > -200) & (y < H + 200)
        for i in np.where(k)[0]:
            X, Y = int(np.clip((x[i] + x2[i]) / 2, 0, W - 1)), int(np.clip((y[i] + y2[i]) / 2, 0, H - 1))
            if d[i] > zm[Y, X]: continue
            b = 0 if d[i] > 6 else 1 if d[i] > 2.2 else 2; w_ = FX * .0011 / d[i]; a = min(1., w_ / 1.) * (.75 if b == 0 else .62 if b == 1 else .34); cv2.line(lay[b], (int(x[i] * 16), int(y[i] * 16)), (int(x2[i] * 16), int(y2[i] * 16)), int(255 * a), max(1, int(round(w_))), cv2.LINE_AA, 4)
        m = lay[0].astype(f4) + lay[1] + cv2.GaussianBlur(lay[2], (0, 0), 2.6).astype(f4) * 1.5; return np.clip(m / 255, 0, 1)
    def snow(s, f, p, zm, d0=0., d1=99.):
        t = f / FPS; a = np.zeros((H // 1, W // 1), np.uint8); nb = np.zeros((H // 2, W // 2), np.uint8); wn = s.drift(t); q = s.h0.copy(); h = s.ha; q[:, 0] += wn[0] * .75 + .22 * np.sin(TAU * (h[:, 0] * .5 + .25) * t + h[:, 1] * 6.3) + .10 * np.sin(TAU * 1.1 * t + h[:, 2] * 6.3); q[:, 1] += .15 * np.sin(TAU * (h[:, 1] * .4 + .2) * t + h[:, 3] * 6.3); q[:, 2] -= (.75 + .5 * h[:, 4]) * t; q = s.wrap(q); x, y, d, k = s.px(q, p); k &= (d >= d0) & (d < d1) & (x > -30) & (x < W + 30) & (y > -30) & (y < H + 30)
        for i in np.where(k)[0]:
            X, Y = int(np.clip(x[i], 0, W - 1)), int(np.clip(y[i], 0, H - 1))
            if d[i] > zm[Y, X]: continue
            r = FX * (.0045 + .0050 * h[i, 2]) / d[i]; co = 7.5 * abs(1 / d[i] - 1 / 3.2) * 4.; R = np.sqrt(r * r + co * co); al = np.clip((r / R) ** 2 * 1.25, 0, 1) * min(1, r / .7)
            if R > 7: cv2.circle(nb, (int(x[i] * 8), int(y[i] * 8)), int(R * 8), int(255 * min(.30, al * 1.1)), -1, cv2.LINE_AA, 4)
            else: cv2.circle(a, (int(x[i] * 16), int(y[i] * 16)), int(max(R, .75) * 16), int(255 * min(1, al)), -1, cv2.LINE_AA, 4)
        return np.clip((a.astype(f4) + cv2.resize(cv2.GaussianBlur(nb, (0, 0), 3.5), (W, H)).astype(f4)) / 255, 0, 1)
    def tumble(s, f, p, zm, a, amb_):
        """Petals, leaves, straw: small bent plates that turn as they fall."""
        kind, n = Q['girta']; t = f / FPS; g = s.ga; wn = s.drift(t); q = s.g0.copy(); sp = dict(pankh=.75, baanspatte=.55, tinke=.35)[kind] * (.7 + .6 * g[:, 0]); q[:, 0] += wn[0] * (.55 if kind != 'tinke' else .85) + .25 * np.sin(TAU * (.3 + .4 * g[:, 1]) * t + g[:, 2] * 6.3); q[:, 1] += .2 * np.sin(TAU * .4 * t + g[:, 3] * 6.3); q[:, 2] -= sp * t; q = s.wrap(q); x, y, d, k = s.px(q, p); L_, W_ = dict(pankh=(.030, .022), baanspatte=(.075, .011), tinke=(.030, .0045))[kind]; base_ = dict(pankh=(.80, .085, .015), baanspatte=(.50, .40, .14), tinke=(.34, .25, .13))[kind]
        lay = np.zeros((H, W, 3), np.uint8); al = np.zeros((H, W), np.uint8); far = [None, None]
        for i in np.where(k & (x > -60) & (x < W + 60) & (y > -60) & (y < H + 60))[0]:
            X, Y = int(np.clip(x[i], 0, W - 1)), int(np.clip(y[i], 0, H - 1))
            if d[i] > zm[Y, X] or d[i] < .8: continue
            w0 = TAU * (.6 + 1.6 * g[i, 4]) * (2.2 if kind == 'tinke' else 1); a1, a2, a3 = w0 * t + g[i, 5] * 6.3, .7 * w0 * t + g[i, 1] * 6.3, .4 * w0 * t + g[i, 2] * 6.3; e1 = np.array([np.cos(a1) * np.cos(a3), np.sin(a1) * np.cos(a3), np.sin(a3)]); e2 = np.cross(e1, [np.cos(a2), np.sin(a2), .5]); e2 /= np.linalg.norm(e2) + 1e-6; nn = np.cross(e1, e2); lt = .55 + .45 * abs(nn[2]) + (1.1 * max(0, abs(nn @ SUN)) if kind != 'tinke' else .2)
            sc = .75 + .6 * g[i, 0]; u = np.array([-1, -.45, .35, 1, .35, -.45]) * L_ * sc; v = np.array([0, .8, 1, 0, -1, -.8]) * W_ * sc * .5; P = q[i] + u[:, None] * e1 + v[:, None] * e2 + (u[:, None] ** 2) * nn * 9; xx, yy, dd, _ = s.px(P, p); poly = np.stack([xx, yy], -1); c = np.array(base_) * lt * (.75 + .5 * g[i, 3]); cc = tuple(int(v) for v in np.clip(255 * (np.clip(c / 1.6, 0, 1)) ** (1 / 2.2), 0, 255)); cv2.fillConvexPoly(lay, (poly * 16).astype(np.int32), cc, cv2.LINE_AA, 4); cv2.fillConvexPoly(al, (poly * 16).astype(np.int32), 255, cv2.LINE_AA, 4)
        m = al.astype(f4)[..., None] / 255; col = (lay.astype(f4) / 255) ** 2.2 * 1.6 / np.maximum(m, .04) ** 1.2; return a * (1 - m) + np.minimum(col, 2) * m * amb_
    # ---- one frame ----
    def frame(s, f):
        ss = SS; w, h = W * ss, H * ss; t = f / FPS; cam(0); p = cam(1, f, ss); fl = s.fl(t); C.set_drift(F_(.0016 * t * Q.get('chaal', 6.))); bolt = np.array([.72, .82, 1.], f4)
        if s.wet:
            s.mz[:] = 1e9; C.set_target(w, h, s.my * ss, p_(s.mr), p_(s.mz), p_(s.me), 1, 2); s.scene(f); C.set_tex(p_(sheet('plate')), W, H); C.fill_sky(); s.K.draw(f, R0, p, FX * ss, w, (H - s.my) * ss, s.mr, s.mz, flash=.5 * fl, mir=s.my * ss)
        s.z[:] = 1e9; C.set_target(w, h, 0, p_(s.rgb), p_(s.z), p_(s.e), 0, 2); s.scene(f); C.set_tex(p_(sheet('plate')), W, H); C.fill_sky()
        if LAU:
            s.pr = s.pr0.copy()
            for tg, g in s.weights(t).items(): s.pr = s.pr + g * s.prt[tg]
            s.pr = s.K.pr = cont(s.pr)
        if fl > .01: k = s.z > 1e8; s.rgb[k] += (bolt * .55 * fl).astype(f4)
        if s.wet:
            hh = cont(s.o['h'][f]); dx = (GX[1] - GX[0]) / (NX - 1); gx, gy = cv2.Sobel(hh, cv2.CV_32F, 1, 0, scale=1 / (8 * dx)), cv2.Sobel(hh, cv2.CV_32F, 0, 1, scale=1 / (8 * dx)); wv = np.array([(a, b, c, (ph - om * t) % TAU) for a, b, c, ph, om in s.waves], f4); X, Y = np.meshgrid(np.linspace(GX[0], GX[1], 64), np.linspace(GX[2], GX[3], 32)); wa = sum(np.hypot(*wind(X, Y, 0 * X + .3, t - .25 * i)) for i in range(1, 7)) / 6; am = cont(.10 + .30 * np.clip(wa / 4., 0, 1.4) ** 1.4)
            C.set_target(w, h, 0, p_(s.rgb), p_(s.z), p_(s.e), 0, 2); body = np.array([.007, .013, .011], f4) * (1 + 2 * fl)
            C.water(p_(cont(G['gr'])), G['gr'].shape[1], G['gr'].shape[0], p_(cont(G['grb'])), p_(gx), p_(gy), NX, NY, p_(np.array(GX, f4)), len(wv), p_(wv), p_(am), p_(s.mr), p_(s.mz), p_(s.me), w, (H - s.my) * ss, s.my * ss, p_(cont(SUN)), F_(0.), p_(cont(SUNC)), p_(cont(body)))
        s.K.draw(f, R0, p, FX * ss, w, h, s.rgb, s.z, flash=.5 * fl)
        a = np.empty((H, W, 3), f4); C.down2(p_(s.rgb), w, h, 3, p_(a)); z = np.minimum(s.z[::ss, ::ss], s.z[1::ss, 1::ss]).copy()
        # the air: optical depth along each ray through a layer that thins out with height, patchy and drifting
        den, hs, br, gl, pat = Q['dhund']; dist = np.minimum(z, 500) * s.dl; dz = np.minimum(z, 500) * s.wz; q = dz / hs; od = den * dist * np.where(np.abs(q) < 1e-3, 1, (1 - np.exp(-np.clip(q, -3, 60))) / np.where(np.abs(q) < 1e-3, 1, q)) * np.exp(-max(p[2], 0) / hs)
        if pat:
            sp = 34 * Q.get('chaal', 6.) / 6 * (Q['hawa'] ** .5 + .4); no = 0
            for i, (sc, dd, v) in enumerate(((1.0, 5., 2.6), (.75, 12., 1.4), (.6, 30., .7))): n = s.fn[i]; x0 = (t * sp * v + 300 * i) ; mx = ((np.arange(W) * sc + x0 * sc - (p[0] - P0[0]) * FX / dd * sc) % 2046).astype(f4); my = np.clip(np.arange(H) * sc * 1.3 % 1020, 0, 1022).astype(f4); m = cv2.remap(n, np.tile(mx, (H, 1)), np.tile(my[:, None], (1, W)), cv2.INTER_LINEAR); no = no + (m - .5) * 2 * smooth(dist, dd * .3, dd * 1.2)
            od = od * np.clip(1 + pat * no * 1.5, .15, 3.)
        T = np.exp(-od)[..., None].astype(f4); fc = s.hor * br * (1 + (.6 * gl * s.phase)[..., None] * np.minimum(SUNC / max(SUNC.max(), 1e-6), 1).astype(f4) * 1.3) + bolt * fl * .30; a = a * T + fc * (1 - T); s.fc = fc
        if Q['kiran'] and s.sunpx: a = s.rays(a, z, T)
        if s.aag: a = s.aag.dhuaan(a, z, f, p, Q)
        lit = s.lit
        # depth of field behind her
        if s.radha: bl = cv2.GaussianBlur(a, (0, 0), Q['dof']); k = smooth(z, 4.5, 14)[..., None] * .85; kn = 1 - smooth(z, 1.4, 2.4)[..., None]; k = np.maximum(k, kn * .9); a = a * (1 - k) + bl * k
        if s.aag: a = s.aag.lau(a, z, f, p)
        if s.radha: A, al = s.her(f, p, fl)
        if Q.get('girta'): a = s.tumble(f, p, z, a, lit + .25)
        if Q.get('barsaat'): m = s.rain(f, p, z, 2.7)[..., None]; rc = s.hor * .85 + bolt * fl * .8; a = a * (1 - .42 * m) + rc * .42 * m; s.splash(a, f, p, z, lit, fl)
        if Q.get('himpaat'): sc = s.pr[4:20, 40:56].mean((0, 1)) * 1.05; m = s.snow(f, p, z, 2.7)[..., None]; a = a * (1 - .88 * m) + sc * .88 * m
        if s.radha:
            sf = cv2.GaussianBlur(cv2.resize(al, (W // 4, H // 4)), (0, 0), 9); a = a * (1 - .10 * cv2.resize(sf, (W, H))[..., None]); a = a * (1 - al[..., None]) + A * al[..., None]
        if Q.get('barsaat'): m = s.rain(f, p, z, 0, 2.7)[..., None]; a = a * (1 - .42 * m) + rc * .42 * m
        if Q.get('himpaat'): m = s.snow(f, p, z, 0, 2.7)[..., None]; a = a * (1 - .8 * m) + sc * .8 * m
        return s.finish(a, f, t, fl)
    def splash(s, a, f, p, z, lit, fl):
        r = np.random.default_rng(f // 1); lay = np.zeros((H, W), np.uint8)
        q = s.o['boond'][f]; q = q[q[:, 0] < 1e5]
        if len(q):
            P = np.c_[q, 0 * q[:, 0] + .01]; x, y, d, k = s.px(P, p)
            for i in np.where(k & (d < 7) & (y < H) & (x > 0) & (x < W))[0]:
                if d[i] < z[int(y[i]), int(x[i])] + .3: h_ = FX * r.uniform(.012, .035) / d[i]; cv2.line(lay, (int(x[i] * 16), int(y[i] * 16)), (int((x[i] + r.normal(0, 1)) * 16), int((y[i] - h_) * 16)), int(130 * min(1, 3 / d[i])), 1, cv2.LINE_AA, 4)
        m = lay.astype(f4)[..., None] / 255 * .8; a[:] = a * (1 - m) + (s.hor * .9 + .2 * fl) * m
    def rays(s, a, z, T):
        k = 4; sx, sy = f4(s.sunpx[0] / k), f4(s.sunpx[1] / k); ws, hs = W // k, H // k; m = cv2.resize((z > 60).astype(f4) * np.minimum(a.max(-1) / (s.lit * 4), 1.), (ws, hs), interpolation=cv2.INTER_AREA); Y, X = np.mgrid[0:hs, 0:ws].astype(f4); m = m * (.15 + .85 * np.exp(-((X - sx) ** 2 + (Y - sy) ** 2) / (2 * (170) ** 2))); o = m.copy(); step = .90
        for i in range(5): sc = f4(1 - (1 - step) * .5 ** (4 - i)); o = .5 * (o + cv2.remap(o, sx + (X - sx) * sc, sy + (Y - sy) * sc, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
        for sc in (f4(.93), f4(.82), f4(.66)): o = .5 * (o + cv2.remap(o, sx + (X - sx) * sc, sy + (Y - sy) * sc, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
        o = cv2.resize(cv2.GaussianBlur(o, (0, 0), 1.5), (W, H)); c = SUNC / SUNC.max(); near_ = 1 - np.exp(-np.minimum(z, 40) * s.dl / 14); return a + (o * near_)[..., None] * c.astype(f4) * Q['kiran'] * s.lit * 1.1
    def her(s, f, p, fl):
        r = Q['radha']; d = f'{HERE}/radha/{name}'; i = min(f, len(os.listdir(d + '/c')) - 1); c, n = cv2.imread(f'{d}/c/{i:04d}.png', -1), cv2.imread(f'{d}/n/{i:04d}.png', -1); k = r['s'] * r['d'] / (r['d'] - .55 * (p[1] - P0[1])); x = r['x'] - (p[0] - P0[0]) * FX / r['d'] * .8; M_ = np.float32([[k, 0, x - 960 * k], [0, k, r['bot'] - 1080 * k + (k - r['s']) * 300]])
        c, n = (cv2.warpAffine(q, M_, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR) for q in (c, n)); t = f / FPS; dp = .55 + .45 * np.sin(1.3 * t + .6) * np.sin(2.1 * t) if name == 'dhoop' else .9
        if s.aag and 'jalna' in LAU: kj = float(np.minimum(s.aag.jala(t), 1).mean()); r = dict(r, kg=r['kg'] * (.30 + .85 * kj), tej=r['tej'] * (.80 + .22 * kj))      # she brightens as the lamps are lit
        A, al = shade(c, n, s.pr, s.Lc, SUNC.astype(f4), r, dp, fl * .85); T = .97 if name != 'kohra' else .955; A = A * T + s.fc * (1 - T); return A, np.clip(al, 0, 1)
    def finish(s, a, f, t, fl):
        a = cont(np.maximum(a, 0) * Q.get('ujala', 1.)); C.lut(p_(a), H * W, p_(s.L), 40); a = np.clip(a, 0, 1); q = cv2.resize(np.clip(a - .60, 0, 1), (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(q, (0, 0), 7) * .7 + cv2.GaussianBlur(q, (0, 0), 34) * .9; a = 1 - (1 - a) * (1 - np.clip(cv2.resize(b, (W, H)) * Q['bloom'], 0, 1))
        L = a.mean(-1, keepdims=True); a = np.clip((L + (a - L) * Q['sat']) * np.array(Q['warm'], f4), 0, 1); g = .45; c = Q['con']; a = np.where(a < g, g * (a / g) ** c, 1 - (1 - g) * ((1 - a) / (1 - g)) ** c); a = a * s.vig; a = a + .22 * (a - cv2.GaussianBlur(a, (0, 0), 1.1)) + np.random.default_rng(f).normal(0, .004, (H, W, 1)).astype(f4); return (np.clip(a[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8)
