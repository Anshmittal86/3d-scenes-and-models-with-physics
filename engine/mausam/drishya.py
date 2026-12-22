"""Five weathers, five kinds of trees. Builds a scene in Blender, lights it once with Cycles, and exports geometry + sheets for hawa.py.
   python drishya.py dhoop|aandhi|baarish|kohra|barf W H SPP            draft picture -> /tmp/<name>.png
   python drishya.py <name> W H SPP parat [sheet ...]                    sheets + geo.npz -> parat/<name>/"""
import sys, os; from ped import *
name, W, H, SPP = sys.argv[1], *(int(v) for v in sys.argv[2:5]); mode = sys.argv[5] if len(sys.argv) > 5 else 'draft'; only = sys.argv[6:]
s = reset(); van = Van(); META = dict(water=0.); base = lambda n: n.split('.')[0]; STAT = []      # STAT: names of things that never move, painted into the ground sheet
rad = math.radians

def ground_mat(name='zameen', **k): return dirt(name, **k)
def snowmat():
    m = M('barf'); p = m.n('NewGeometry').outputs['Position']; n = m.noise(p, .8, 5, .55); f = m.noise(p, 14, 6, .65); g = m.noise(p, 260, 2, .5)
    return m.out(m.bsdf(m.mix(n, (.80, .84, .92), (.90, .92, .96)), .62, .35, m.bump(m.math('ADD', m.math('MULTIPLY', f, .35), m.math('ADD', n, m.math('MULTIPLY', g, .04))), .05, .55), **{'Subsurface Weight': .25, 'Subsurface Radius': (.05, .08, .12), 'Subsurface Scale': 1.}))
def pahaad(y, h, seed, mat, x0=-260, x1=260, w=60, nx=360, ny=60, base_=0.):
    r = lambda x, yy: base_ + h * np.clip(1 - np.abs(yy - y) / w, 0, 1) ** 1.1 * (.55 + .34 * noise2(x, yy, seed, 2, .0035) + .16 * (1 - np.abs(noise2(x, yy, seed + 1, 3, .009))) + .035 * noise2(x, yy, seed + 2, 3, .03))
    return land(r, x0, x1, y - w, y + w, nx, ny, mat, 'pahaad')
def mix_ch(rng, spr, w): return rng.choice(len(w), len(spr[0]), p=np.array(w) / sum(w))

if name == 'dhoop':                                                          # ---- 1. morning sun, gulmohar in flower
    rng = np.random.default_rng(11); path = lambda y: 1.4 + .5 * np.sin(y * .22) + .05 * y
    gr = lambda x, y: .16 * noise2(x, y, 3, 3, .05) - .05 * np.exp(-((x - path(y)) / .9) ** 2) + .012 * np.maximum(y - 6, 0)
    B = bark(light=(.44, .36, .28), dark=(.14, .10, .07), moss=.25, dust=(.42, .27, .15)); tw = bark('tw', light=(.34, .27, .19), moss=.1, dusth=.01)
    pt = patta('gulpatta', ((.05, .13, .015), (.10, .22, .02), (.17, .30, .03)), trans=.55, tcol=(.50, .62, .05)); lal = patta('gulmohar', ((.62, .030, .010), (.80, .075, .012), (.88, .18, .02)), gloss=.5, trans=.5, tcol=(1., .22, .03))
    sp = [tahni(f's{i}', rng, pt, tw, k=26, L=.085, W=.022, length=.42, side=1.25, up=.1, shed=.18) for i in range(2)] + [phool(f's{2+i}', rng, lal, tw, n=8, r=.062, R=.15) for i in range(2)]
    for c, zc, Hh, R, n, L, r in (((-3.1, 9.6), 2.6, 6.4, 7.0, 9, 6.4, .155), ((8.6, 21), 2.8, 6.8, 6.5, 8, 6., .15), ((-14, 25), 2.8, 7.2, 7., 8, 6.5, .16)):
        far = c[1] > 15; van.still.append(tanaa(c, zc, r * 1.75, gr, rng)); o, p, l = umbrella(rng, c, zc, gr, n, L, r, Hh, R, dens=1.25 if far else 1.75, up=.42, e0=(.55, .95), e1=(.06, .22), leafy=1.); up = np.clip((p[0][:, 2] - gr(*c) - 3.4) / 2.6, 0, 1); f = rng.random(len(p[0])) < .28 + .52 * up; p[2][f] *= 1.15; van.add(o, p, l, np.where(f, rng.integers(2, 4, len(f)), rng.integers(0, 2, len(f))))
    van.done(B, sp, tw, rng); print('sprigs', len(van.spr[0]))
    land(gr, -60, 60, -4, 130, 300, 360, dirt(a=(.34, .20, .11), b=(.52, .35, .20), green=.55, gcol=(.13, .17, .035), gs=.5), power=1.7)
    G = grassmat(a=(.05, .12, .012), b=(.22, .32, .035), dryness=.18); on = lambda x, y: np.abs(x - path(y)) > .62 + .3 * noise2(x, y, 12, 3, .35)
    field(rng, 46000, lambda r, n: (lambda Y: r.uniform(-1, 1, n) * (4 + (Y + 1) * .85)), lambda r, n: -.4 + 55 * r.random(n) ** 1.7, gr, G, keep=lambda x, y: on(x, y), size=(.35, 1.05), h=.27, k=30, w=.0045, R=.09)
    fl = [mesh(f'pn{i}', *(lambda q: (q[0], q[1]))(leafgeo(.06, .045, .3, -.6)), lal, leafgeo(.06, .045, .3, -.6)[2], {'lr': np.full(12, i / 3)}, link=False) for i in range(3)]
    n = 9000; a, q = rng.random(n) * TAU, 6.6 * np.sqrt(rng.random(n)); x, y = -3.1 + q * np.cos(a), 9.6 + q * np.sin(a); k = y > .4; x, y = x[k], y[k]; a = rng.random(len(x)) * TAU; scatter('pankh', fl, np.column_stack([x, y, gr(x, y) + rng.uniform(.01, .11, len(x)) * on(x, y) + .008]), np.stack([np.cos(a), np.sin(a), rng.normal(0, .15, len(a))], -1), rng.uniform(.7, 1.2, len(a)), rng=rng)
    dl = patta('door', ((.05, .10, .02), (.09, .16, .03), (.15, .22, .04)), trans=.4); grove(rng, [(x, rng.uniform(36, 66), rng.uniform(4.5, 7.5)) for x in np.linspace(-48, 52, 26) + rng.normal(0, 1.5, 26)], dl, tw, gr, per=800, L=.34); META['grove'] = 1
    sun = (15, 63); world(rad(sun[0]), rad(sun[1]), .22, sun=8.5, sun_col=(1, .70, .40), sun_size=.8, dust=2.2, cloud=.55, ccol=(2.6, 2.0, 1.5), cdark=(.95, .85, .95)); camera((0, -2.6, 1.55), (.1, 6, 2.05), lens=25); EXPO = .55; SUN = (8.5, (1, .70, .40))

elif name == 'aandhi':                                                       # ---- 2. dust storm: date palms, neem, a wall of posters
    rng = np.random.default_rng(23); gr = lambda x, y: .07 * noise2(x, y, 3, 3, .06) * np.clip((y - 1) / 4, 0, 1)
    B = bark(light=(.36, .28, .21), dark=(.11, .08, .055), moss=.05, dust=(.46, .32, .19)); tw = bark('tw', light=(.32, .25, .18), moss=0, dusth=.01)
    nm = patta('neem', ((.055, .12, .02), (.10, .18, .03), (.17, .24, .05)), old=(.38, .32, .06), trans=.45, tcol=(.45, .48, .10)); sp = [tahni(f's{i}', rng, nm, tw, k=16, L=.082, W=.022, length=.34, side=1.05, up=.05, curl=(.3, 1.1), shed=.35) for i in range(4)]
    for c, zc, Hh, R, n, L, r in (((-5.6, 10.5), 2.7, 8.2, 5.0, 8, 5.2, .15), ((9.5, 23), 2.7, 8., 4.8, 7, 5., .14)): van.still.append(tanaa(c, zc, r * 1.7, gr, rng)); o, p, l = umbrella(rng, c, zc, gr, n, L, r, Hh, R, dens=1.9 if c[1] < 15 else 1.4, up=.75, e0=(.8, 1.25), e1=(.3, .7), droop=.05); van.add(o, p, l, rng.integers(0, 4, len(p[0])))
    van.done(B, sp, tw, rng); print('sprigs', len(van.spr[0]))
    kh = patta('khajoor', ((.07, .11, .04), (.12, .17, .06), (.18, .22, .08)), trans=.3, gloss=.38, tcol=(.45, .45, .12))
    for x, y, h in ((3.4, 9.5, 6.4), (5.6, 12.5, 7.6), (1.4, 17, 7.), (-1.8, 24, 7.5), (13, 19, 8.)): palm(rng, x, y, h, kh, B, gr)
    land(gr, -60, 60, -4, 130, 260, 320, dirt(a=(.40, .27, .16), b=(.58, .43, .28), green=.12, gcol=(.20, .19, .07)), power=1.7)
    G = grassmat(a=(.12, .13, .04), b=(.38, .33, .13), dryness=.6); field(rng, 15000, lambda r, n: (lambda Y: r.uniform(-1, 1, n) * (4 + (Y + 1) * .85)), lambda r, n: 1.5 + 45 * r.random(n) ** 1.6, gr, G, keep=lambda x, y: (noise2(x, y, 9, 3, .16) > .10) & ~((y < 4.3) & (x < 0)), size=(.4, 1.1), h=.30, k=24, w=.005, R=.10)
    # the wall: old lime plaster over brick, its face is the plane y = 3.4
    wm = M('deewar'); g = wm.n('NewGeometry'); p = g.outputs['Position']; z = wm.n('SeparateXYZ', {0: p}).outputs[2]; n1 = wm.noise(p, 1.3, 8, .65); n2 = wm.noise(p, 9, 7, .7); st = wm.noise(wm.map(p, (7, 7, .5)), 1., 6, .6); c = wm.mix(wm.ramp(n1, (.35, 0.), (.65, 1.)), (.56, .44, .29), (.70, .58, .40)); c = wm.mix(wm.math('MULTIPLY', wm.ramp(st, (.5, 0.), (.72, 1.)), .5), c, (.30, .22, .15)); c = wm.mix(wm.ramp(n2, (.30, .7), (.42, 0.)), c, (.38, .27, .18)); c = wm.mix(wm.ramp(wm.math('ADD', wm.math('MULTIPLY', z, 1.4), n1), (.4, .8), (1.1, 0.)), c, (.40, .27, .17)); wmt = wm.out(wm.bsdf(c, .92, .15, wm.bump(wm.math('ADD', n1, wm.math('MULTIPLY', n2, .5)), .018, .8)))
    v, f, q = boxes(np.array([[-3.1, 3.53, 1.0], [-3.1, 3.53, 2.06], [-.42, 3.53, 1.05]]), np.array([[5.2, .26, 2.0], [5.3, .36, .10], [.36, .40, 2.1]]), np.zeros(3), rng); bevel(mesh('deewar', v, f, wmt, attrs={'lr': q}, smooth=False), .012); STAT += ['deewar']
    dl = patta('door', ((.09, .11, .05), (.14, .16, .07), (.19, .20, .09)), trans=.35); grove(rng, [(x, rng.uniform(38, 66), rng.uniform(3.8, 6)) for x in np.linspace(-46, 50, 22) + rng.normal(0, 1.5, 22)], dl, tw, gr, per=600, L=.36); META['grove'] = 1
    sun = (26, 128); world(rad(sun[0]), rad(sun[1]), 1., sun=3.0, sun_col=(1, .72, .42), sun_size=9, flat=(.8, .5, .3)); w_ = s.world.node_tree; k = M.__new__(M); k.t = w_; d = k.n('TexCoord').outputs['Generated']; x, y, z = k.n('SeparateXYZ', {0: d}).outputs
    v = k.n('CombineXYZ', {0: k.math('MULTIPLY', x, 1.6), 1: k.math('MULTIPLY', y, 1.6), 2: k.math('MULTIPLY', z, 3.6)}).outputs[0]; n1 = k.noise(v, 1.7, 9, .60, .7); n2 = k.noise(v, 3.8, 8, .62, .5); c = k.ramp(z, (0., (.74, .47, .25)), (.22, (.66, .43, .25)), (.6, (.40, .30, .23))); c = k.mix(k.ramp(n1, (.36, 0.), (.68, .85)), c, (.27, .165, .095)); c = k.mix(k.math('MULTIPLY', k.ramp(n2, (.5, 0.), (.75, .6)), k.ramp(z, (.02, 0.), (.2, 1.))), c, (.95, .68, .40))
    sd = (math.cos(rad(26)) * math.cos(rad(128)), math.cos(rad(26)) * math.sin(rad(128)), math.sin(rad(26))); dt = k.math('MAXIMUM', k.n('VectorMath', {0: d, 1: sd}, operation='DOT_PRODUCT').outputs['Value'], 0.); c = k.mix(k.math('MULTIPLY', k.math('POWER', dt, 26.), .75), c, (1.7, 1.12, .60)); c = k.mix(k.math('MULTIPLY', k.math('SUBTRACT', dt, math.cos(rad(1.5))), 9000., clamp=True), c, (2.8, 2.1, 1.3)); bg = [q for q in w_.nodes if q.type == 'BACKGROUND'][0]; k._set(bg.inputs[0], c); bg.inputs[1].default_value = .85
    camera((.1, -2.6, 1.5), (0., 6, 2.0), lens=25); EXPO = .35; SUN = (3.0, (1, .72, .42)); META['wall'] = 3.4

elif name == 'baarish':                                                      # ---- 3. monsoon: kadamb over a brimming pond
    rng = np.random.default_rng(37); sh = lambda x: 5.6 + .5 * np.sin(x * .5 + 1) + .25 * np.sin(x * 1.3); near = lambda x: .55 + .30 * np.sin(x * .8 + 2) + .22 * x * (x > 0) * 0
    gr = lambda x, y: np.clip(np.maximum((y - sh(x)) * .16, (near(x) - y) * .20), -.5, .75) + .06 * noise2(x, y, 4, 3, .16) + .010 * np.maximum(y - 9, 0)
    B = bark(light=(.25, .20, .15), dark=(.07, .05, .035), moss=.8, dust=(.16, .11, .07), wet=.9); tw = bark('tw', light=(.18, .14, .10), moss=.3, dusth=.01, wet=.9)
    kd = patta('kadamb', ((.045, .16, .025), (.085, .25, .035), (.16, .36, .05)), gloss=.17, trans=.42, tcol=(.32, .52, .06)); gm = M('gend'); c = gm.mix(gm.attr('lr'), (.80, .22, .02), (.95, .62, .22)); gmt = gm.out(gm.bsdf(c, .5, .3))
    sp = [tahni(f's{i}', rng, kd, tw, k=8, L=.20, W=.115, length=.36, side=1.0, up=.1, curl=(.3, 1.1), shed=.12, both=False) for i in range(3)] + [gend('s3', gmt, r=.042)]
    for c, zc, Hh, R, n, L, r in (((-3.6, 8.6), 2.5, 7.4, 5.2, 9, 5.2, .15), ((7.6, 13.5), 2.6, 7.6, 5., 8, 5., .14), ((-13, 17), 2.6, 8., 5.4, 8, 5., .14)):
        van.still.append(tanaa(c, zc, r * 1.75, gr, rng)); o, p, l = umbrella(rng, c, zc, gr, n, L, r, Hh, R, dens=1.65 if c[1] < 10 else 1.3, up=.45, droop=.08, e0=(.5, 1.1), e1=(-.05, .3)); f = rng.random(len(p[0])) < .11; van.add(o, p, l, np.where(f, 3, rng.integers(0, 3, len(f))))
    van.done(B, sp, tw, rng); print('sprigs', len(van.spr[0]))
    land(gr, -60, 60, -4, 130, 320, 420, dirt(a=(.13, .085, .05), b=(.22, .15, .09), green=.75, gcol=(.05, .10, .02), wet=1.), power=1.7)
    G = grassmat(a=(.03, .10, .012), b=(.13, .28, .035), dryness=.04); field(rng, 42000, lambda r, n: (lambda Y: r.uniform(-1, 1, n) * (4 + (Y + 1) * .85)), lambda r, n: -.8 + 50 * r.random(n) ** 1.6, gr, G, keep=lambda x, y: (gr(x, y) > .015) & (noise2(x, y, 9, 3, .2) > -.35), size=(.4, 1.1), h=.28, k=28, w=.0055, R=.09)
    field(rng, 900, lambda r, n: r.uniform(-9, 9, n), lambda r, n: r.uniform(-.2, 7.5, n), gr, G, keep=lambda x, y: (np.abs(gr(x, y)) < .07) & (noise2(x, y, 8, 2, .3) > .0) & ((y > 3) | (np.abs(x) > 1.6)), size=(.6, 1.2), h=.75, k=20, w=.009, name='sarkanda', R=.10)
    def kp(r): a = np.linspace(.14, TAU - .14, 30); return np.concatenate([[[0, 0, .004]], np.stack([r * np.cos(a), r * np.sin(a), .010 + .02 * np.sin(a * 3) ** 2], -1)]), np.array([(0, i, i + 1) for i in range(1, 30)])
    pm = leafmat('kamalpatta', ((.03, .11, .03), (.06, .17, .04), (.11, .22, .05)), old=0, gloss=.25, trans=.1); ch = []
    for i, r in enumerate((.26, .20, .15)): v, f = kp(r); ch.append(mesh(f'pad{i}', v, f, pm, np.tile([[.2, .5]], (f.size, 1)), {'lr': np.full(len(f), i / 3)}, link=False))
    q = np.concatenate([c + rng.normal(0, .6, (k, 2)) * [1.6, .7] for c, k in zip(((-3.6, 3.2), (3.4, 4.2), (-1.0, 4.8), (5.8, 3.), (-6.5, 4.5)), (22, 24, 12, 18, 18))]); kpp = []
    for a in q:
        if all(np.hypot(*(a - k)) > .36 for k in kpp) and gr(*a) < -.10: kpp.append(a)
    kpp = np.array(kpp); a = rng.random(len(kpp)) * TAU; scatter('kamalpatte', ch, np.column_stack([kpp, np.full(len(kpp), .006)]), np.stack([np.cos(a), np.sin(a), 0 * a], -1), rng.uniform(.75, 1.25, len(kpp)), 0 * a, rng)
    dl = patta('door', ((.03, .075, .03), (.05, .11, .04), (.08, .15, .05)), trans=.35); grove(rng, [(x, rng.uniform(30, 60), rng.uniform(4.5, 7.5)) for x in np.linspace(-46, 50, 26) + rng.normal(0, 1.5, 26)], dl, tw, gr, per=800, L=.36); META['grove'] = 1; META['water'] = 1.
    sun = (52, 110); world(rad(sun[0]), rad(sun[1]), 1., sun=.9, sun_col=(.80, .90, 1), sun_size=40, flat=(.3, .4, .5)); w_ = s.world.node_tree; k = M.__new__(M); k.t = w_; d = k.n('TexCoord').outputs['Generated']; x, y, z = k.n('SeparateXYZ', {0: d}).outputs; zz = k.math('ADD', k.math('MAXIMUM', z, 0.), .20); v = k.n('CombineXYZ', {0: k.math('DIVIDE', x, zz), 1: k.math('DIVIDE', y, zz), 2: 0.}).outputs[0]
    n1 = k.noise(v, .9, 10, .58, .5); n2 = k.noise(v, 2.4, 8, .6, .3); c = k.ramp(z, (0., (.46, .54, .58)), (.13, (.33, .40, .47)), (.5, (.17, .215, .28))); c = k.mix(k.math('MULTIPLY', k.ramp(n1, (.38, 0.), (.66, 1.)), k.ramp(z, (.0, .15), (.18, .9))), c, (.075, .10, .14)); c = k.mix(k.math('MULTIPLY', k.ramp(n2, (.55, 0.), (.8, .5)), k.ramp(z, (.0, .2), (.2, 1.))), c, (.42, .48, .54)); bg = [q for q in w_.nodes if q.type == 'BACKGROUND'][0]; k._set(bg.inputs[0], c); bg.inputs[1].default_value = 1.
    l = bpy.data.lights.new('bijli', 'SUN'); l.energy = 0.; l.angle = rad(3); l.color = (.72, .82, 1); ob = bpy.data.objects.new('bijli', l); s.collection.objects.link(ob); ob.rotation_euler = Vector((-.55, .62, .42)).to_track_quat('Z', 'Y').to_euler()
    camera((.1, -2.7, 1.62), (.1, 6, 1.75), lens=25); EXPO = 1.35; SUN = (.9, (.80, .90, 1))

elif name == 'kohra':                                                        # ---- 4. winter fog: a bamboo grove, pale sun behind it
    rng = np.random.default_rng(41); path = lambda y: .55 * np.sin(y * .30 + .3) + .02 * y; gr = lambda x, y: .10 * noise2(x, y, 3, 3, .07) + .03 * noise2(x, y, 4, 3, .3) - .07 * np.exp(-((x - path(y)) / 1.) ** 2)
    m = M('baans'); uv = m.n('TexCoord').outputs['UV']; u_, vv, _ = m.n('SeparateXYZ', {0: uv}).outputs; r = m.attr('rnd'); sg = m.math('FRACT', m.math('ADD', m.math('MULTIPLY', vv, 3.1), r)); ring = m.ramp(m.math('ABSOLUTE', m.math('SUBTRACT', sg, .5)), (.0, 1.), (.045, 0.)); band = m.ramp(m.math('SUBTRACT', sg, .5), (.03, 1.), (.16, 0.)); n = m.noise(m.map(uv, (30, 1.2, 1)), 1, 6, .6); c = m.mix(r, (.13, .22, .05), (.30, .33, .09)); c = m.mix(m.math('MULTIPLY', n, .55), c, (.34, .27, .10)); c = m.mix(m.math('MULTIPLY', band, .4), c, (.55, .58, .42)); c = m.mix(ring, c, (.10, .075, .03)); bm = m.out(m.bsdf(c, .34, .5, m.bump(ring, .006, .8))); tw = bark('tw', light=(.30, .30, .12), dark=(.12, .12, .05), moss=0, dusth=.01)
    bp = patta('baanspatta', ((.07, .15, .02), (.13, .24, .03), (.21, .31, .045)), old=(.48, .38, .12), gloss=.4, trans=.5, tcol=(.55, .62, .10)); sp = [tahni(f's{i}', rng, bp, tw, k=7, L=.165, W=.021, length=.17, side=.75, up=-.1, curl=(.1, .8), shed=.45) for i in range(4)]
    cl = [(-2.7, 3.2, 22, .42), (2.9, 4.0, 22, .45), (-3.9, 6.2, 26, .6), (4.4, 7.4, 26, .6), (-2.5, 9.2, 24, .5), (3.0, 11.2, 26, .55), (-5.5, 11, 24, .7), (6.5, 13, 24, .7), (-3.0, 14.5, 26, .6), (3.4, 17, 26, .6), (-7, 18, 24, .8), (-.9, 21, 26, .9), (8, 20, 22, .8)]
    C = np.concatenate([np.array([x, y]) + rng.normal(0, r, (n, 2)) for x, y, n, r in cl]); far = C[:, 1] > 12
    for q, d in ((C[~far], .95), (C[far], .55)): o, p, l = baans(rng, q, gr, (7.5, 11.5), (.030, .047), d); van.add(o, p, l, rng.integers(0, 4, len(p[0])))
    van.done(bm, sp, tw, rng, k=(12, 5, 4, 3), rough=0.); print('sprigs', len(van.spr[0]))
    land(gr, -50, 50, -4, 110, 260, 340, dirt(a=(.20, .14, .085), b=(.32, .23, .14), green=.35, gcol=(.09, .12, .03)), power=1.7)
    G = grassmat(a=(.05, .10, .02), b=(.17, .24, .05), dryness=.3); field(rng, 14000, lambda r, n: (lambda Y: r.uniform(-1, 1, n) * (3 + (Y + 1) * .8)), lambda r, n: 0. + 40 * r.random(n) ** 1.6, gr, G, keep=lambda x, y: (np.abs(x - path(y)) > 1.0) & (noise2(x, y, 9, 3, .2) > .0), size=(.4, 1.), h=.24, k=24, w=.005, R=.10)
    dm = patta('sookha', ((.30, .21, .09), (.42, .31, .14), (.52, .42, .22)), trans=.2, tcol=(.5, .4, .15)); n = 26000; y = -.5 + 34 * rng.random(n) ** 1.6; x = rng.uniform(-1, 1, n) * (3 + (y + 1) * .7); k = (np.abs(x - path(y)) > .5) | (rng.random(n) < .4); ch = []
    for i in range(3): V, F, U = leafgeo(.15, .02, rng.uniform(.1, .6), rng.uniform(-.4, .9)); ch.append(mesh(f'sl{i}', V, F, dm, U, {'lr': np.full(len(F), i / 3)}, link=False))
    x, y = x[k], y[k]; a = rng.random(len(x)) * TAU; scatter('sookhe', ch, np.column_stack([x, y, gr(x, y) + rng.uniform(.004, .03, len(x))]), np.stack([np.cos(a), np.sin(a), rng.normal(0, .12, len(x))], -1), rng.uniform(.6, 1.2, len(x)), rng.uniform(-.4, .4, len(x)), rng)
    # a notice post by the path
    wd = bark('khamba', light=(.30, .22, .15), dark=(.10, .07, .05), moss=.5, dusth=.2); wood('khamba', [tubes(np.array([[[-1.42, 3.0, z] for z in np.linspace(-.1, 1.95, 12)]]), np.full((1, 12), .055), 14, .03, rng)], wd); v, f, q = boxes(np.array([[-1.42, 2.93, 1.52]]), np.array([[.62, .025, .74]]), np.zeros(1), rng); bevel(mesh('takhta', v, f, wd, attrs={'lr': q}, smooth=False), .006); STAT += ['khamba', 'takhta']
    sun = (17, 82); world(rad(sun[0]), rad(sun[1]), 1., sun=3.4, sun_col=(1, .84, .62), sun_size=4, flat=(.6, .66, .70)); w_ = s.world.node_tree; k = M.__new__(M); k.t = w_; d = k.n('TexCoord').outputs['Generated']; z = k.n('SeparateXYZ', {0: d}).outputs[2]; sd = (math.cos(rad(17)) * math.cos(rad(82)), math.cos(rad(17)) * math.sin(rad(82)), math.sin(rad(17))); dt = k.math('MAXIMUM', k.n('VectorMath', {0: d, 1: sd}, operation='DOT_PRODUCT').outputs['Value'], 0.); c = k.ramp(z, (0., (.74, .76, .74)), (.4, (.56, .63, .70)), (1., (.40, .50, .62))); c = k.mix(k.math('MULTIPLY', k.math('POWER', dt, 9.), .8), c, (1.25, 1.06, .82)); c = k.mix(k.math('MULTIPLY', k.math('SUBTRACT', dt, math.cos(rad(1.1))), 9000., clamp=True), c, (4.5, 3.9, 3.)); bg = [q for q in w_.nodes if q.type == 'BACKGROUND'][0]; k._set(bg.inputs[0], c); bg.inputs[1].default_value = .8
    camera((-.05, -2.4, 1.5), (.05, 6, 1.95), lens=25); EXPO = .45; SUN = (3.4, (1, .84, .62)); META['wall'] = 2.9175

elif name == 'barf':                                                         # ---- 5. snow: Himalayan cedars
    rng = np.random.default_rng(53); path = lambda y: -.5 + .7 * np.sin(y * .16) - .04 * y
    gr = lambda x, y: .22 * noise2(x, y, 3, 3, .05) - .08 * np.exp(-((x - path(y)) / 1.) ** 2) + .05 * np.maximum(np.abs(x - path(y)) - 2, 0) + .02 * np.maximum(y - 5, 0)
    B = bark(light=(.27, .21, .17), dark=(.08, .06, .05), moss=.15, dust=(.80, .84, .9), dusth=.35); tw = bark('tw', light=(.22, .17, .13), moss=0, dusth=.01)
    dd = patta('deodar', ((.030, .085, .050), (.050, .125, .070), (.085, .17, .095)), gloss=.5, trans=.25, tcol=(.16, .28, .10), barf=.12); sp = [tahni(f's{i}', rng, dd, tw, k=44, L=.085, W=.0095, length=.28, side=.95, up=.25, curl=(-.1, .4), taper=.2, shed=.15) for i in range(3)]
    # one sprig in three carries a pad of snow
    sm = M('barfpatta'); smt = sm.out(sm.bsdf((.88, .91, .97), .7, .3, **{'Subsurface Weight': .3, 'Subsurface Radius': (.03, .05, .08)})); sp.append(tahni('s3', rng, smt, tw, k=9, L=.15, W=.085, length=.26, side=.6, up=.15, curl=(.2, .9), fold=(-.35, -.1)))
    for (x, y, h, nb, d) in ((-4.4, 7.6, 11.5, 120, 1.), (4.6, 9.4, 12.5, 125, .95), (-1.9, 14.5, 10.5, 95, .75), (8.8, 13.5, 13, 95, .7), (-9.6, 13, 13, 95, .7), (2.0, 20, 11, 80, .6), (-6.2, 22, 12.5, 80, .6), (6.6, 23, 12, 75, .55), (13.5, 21, 13, 75, .55), (-14, 22, 13, 75, .55)):
        o, p, l = shanku(rng, np.array([x, y]), h, gr, R=.25, r=.019 * h, nb=nb, dens=d, z0=.08); p[2][:] *= 1.15 / d ** .35; sn = rng.random(len(p[0])) < .15; p[0][sn, 2] += .02; van.add(o, p, l, np.where(sn, 3, rng.integers(0, 3, len(sn))))
    van.done(B, sp, tw, rng, k=(16, 7, 4, 3)); print('sprigs', len(van.spr[0]))
    land(gr, -70, 70, -4, 120, 420, 460, snowmat(), power=1.7)
    G = grassmat(a=(.16, .13, .08), b=(.42, .34, .20), dryness=.7); field(rng, 700, lambda r, n: (lambda Y: r.uniform(-1, 1, n) * (4 + (Y + 1) * .85)), lambda r, n: .3 + 18 * r.random(n) ** 1.3, gr, G, keep=lambda x, y: (np.abs(x - path(y)) > .9) & (noise2(x, y, 9, 3, .2) > .15), size=(.5, 1.1), h=.34, k=14, w=.004, R=.08)
    pm = M('pahaad'); g = pm.n('NewGeometry'); nz = pm.n('SeparateXYZ', {0: g.outputs['Normal']}).outputs[2]; n = pm.noise(g.outputs['Position'], .06, 8, .65); c = pm.mix(pm.ramp(pm.math('ADD', nz, pm.math('MULTIPLY', n, .5)), (.85, 0.), (1.05, 1.)), (.16, .19, .25), (.84, .88, .96)); pmt = pm.out(pm.bsdf(c, .9, .1)); pahaad(420, 175, 5, pmt, -520, 520, 150, 420, 90, -10); pahaad(260, 62, 9, pmt, -360, 360, 90, 360, 70, -6); STAT += ['pahaad']
    dl = patta('door', ((.03, .06, .045), (.045, .085, .06), (.07, .11, .08)), trans=.2, barf=.35); C = [(x, rng.uniform(36, 75), rng.uniform(9, 14)) for x in np.linspace(-60, 60, 58) + rng.normal(0, 1.5, 58)]; P, D, S, st = [], [], [], []
    ds = [tahni(f'gs{i}', rng, dl, tw, k=13, L=.5, W=.16, length=.9, side=.8, up=.1, both=False) for i in range(2)]
    for x, y, h in C: n = 520; t = 1 - np.sqrt(rng.random(n)); a = rng.random(n) * TAU; r = .23 * h * (1 - t) ** .9 * rng.uniform(.35, 1, n) ** .5; P.append(np.column_stack([x + r * np.cos(a), y + r * np.sin(a), gr(x, y) + .06 * h + t * h * .94 - .25 * r])); D.append(np.column_stack([np.cos(a), np.sin(a), -.25 + 0 * a + 1.2 * t ** 4])); S.append(rng.uniform(.6, 1., n) * (1.15 - .6 * t))
    scatter('grove', ds, np.concatenate(P), np.concatenate(D), np.concatenate(S), rng=rng); META['grove'] = 1; GC = C
    sun = (9, 48); world(rad(sun[0]), rad(sun[1]), 1., sun=2.6, sun_col=(1, .66, .46), sun_size=5, flat=(.5, .6, .8)); w_ = s.world.node_tree; k = M.__new__(M); k.t = w_; d = k.n('TexCoord').outputs['Generated']; x, y, z = k.n('SeparateXYZ', {0: d}).outputs; v = k.n('CombineXYZ', {0: k.math('MULTIPLY', x, 1.4), 1: k.math('MULTIPLY', y, 1.4), 2: k.math('MULTIPLY', z, 4.5)}).outputs[0]; n1 = k.noise(v, 1.5, 8, .55, .5); sd = (math.cos(rad(9)) * math.cos(rad(48)), math.cos(rad(9)) * math.sin(rad(48)), math.sin(rad(9))); dt = k.math('MAXIMUM', k.n('VectorMath', {0: d, 1: sd}, operation='DOT_PRODUCT').outputs['Value'], 0.)
    c = k.ramp(z, (0., (.70, .62, .66)), (.14, (.52, .56, .70)), (.5, (.28, .37, .55))); c = k.mix(k.ramp(n1, (.40, 0.), (.70, .75)), c, (.62, .62, .70)); c = k.mix(k.math('MULTIPLY', k.math('POWER', dt, 7.), .7), c, (1.25, .80, .58)); bg = [q for q in w_.nodes if q.type == 'BACKGROUND'][0]; k._set(bg.inputs[0], c); bg.inputs[1].default_value = .95
    camera((0, -2.6, 1.55), (0., 6, 2.15), lens=25); EXPO = .55; SUN = (2.6, (1, .66, .46))

elif name in ('aangan_subah', 'aangan_raat', 'chulha_subah', 'chulha_raat'):  # ---- a courtyard, by morning sun or by lamplight, from two places
    import aangan; rng = np.random.default_rng(61); gr = aangan.gr; LAMPS = aangan.bana(van, rng); META['grove'] = 1; STAT += ['saman']; print('sprigs', len(van.spr[0]), 'lamps', len(LAMPS)); raat = name.endswith('raat')
    if raat:
        sun = (46, 118); world(rad(sun[0]), rad(sun[1]), 1., sun=.075, sun_col=(.55, .70, 1), sun_size=1.2, flat=(.01, .02, .05)); w_ = s.world.node_tree; k = M.__new__(M); k.t = w_; d = k.n('TexCoord').outputs['Generated']; x, y, z = k.n('SeparateXYZ', {0: d}).outputs; c = k.ramp(z, (0., (.060, .070, .110)), (.12, (.030, .045, .095)), (.5, (.010, .018, .052))); zz = k.math('ADD', k.math('MAXIMUM', z, 0.), .15); v = k.n('CombineXYZ', {0: k.math('DIVIDE', x, zz), 1: k.math('DIVIDE', y, zz), 2: 0.}).outputs[0]; n1 = k.noise(v, .8, 8, .58, .5); c = k.mix(k.math('MULTIPLY', k.ramp(n1, (.48, 0.), (.72, .7)), k.ramp(z, (0., .1), (.2, 1.))), c, (.052, .064, .100))
        st = k.n('TexVoronoi', {'Vector': d, 'Scale': 95.}, feature='F1'); sc_ = k.n('SeparateColor', {0: st.outputs['Color']}).outputs; g = k.math('MULTIPLY', k.ramp(st.outputs['Distance'], (0., 1.), (.075, 0.)), k.math('POWER', sc_[0], 7.)); lp = k.n('LightPath').outputs['Is Camera Ray']; c = k.mix(k.math('MULTIPLY', k.math('MULTIPLY', g, lp), k.ramp(n1, (.45, 1.), (.62, 0.))), c, (1.5, 1.6, 1.9)); bg = [q for q in w_.nodes if q.type == 'BACKGROUND'][0]; k._set(bg.inputs[0], c); bg.inputs[1].default_value = .62; EXPO = 2.6; SUN = (.075, (.55, .70, 1))
        def lamp(nm, p, w, col, r, sp=None): l = bpy.data.lights.new(nm, 'POINT'); l.energy = 0.; l.color = col; l.shadow_soft_size = r; l['w'] = w; ob = bpy.data.objects.new(nm, l); s.collection.objects.link(ob); ob.location = p
        for i, q in enumerate(LAMPS): lamp('jyoti_b' if q[4] == 0 else 'jyoti_c', (q[0], q[1], q[2] + (q[3] * .55 if q[4] == 0 else .16)), .55 if q[4] == 0 else 5.5, (1, .47, .15) if q[4] == 0 else (1, .40, .10), .010 if q[4] == 0 else .07)
        lamp('jyoti_c', (-.9, 8.4, 1.5), 7., (1, .50, .18), .05); lamp('jyoti_c', (2.9, 8.6, 1.7), 6., (1, .50, .18), .05); lamp('jyoti_c', (-3.45, 3.62, .30), 2.5, (1, .40, .10), .06)
    else:
        sun = (31, 206); world(rad(sun[0]), rad(sun[1]), .30, sun=6.2, sun_col=(1, .74, .46), sun_size=.7, dust=1.8, cloud=.35, ccol=(2.2, 1.9, 1.6), cdark=(.9, .88, .95)); EXPO = .35; SUN = (6.2, (1, .74, .46))
    if name.startswith('aangan'): camera((.05, -2.6, 1.50), (-.05, 4.5, 1.50), lens=25, focus=5., f=5.); RX = 1400
    else: camera((-1.35, .85, 1.28), (-3.0, 4.3, 1.08), lens=26, focus=3.6, f=5.); RX = 1450
# ---- the sprigs, in sheets by distance so that what hides behind is lit too ----------------------------------------------
cam = s.camera; bpy.context.view_layer.update(); cp = np.array(cam.location); fw = -np.array(cam.matrix_world.to_3x3())[:, 2]
P, D, S, CH = van.spr; NL = 3; dep = (P - cp) @ fw; cut = np.quantile(dep, np.linspace(0, 1, NL + 1)); cut[-1] += 1; ly = np.clip(np.searchsorted(cut, dep, side='right') - 1, 0, NL - 1); rl = np.random.default_rng(5).uniform(-.5, .5, len(P)); IDX = {}
for i in range(NL):
    for c in range(len(van.sprigs)):
        k = np.where((ly == i) & (CH == c))[0]
        if len(k): scatter(f'patte{i}_{c}', van.sprigs[c], P[k], D[k], S[k], roll=rl[k]); IDX[f'patte{i}_{c}'] = k
s.view_settings.exposure = EXPO
if mode == 'draft' and 'raat' in name:
    for o in s.objects:
        if o.type == 'LIGHT' and o.name.startswith('jyoti'): o.data.energy = o.data['w']
    s.cycles.use_light_tree = True
if mode == 'draft': render(f'/tmp/{name}.png', W, H, SPP, EXPO, bounces=5); sys.exit()

# ---- export ----------------------------------------------------------------------------------------------------------------
OUT = os.path.abspath(f'parat/{name}'); os.makedirs(OUT, exist_ok=True)
LAY = {'plate': ['zameen'] + STAT, **({'beech': ['beech'], 'aage': ['aage']} if 'aangan' in globals() else {}), 'door': ['grove', 'grovewood', 'palm', 'palmwood'], 'ghaas': ['ghaas', 'sarkanda', 'pankh', 'sookhe', 'kamalpatte'], 'lakdi': ['tana', 'T0', 'T1', 'T2', 'T3'], **{f'patte{i}': [f'patte{i}_{c}' for c in range(9)] for i in range(NL)}}
def getm(o):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data if o.modifiers and o.modifiers[0].type == 'BEVEL' else o.data; V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); me.calc_loop_triangles(); F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', F); return V.reshape(-1, 3), F.reshape(-1, 3)
if not only or 'geo' in only:
    ex = {}; dg = bpy.context.evaluated_depsgraph_get(); I = {}; ch = set()
    for x in dg.object_instances:
        if x.is_instance and x.parent: pn = x.parent.original.name; on = x.instance_object.original.name; I.setdefault((pn, on), []).append([v for r in x.matrix_world[:3] for v in r]); ch.add(on)
    for (pn, on), L in I.items(): ex[f'inst|{pn}|{on}'] = np.array(L, np.float32)
    for on in ch: ex[f'mesh|{on}|V'], ex[f'mesh|{on}|F'] = getm(bpy.data.objects[on])
    for o in s.objects:
        if o.type == 'MESH' and len(o.data.polygons): ex[f'mesh|{o.name}|V'], ex[f'mesh|{o.name}|F'] = getm(o)
    for i in range(4): ex[f'T{i}P'], ex[f'T{i}R'] = van.T[i].astype(np.float32), van.R[i].astype(np.float32); ex[f'L{i}b'], ex[f'L{i}t'] = van.L[i]
    ex['Tk'] = np.array(van.k); ex['sprP'] = P
    for k, v in IDX.items(): ex['idx|' + k] = v
    el, az = rad(sun[0]), rad(sun[1]); ex['cam'] = np.array(cam.matrix_world); ex['lens'] = np.array([cam.data.lens, cam.data.sensor_width]); ex['sun'] = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el), *[SUN[0] * v / math.pi for v in SUN[1]]]); ex['lamps'] = LAMPS if 'LAMPS' in globals() else np.zeros((0, 6)); ex['water'] = np.array(META['water']); ex['wall'] = np.array(META.get('wall', 0.))
    xs = np.linspace(-30, 30, 1201); ys = np.linspace(-4, 26, 601); X, Y = np.meshgrid(xs, ys); ex['gr'] = gr(X, Y).astype(np.float32); ex['grb'] = np.array([-30, 30, -4, 26.]); np.savez(OUT + '/geo.npz', **ex); print({k: len(v) for k, v in I.items()})
def setup(w, h, spp):
    r = s.render; c = s.cycles; r.engine = 'CYCLES'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 4; c.caustics_reflective = False; c.caustics_refractive = False; c.use_light_tree = False; r.use_persistent_data = True; r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
setup(W, H, SPP); i = s.render.image_settings
if not only or 'lut' in only: n = 40; g = .18 * 2 ** (-12 + 19 * np.linspace(0, 1, n)); g[0] = 0; A, B_, Cc = np.meshgrid(g, g, g, indexing='ij'); px = np.stack([A, B_, Cc, 0 * A + 1], -1).astype(np.float32); im = bpy.data.images.new('lut', n * n, n, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(px.ravel()); i.file_format = 'PNG'; i.color_mode = 'RGB'; i.color_depth = '16'; im.save_render(OUT + '/lut.png', scene=s)
i.file_format = 'OPEN_EXR'; i.color_mode = 'RGBA'; i.color_depth = '16'; i.exr_codec = 'ZIP'; NOTMESH = [o for o in s.objects if o.type == 'MESH']
def sheet(ln, obs, tag=''):
    for o in NOTMESH: o.visible_camera = base(o.name) in obs
    if not tag: k_ = 1. if ln == 'plate' else 2 / 3; s.render.resolution_x, s.render.resolution_y = int(W * k_), int(H * k_)
    s.render.film_transparent = ln != 'plate'; s.render.filepath = f'{OUT}/{ln}{tag}.exr'; t0 = time.time(); bpy.ops.render.render(write_still=True); print(name, ln + tag, 'sec', round(time.time() - t0, 1), flush=True)
for ln, obs in LAY.items():
    if not only or ln in only: sheet(ln, obs)
if name == 'baarish' and (not only or 'bijli' in only):                      # the same scene lit by the lightning alone
    e0 = bpy.data.objects['sun'].data.energy; b0 = bg.inputs[1].default_value; bpy.data.objects['sun'].data.energy = 0; bg.inputs[1].default_value = 0; bpy.data.objects['bijli'].data.energy = 9.; setup(W // 2, H // 2, max(8, SPP // 2))
    for ln, obs in LAY.items(): sheet(ln, obs, '_b')
    bpy.data.objects['sun'].data.energy = e0; bg.inputs[1].default_value = b0; bpy.data.objects['bijli'].data.energy = 0
if name.endswith('raat'):                                                    # lamps alone, stove and rooms alone: hawa.py makes each flicker
    e0 = bpy.data.objects['sun'].data.energy; b0 = bg.inputs[1].default_value; bpy.data.objects['sun'].data.energy = 0; bg.inputs[1].default_value = 0; J = [o.data for o in s.objects if o.type == 'LIGHT' and o.name.startswith('jyoti')]
    for tg in ('_b', '_c'):
        for l in J: l.energy = l['w'] if l.name.startswith('jyoti' + tg) else 0
        setup(int(W * .6), int(H * .6), SPP); s.cycles.use_light_tree = True; s.cycles.adaptive_threshold = .02
        for ln, obs in LAY.items():
            if not only or tg in only or ln + tg in only: sheet(ln, obs, tg)
    for l in J: l.energy = 0
    bpy.data.objects['sun'].data.energy = e0; bg.inputs[1].default_value = b0
if not only or 'probe' in only:                                              # how bright the sky is from every side, where Radha and the papers are
    lamp = bpy.data.objects['sun']; lamp.data.energy = 0; setup(96, 96, 128); m = M('gola'); wm = m.out(m.n('BsdfDiffuse', {'Color': (1., 1., 1.)}).outputs[0]); q = cp + fw * 3.0 + (np.array(cam.matrix_world.to_3x3())[:, 0] * (RX - 960) / 1333 * 3.0 if 'RX' in globals() else 0); R = .1; th = np.linspace(0, np.pi, 40); b = lathe('gola', [(R * math.sin(t), -R * math.cos(t)) for t in th], wm, tuple(q), 60)
    for o in NOTMESH: o.visible_camera = False
    cd = bpy.data.cameras.new('pc'); cd.type = 'ORTHO'; cd.ortho_scale = 2 * R; co = bpy.data.objects.new('pc', cd); s.collection.objects.link(co); co.matrix_world = cam.matrix_world.copy(); co.location = q - fw * .4; cd.clip_start = .2; s.camera = co; s.render.film_transparent = False; s.render.filepath = OUT + '/probe.exr'; bpy.ops.render.render(write_still=True)
    if name.endswith('raat'):
        bg.inputs[1].default_value = 0; s.cycles.use_light_tree = True
        for tg in ('_b', '_c'):
            for l in J: l.energy = l['w'] if l.name.startswith('jyoti' + tg) else 0
            s.render.filepath = OUT + f'/probe{tg}.exr'; bpy.ops.render.render(write_still=True)
print('done', name, flush=True)
