"""Blender side of the pigeon: materials, feather atlas, and build(P) that turns a pose into objects. Import after bpy."""
import bpy, numpy as np, sys, os, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/out'; sys.path.insert(0, HERE)
from kabootar import Kabootar, _rot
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

sc = bpy.context.scene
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

