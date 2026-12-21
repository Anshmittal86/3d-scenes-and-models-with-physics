"""Set: a rooftop (chhat) in the late afternoon. Cement floor with old stains, whitewashed parapet, a stair room, a black
water tank, four washing lines on iron pipes, neighbouring roofs and a neem behind.  python set_chhat.py W H SPP -> set_chhat/
Lines run along x at y = LINES, from x = -X1 to +X1, 2 m up; the cloth film hangs its garments on them."""
from drishya import *
W, H, SPP = (int(v) for v in sys.argv[1:4]); s = reset(); rng = np.random.default_rng(21)
LINES = (0., .95, 1.9, 2.85); X1 = 2.35; ZL = 2.02

def plaster(name, a, b, dirt_=(.16, .14, .11), scale=1.):
    m = M(name); p = m.n('NewGeometry').outputs['Position']; x, y, z = m.n('SeparateXYZ', {0: p}).outputs
    big = m.noise(p, 1.3 * scale, 8, .62); mid = m.noise(p, 6 * scale, 8, .68); fin = m.noise(p, 40 * scale, 5, .7); drip = m.noise(m.map(p, (6, 6, .5)), 1., 7, .6, .3)
    c = m.mix(m.ramp(mid, (.35, 0.), (.65, 1.)), a, b); c = m.mix(m.math('MULTIPLY', m.ramp(drip, (.5, 0.), (.75, 1.)), .7), c, dirt_)
    c = m.mix(m.ramp(fin, (.3, .3), (.55, 0.)), c, tuple(v * .7 for v in a)); c = m.mix(m.ramp(big, (.55, 0.), (.7, .5)), c, dirt_)
    return m.out(m.bsdf(c, .93, .15, m.bump(m.math('ADD', fin, m.math('MULTIPLY', mid, .4)), .01, .7)))

# ---- floor: cement screed, hairline cracks, darker where water stands, a faint tile grid of old patches
m = M('farsh'); p = m.n('NewGeometry').outputs['Position']; n1 = m.noise(p, .8, 8, .62); n2 = m.noise(p, 9, 7, .7); n3 = m.noise(p, 60, 5, .7)
cr = m.n('TexVoronoi', {'Vector': m.n('VectorMath', {0: p, 1: m.n('VectorMath', {0: m.n('TexNoise', {'Vector': p, 'Scale': 2., 'Detail': 6}).outputs[1], 3: .25}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0], 'Scale': 1.6}, feature='DISTANCE_TO_EDGE').outputs[0]
c = m.mix(m.ramp(n1, (.35, 0.), (.65, 1.)), (.20, .19, .17), (.33, .31, .28)); c = m.mix(m.ramp(n2, (.4, .5), (.62, 0.)), c, (.13, .12, .11)); c = m.mix(m.ramp(cr, (0., .8), (.006, 0.)), c, (.07, .065, .06))
c = m.mix(m.ramp(n3, (.3, .25), (.55, 0.)), c, (.40, .38, .34)); fm = m.out(m.bsdf(c, .9, .2, m.bump(m.math('ADD', n3, m.math('MULTIPLY', m.ramp(cr, (0., 1.), (.01, 0.)), -.5)), .02, .6)))
land(lambda x, y: 0 * x, -6, 6, -6, 5.2, 60, 60, fm, 'farsh')
# ---- parapet: back and left, whitewash over grey plaster, a cement coping on top
pm = plaster('mundher', (.55, .53, .48), (.68, .66, .60)); cp = plaster('mundher_top', (.30, .29, .27), (.40, .38, .35), scale=2)
block('mundher', (0, 4.35, .45), (12, .23, .9), pm, .01); block('mundher', (-5.2, 0, .45), (.23, 8.7, .9), pm, .01); block('mundher', (5.2, 0, .45), (.23, 8.7, .9), pm, .01)
block('mundher_top', (0, 4.35, .92), (12.06, .30, .05), cp, .008); block('mundher_top', (-5.2, 0, .92), (.30, 8.76, .05), cp, .008); block('mundher_top', (5.2, 0, .92), (.30, 8.76, .05), cp, .008)
# ---- stair room (mumty) with a green tin door, and the water tank on a brick stand
sm = plaster('mumty', (.62, .55, .44), (.74, .67, .55)); block('mumty', (-3.7, 3.0, 1.25), (2.3, 2.2, 2.5), sm, .01); block('mumty_chhat', (-3.7, 3.0, 2.53), (2.5, 2.4, .08), cp, .01)
dm = M('darwaza'); p = dm.n('NewGeometry').outputs['Position']; g = dm.noise(p, 9, 8, .7); dc = dm.mix(dm.ramp(g, (.66, 0.), (.70, 1.)), (.05, .16, .11), (.16, .08, .04)); dm.out(dm.bsdf(dc, .45, .4, dm.bump(g, .001, .3)))
quad('darwaza', (-3.15, 1.895, .02), (.85, 0, 0), (0, 0, 1.95), dm.m)
bm = plaster('eent', (.30, .12, .07), (.42, .19, .11), scale=3); block('stand', (3.3, 3.6, .3), (1.4, 1.4, .6), bm, .01)
tm = M('tanki'); p = tm.n('NewGeometry').outputs['Position']; g = tm.noise(p, 6, 6, .6); tm.out(tm.bsdf(tm.mix(tm.ramp(g, (.4, 0.), (.7, 1.)), (.012, .012, .013), (.04, .038, .035)), .45, .5))
z = np.linspace(0, 1.15, 40); r = .56 + .015 * np.sin(z * 22) - .06 * np.clip((z - 1.05) / .1, 0, 1) ** 2; lathe('tanki', list(zip(r, z + .6)), tm.m, (3.3, 3.6, 0), 48)
# ---- washing-line posts: galvanised pipes, two per line, a bit of rust at the foot
pp = M('pipe'); p = pp.n('NewGeometry').outputs['Position']; x, y, zz = pp.n('SeparateXYZ', {0: p}).outputs; g = pp.noise(p, 18, 8, .7)
c = pp.mix(pp.ramp(zz, (.0, 1.), (.5, 0.)), pp.mix(pp.ramp(g, (.4, 0.), (.6, 1.)), (.32, .33, .34), (.45, .46, .46)), (.20, .09, .04)); pp.out(pp.bsdf(c, .45, .6, pp.bump(g, .002, .4)))
for y in LINES:
    for x in (-X1 - .04, X1 + .04): cyl('pipe', x, y, .022, 0, ZL + .12, pp.m, 16)
# ---- neighbours: roofs and walls of other houses, a neem behind, some wires
for i in range(18):
    x = rng.uniform(-30, 30); y = rng.uniform(9, 40); w = rng.uniform(4, 9); h = rng.uniform(2.5, 9); cl = [(.62, .55, .45), (.55, .58, .56), (.70, .62, .48), (.52, .44, .40), (.64, .64, .60)][i % 5]
    block('ghar', (x, y, h / 2 - 2.8), (w, rng.uniform(4, 8), h), plaster(f'ghar{i}', tuple(v * .8 for v in cl), cl, scale=.5), .02)
wd = bark('lakdi', light=(.26, .2, .14), moss=.1); grove(rng, [(x, rng.uniform(16, 28), rng.uniform(6, 9)) for x in (-12, -5, 6, 14)], leafmat('neem', old=.1), wd, lambda x, y: 0 * x - 2.8, per=2200, L=.11)
camera((-4.75, -3.9, 1.6), (.55, 1.55, 1.25), lens=26, focus=5.8, f=6.)
stage('set_chhat', 26, 64, W, H, SPP, normal=(0, 0, 1), centre=(0, 1.4, 1.), sun=8.0, sun_col=(1, .72, .46), sky=.16, exposure=.3, cloud=.45, dust=1.4, ccol=(3., 2.5, 2.), cdark=(1.2, 1.1, 1.1), nocast=('grove', 'ghar'))
