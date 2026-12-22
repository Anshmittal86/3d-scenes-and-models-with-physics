"""Wind, water, rain, snow, dust and paper for the five weathers. Nothing is keyframed: every motion comes from a physical model.
   python hawa.py <name> prep | sim | draw FROM TO STEP | still F [F ...]"""
import sys, os, ctypes, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../kaagaz']; sys.path.append(HERE + '/../bargad'); cv2.setNumThreads(1); f4 = np.float32; TAU = 2 * np.pi; FPS = 30; SEC = 8.; NF = int(FPS * SEC); W, H, SS = 1920, 1080, 2
SO = HERE + '/chitra.so'
if not os.path.exists(SO) or os.path.getmtime(SO) < os.path.getmtime(HERE + '/chitra.c'): import subprocess; subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-w', HERE + '/chitra.c', '-o', SO, '-lm'])
C = ctypes.CDLL(SO); F_ = ctypes.c_float; p_ = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p); cont = lambda a, t=f4: np.ascontiguousarray(a, t); base = lambda n: n.split('.')[0]
from mausam import MAUSAM
name = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in MAUSAM else os.environ.get('MAUSAM', 'dhoop'); Q = MAUSAM[name]; D = f'{HERE}/parat/{name}'
G = dict(np.load(D + '/geo.npz')); M = G['cam']; R0 = M[:3, :3].T; P0 = M[:3, 3]; FX = float(G['lens'][0] / G['lens'][1]) * W; SUN = G['sun'][:3]; SUNC = G['sun'][3:]
def campos(f): u = f / (NF - 1); u = u * u * (3 - 2 * u) * .6 + u * .4; return P0 + (-R0[2]) * np.array([1, 1, 0]) * Q['push'] * u + R0[0] * Q['slide'] * (u - .5) + [0, 0, Q.get('rise', 0.) * u]
def cam(k, f=None, ss=1): p = P0 if f is None else campos(f); C.set_cam(k, p_(np.concatenate([R0.ravel(), p, [FX * ss, W / 2 * ss, H / 2 * ss]]).astype(f4))); return p
_T = {}
def exr(n):
    import OpenEXR; ch = OpenEXR.File(n).channels(); return [v.pixels for v in ch.values()][0]
def sheet(n):
    if n not in _T:
        a = cont(exr(f'{D}/{n}.exr')[..., :4]); a = np.dstack([a, np.ones(a.shape[:2], f4)]) if a.shape[2] == 3 else a
        if a.shape[0] != H: a = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC); a[..., 3] = np.clip(a[..., 3], 0, 1); a = np.maximum(a, 0)
        if LAU and n.endswith('_c'): a[..., :3] *= 1 / (1 + (a[..., :3].max(-1, keepdims=True) / .13) ** 1.5) ** (1 / 1.5)      # clay beside the fire keeps its colour instead of burning white
        _T[n] = cont(a)
    return _T[n]
HAI = [l for l in ('door',) if os.path.exists(f'{D}/{l}.exr')]
HAI += [l for l in ('beech', 'aage') if os.path.exists(f'{D}/{l}.exr')]
LAYERS = ['plate', *HAI, 'ghaas', 'lakdi', 'patte0', 'patte1', 'patte2']; LOF = dict(zameen='plate', deewar='plate', khamba='plate', takhta='plate', pahaad='plate', grovewood='door', palm='door', palmwood='door', tana='lakdi', T0='lakdi', T1='lakdi', T2='lakdi', T3='lakdi', ghaas='ghaas', sarkanda='ghaas', pankh='ghaas', sookhe='ghaas', kamalpatte='ghaas', grove='door', saman='plate', beech='beech', aage='aage')
TAGS = [t for t in ('_b', '_c') if os.path.exists(f'{D}/plate{t}.exr')]; LAU = Q.get('lau')      # LAU: _b is clay lamps, _c is the stove fire and the rooms
FL = bool(TAGS) and not LAU                                       # lightning-lit twins of the sheets
MV, MF, IM, INST, MESH = {}, {}, {}, [], []
for k in G:
    if k.startswith('mesh|'): (MV if k.endswith('V') else MF)[k.split('|')[1]] = cont(G[k], f4 if k.endswith('V') else np.int32)
for k in G:
    if k.startswith('inst|'):
        _, a, c = k.split('|'); IM[k] = cont(G[k]); b = base(a); nv = len(MV[c]); ly = b.split('_')[0] if b.startswith('patte') else LOF[b]; kd = (1, 0, 10) if b in ('ghaas', 'sarkanda') else (0, 20, 21) if nv > 21 and (nv - 20) % 21 == 0 else (2, 0, nv); INST.append((ly, a, c, *kd))
kids = {c for _, _, c, *_ in INST}
for n in MV:
    if n not in kids and base(n) in LOF: MESH.append((LOF[base(n)], n))
if Q.get('chhaant'):                                                            # bare twigs that hang below the crown are pruned
    for n in ('T1', 'T2', 'T3'): z_ = MV[n][:, 2]; MF[n] = cont(MF[n][(z_[MF[n]] > Q['chhaant']).any(1)], np.int32)
def baareek(V, F, px=12.):
    """Split big flat faces until every edge is a few pixels long at the rest camera, so a wall keeps its texture right up to what stands before it.
    Shared edges get the same answer from both sides, so no cracks."""
    V = V.astype(np.float64)
    for _ in range(12):
        E = np.sort(np.stack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1).reshape(-1, 2), 1); U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); A, B = V[U[:, 0]], V[U[:, 1]]; L = np.linalg.norm(A - B, axis=1); d = np.minimum(np.minimum((A - P0) @ -R0[2], (B - P0) @ -R0[2]), ((A + B) / 2 - P0) @ -R0[2]); far = np.maximum((A - P0) @ -R0[2], (B - P0) @ -R0[2]); lim = np.where(far < .2, 3., np.maximum(px * np.maximum(d, 1.) / FX, .004))
        xa, xb, ya, yb = ((Q_ - P0) @ R0[k] for k in (0, 1) for Q_ in (A, B)); za, zb = ((Q_ - P0) @ -R0[2] + .4 for Q_ in (A, B)); ex, ey = .80, .48; off = ((xa > ex * za) & (xb > ex * zb)) | ((xa < -ex * za) & (xb < -ex * zb)) | ((ya > ey * za) & (yb > ey * zb)) | ((ya < -ey * za) & (yb < -ey * zb)); lim = np.where(off, np.maximum(lim, .6), lim); m = L > lim
        if not m.any(): break
        nid = np.full(len(U), -1); nid[m] = len(V) + np.arange(m.sum()); V = np.concatenate([V, (A[m] + B[m]) / 2]); q = nid[inv]; n = (q >= 0).sum(1); out = [F[n == 0]]
        f, e = F[n == 3], q[n == 3]; out += [np.c_[f[:, 0], e[:, 0], e[:, 2]], np.c_[e[:, 0], f[:, 1], e[:, 1]], np.c_[e[:, 2], e[:, 1], f[:, 2]], np.c_[e[:, 0], e[:, 1], e[:, 2]]]
        for k in range(3):
            r = [(k + j) % 3 for j in range(3)]; s1 = (n == 1) & (q[:, k] >= 0); f, e = F[s1][:, r], q[s1][:, k]; out += [np.c_[f[:, 0], e, f[:, 2]], np.c_[e, f[:, 1], f[:, 2]]]
            s2 = (n == 2) & (q[:, k] < 0); f, e = F[s2][:, r], q[s2][:, r]; out += [np.c_[f[:, 0], f[:, 1], e[:, 1]], np.c_[f[:, 0], e[:, 1], e[:, 2]], np.c_[e[:, 2], e[:, 1], f[:, 2]]]
        F = np.concatenate(out)
    return cont(V), cont(F, np.int32)
if LAU:
    for n in [n for _, n in MESH if base(n) in ('saman', 'beech', 'aage', 'zameen')]:
        V, F0 = MV[n], MF[n]; dp = (V - P0) @ -R0[2]; keep = (dp[F0] > .15).any(1); MV[n], MF[n] = baareek(V, F0[keep]) if keep.any() else (V, F0)
    if __name__ == '__main__' and sys.argv[2] == 'prep': print('faces', sum(len(MF[n]) for _, n in MESH))
def inst(kd, nt, n1, c, M_, D7, t, seed, pc, pv, clip, tol=.06): C.draw_inst(kd, nt, n1, len(MV[c]), p_(MV[c]), len(MF[c]), p_(MF[c]), len(M_), p_(M_), p_(D7), F_(t), seed, p_(pc), p_(pv), clip, F_(tol))
def mesh(n, Vn, col, vis, clip, tol=.04): C.draw_mesh(len(Vn), p_(MV[n]), p_(Vn), len(MF[n]), p_(MF[n]), p_(col), p_(vis), clip, F_(0.), F_(tol))

def prep():
    """Which leaf, twig or blade can be seen in its sheet, and a colour (from its nearest visible neighbours) for those that cannot."""
    from scipy.spatial import cKDTree
    cam(0); cam(1); z = np.empty((H, W), f4); out = {}; rng = np.random.default_rng(2)
    for tag in ('', *TAGS):
        for ly in LAYERS:
            tx = sheet(ly + tag); C.set_tex(p_(tx), W, H); z[:] = 1e9; far = ly == 'door'
            for md in (0, 1):
                C.set_target(W, H, 0, None, p_(z), None, 0, md); vis_, col_, pos_, key = [], [], [], []
                for l, a, c, kd, nt, n1 in INST:
                    if l != ly: continue
                    N = IM[f'inst|{a}|{c}']; q = (len(MV[c]) - nt) // n1 + (nt > 0); pc = np.zeros((len(N) * q, 3), f4); pv = np.zeros(len(N) * q, np.uint8); inst(kd, nt, n1, c, N, np.zeros((len(N), 7), f4), 0, 0, pc, pv, 0, .4 if far else .05)
                    if md: V = MV[c]; ce = np.array([V[nt + j * n1:nt + (j + 1) * n1].mean(0) for j in range((len(V) - nt) // n1)] + ([V[:nt].mean(0)] if nt else [])); A = N.reshape(-1, 3, 4); pos_.append((np.einsum('nij,pj->npi', A[:, :, :3], ce) + A[:, None, :, 3]).reshape(-1, 3)); vis_.append(pv); col_.append(pc); key.append(f'i|{a}|{c}')
                for l, n in MESH:
                    if l != ly: continue
                    V = MV[n]; c = np.zeros((len(V), 3), f4); v = np.zeros(len(V), np.uint8); mesh(n, V, c, v, 0, .3 if far else .05); pos_.append(V); vis_.append(v); col_.append(c); key.append(f'm|{n}')
            if not key: continue
            P = np.concatenate(pos_); v = np.concatenate(vis_) > 0; c = np.concatenate(col_); ok = v & np.isfinite(c).all(1); bad = np.where(~ok)[0]; o = 0
            for x, k in zip(col_, key):                                       # borrow from the same kind of thing: petals from petals, leaves from leaves
                g = slice(o, o + len(x)); kk = ok[g]; bb = np.where(~kk)[0]
                src = (P[g][kk], c[g][kk]) if kk.sum() > 40 else (P[ok], c[ok])
                if len(bb) and len(src[0]): d, i = cKDTree(src[0]).query(P[g][bb], k=min(5, len(src[0])), workers=2); cc = src[1][i]; cc = np.median(cc, 1) if cc.ndim == 3 else cc; x_ = c[g]; x_[bb] = cc * (rng.uniform(.6, .95, (len(bb), 1)) if ly[:5] in ('patte', 'ghaas') else .85); c[g] = x_
                out[f'c{tag}' + k] = c[g].astype(f4); out['v' + tag + k] = kk.astype(np.uint8); o += len(x)
            print(name, ly + tag, 'seen', round(ok.mean(), 3), flush=True)
    np.savez(D + '/col.npz', **out)

# ---- wind ------------------------------------------------------------------------------------------------------------------
rg = np.random.default_rng(12); WK = [(TAU / l, rg.uniform(-.9, .9), rg.random() * TAU, rg.random() * TAU, l ** .33) for l in np.geomspace(1.4, 28, 14)]; WN = sum(k[4] for k in WK) ** .5
def gust(t): return Q['hawa'] + sum(a * np.exp(-((t - t0) / w) ** 2) for t0, a, w in Q['jhonke'])
def wind(x, y, z, t):
    """Horizontal wind, m/s: gusts sweep across at the speed of the wind itself, carrying eddies of every size; slower near the ground."""
    c = Q.get('chaal', 6.); g = gust(t - (x + 6) / c - .05 * np.sin(y * .4)); tu = 0 * x; tv = 0 * x
    for k, a, p1, p2, A in WK: ph = k * (x * np.cos(a) + y * np.sin(a) - .55 * c * t * np.cos(a)); tu = tu + A * np.sin(ph + p1); tv = tv + A * np.sin(ph * 1.07 + p2)
    pr = np.clip((np.maximum(z, .05) / 6) ** .2, .45, 1.15); return g * (1 + 1.68 * tu / WN ** 2) * pr, g * (.12 + 1.57 * tv / WN ** 2) * pr
class Spring:
    def __init__(s, n, f, z): s.x = np.zeros((n, 2), f4); s.v = np.zeros((n, 2), f4); s.w = (TAU * np.broadcast_to(f, (n,)))[:, None].astype(f4); s.z = z
    def step(s, tg, dt): s.v += (s.w ** 2 * (tg - s.x) - 2 * s.z * s.w * s.v) * dt; s.x += s.v * dt; return s.x
def lerp(q, b, t): x = t * (q.shape[1] - 1); i = np.minimum(x.astype(int), q.shape[1] - 2); f = (x - i)[:, None]; return q[b, i] * (1 - f) + q[b, i + 1] * f
GX = (-14., 14., -3.5, 10.); NX, NY = 561, 271
def bil(F, x, y): return cv2.remap(cont(F), cont(np.clip((x - GX[0]) / (GX[1] - GX[0]) * (NX - 1), 1, NX - 2))[:, None], cont(np.clip((y - GX[2]) / (GX[3] - GX[2]) * (NY - 1), 1, NY - 2))[:, None], cv2.INTER_LINEAR)[:, 0]
def land(x, y): b = G['grb']; g = G['gr']; return cv2.remap(g, cont(np.clip((np.asarray(x) - b[0]) / (b[1] - b[0]) * (g.shape[1] - 1), 0, g.shape[1] - 1))[:, None], cont(np.clip((np.asarray(y) - b[2]) / (b[3] - b[2]) * (g.shape[0] - 1), 0, g.shape[0] - 1))[:, None], cv2.INTER_LINEAR)[:, 0]
def sim():
    rng = np.random.default_rng(4); SUB = 4; dt = 1 / FPS / SUB; T = [G[f'T{i}P'] for i in range(4)]; Lk = [(G[f'L{i}b'], G[f'L{i}t']) for i in range(4)]; mk = lambda n, s, t=np.float16: np.lib.format.open_memmap(f'{D}/{n}.npy', 'w+', t, (NF,) + s)
    Ls = [np.linalg.norm(np.diff(t, axis=1), axis=-1).sum(1) for t in T]; k = Q['lachak']; fr = [.42 * (9 / np.maximum(Ls[0], 4)) ** .7, .85 * (3 / np.maximum(Ls[1], .8)) ** .7, 1.5 * (1.3 / np.maximum(Ls[2], .3)) ** .6, 2.4 * (.6 / np.maximum(Ls[3], .15)) ** .5]; am = [.0004 * Ls[0] * k[0], .0021 * Ls[1] * k[1], .0040 * Ls[2] * k[2], .0070 * Ls[3] * k[3]]
    S = [Spring(len(t), f * rng.uniform(.88, 1.12, len(t)), z) for t, f, z in zip(T, fr, (.10, .11, .13, .16))]; mid = [t[:, int(t.shape[1] * .7)] for t in T]; phi = [(np.linspace(0, 1, t.shape[1]) ** 1.6)[None, :, None] for t in T]; O = [mk(f'dT{i}', T[i].shape) for i in range(4)]
    spP = G['sprP']; ns = len(spP); oS = mk('dS', (ns, 7)); Ss = Spring(ns, rng.uniform(1.5, 2.6, ns), .14); sb, st = Lk[3]
    gk = [k_ for k_ in IM if base(k_.split('|')[1]) in ('ghaas', 'sarkanda')]; gp = np.concatenate([IM[k_].reshape(-1, 3, 4)[:, :, 3] for k_ in gk]) if gk else np.zeros((1, 3)); Sg = Spring(len(gp), rng.uniform(1., 1.9, len(gp)), .22); oG = mk('dG', (len(gp), 2))
    cell = np.array([[x, y] for x in np.arange(-66, 67, 6) for y in np.arange(28, 78, 6)], float); Sc = Spring(len(cell), rng.uniform(.28, .42, len(cell)), .1); oC = mk('dC', (len(cell), 2), f4)
    pm = [n for l, n in MESH if base(n) == 'palm']; Sp = Spring(len(pm), .36, .09); Sf = Spring(len(pm) * 34, rng.uniform(.7, 1.2, len(pm) * 34), .12); oP = mk('dP', (len(pm), 2), f4); oF = mk('dF', (len(pm) * 34, 2), f4); pc = np.array([MV[n].mean(0) for n in pm]).reshape(-1, 3)
    W2 = lambda P, t: (lambda u, v: np.stack([u, v], -1) * (16 * np.tanh(np.hypot(u, v) ** 2 / 16) / np.maximum(np.hypot(u, v), .01))[:, None])(*wind(P[:, 0], P[:, 1], P[:, 2], t)); W1 = lambda P, t: np.stack(wind(P[:, 0], P[:, 1], P[:, 2], t), -1)
    wet = Q.get('paani'); pk = [k_ for k_ in IM if 'kamalpatte' in k_]; pad = np.concatenate([IM[k_].reshape(-1, 3, 4)[:, :, 3] for k_ in pk]) if pk else np.zeros((0, 3))
    if wet:
        dx = (GX[1] - GX[0]) / (NX - 1); xs, ys = np.linspace(GX[0], GX[1], NX), np.linspace(GX[2], GX[3], NY); XX, YY = np.meshgrid(xs, ys); wat = (np.stack([land(XX[j], YY[j]) for j in range(NY)]) < 0).astype(f4); h0 = np.zeros((NY, NX), f4); h1 = h0.copy(); oH = mk('h', (NY, NX), f4); damp = wat; Sk = Spring(len(pad), rng.uniform(.22, .36, len(pad)), .16); oK = mk('dK', (len(pad), 7), f4)
        q = np.mgrid[-4:5, -4:5] * dx; gs = np.exp(-(q ** 2).sum(0) / .055 ** 2); gs = (gs - gs.mean()).astype(f4); wi = np.argwhere(wat > 0); wi = wi[(wi[:, 0] > 6) & (wi[:, 0] < NY - 7) & (wi[:, 1] > 6) & (wi[:, 1] < NX - 7)]; b = np.array(Q['naav'][:2], float); bv = np.zeros(2); ba = Q['naav'][2]; bw = 0.; bt = np.zeros(2); btv = np.zeros(2); bz = 0.; oB = mk('naav', (6,), f4); oR = mk('boond', (400, 2), f4); oR[:] = 1e6
    for pre in range(-75, NF):
        rn = 0
        for q_ in range(SUB):
            t = (pre + q_ / SUB) / FPS; d = []
            for i in range(4):
                S[i].step(W2(mid[i], t) * am[i][:, None], dt); b2 = S[i].x[:, None] * phi[i]; e = np.concatenate([b2, -.45 * np.abs(b2[..., :1]) - .25 * b2[..., 1:]], -1)
                if i: e = e + lerp(d[i - 1], *Lk[i - 1])[:, None]
                d.append(e)
            w = W1(spP, t); sp = np.hypot(*w.T); Ss.step(w * sp[:, None] * .016 * Q.get('jhool', 1.), dt); wg = W1(gp, t); Sg.step(wg * np.maximum(np.hypot(*wg.T), .01)[:, None] ** .35 * .16, dt); Sc.step(W2(np.c_[cell, 0 * cell[:, 0] + 6], t) * .011, dt)
            if len(pm): Sp.step(W2(pc, t) * .030, dt); wf = np.repeat(W1(pc, t), 34, 0); Sf.step(wf * .13 * (1 + .5 * np.sin(np.arange(len(Sf.x)) * 2.4 + t * 5.)[:, None]), dt)
            if wet:
                for r in range(rng.poisson(Q['boondein'] / FPS / SUB)):
                    j, i = wi[rng.integers(len(wi))]; a = -rng.uniform(.004, .013); h1[j - 4:j + 5, i - 4:i + 5] += a * gs; h0[j - 4:j + 5, i - 4:i + 5] += a * gs
                    if pre >= 0 and rn < 400: oR[pre, rn] = xs[i], ys[j]; rn += 1
                lap = cv2.Laplacian(h1, cv2.CV_32F, borderType=cv2.BORDER_REPLICATE) / dx ** 2; h2 = h1 * 2 - h0 + (.55 * dt) ** 2 * lap - 1.3 * dt * (h1 - h0); h0, h1 = h1 * damp, h2 * damp; Sk.step(W1(np.c_[pad[:, :2], 0 * pad[:, 0] + .1], t) * .03, dt) if len(pad) else None
                wb = np.array([v[0] for v in wind(b[:1], b[1:], np.array([.15]), t)]); bv += (wb * .085 - bv) * .9 * dt; b = b + bv * dt; sx, sy = cv2.Sobel(h1, cv2.CV_32F, 1, 0, scale=1 / (8 * dx)), cv2.Sobel(h1, cv2.CV_32F, 0, 1, scale=1 / (8 * dx)); sl = np.array([bil(sx, b[:1], b[1:])[0], bil(sy, b[:1], b[1:])[0]]); btv += ((sl * 1.4 + wb * .022 + [.05 * np.sin(t * 3.1), .06 * np.sin(t * 2.3 + 1)] - bt) * 60 - btv * 4) * dt; bt = bt + btv * dt; bw += (.25 * np.sin(t * .8) - .5 * bw) * dt; ba += bw * dt * .6; bz += (bil(h1, b[:1], b[1:])[0] - bz) * 14 * dt
        if pre < 0: continue
        f = pre; [O[i].__setitem__(f, d[i]) for i in range(4)]; bb = lerp(d[3], sb, st); oS[f] = np.c_[bb, -Ss.x[:, 1], Ss.x[:, 0], .35 * Ss.x[:, 0], Q.get('fadfad', (.06, .085))[0] + Q.get('fadfad', (.06, .085))[1] * sp]; oG[f] = Sg.x; oC[f] = Sc.x; oP[f] = Sp.x; oF[f] = Sf.x
        if wet:
            oH[f] = h1; oB[f] = *b, bz, ba, *bt
            if len(pad): pz = pad[:, :2] + Sk.x; oK[f] = np.c_[Sk.x, bil(h1, *pz.T), bil(sy, *pz.T), -bil(sx, *pz.T), 0 * pz]
        if f % 60 == 0: print(name, f, 'limb', np.abs(d[0]).max().round(3), 'tip', np.abs(bb).max().round(3), 'sprig', np.abs(Ss.x).max().round(3), 'grass', np.abs(Sg.x).max().round(3), flush=True)
if __name__ == '__main__':
    c = sys.argv[2]
    if c == 'prep': prep()
    if c == 'sim': sim()
    if c in ('draw', 'still'):
        import time; from chitrakaar import Film; F = Film(); L = [int(v) for v in sys.argv[3:]]; L = L if c == 'still' else range(*L); os.makedirs(D + '/fr', exist_ok=True)
        for f in L: t = time.time(); im = F.frame(f); cv2.imwrite(f'{D}/fr/{f:04d}.jpg' if c == 'draw' else f'/tmp/v/{name}{f}.jpg', im, [1, 96]); print(name, f, round(time.time() - t, 2), flush=True)
