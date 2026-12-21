"""Render the face (front and profile, orthographic, at exactly the sheet's scale) and lay it over ref/3_chehra.
python dekho_chehra.py [spp] [tag]  ->  out/chehra_<tag>.jpg : sheet | render | mixed with the render's outline, front then side"""
import bpy, numpy as np, sys, os, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/out'
SPP = int(sys.argv[1]) if len(sys.argv) > 1 else 32; TAG = sys.argv[2] if len(sys.argv) > 2 else 'a'
d = np.load(OUT + '/chehra.npz'); K = .0431; S = 696
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = .01

def obj(name, v, f, col=None, mat=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    for p in me.polygons: p.use_smooth = True
    if col is not None:
        a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(col))].ravel())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat); return o

def material(name, rough, sss=0., coat=0., base=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    if base is None:
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'c'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Subsurface Weight'].default_value = sss
    b.inputs['Subsurface Radius'].default_value = (1.0, .4, .2); b.inputs['Subsurface Scale'].default_value = .35
    b.inputs['Coat Weight'].default_value = coat; return m

skin = material('twacha', .5, sss=.35); eye = material('aankh', .35, sss=.1, coat=1.); hair = material('baal', .38, base=(.012, .009, .008))
obj('chehra', d['v'], d['f'], d['col'], skin)
for n in ('b', 'd'): obj('eye_' + n, d['eye_' + n], d['eye_f'], d['eye_col'], eye)
obj('baal', d['hair_v'], d['hair_f'], None, hair)
def light(name, loc, en, size):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = en; L.size = size; o = bpy.data.objects.new(name, L); o.location = loc
    t = bpy.data.objects.new(name + 't', None); t.location = (0, -4, 145); sc.collection.objects.link(t)
    c = o.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; sc.collection.objects.link(o)
light('key', (-60, -120, 190), 3.2e5, 60); light('fill', (80, -90, 150), 1.2e5, 80); light('rim', (30, 120, 170), 2e5, 40)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .8, .82, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .25; sc.world = w
sc.view_settings.view_transform = 'Standard'; sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = S
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = S * K; cam.clip_end = 3000
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
R = cv2.imread(HERE + '/ref/3_chehra.png'); rows = []
for name, loc, rot, cc in (('front', (0, -400, 146), (np.pi / 2, 0, 0), 492), ('side', (-400, -2, 146), (np.pi / 2, 0, -np.pi / 2), 1380)):
    co.location = loc; co.rotation_euler = rot; sc.render.filepath = f'{OUT}/chehra_{name}.png'; bpy.ops.render.render(write_still=True)
    im = cv2.imread(f'{OUT}/chehra_{name}.png', -1).astype(np.float32); a = im[..., 3:] / 255.
    r0 = int(1150 - 10 / K) - S // 2; ref = R[r0:r0 + S, cc - S // 2:cc + S // 2].astype(np.float32)
    ren = im[..., :3] * a + 255 * (1 - a); mix = ref * (1 - .5 * a) + im[..., :3] * .5 * a
    e = cv2.Canny((a[..., 0] * 255).astype(np.uint8), 50, 150) > 0; mix[e] = (0, 220, 255); rows += [ref, ren, mix]
cv2.imwrite(f'{OUT}/chehra_{TAG}.jpg', np.hstack(rows).clip(0, 255).astype(np.uint8), [1, 88])
