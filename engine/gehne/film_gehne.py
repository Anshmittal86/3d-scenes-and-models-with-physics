"""Jewellery stand film: a jhumka pair, a maang tikka and a paayal hang from a rosewood bar; the stand is tapped twice and a breeze
passes, and everything swings by its own physics (jhoola.py). python film_gehne.py sim | W H SPP first last step  -> fr/NNNN.png"""
import sys, os, numpy as np
import gehna as K
from rupa import *
from jhoola import Jhoola, q_rot
u = .001; FPS = 30; SEC = 6.5; WARM = 1.5;   # the first 1.5 s only let everything settle
BAR = np.array([0, 0, .30])
def tap(t):
    o = np.zeros(3)
    for t0, A, d, f in ((2.5, 2.6e-3, (1, .25, 0), 7.), (5.1, 1.8e-3, (-.4, 1, 0), 6.)):
        if t > t0: o += A * np.exp(-(t - t0) / .16) * np.sin(2 * np.pi * f * (t - t0)) * np.array(d)
    return o
def wind(t): return np.array([1., -.3, 0]) * (.25 + .9 * np.exp(-((t - 6.5) / .6) ** 2))
def rig():
    """Physics and drawables together: returns the Jhoola (run) and a list of (part index, geometry G)."""
    J = Jhoola(); D = []
    bt, rim, cl = K.jhumka_bell(); top = K.jhumka_top(); off = np.array([0, 0, -1.6 * u])
    bell = G().put(bt, t=off); bell.P = [p for p in bell.P]; drop = K.moti_drop(); clap = K.moti_drop(9 * u, 2.4 * u)
    for x in (-.075, -.040):
        h = J.p(BAR + [x, -.004, -.004], 1.); J.fix(h); s = J.p(BAR + [x, -.004, -.004 - 8.6 * u], 2e-3, 2e-5); J.link(h, s); ks = J.part('stud', h, s); D.append((ks, top))
        b = J.p(J.x[s] + [0, 0, -12 * u], 6e-3, 6e-5); J.link(s, b); kb = J.part('bell', s, b, twist=(1.6, .05)); D.append((kb, bell))
        for r_ in rim:
            loc = r_ + off; pp = J.p(J.x[s] + loc + [0, 0, -5 * u], 1.2e-4, 3e-6); J.hang(kb, loc, pp, 5. * u); D.append((J.part('moti', (kb, loc), pp), drop))
        loc = cl + off; pp = J.p(J.x[s] + loc + [0, 0, -11 * u], 4e-4, 5e-6); J.hang(kb, loc, pp, 11.4 * u); D.append((J.part('moti', (kb, loc), pp), clap))
    # maang tikka: hook pinned, chain of 32 links of 5 mm, round pendant, five pearls
    x = .005; seg = 4.9 * u; n = 23; prev = J.p(BAR + [x, -.004, -.006], 1.); J.fix(prev); hookg = G(); v, f = tube(np.stack([np.zeros(14), np.sin(np.linspace(0, 3.4, 14)) * 5 * u, np.linspace(0, 14, 14) * u], -1), .7 * u, 8); hookg.add(v, f, 'sona'); D.append((J.part('hook', prev, prev), hookg))
    lk = G(); [lk.add(*K.chain(np.array([[0, 0, -(q - .25) * seg], [0, 0, -(q + .25) * seg]]), 3.4 * u, .45 * u)[:2], 'sona') for q in (.25, .75)]
    for i in range(n):
        c = J.p(J.x[prev] + [0, 0, -seg], 1.5e-4, 2e-6); J.link(prev, c); D.append((J.part('kadi', prev, c), lk)); prev = c
    pd = G(); Rr = 16 * u; pd.add(*lathe([(0, -1.5 * u), (Rr, -1.5 * u), (Rr + .3 * u, 0), (Rr, 1.2 * u), (0, 1.4 * u)], 64), 'sona'); v, f = stone(5.2 * u, 16, flat=True); pd.add(v + [0, 0, 1.2 * u], f, 'polki', False); pd.add(*K.granules(6.4 * u, 1.3 * u, 20, .5 * u), 'sona')
    for i in range(8):
        a = i * TAU / 8 + TAU / 16; v, f = stone(2.4 * u, 14); v[:, 0] *= 1.7; v = v @ rot((0, 0, 1), a).T + [10.4 * u * np.cos(a), 10.4 * u * np.sin(a), 1.4 * u]; pd.add(v, f, 'panna', False)
        b_ = a + TAU / 16; v, f = cab(1.2 * u, .6, 12); pd.add(v + [10.9 * u * np.cos(b_), 10.9 * u * np.sin(b_), 1.2 * u], f, 'manik')
    pd.add(*K.granules(Rr + .4 * u, .1 * u, 64, .8 * u), 'sona'); v, f = ring(2 * u, .5 * u, 8, 20); pd.add(v + [0, 0, Rr + 2 * u], f, 'sona'); pd.xf(rot((1, 0, 0), np.pi / 2), (0, 0, -Rr - 4 * u))
    pc = J.p(J.x[prev] + [0, 0, -Rr - 4 * u], 7e-3, 1.2e-4); J.link(prev, pc); kp = J.part('pendant', prev, pc, twist=(.9, .04)); D.append((kp, pd))
    for xx in (-9, -4.6, 0, 4.6, 9):
        loc = np.array([xx * u, 0, -Rr - 4 * u - Rr * np.cos(np.arcsin(xx * u / Rr * 1.05)) - .8 * u]); pp = J.p(J.x[prev] + loc + [0, 0, -6 * u], 1.5e-4, 3e-6); J.hang(kp, loc, pp, 6.3 * u); D.append((J.part('moti', (kp, loc), pp), K.moti_drop(4.5 * u, 2.1 * u)))
    # paayal: hung in a loop between two hooks, a bell on every second link
    a0 = BAR + [.050, -.004, -.006]; a1 = BAR + [.118, -.004, -.006]; P = cat(a0, a1, .20, 41, (0, .15, -1)); bellg = K.ghungroo(); ids = []
    clk = G(); [clk.add(*K.chain(np.array([[0, 0, -(q - .25) * 5 * u], [0, 0, -(q + .25) * 5 * u]]), 4.2 * u, .55 * u)[:2], 'chandi') for q in (.25, .75)]
    for i, p in enumerate(P):
        k = J.p(p, 4e-4, 3e-6); ids.append(k)
        if i in (0, len(P) - 1): J.fix(k)
        if i: J.link(ids[-2], k); D.append((J.part('kadi', ids[-2], k), clk))
        if 0 < i < len(P) - 1 and i % 2 == 0: bb = J.p(p + [0, 0, -5.8 * u], 1.3e-3, 1.5e-5); J.link(k, bb); D.append((J.part('ghungroo', k, bb), bellg))
    return J, D
if __name__ == '__main__' and sys.argv[1] == 'sim':
    import time, pickle; t = time.time(); J, D = rig(); J.run(SEC + WARM, FPS, sub=40, it=10, move=tap, wind=wind); print('sim', round(time.time() - t, 1), 'parts', len(J.parts))
    w0 = int(WARM * FPS); pickle.dump(dict(T=J.T[w0:], Q=J.Q[w0:], X=J.X[w0:], A=J.A[w0:], names=[p['name'] for p in J.parts]), open('jhoola.pkl', 'wb'))
    import cv2; im = np.full((540, 960, 3), 255, np.uint8)
    for f in range(0, len(J.T), 6):
        for k, p in enumerate(J.T[f]): cv2.circle(im, (int(480 + (p[0]) * 3800), int(540 - (p[2] - .12) * 3800)), 1, (int(255 - f), 0, f % 255), -1)
    cv2.imwrite('/tmp/jh.png', im)
if __name__ == '__main__' and sys.argv[1] != 'sim':
    import bpy, pickle, time
    from kit import mesh, reset, camera, M
    import sajja as S
    W, H, SPP, f0, f1, st = map(int, sys.argv[1:7]); d = pickle.load(open('jhoola.pkl', 'rb')); n = len(d['T'])
    reset(); S.MATS.clear(); S.world(); S.settings(W, H, SPP); s = bpy.context.scene; s.render.fps = FPS; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5; s.render.use_persistent_data = True
    S.sweep(-.6, .6, .16, .14); J, D = rig(); mshes = {}
    def one(g, name):
        gr = g.groups(); mats = []; V, F, MI = [], [], []; o = 0; smooth = []
        for i, ((mn, sm), (v, f)) in enumerate(gr.items()):
            if mn not in S.MATS: S.MATS[mn] = S.mat(mn)
            mats.append(S.MATS[mn]); V.append(v); F.append(f + o); MI.append(np.full(len(f), i)); o += len(v); smooth.append(np.full(len(f), sm))
        ob = mesh(name, np.concatenate(V), np.concatenate(F), None, mats=mats, mi=np.concatenate(MI), link=False); ob.data.polygons.foreach_set('use_smooth', np.concatenate(smooth)); return ob.data
    obs = []
    for k, g in D:
        if id(g) not in mshes: mshes[id(g)] = one(g, J.parts[k]['name'])
        o = bpy.data.objects.new(f"{J.parts[k]['name']}_{k}", mshes[id(g)]); s.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; obs.append((k, o))
    wood = M('sheesham'); p = wood.n('NewGeometry').outputs['Position']; gr_ = wood.noise(wood.map(p, (40, 900, 900)), 1, 6, .6, 2.); c = wood.mix(wood.ramp(gr_, (.35, 0.), (.7, 1.)), (.10, .035, .02), (.035, .012, .008)); wood.out(wood.bsdf(c, .28, .5, wood.bump(gr_, .0002, .3), **{'Coat Weight': .6, 'Coat Roughness': .12}))
    x0, x1 = -.115, .155; stand = []
    v, f = tube(np.stack([np.linspace(x0 - .012, x1 + .012, 30), np.zeros(30), np.full(30, BAR[2])], -1), 6 * u, 24); stand.append(mesh('bar', v, f, wood.m))
    for x in (x0, x1):
        v, f = tube([[x, 0, .012], [x, 0, BAR[2] - .002]], 7 * u, 24); stand.append(mesh('khamba', v, f, wood.m)); v, f = lathe([(0, 0), (.032, 0), (.034, .006), (.03, .012), (.008, .014), (0, .014)], 48); stand.append(mesh('paya', v + [x, 0, 0], f, wood.m))
        v, f = balls([[x, 0, BAR[2] + .002]], 9 * u, 20); stand.append(mesh('lattu', v, f, wood.m))
    S.MATS['sheesham'] = wood.m
    def fc(ob, path, vals):
        ad = ob.animation_data_create(); ad.action = ad.action or bpy.data.actions.new(ob.name)
        for i in range(vals.shape[1]):
            cu = ad.action.fcurves.new(path, index=i) if hasattr(ad.action, 'fcurves') else None
            if cu is None: break
            cu.keyframe_points.add(len(vals)); cu.keyframe_points.foreach_set('co', np.stack([np.arange(1, len(vals) + 1), vals[:, i]], -1).ravel().astype(np.float32)); [setattr(kp, 'interpolation', 'LINEAR') for kp in cu.keyframe_points]
        return ad.action
    def key(ob, path, vals):
        for f_ in range(len(vals)): setattr(ob, path, vals[f_]); ob.keyframe_insert(path, frame=f_ + 1)
    t0 = time.time(); off = np.array([tap((f_ ) / FPS + WARM) for f_ in range(n)])
    for k, o in obs: key(o, 'location', d['T'][:, k]); key(o, 'rotation_quaternion', d['Q'][:, k])
    for o in stand: key(o, 'location', off)
    print('keys', round(time.time() - t0, 1), flush=True)
    camera((-.13, -.80, .27), (.02, 0, .217), 85, .81, 11.); S.rig((.02, 0, .217), .75); s.frame_start = 1; s.frame_end = n
    os.makedirs('fr', exist_ok=True)
    for f_ in range(f0, min(f1, n), st):
        s.frame_set(f_ + 1); s.render.filepath = f'{os.getcwd()}/fr/{f_:04d}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print(f_, 'sec', round(time.time() - t, 1), flush=True)
