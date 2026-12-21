"""Review sheet: the walk from the front, the side and three-quarter, every 3rd frame, cropped to hips and legs, plus
numbers per frame: how close the two thighs come (cm; negative = passing through each other) and the knee angle.
python jaanch.py [tag]  ->  out/jaanch_<tag>.jpg"""
import bpy, numpy as np, sys, os, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/out'; sys.path.insert(0, HERE)
from dhaancha import Dhaancha, chaal, NAMES, IDX
from scipy.spatial import cKDTree
tag = sys.argv[1] if len(sys.argv) > 1 else 'a'
d = np.load(OUT + '/shareer.npz'); v, f = d['v'], d['f']; D = Dhaancha(v, f)
own = D.W.argmax(1); Lt = np.isin(own, [IDX['jangh_b'], IDX['ghutna_b']]); Rt = np.isin(own, [IDX['jangh_d'], IDX['ghutna_d']])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
me = bpy.data.meshes.new('r'); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
for p in me.polygons: p.use_smooth = True
ob = bpy.data.objects.new('r', me); sc.collection.objects.link(ob)
m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .23, .14, 1); me.materials.append(m)
L = bpy.data.lights.new('k', 'SUN'); L.energy = 3; o = bpy.data.objects.new('k', L); o.rotation_euler = (.7, -.3, -.6); sc.collection.objects.link(o)
L2 = bpy.data.lights.new('k2', 'SUN'); L2.energy = 2; o2 = bpy.data.objects.new('k2', L2); o2.rotation_euler = (.9, .2, 1.9); sc.collection.objects.link(o2)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .8; sc.world = w
sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = True; sc.unit_settings.scale_length = .01
sc.render.resolution_x, sc.render.resolution_y = 260, 330; sc.render.film_transparent = True
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 100; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
VIEWS = (((0, -500, 62), (np.pi / 2, 0, 0)), ((500, 0, 62), (np.pi / 2, 0, np.pi / 2)), ((-300, -400, 62), (np.pi / 2, 0, -.6435)))
rows = [[], [], []]; info = []
for i in range(0, 34, 3):
    A, root = chaal(i / 30); V = D.pose(A, root); V[:, 2] -= min(0, V[:, 2].min()); me.vertices.foreach_set('co', V.ravel()); me.update()
    dist, _ = cKDTree(V[Rt]).query(V[Lt]); low = V[Lt][:, 2] < 70; gap = dist[low].min()
    for r, (loc, rot) in enumerate(VIEWS):
        co.location = loc; co.rotation_euler = rot; sc.render.filepath = '/tmp/j.png'; bpy.ops.render.render(write_still=True)
        im = cv2.imread('/tmp/j.png', -1); a = im[..., 3:] / 255.; im = (im[..., :3] * a + 235 * (1 - a)).astype(np.uint8)
        cv2.putText(im, f'{i}' + (f' gap {gap:.1f}' if r == 0 else ''), (4, 18), 0, .5, (0, 0, 200), 1); rows[r].append(im)
cv2.imwrite(f'{OUT}/jaanch_{tag}.jpg', np.vstack([np.hstack(r) for r in rows]), [1, 85])
