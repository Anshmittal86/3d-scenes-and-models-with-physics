"""Render the pigeon in a few poses for checking.  python dekho_kabootar.py [spp] [tag] -> out/kabootar_<tag>.jpg"""
import bpy, numpy as np, sys, os, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/out'; sys.path.insert(0, HERE)
from kabootar import Kabootar, _rot
SPP = int(sys.argv[1]) if len(sys.argv) > 1 else 32; TAG = sys.argv[2] if len(sys.argv) > 2 else 'a'
K = Kabootar(1)

def tube(a, b, ra, rb, n=12, m=6):
    a, b = np.array(a, float), np.array(b, float); ax = b - a; L = np.linalg.norm(ax); z = ax / L
    x = np.cross(z, [0, 0, 1.] if abs(z[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x); y = np.cross(z, x)
    V = []
    for i in range(m + 1):
        t = i / m; r = ra + (rb - ra) * t
        for j in range(n): th = 2 * np.pi * j / n; V.append(a + ax * t + r * (np.cos(th) * x + np.sin(th) * y))
    V += [a - z * ra * .6, b + z * rb * .6]; F = []
    for i in range(m):
        for j in range(n): p, q = i * n + j, i * n + (j + 1) % n; F += [(p, q, q + n), (p, q + n, p + n)]
    c0, c1 = len(V) - 2, len(V) - 1
    for j in range(n): F += [(c0, (j + 1) % n, j), (c1, m * n + j, m * n + (j + 1) % n)]
    return np.array(V), np.array(F)

def sphere(c, r, n=24):
    th, ph = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n, endpoint=False), indexing='ij')
    u = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1).reshape(-1, 3); F = []
    for i in range(n - 1):
        for j in range(2 * n): a = i * 2 * n + j; b = i * 2 * n + (j + 1) % (2 * n); F += [(a, b, b + 2 * n), (a, b + 2 * n, a + 2 * n)]
    return c + u * r, np.array(F), u

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = .01
IMG = bpy.data.images.load(HERE + '/pankh_atlas.png')

def mat(name, feather=False, rough=.6, base=None, sss=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = .4 if feather else 0
    b.inputs['Subsurface Weight'].default_value = sss
    if base is not None: b.inputs['Base Color'].default_value = (*base, 1)
    else:
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'c'; col = a.outputs['Color']
        if feather:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = IMG; uv = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uv.outputs[0], t.inputs[0])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
            nt.links.new(col, mx.inputs['A']); nt.links.new(t.outputs['Color'], mx.inputs['B']); col = mx.outputs['Result']
            nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        nt.links.new(col, b.inputs['Base Color'])
        ir = nt.nodes.new('ShaderNodeAttribute'); ir.attribute_name = 'irid'; mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'
        mt.inputs[1].default_value = 420; nt.links.new(ir.outputs['Fac'], mt.inputs[0]); nt.links.new(mt.outputs[0], b.inputs['Thin Film Thickness'])
    return m

def obj(name, v, f, m, col=None, irid=None, uv=None, smooth=True, nrm=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist()); me.update()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if col is not None:
        a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(col))].ravel())
    if irid is not None:
        a = me.attributes.new('irid', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(irid, float))
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv)[np.asarray(f).ravel()].ravel())
    if nrm is not None:                                       # feathers shade like the smooth surface they lie on, not like flat cards
        for p in me.polygons: p.use_smooth = True
        me.normals_split_custom_set_from_vertices(np.asarray(nrm).tolist())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m); return o

M_body = mat('badan', rough=.7); M_f = mat('pankh', feather=True, rough=.55)
M_beak = mat('chonch', rough=.4); M_feet = mat('panje', rough=.5, base=(.42, .10, .10), sss=.2); M_eye = mat('aankh', rough=.15)
for m in (M_f,):
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None

def build(P, off=(0, 0, 0)):
    g = K.pose(P); o = np.array(off); objs = []
    objs.append(obj('badan', g['body']['v'] + o, g['body']['f'], M_body, g['body']['col'], g['body']['irid']))
    objs.append(obj('chonch', g['beak']['v'] + o, g['beak']['f'], M_beak, g['beak']['col']))
    for name in ('cover', 'feathers'):
        d = g[name]; ob = obj(name, d['v'] + o, d['f'], M_f, d['col'], d['irid'], d['uv'], smooth=False, nrm=d['nrm']); objs.append(ob)
        if name == 'cover': ob.visible_shadow = False         # body feathers lie flat: their own little shadows would draw scales
    for c, look in g['eyes']:
        v, f, u = sphere(c + o, .42); a = np.degrees(np.arccos(np.clip(u @ look, -1, 1)))
        col = np.where((a < 22)[:, None], [.004, .004, .004], np.where((a < 52)[:, None], [.75, .25, .03], [.25, .27, .32]))
        objs.append(obj('aankh', v, f, M_eye, col))
    V, F, n = [], [], 0
    for a, b, ra, rb in g['feet']:
        v, f = tube(np.array(a) + o, np.array(b) + o, ra, rb); V.append(v); F.append(f + n); n += len(v)
    objs.append(obj('panje', np.concatenate(V), np.concatenate(F), M_feet))
    return objs

POSES = [dict(), dict(yaw=-45, head_yaw=20), dict(spread=1., flap=12, pitch=0, legs=0., tail_spread=.8, pos=(0, 0, 0))]
fl = bpy.data.meshes.new('farsh'); fl.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)])
fo = bpy.data.objects.new('farsh', fl); sc.collection.objects.link(fo); fm = mat('f', base=(.35, .31, .26), rough=.9); fl.materials.append(fm)
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.5; sun.angle = .05; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (np.radians(40), 0, np.radians(-35)); sc.collection.objects.link(so)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; sc.world = w
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 64
sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 800, 600
cam = bpy.data.cameras.new('c'); cam.lens = 85; cam.clip_start = 1; cam.clip_end = 5000; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
tg = bpy.data.objects.new('t', None); sc.collection.objects.link(tg); c = co.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
VIEWS = [((-80, -8, 18), (0, -1, 8)), ((-70, -90, 28), (0, -1, 9)), ((-60, -70, 110), (0, 0, 12))]
tiles = []
for i, (P, (cl, tgt)) in enumerate(zip(POSES, VIEWS)):
    objs = build({**P, 'pos': (0, 0, 12 if i == 2 else 0)} if i == 2 else P)
    co.location = cl; tg.location = tgt; sc.render.filepath = f'/tmp/k{i}.png'; bpy.ops.render.render(write_still=True)
    tiles.append(cv2.imread(f'/tmp/k{i}.png'))
    for o in objs: bpy.data.objects.remove(o)
cv2.imwrite(f'{OUT}/kabootar_{TAG}.jpg', np.hstack(tiles), [1, 90])
