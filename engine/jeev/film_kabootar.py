"""A pigeon on a rooftop: walks with its head bobbing, pecks at grain, looks round, takes off and lands on the parapet.
python film_kabootar.py still 0 60 120 ...   -> /tmp/kf<frame>.png (quick looks)
python film_kabootar.py draw K N              -> fr/####.png, frames K, K+N, ... (split the work over processes)"""
import bpy, numpy as np, sys, os, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = .01
from rang import build, mat, obj, K
from chaal import Kahani
FPS = 30; W, H = 1280, 720
SCRIPT = [('walk', 2.1, dict(speed=18)), ('peck', .75, dict(n=2)), ('walk', .55, dict(speed=16)), ('peck', .4, dict(n=1)),
          ('look', .7, dict(yaw=40)), ('takeoff', .3, {}), ('fly', 1.55, dict(to=(70., 75., 82.))), ('land', .9, {}), ('settle', 1.2, {})]
KH = Kahani(SCRIPT, start=(-48., 0., 0.), heading=90.); NF = int(KH.T * FPS)
rng = np.random.default_rng(5)

# ---- the set: cement roof, lime-washed parapet, grain, afternoon sky ----------------------------------------------
def noise_mat(name, c1, c2, scale, rough=.9, bump=.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 12
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale * 9; n2.inputs['Detail'].default_value = 6
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    cr.color_ramp.elements[0].position = .5; cr.color_ramp.elements[1].position = .85
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = .35
    nt.links.new(n2.outputs['Fac'], mx.inputs[0]); nt.links.new(n1.outputs['Fac'], mx.inputs[2]); nt.links.new(mx.outputs[0], cr.inputs[0])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = bump; nt.links.new(n2.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
    return m

def box(name, lo, hi, m):
    x0, y0, z0 = lo; x1, y1, z1 = hi
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    o.data.uv_layers.new(); return o

box('farsh', (-500, -400, -5), (500, 66, 0), noise_mat('cement', (.13, .12, .11), (.36, .33, .29), .05, bump=.4))
box('mundher', (-500, 66, 0), (500, 88, 80), noise_mat('choona', (.38, .35, .30), (.68, .64, .57), .04, bump=.4))
box('mundher_top', (-502, 64, 80), (502, 90, 84), noise_mat('choona2', (.42, .40, .36), (.62, .59, .54), .05, bump=.25))
# grain where it pecks: a few dozen little ellipsoids
gv, gf = [], []
from rang import sphere
P0 = np.array(KH.items[1]['p0']); P1 = np.array(KH.items[3]['p0'])
for c in [P0, P1]:
    for _ in range(40):
        q = c + np.array([rng.normal(-9, 3.5), rng.normal(0, 3.5), .12]) + np.array([0, 0, 0])
        v, f, u = sphere(q, 1., 6); v = q + (v - q) * np.array([.22, .14, .12]) @ np.diag([1, 1, 1]); R = rng.uniform(0, np.pi)
        cR, sR = np.cos(R), np.sin(R); v = q + (v - q) @ np.array([[cR, -sR, 0], [sR, cR, 0], [0, 0, 1]]).T; gf.append(f + sum(len(x) for x in gv)); gv.append(v)
obj('daana', np.concatenate(gv), np.concatenate(gf), mat('daana', base=(.55, .40, .16), rough=.6))
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = np.radians(.8); sun.color = (1., .9, .78)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (np.radians(52), 0, np.radians(-35)); sc.collection.objects.link(so)
w = bpy.data.worlds.new('w'); w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky')
try: sky.sky_type = 'NISHITA'; sky.sun_elevation = np.radians(35); sky.sun_rotation = np.radians(325)
except Exception: pass
nt.links.new(sky.outputs['Color'], nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value = .18; sc.world = w
sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 64; sc.view_settings.view_transform = 'AgX'
sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.cameras.new('c'); cam.lens = 40; cam.clip_start = 1; cam.clip_end = 5000; cam.dof.use_dof = True; cam.dof.aperture_fstop = 4.0
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
tg = bpy.data.objects.new('t', None); sc.collection.objects.link(tg); cc = co.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'
cam.dof.focus_object = tg

def bird_at(t): P = KH.pose(t); return np.array(P['pos']) + (0, 0, 7)
# camera: low on the roof, follows the bird with a lag and drifts back and up as it flies
TR = np.array([bird_at(i / FPS) for i in range(NF)]); SM = TR.copy()
for i in range(1, NF): SM[i] = SM[i - 1] + (TR[i] - SM[i - 1]) * .12
for i in range(NF - 2, -1, -1): SM[i] = SM[i] + (SM[i + 1] - SM[i]) * .0
def camera(i):
    t = SM[i]; fly = np.clip((i / FPS - 4.4) / 1.6, 0, 1); fly = fly * fly * (3 - 2 * fly)
    co.location = (t[0] * .55 - 20 - 30 * fly, -150 - 90 * fly, 22 + 35 * fly); tg.location = tuple(t)

def frame(i, path, spp=24, sub=1):
    acc = None
    for j in range(sub):
        t = (i + (j + .5) / sub - .5) / FPS if sub > 1 else i / FPS
        objs = build(KH.pose(t)); camera(i); sc.cycles.samples = spp; sc.render.filepath = '/tmp/_kf.png'; bpy.ops.render.render(write_still=True)
        im = cv2.imread('/tmp/_kf.png').astype(np.float32); acc = im if acc is None else acc + im
        for o in objs: bpy.data.objects.remove(o)
    cv2.imwrite(path, (acc / sub).astype(np.uint8))

def flying(i): t = i / FPS; return KH.items[5]['t0'] + .1 < t < KH.items[7]['t1'] - .3

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for a in sys.argv[2:]: frame(int(a), f'/tmp/kf{a}.png', 24, 2 if flying(int(a)) else 1)
    elif sys.argv[1] == 'draw':
        k, n = int(sys.argv[2]), int(sys.argv[3]); os.makedirs(HERE + '/fr', exist_ok=True)
        for i in range(k, NF, n):
            p = f'{HERE}/fr/{i:04d}.png'
            if not os.path.exists(p): frame(i, p, 20, 3 if flying(i) else 1)
        print('done', k)
    print('frames', NF)
