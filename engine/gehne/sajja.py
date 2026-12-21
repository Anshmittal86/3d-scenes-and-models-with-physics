"""Blender side for jewellery: metals, stones, pearls, glass and velvet as node materials (no pictures), a velvet sweep,
softbox light, and a still of each piece.   python sajja.py W SPP [names] -> out/<name>.png"""
import sys, os, math, numpy as np, bpy
from mathutils import Vector
from kit import M, reset, camera
import gehna as G_
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); os.makedirs(OUT, exist_ok=True)
def mat(name):
    m = M(name); g = m.n('NewGeometry'); p = g.outputs['Position']; ao = m.n('AmbientOcclusion', {'Distance': .0025}, samples=6).outputs['AO']
    crev = m.ramp(ao, (.25, 1.), (.85, 0.))                                                                                   # 1 deep in the grooves, where polish never reaches
    if name == 'sona':
        n = m.noise(p, 900, 4, .6); c = m.mix(m.math('MULTIPLY', crev, .85), (1.0, .75, .37), (.30, .16, .05)); r = m.math('ADD', m.math('MULTIPLY', n, .08), m.math('ADD', .11, m.math('MULTIPLY', crev, .35)))
        return m.out(m.bsdf(c, r, .5, m.bump(n, .00004, .25), Metallic=1., **{'Specular Tint': (1., .85, .5)}))
    if name == 'chandi':
        n = m.noise(p, 1200, 4, .6); c = m.mix(m.math('MULTIPLY', crev, .95), (.92, .91, .88), (.05, .05, .05)); r = m.math('ADD', m.math('MULTIPLY', n, .1), m.math('ADD', .16, m.math('MULTIPLY', crev, .5)))
        return m.out(m.bsdf(c, r, .5, m.bump(n, .00004, .25), Metallic=m.math('SUBTRACT', 1., m.math('MULTIPLY', crev, .6))))
    if name == 'moti':
        n = m.noise(p, 1500, 3, .5); c = m.mix(m.math('MULTIPLY', n, .3), (.93, .90, .84), (.95, .85, .80))
        return m.out(m.bsdf(c, .22, .5, None, **{'Subsurface Weight': .35, 'Subsurface Radius': (.0008, .0007, .0006), 'Subsurface Scale': 1., 'Coat Weight': .8, 'Coat Roughness': .08, 'Thin Film Thickness': 420., 'Thin Film IOR': 1.55}))
    gems = dict(manik=((.92, .03, .07), 1.76), panna=((.05, .62, .27), 1.57), polki=((.98, .97, .95), 2.42))
    if name in gems:
        col, ior = gems[name]; return m.out(m.bsdf(col, .0, .5, None, **{'Transmission Weight': 1., 'IOR': ior}))
    if name == 'firoza':
        v = m.n('TexVoronoi', {'Vector': p, 'Scale': 900., 'Randomness': 1.}, feature='DISTANCE_TO_EDGE').outputs[0]; n = m.noise(p, 600, 6, .65)
        c = m.mix(m.ramp(v, (.0, 1.), (.06, 0.)), m.mix(m.ramp(n, (.3, 0.), (.7, 1.)), (.16, .55, .56), (.30, .72, .66)), (.16, .11, .07)); return m.out(m.bsdf(c, .32, .5, m.bump(m.ramp(v, (0., 0.), (.06, 1.)), .00005, .4)))
    beads = dict(safed=(.80, .78, .72), laal=(.55, .015, .02), neela=(.015, .10, .45), naranji=(.85, .30, .02), hara=(.02, .30, .09), peela=(.85, .62, .03))
    if name.startswith('kaanch_'):
        c = beads[name[7:]]; return m.out(m.bsdf(c, .14, .5, None, **{'Coat Weight': .5, 'Coat Roughness': .05, 'Subsurface Weight': .15, 'Subsurface Radius': (.0006, .0006, .0006)}))
    if name.startswith('choodi_'):
        c = dict(laal=(.75, .02, .04), hara=(.03, .55, .18))[name[7:]]; return m.out(m.bsdf(c, .02, .5, None, **{'Transmission Weight': .92, 'IOR': 1.52}))
    if name == 'lakh':
        v = m.n('TexVoronoi', {'Vector': p, 'Scale': 3000.}, feature='F1').outputs['Color']; fl = m.ramp(m.n('SeparateColor', {0: v}).outputs[0], (.9, 0.), (.93, 1.))
        return m.out(m.bsdf(m.mix(fl, (.36, .02, .03), (1., .72, .3)), m.math('SUBTRACT', .32, m.math('MULTIPLY', fl, .1)), .5, None, Metallic=fl))
    if name == 'dori': return m.out(m.bsdf((.30, .01, .02), .6, .3, None, **{'Sheen Weight': .6}))
    if name == 'makhmal':                                                                                                       # velvet: dark, the pile lights up at grazing angles
        n = m.noise(p, 40, 6, .6); f = m.noise(p, 3000, 3, .5); c = m.mix(m.math('MULTIPLY', n, .5), (.030, .004, .008), (.055, .008, .014))
        return m.out(m.bsdf(c, 1., .1, m.bump(m.math('ADD', n, m.math('MULTIPLY', f, .15)), .0006, .4), **{'Sheen Weight': 1., 'Sheen Roughness': .45, 'Sheen Tint': (.85, .35, .40)}))
    raise KeyError(name)
MATS = {}
def build(g, name, R=np.eye(3), t=(0, 0, 0)):
    from kit import mesh
    for (mn, sm), (V, F) in g.groups().items():
        if mn not in MATS: MATS[mn] = mat(mn)
        mesh(f'{name}_{mn}', V @ np.asarray(R).T + t, F, MATS[mn], smooth=sm)
def sweep(x0, x1, y_wall=.14, R=.12):
    """Velvet floor that bends up into a wall behind, so there is no horizon."""
    from kit import mesh
    a = np.linspace(0, np.pi / 2, 16); prof = np.concatenate([np.stack([np.linspace(-.5, y_wall - R, 10), np.zeros(10)], -1)[:-1], np.stack([y_wall - R + R * np.sin(a), R - R * np.cos(a)], -1), np.stack([np.full(8, y_wall), np.linspace(R, .7, 9)[1:]], -1)])
    xs = np.linspace(x0, x1, 2); V = np.array([[x, y, z] for x in xs for y, z in prof]); n = len(prof); F = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
    MATS['makhmal'] = MATS.get('makhmal') or mat('makhmal'); return mesh('makhmal', V, F, MATS['makhmal'])
def light(name, pos, look, size, power, col=(1, .9, .78)):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o
def rig(c, s):
    """Softbox key from upper left, a strip from the right for edges, a small top light for sparkle; c = subject centre, s = scale."""
    c = np.array(c); L = [light('key', c + s * np.array([-1.1, -1.3, 1.5]), c, (1.0 * s, .7 * s), 60 * s * s, (1, .94, .86)), light('strip', c + s * np.array([1.4, -.4, .7]), c, (.15 * s, 1.0 * s), 30 * s * s, (.85, .9, 1.)),
         light('top', c + s * np.array([.2, .3, 1.8]), c, (.25 * s, .25 * s), 25 * s * s, (1, .95, .9))]; return L
def world():
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; N = w.node_tree.nodes; N.clear(); o = N.new('ShaderNodeOutputWorld'); b = N.new('ShaderNodeBackground'); b.inputs[0].default_value = (.10, .095, .09, 1); b.inputs[1].default_value = 1.; w.node_tree.links.new(b.outputs[0], o.inputs[0])
def settings(W, H, spp):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.use_denoising = True; c.max_bounces = 12; c.glossy_bounces = 8; c.transmission_bounces = 10; c.diffuse_bounces = 3; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6
    r.resolution_x, r.resolution_y = W, H; r.image_settings.file_format = 'PNG'; s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
# where each piece sits and how it is shot: (place, rotation, camera from, look at, lens, f-stop)
u = .001
SHOTS = dict(
    jhumka=dict(R=G_.rot((0, 0, 1), .25), t=(0, .06, .11), cam=(.0, -.10, .118), at=(0, .06, .0925), lens=100, f=11),
    tikka=dict(R=G_.rot((0, 0, 1), .15), t=(0, .07, .25), cam=(0, -.19, .13), at=(0, .07, .085), lens=100, f=14),
    choodiyan=dict(R=G_.rot((1, 0, 0), .0), t=(0, -.02, 0), cam=(0, -.27, .22), at=(0, -.02, .018), lens=85, f=11),
    paayal=dict(R=np.eye(3), t=(0, -.03, 0), cam=(0, -.17, .17), at=(0, -.03, 0), lens=85, f=11),
    squash_blossom=dict(R=np.eye(3), t=(0, -.07, 0), cam=(0, -.40, .44), at=(0, -.03, 0), lens=85, f=11),
    maasai=dict(R=np.eye(3), t=(0, -.10, 0), cam=(0, -.62, .70), at=(0, -.09, 0), lens=85, f=11),
    torc=dict(R=G_.rot((0, 0, 1), 0.), t=(0, -.04, 0), cam=(0, -.37, .36), at=(0, -.03, .005), lens=85, f=11))
if __name__ == '__main__':
    W = int(sys.argv[1]); spp = int(sys.argv[2]); names = sys.argv[3:] or list(SHOTS)
    for k, n in enumerate(names):
        reset(); MATS.clear(); world(); settings(W, W, spp); sh = SHOTS[n]; sweep(-.5, .5); build(getattr(G_, n)(), n, sh['R'], sh['t'])
        d = np.linalg.norm(np.subtract(sh['cam'], sh['at'])); camera(sh['cam'], sh['at'], sh['lens'], d, sh['f']); rig(sh['at'], d * .9)
        bpy.context.scene.render.filepath = f'{OUT}/{n}.png'; import time; t = time.time(); bpy.ops.render.render(write_still=True); print(n, 'sec', round(time.time() - t, 1), flush=True)
