"""Render the mannequin walking (treadmill) from a three-quarter view.
python chalao.py [frames] [spp] [size]  ->  out/chaal/####.png and out/chaal.mp4"""
import bpy, numpy as np, sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/out'; sys.path.insert(0, HERE)
from dhaancha import Dhaancha, chaal
N = int(sys.argv[1]) if len(sys.argv) > 1 else 66; SPP = int(sys.argv[2]) if len(sys.argv) > 2 else 16; RES = int(sys.argv[3]) if len(sys.argv) > 3 else 720
d = np.load(OUT + '/shareer.npz'); v, f = d['v'], d['f']; D = Dhaancha(v, f)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
me = bpy.data.meshes.new('radha'); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
for p in me.polygons: p.use_smooth = True
ob = bpy.data.objects.new('radha', me); sc.collection.objects.link(ob)
m = bpy.data.materials.new('twacha'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (.42, .23, .14, 1); b.inputs['Roughness'].default_value = .45
b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (1.0, .45, .25); b.inputs['Subsurface Scale'].default_value = .6
me.materials.append(m)
fl = bpy.data.meshes.new('farsh'); fl.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)])
fo = bpy.data.objects.new('farsh', fl); sc.collection.objects.link(fo); fm = bpy.data.materials.new('f'); fm.use_nodes = True
fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .52, .48, 1); fl.materials.append(fm)
def light(name, loc, en, size):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = en; L.size = size; o = bpy.data.objects.new(name, L); o.location = loc
    c = o.constraints.new('TRACK_TO'); c.target = ob; c.track_axis = 'TRACK_NEGATIVE_Z'; sc.collection.objects.link(o)
light('key', (-150, -200, 260), 3.2e6, 90); light('fill', (220, -160, 120), 8e5, 160); light('rim', (60, 260, 200), 2e6, 80)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .62, .66, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .3; sc.world = w
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.unit_settings.scale_length = .01
cam = bpy.data.cameras.new('c'); cam.lens = 110; cam.clip_end = 5000; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (-330, -440, 120); tgt = bpy.data.objects.new('t', None); tgt.location = (0, 0, 80); sc.collection.objects.link(tgt)
c = co.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
sc.render.resolution_x = sc.render.resolution_y = RES
os.makedirs(OUT + '/chaal', exist_ok=True)
for i in ([6, 24] if N == 2 else range(N)):
    A, root = chaal(i / 30); V = D.pose(A, root); V[:, 2] -= min(0, V[:, 2].min())      # keep the lowest point on the floor
    me.vertices.foreach_set('co', V.ravel()); me.update()
    sc.render.filepath = f'{OUT}/chaal/{i:04d}.png'; bpy.ops.render.render(write_still=True)
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{OUT}/chaal/%04d.png', '-vf', 'format=yuv420p', '-crf', '18', f'{OUT}/chaal.mp4'])
