"""Render the mannequin from the front and the side (orthographic) and lay it over the turnaround sheet.
python dekho.py [spp]  ->  out/front.png, out/side.png, out/milan.jpg (sheet | render | both mixed, for front and side)"""
import bpy, numpy as np, sys, os, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/out'; SPP = int(sys.argv[1]) if len(sys.argv) > 1 else 24
d = np.load(OUT + '/shareer.npz'); v, f = d['v'], d['f']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
me = bpy.data.meshes.new('radha'); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
for p in me.polygons: p.use_smooth = True
ob = bpy.data.objects.new('radha', me); sc.collection.objects.link(ob)
m = bpy.data.materials.new('twacha'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (.42, .23, .14, 1); b.inputs['Roughness'].default_value = .45
b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (1.0, .45, .25)
b.inputs['Subsurface Scale'].default_value = .6; me.materials.append(m)
def light(name, loc, en, size):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = en; L.size = size; o = bpy.data.objects.new(name, L); o.location = loc
    c = o.constraints.new('TRACK_TO'); c.target = ob; c.track_axis = 'TRACK_NEGATIVE_Z'; sc.collection.objects.link(o)
light('key', (-120, -220, 220), 3.2e6, 120); light('fill', (200, -150, 120), 9e5, 150); light('rim', (60, 250, 200), 2e6, 80)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .5, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .25; sc.world = w
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.render.film_transparent = True
sc.unit_settings.scale_length = .01
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 180; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
cam.clip_end = 2000; R = 900; sc.render.resolution_x, sc.render.resolution_y = R, R
for name, loc, rot in (('front', (0, -500, 80), (np.pi / 2, 0, 0)), ('side', (500, 0, 80), (np.pi / 2, 0, np.pi / 2)), ('teen', (-300, -400, 80), (np.pi / 2, 0, -np.radians(36.87)))):
    co.location = loc; co.rotation_euler = rot; sc.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)

# ---- lay over the sheet: in the render 1 px = 180/900 cm, z=80 at the centre; on the sheet crown 345 px, sole 2085 px
S = cv2.imread(HERE + '/ref/2_turnaround.png'); k = 1740 / 158.0             # sheet px per cm
rows = []
for name, cx in (('front', 345), ('side', 820)):
    r = cv2.imread(f'{OUT}/{name}.png', -1); cm = 180 / R
    r = cv2.resize(r, None, fx=cm * k, fy=cm * k, interpolation=cv2.INTER_AREA)     # now at sheet scale
    hh, ww = r.shape[:2]; y_floor = 2085; yc = int(y_floor - 80 * k); top = yc - hh // 2; left = cx - ww // 2
    crop = S[300:2110, cx - 330:cx + 330].astype(np.float32); can = np.full_like(crop, 255.)
    ys0, xs0 = top - 300, left - (cx - 330); al = np.zeros(crop.shape[:2], np.float32)
    y0, x0 = max(0, ys0), max(0, xs0); y1, x1 = min(crop.shape[0], ys0 + hh), min(crop.shape[1], xs0 + ww)
    sub = r[y0 - ys0:y1 - ys0, x0 - xs0:x1 - xs0]; a = sub[..., 3:] / 255.
    can[y0:y1, x0:x1] = can[y0:y1, x0:x1] * (1 - a) + sub[..., :3] * a; al[y0:y1, x0:x1] = a[..., 0]
    mix = crop * (1 - .55 * al[..., None]) + can * .55 * al[..., None]
    edge = cv2.Canny((al * 255).astype(np.uint8), 50, 150) > 0; mix[edge] = (0, 200, 255)
    rows += [crop, can, mix]
cv2.imwrite(OUT + '/milan.jpg', np.hstack(rows).clip(0, 255).astype(np.uint8)[::2, ::2], [1, 88])
