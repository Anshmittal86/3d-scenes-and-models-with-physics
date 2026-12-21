"""Blender side: meshes, materials, light, instancing, render. All textures are node noise, no pictures."""
import bpy, numpy as np, math, time, os
from mathutils import Vector
from grow import *
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def mesh(name, V, F, mat=None, uv=None, attrs=None, smooth=True, link=True, mats=None, mi=None):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * k)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    for n, a in (attrs or {}).items():
        a = np.asarray(a, np.float32); d = 'POINT' if len(a) == len(V) else 'FACE'
        me.attributes.new(n, 'FLOAT', d).data.foreach_set('value', a)
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for m in (mats or ([mat] if mat else [])): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.update(calc_edges=True); me.validate(); o = bpy.data.objects.new(name, me)
    if link: bpy.context.scene.collection.objects.link(o)
    return o
def wood(name, ms, mat): V, F, U, A, D = join(ms); return mesh(name, V, F, mat, U, {'along': A, 'rnd': D})

def scatter(name, child, P, D, S, roll=None, rng=None):
    """Instance `child` (grows along +Y, up +Z) at points P, pointing along D, sized S: one small triangle per copy."""
    rng = rng or np.random.default_rng(3); n = len(P); D = nrm(D); roll = rng.uniform(-.6, .6, n) if roll is None else roll
    up = np.tile([0., 0, 1], (n, 1)); X = np.cross(D, up); bad = np.linalg.norm(X, axis=1) < .05; X[bad] = [1, 0, 0]; X = nrm(X); Z = np.cross(X, D)
    Z, X = Z * np.cos(roll)[:, None] + X * np.sin(roll)[:, None], X * np.cos(roll)[:, None] - Z * np.sin(roll)[:, None]
    # geometry nodes: points with rotation + scale
    import mathutils
    M = np.stack([X, D, Z], -1); tr = np.trace(M, axis1=1, axis2=2); q = np.empty((n, 4)); 
    q[:, 0] = np.sqrt(np.maximum(0, 1 + tr)) / 2; q[:, 1] = np.copysign(np.sqrt(np.maximum(0, 1 + M[:, 0, 0] - M[:, 1, 1] - M[:, 2, 2])) / 2, M[:, 2, 1] - M[:, 1, 2])
    q[:, 2] = np.copysign(np.sqrt(np.maximum(0, 1 - M[:, 0, 0] + M[:, 1, 1] - M[:, 2, 2])) / 2, M[:, 0, 2] - M[:, 2, 0]); q[:, 3] = np.copysign(np.sqrt(np.maximum(0, 1 - M[:, 0, 0] - M[:, 1, 1] + M[:, 2, 2])) / 2, M[:, 1, 0] - M[:, 0, 1])
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
    me.attributes.new('rot', 'QUATERNION', 'POINT').data.foreach_set('value', q.astype(np.float32).ravel()); me.attributes.new('siz', 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(S, np.float32)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes; a = N.new('NodeGroupInput'); z = N.new('NodeGroupOutput'); i = N.new('GeometryNodeInstanceOnPoints'); oi = N.new('GeometryNodeObjectInfo'); oi.inputs['As Instance'].default_value = True
    child = child if isinstance(child, (list, tuple)) else [child]; ro = N.new('GeometryNodeInputNamedAttribute'); ro.data_type = 'QUATERNION'; ro.inputs['Name'].default_value = 'rot'; si = N.new('GeometryNodeInputNamedAttribute'); si.data_type = 'FLOAT'; si.inputs['Name'].default_value = 'siz'
    l = g.links.new; l(a.outputs[0], i.inputs['Points']); l(ro.outputs['Attribute'], i.inputs['Rotation']); l(si.outputs['Attribute'], i.inputs['Scale'])
    if len(child) == 1: oi.inputs['Object'].default_value = child[0]; l(oi.outputs['Geometry'], i.inputs['Instance'])
    else:
        j = N.new('GeometryNodeGeometryToInstance')
        for c in child: oo = N.new('GeometryNodeObjectInfo'); oo.inputs['As Instance'].default_value = True; oo.inputs['Object'].default_value = c; l(oo.outputs['Geometry'], j.inputs[0])
        N.remove(oi); i.inputs['Pick Instance'].default_value = True; l(j.outputs[0], i.inputs['Instance'])
    l(i.outputs['Instances'], z.inputs[0]); md = o.modifiers.new('i', 'NODES'); md.node_group = g; return o

# ---- materials: a tiny expression layer over nodes ----
class M:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.o = s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s, ty, ins=None, **kw):
        x = s.t.nodes.new('ShaderNode' + ty)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (ins or {}).items():
            i = x.inputs[k]
            if hasattr(v, 'is_output'): s.t.links.new(v, i)
            else: i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA' else v
        return x
    def noise(s, vec, scale, detail=6, rough=.6, dist=0., kind='FBM'): return s.n('TexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[0]
    def ramp(s, f, *st):
        x = s.n('ValToRGB', {0: f}); e = x.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (p, c) in zip(e, st): q.position = p; q.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'): x = s.n('Mix', data_type='RGBA', blend_type=mode); i = x.inputs; [s._set(i[k], v) for k, v in ((0, f), (6, a), (7, b))]; return x.outputs[2]
    def _set(s, i, v):
        if hasattr(v, 'is_output'): s.t.links.new(v, i)
        else: i.default_value = (*v, 1) if isinstance(v, tuple) else v
    def math(s, op, a, b=0., c=0., clamp=False): x = s.n('Math', operation=op, use_clamp=clamp); [s._set(x.inputs[k], v) for k, v in enumerate((a, b, c))]; return x.outputs[0]
    def map(s, vec, scale): return s.n('Mapping', {'Vector': vec, 'Scale': scale}).outputs[0]
    def attr(s, n): return s.n('Attribute', attribute_name=n).outputs['Fac']
    def out(s, sh, disp=None): s.t.links.new(sh, s.o.inputs[0]); return s.m
    def bsdf(s, col, rough=.8, spec=.3, normal=None, **k):
        i = {'Base Color': col, 'Roughness': rough, 'Specular IOR Level': spec}; i.update(k)
        if normal: i['Normal'] = normal
        return s.n('BsdfPrincipled', i).outputs[0]
    def bump(s, h, dist=.02, strength=1., normal=None): i = {'Height': h, 'Distance': dist, 'Strength': strength}; (normal and i.update(Normal=normal)); return s.n('Bump', i).outputs[0]

def bark(name='bark', light=(.33, .265, .20), dark=(.085, .058, .04), moss=.35, red=.0, dust=(.42, .25, .14), dusth=.8, wet=0.):
    m = M(name); uv = m.n('TexCoord').outputs['UV']; geo = m.n('NewGeometry'); pos = geo.outputs['Position']; nz = m.n('SeparateXYZ', {0: geo.outputs['Normal']}).outputs[2]; z = m.n('SeparateXYZ', {0: pos}).outputs[2]
    fib = m.noise(m.map(uv, (26, 2.2, 1)), 1, 8, .65, .6); big = m.noise(pos, 1.1, 5, .6); crk = m.noise(m.map(uv, (15, 3.2, 1)), 1., 9, .72, .35); len_ = m.n('TexVoronoi', {'Vector': m.map(uv, (10, 42, 1)), 'Scale': 1.}, feature='F1').outputs[0]
    h = m.math('ADD', m.math('MULTIPLY', fib, .5), m.math('ADD', m.math('MULTIPLY', crk, .9), m.math('MULTIPLY', m.math('SMOOTH_MIN', len_, .35, .1), .35)))
    c = m.mix(m.ramp(crk, (.36, 0.), (.6, 1.)), dark, light); c = m.mix(m.ramp(fib, (.3, 0.), (.7, 1.)), m.mix(.75, c, tuple(v * .5 for v in light)), c); c = m.mix(m.ramp(big, (.35, 0.), (.68, .55)), c, (.40, .36, .30))
    rnd = m.attr('rnd'); c = m.mix(m.math('MULTIPLY', rnd, .35), c, (.24, .14, .08)); cav = m.n('AmbientOcclusion', {'Distance': .25}, samples=3).outputs['AO']; c = m.mix(m.ramp(cav, (.15, .62), (.8, 0.)), c, (.055, .036, .026))
    mo = m.math('MULTIPLY', m.ramp(m.math('ADD', m.math('MULTIPLY', nz, .42), m.noise(pos, 2.3, 6, .7)), (.58, 0.), (.82, 1.)), moss); c = m.mix(mo, c, (.10, .14, .035))
    c = m.mix(m.math('MULTIPLY', m.ramp(m.math('DIVIDE', z, dusth), (0., 1.), (1., 0.)), .65), c, dust)
    if red: c = m.mix(red, c, (.42, .16, .07))
    return m.out(m.bsdf(c, .88 - .4 * wet, .25 + .3 * wet, m.bump(h, .028, .95)))
def rootmat(name='jata', old=(.36, .25, .16), new=(.50, .19, .075)):
    m = M(name); uv = m.n('TexCoord').outputs['UV']; a = m.attr('along'); r = m.attr('rnd'); f = m.noise(m.map(uv, (60, 3, 1)), 1, 5, .6)
    c = m.mix(m.math('ADD', m.math('MULTIPLY', a, .55), m.math('MULTIPLY', r, .45)), old, new); c = m.mix(m.ramp(f, (.3, 0.), (.7, 1.)), m.mix(.7, c, (.06, .035, .02)), c); c = m.mix(m.math('MULTIPLY', m.math('FRACT', m.math('MULTIPLY', r, 7.3)), .45), c, (.50, .42, .33))
    return m.out(m.bsdf(c, .85, .2, m.bump(f, .006, .7)))
def leafmat(name='patta', cols=((.022, .062, .012), (.045, .115, .018), (.095, .17, .022)), old=.05, gloss=.36, trans=.45, tcol=(.30, .46, .03)):
    m = M(name); uv = m.n('TexCoord').outputs['UV']; x, y, _ = m.n('SeparateXYZ', {0: uv}).outputs; rnd = m.n('ObjectInfo').outputs['Random']; lr = m.attr('lr'); q = m.math('FRACT', m.math('ADD', m.math('MULTIPLY', rnd, .7), m.math('MULTIPLY', lr, .6)))
    c = m.ramp(q, (0., cols[0]), (.5, cols[1]), (.93, cols[2]), (1., (.30, .22, .03))) if old else m.ramp(q, (0., cols[0]), (.5, cols[1]), (1., cols[2]))
    mid = m.math('ABSOLUTE', m.math('SUBTRACT', x, .5)); vein = m.n('TexWave', {'Vector': m.n('CombineXYZ', {0: m.math('SUBTRACT', y, m.math('MULTIPLY', mid, .9)), 1: 0., 2: 0.}).outputs[0], 'Scale': 2.6}).outputs[1]
    rib = m.math('MAXIMUM', m.ramp(mid, (.012, 1.), (.035, 0.)), m.math('MULTIPLY', m.ramp(vein, (.88, 0.), (1., 1.)), .45)); c = m.mix(m.math('MULTIPLY', rib, .55), c, (.24, .30, .09)); back = m.n('NewGeometry').outputs['Backfacing']; c = m.mix(m.math('MULTIPLY', back, .6), c, (.11, .16, .06))
    b = m.bsdf(c, gloss, .5, m.bump(rib, .004, -.5)); t = m.n('BsdfTranslucent', {'Color': m.mix(.6, c, tcol)}).outputs[0]
    return m.out(m.n('MixShader', {0: trans, 1: b, 2: t}).outputs[0])

def leafgeo(L=.17, W=.105, fold=.25, curl=.5, n=7):
    """One banyan leaf: broad oval, blunt tip, folded along the midrib, curling down."""
    t = np.linspace(0, 1, n); w = W / 2 * np.sin(np.pi * np.clip(t * .97 + .03, 0, 1) ** .82) ** .72; w[-1] = .002; w[0] = .003; y = t * L; z = -curl * L * t ** 2 * .5
    V = np.concatenate([np.stack([-w, y, z + w * fold * 1.6], -1), np.stack([0 * w, y, z], -1), np.stack([w, y, z + w * fold * 1.6], -1)]); F, U = [], []
    for s, (a, b) in enumerate(((0, n), (n, 2 * n))):
        for i in range(n - 1): F.append([a + i, b + i, b + i + 1, a + i + 1]); ua = .5 - w / W if s == 0 else 0 * w + .5; ub = 0 * w + .5 if s == 0 else .5 + w / W; U += [(ua[i], t[i]), (ub[i], t[i]), (ub[i + 1], t[i + 1]), (ua[i + 1], t[i + 1])]
    return V, np.array(F), np.array(U)
def rotv(V, az, el, roll=0):
    ca, sa, ce, se, cr, sr = math.cos(az), math.sin(az), math.cos(el), math.sin(el), math.cos(roll), math.sin(roll); x, y, z = V.T; x, z = x * cr + z * sr, z * cr - x * sr; y, z = y * ce - z * se, y * se + z * ce; return np.stack([x * ca - y * sa, x * sa + y * ca, z], -1)
def sprig(name, rng, mat, tw, k=9, L=.17, length=.34, spread=1.):
    V, F, U, R, MI = [], [], [], [], []; o = 0; T = tubes(np.stack([np.zeros(5), np.linspace(0, length, 5), .03 * np.sin(np.linspace(0, 3, 5))], -1)[None], np.linspace(.006, .003, 5)[None], 4); V.append(T[0]); F.append(T[1]); U.append(T[2]); R.append(np.zeros(len(T[1]))); MI.append(np.ones(len(T[1]), int)); o = len(T[0])
    for i in range(k):
        q = (i + .4) / k; s = L * rng.uniform(.72, 1.15) * (1 - .25 * abs(q - .6)); v, f, u = leafgeo(s, s * rng.uniform(.56, .68), rng.uniform(.1, .4), rng.uniform(.1, .9)); v[:, 1] += .035; a = i * 2.39 + rng.uniform(-.3, .3); side = math.sin(a) * (1.25 - .75 * q) * spread; v = rotv(v, side * 1.15, math.cos(a) * .55 + .1 - .25 * rng.random(), rng.uniform(-.5, .5)); v += [0, length * (.25 + .75 * q), .0]
        V.append(v); F.append(f + o); U.append(u); R.append(np.full(len(f), rng.random())); MI.append(np.zeros(len(f), int)); o += len(v)
    ob = mesh(name, np.concatenate(V), np.concatenate(F), None, np.concatenate(U), {'lr': np.concatenate(R)}, link=False, mats=[mat, tw], mi=np.concatenate(MI)); return ob

def noise2(x, y, seed=0, oct=4, f=.15):
    r = np.random.default_rng(seed); h = 0 * x
    for i in range(oct):
        for _ in range(3): a = r.random() * TAU; h = h + np.sin((x * math.cos(a) + y * math.sin(a)) * f * 2 ** i * TAU * r.uniform(.7, 1.3) + r.random() * TAU) / 2 ** i / 3
    return h
def land(ground, x0, x1, y0, y1, nx, ny, mat, name='zameen', power=1.):
    x = np.linspace(x0, x1, nx); y = y0 + (y1 - y0) * np.linspace(0, 1, ny) ** power; X, Y = np.meshgrid(x, y); Z = ground(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(ny - 1)[:, None] * nx; j = np.arange(nx - 1)[None]; F = np.stack([i + j, i + j + 1, i + nx + j + 1, i + nx + j], -1).reshape(-1, 4); return mesh(name, V, F, mat)
def tuft(name, rng, mat, k=26, h=.28, w=.006, lean=.6, R=.07):
    V, F, U, D = [], [], [], []
    for i in range(k):
        a = rng.random() * TAU; H = h * rng.uniform(.45, 1.1); t = np.linspace(0, 1, 5); l = lean * H * rng.uniform(.2, 1); p = np.stack([0 * t, l * t ** 2, H * t * (1 - .15 * t)], -1); ww = w * (1 - t ** 2 * .92); v = np.concatenate([p + np.stack([-ww, 0 * t, 0 * t], -1), p + np.stack([ww, 0 * t, 0 * t], -1)]); v = rotv(v, a, 0); v += [R * rng.normal(), R * rng.normal(), 0]; o = 10 * i
        F += [[o + j, o + 5 + j, o + 6 + j, o + 1 + j] for j in range(4)]; V.append(v); U += [q for j in range(4) for q in ((0, t[j]), (1, t[j]), (1, t[j + 1]), (0, t[j + 1]))]; D += [rng.random()] * 4
    return mesh(name, np.concatenate(V), np.array(F), mat, np.array(U), {'lr': np.array(D)}, link=False)
def grassmat(name='ghaas', a=(.05, .11, .015), b=(.17, .24, .04), dry=(.42, .33, .13), dryness=.25):
    m = M(name); y = m.n('SeparateXYZ', {0: m.n('TexCoord').outputs['UV']}).outputs[1]; r = m.attr('lr'); o = m.n('ObjectInfo').outputs['Random']; c = m.mix(y, a, b); c = m.mix(m.ramp(m.math('ADD', m.math('MULTIPLY', r, .55), m.math('MULTIPLY', o, .45)), (1 - dryness - .12, 0.), (1 - dryness + .12, 1.)), c, dry)
    return m.out(m.n('MixShader', {0: .4, 1: m.bsdf(c, .6, .2), 2: m.n('BsdfTranslucent', {'Color': m.mix(.5, c, (.4, .5, .05))}).outputs[0]}).outputs[0])
def dirt(name='mitti', a=(.30, .17, .09), b=(.46, .30, .17), green=.3, gcol=(.075, .10, .025), gs=.35, wet=0.):
    m = M(name); p = m.n('NewGeometry').outputs['Position']; n1 = m.noise(p, 1.4, 9, .62); n2 = m.noise(p, 17, 6, .7); st = m.n('TexVoronoi', {'Vector': p, 'Scale': 22.}).outputs[0]; c = m.mix(m.ramp(n1, (.35, 0.), (.65, 1.)), a, b); c = m.mix(m.ramp(n2, (.35, .45), (.6, 0.)), c, tuple(v * .45 for v in a)); c = m.mix(m.math('MULTIPLY', m.ramp(m.noise(p, gs, 6, .65), (.48, 0.), (.6, 1.)), green), c, gcol)
    return m.out(m.bsdf(c, .95 - .5 * wet, .2 + .3 * wet, m.bump(m.math('ADD', m.math('MULTIPLY', n2, .8), m.math('ADD', n1, m.math('MULTIPLY', m.ramp(st, (.0, 1.), (.4, 0.)), .25))), .05, .9)))

# ---- light, camera, render ----
def world(sun_el, sun_az, strength=.35, sun=3., sun_size=.6, sun_col=(1, .86, .66), air=1., dust=1., ozone=1., cloud=0., ccol=(1, .95, .9), cdark=(.45, .48, .55), tint=None, flat=None, cscale=1.3):
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; N = t.nodes; N.clear(); o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); k = M.__new__(M); k.t = t
    if flat: c = flat
    else:
        sk = k.n('TexSky', sky_type='MULTIPLE_SCATTERING'); sk.sun_disc = False; sk.sun_elevation = sun_el; sk.sun_rotation = math.pi / 2 - sun_az; sk.air_density = air; sk.ozone_density = ozone
        if hasattr(sk, 'aerosol_density'): sk.aerosol_density = dust
        c = sk.outputs[0]
    if tint: c = k.mix(1., c, tint, 'MULTIPLY')
    if cloud:
        d = k.n('TexCoord').outputs['Generated']; x, y, z = k.n('SeparateXYZ', {0: d}).outputs; zz = k.math('ADD', k.math('MAXIMUM', z, 0.), .12); v = k.n('CombineXYZ', {0: k.math('DIVIDE', x, zz), 1: k.math('DIVIDE', y, zz), 2: 0.}).outputs[0]
        n = k.noise(v, cscale, 10, .58, .25); n2 = k.noise(v, cscale * 1.06, 5, .5, .25); f = k.math('MULTIPLY', k.ramp(n, (.62 - .25 * cloud, 0.), (.78 - .12 * cloud, 1.)), k.ramp(z, (.0, .15), (.12, 1.))); c = k.mix(k.math('MULTIPLY', f, .9), c, k.mix(k.ramp(n2, (.45, 0.), (.75, 1.)), ccol, cdark))
    k._set(bg.inputs[0], c); bg.inputs[1].default_value = strength; t.links.new(bg.outputs[0], o.inputs[0])
    if sun:
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = math.radians(sun_size); l.color = sun_col; ob = bpy.data.objects.new('sun', l); s.collection.objects.link(ob); d = Vector((math.cos(sun_el) * math.cos(sun_az), math.cos(sun_el) * math.sin(sun_az), math.sin(sun_el))); ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def haze(density, col=(1, .96, .9), g=.6, box=((-90, 90), (-40, 160), (-2, 30)), emit=0.):
    (x0, x1), (y0, y1), (z0, z1) = box; V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; m = M('haze'); z = m.n('SeparateXYZ', {0: m.n('NewGeometry').outputs['Position']}).outputs[2]
    v = m.n('VolumeScatter', {'Color': col, 'Density': density, 'Anisotropy': g}); m.t.links.new(v.outputs[0], m.o.inputs['Volume']); return mesh('haze', V, F, m.m, smooth=False)
def camera(pos, look, lens=30, focus=None, f=4., shift=(0, 0)):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 3000; c.shift_x, c.shift_y = shift; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = f
def render(path, w=1920, h=1080, spp=64, exposure=0., look='AgX - Medium High Contrast', bounces=6, vol=0):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; c.samples = min(spp, 48); c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.volume_bounces = vol; c.sample_clamp_indirect = 4; c.caustics_reflective = False; c.caustics_refractive = False; c.use_light_tree = False
    r.use_persistent_data = False; r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100; os.makedirs('hd', exist_ok=True); r.filepath = os.path.abspath(('hd/' if w > 1200 else '') + path); r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'; s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = exposure
    try: s.view_settings.look = look
    except Exception as e: print(e)
    t = time.time(); bpy.ops.render.render(write_still=True); print('render sec', round(time.time() - t, 1), flush=True)

# ---- ready parts shared by the scenes ----
def trunk(rng, surf, zc, gr, nc, zl, rmax, run, wander=.45, c=(0, 0), k=12, part=None, th=None):
    """Solid core + nc roots grown over it."""
    th = rng.random(nc) * TAU if th is None else th; r = rng.uniform(.25, 1, nc) * rmax * rng.random(nc) ** .35 + .02
    return [tubes(*cords(rng, surf, c, th, rng.uniform(zl, zc, nc), r, gr, run=run, wander=wander, part=part), k, .04, rng, lobes=.08)]
def pillars(rng, T, n, gr, W=(.07, .26), m=(4, 13), t=(.3, .85), gap=1.1, keep=None, lim=None, k=9, jit=.25):
    ms, feet = [], []
    for j in range(n * 4):
        if len(feet) >= n: break
        b = rng.integers(0, lim or len(T[0])); p, r, a, e = at(T, np.array([b]), np.array([rng.uniform(*t)])); p = p[0]
        if any(np.hypot(*(p[:2] - q)) < gap for q in feet) or (keep and not keep(*p)): continue
        feet.append(p[:2]); f = np.array([p[0] + rng.normal(0, jit), p[1] + rng.normal(0, jit), 0]); f[2] = gr(f[0], f[1])
        ms.append(tubes(*bundle(rng, p, f, rng.integers(*m), rng.uniform(*W), gr, np.array([np.cos(a[0]), np.sin(a[0]), 0])), k, .04, rng))
    return ms, feet
def curtains(rng, Ts, n, gr, m=(6, 26), frac=(.25, .8), r=(.005, .016), keep=None, spread=.12, along=.3, t=(.15, .95), low=.03):
    P, R = [], []; j = 0; curtains.links = []
    while j < n:
        lv = rng.integers(0, len(Ts)); X = Ts[lv]; b = rng.integers(0, len(X[0])); tt = rng.uniform(*t); p, _, a, e = at(X, np.array([b]), np.array([tt])); p = p[0]; h = p[2] - gr(p[0], p[1])
        j += 1
        if h < .6 or (keep and not keep(*p)): continue
        k = rng.integers(*m); curtains.links.append((lv, b, tt, k)); d = np.array([np.cos(a[0]), np.sin(a[0]), 0]); le = np.linalg.norm(np.diff(X[0][b], axis=0), axis=1).sum(); tp = at(X, np.full(k, b), np.clip(tt + rng.normal(0, along, k) / le, .02, 1))[0] + rng.normal(0, .03, (k, 3)); q = strands(rng, tp, np.minimum(rng.uniform(*frac) * h * rng.uniform(.55, 1, k), h - low), rng.uniform(*r, k), spread); P.append(q[0]); R.append(q[1])
    return np.concatenate(P), np.concatenate(R)
def grove(rng, C, mat, tw, gr, per=1100, L=.34):
    """Background trees: rough lumpy crowns of small sprigs on a forked stem. C: x, y, radius."""
    sp = [sprig(f'gs{i}', rng, mat, tw, k=13, L=L, length=.85, spread=1.3) for i in range(2)]; P, D, S, st = [], [], [], []
    for x, y, R in C:
        g = gr(x, y); nl = 9; lc = rng.normal(0, .45, (nl, 3)) * R; lc[:, 2] = np.abs(lc[:, 2]) * .8; lr = R * rng.uniform(.38, .62, nl); i = rng.integers(0, nl, per); v = nrm(rng.normal(size=(per, 3))); p = lc[i] + v * (lr[i] * rng.uniform(.72, 1.05, per))[:, None] + [x, y, g + R * .75]; v[:, 2] += .25; P.append(p); D.append(v); S.append(rng.uniform(.7, 1.3, per) * R / 4.5)
        T = grow(rng, np.tile([x, y, g - .2], (5, 1)).astype(float), rng.random(5) * TAU, 1.4, .8, R * 1.5, R * .06, R * .015, wa=.4, we=.2, n=10); st.append(tubes(*T[:2], 7))
    scatter('grove', sp, np.concatenate(P), np.concatenate(D), np.concatenate(S), rng=rng); wood('grovewood', st, tw)
def litter(rng, P, gr, mat=None, n=None, L=.15):
    """Fallen leaves, flat on the ground."""
    mat = mat or leafmat('sookha', ((.16, .075, .03), (.27, .14, .05), (.38, .24, .09)), old=0, gloss=.6, trans=.2, tcol=(.4, .2, .05)); ch = []
    for i in range(3): V, F, U = leafgeo(L, L * .6, rng.uniform(.3, .9), rng.uniform(-.6, 1.2)); ch.append(mesh(f'sl{i}', V, F, mat, U, {'lr': np.full(len(F), i / 3)}, link=False))
    a = rng.random(len(P)) * TAU; z = gr(P[:, 0], P[:, 1]) + rng.uniform(.005, .035, len(P)); scatter('sookhe', ch, np.column_stack([P, z]), np.stack([np.cos(a), np.sin(a), rng.normal(.0, .12, len(P))], -1), rng.uniform(.6, 1.15, len(P)), rng.uniform(-.35, .35, len(P)), rng)
def field(rng, n, x, y, gr, mats, keep=None, size=(.6, 1.5), h=.3, k=26, w=.006, name='ghaas', R=.07):
    tf = [tuft(f'{name}{i}', rng, mats, k, h, w, R=R) for i in range(3)]; X, Y = x(rng, n), y(rng, n); 
    if callable(X): X = X(Y)
    if keep is not None: q = keep(X, Y); X, Y = X[q], Y[q]
    a = rng.random(len(X)) * TAU; scatter(name, tf, np.stack([X, Y, gr(X, Y)], -1), np.stack([np.cos(a), np.sin(a), 0 * a], -1), rng.uniform(*size, len(X)), 0 * a)
def boxes(C, S, az, rng=None, jit=0.):
    """Many boxes at once (bricks, stones): centres, sizes, turn about z."""
    n = len(C); c = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); V = c[None] * S[:, None]
    if jit: V = V + rng.normal(0, jit, V.shape)
    ca, sa = np.cos(az)[:, None], np.sin(az)[:, None]; x = V[..., 0] * ca - V[..., 1] * sa; y = V[..., 0] * sa + V[..., 1] * ca; V = np.stack([x, y, V[..., 2]], -1) + C[:, None]; f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); F = (np.arange(n)[:, None, None] * 8 + f[None]).reshape(-1, 4); return V.reshape(-1, 3), F, np.repeat(rng.random(n) if rng else np.zeros(n), 6)
def bevel(o, w=.012, seg=2): m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; [setattr(p, 'use_smooth', False) for p in o.data.polygons]; return o
def stone(name, cols, bump=.02, moss=.4, scale=3., rough=.92, mcol=(.10, .15, .03)):
    m = M(name); g = m.n('NewGeometry'); p = g.outputs['Position']; nz = m.n('SeparateXYZ', {0: g.outputs['Normal']}).outputs[2]; r = m.attr('lr'); n = m.noise(p, scale, 9, .68); f = m.noise(p, scale * 11, 6, .7); c = m.ramp(m.math('ADD', m.math('MULTIPLY', r, .6), m.math('MULTIPLY', n, .5)), (.15, cols[0]), (.5, cols[1]), (.85, cols[2])); c = m.mix(m.ramp(f, (.35, .55), (.6, 0.)), c, tuple(v * .35 for v in cols[0])); ao = m.n('AmbientOcclusion', {'Distance': .12}, samples=3).outputs['AO']; c = m.mix(m.ramp(ao, (.2, .7), (.85, 0.)), c, (.04, .03, .022))
    c = m.mix(m.math('MULTIPLY', m.ramp(m.math('ADD', m.math('MULTIPLY', nz, .35), m.noise(p, 1.7, 8, .7)), (.55, 0.), (.8, 1.)), moss), c, mcol); return m.out(m.bsdf(c, rough, .2, m.bump(m.math('ADD', n, m.math('MULTIPLY', f, .6)), bump, .9)))
def plain(name, col, rough=.7, spec=.3, emit=None, es=1., **k): m = M(name); return m.out(m.n('Emission', {'Color': emit, 'Strength': es}).outputs[0] if emit else m.bsdf(col, rough, spec, **k))
def lathe(name, prof, mat, c=(0, 0, 0), k=48):
    prof = np.array(prof, float); n = len(prof); a = np.linspace(0, TAU, k, endpoint=False); V = np.stack([prof[:, :1] * np.cos(a) + c[0], prof[:, :1] * np.sin(a) + c[1], np.repeat(prof[:, 1:], k, 1) + c[2]], -1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * k; j = np.arange(k)[None]; j2 = (j + 1) % k; F = np.stack(np.broadcast_arrays(i + j, i + j2, i + k + j2, i + k + j), -1).reshape(-1, 4); return mesh(name, V, F, mat)
def palm(rng, x, y, H, mat, tw, gr):
    g = gr(x, y); T = grow(rng, np.array([[x, y, g - .2]]), rng.random() * 6, 1.45, 1.35, H, .2, .12, wa=.2, we=.05, n=14); top = T[0][0, -1]; V, F = [], []; o = 0
    for i in range(34):
        a = i * 2.4; el = rng.uniform(-.7, 1.2); Q = grow(rng, top[None], a, el, el - 1.1, 2.6, .03, .008, wa=.1, we=.05, n=12); c = Q[0][0]; s = np.array([-np.sin(a), np.cos(a), 0])
        for sd in (-1, 1):
            for u in np.arange(1, 12, .5): v_ = int(u); f_ = u - v_; L = .75 * np.sin(np.pi * (u / 12) ** .7) + .12; d = nrm(c[v_] - c[v_ - 1]); cu = c[v_] * (1 - f_) + c[min(v_ + 1, 11)] * f_; e = cu + sd * s * L * .75 + d * L * .6 - [0, 0, L * .35]; w = d * .06; V += [cu - w, cu + w, e + w * .2, e - w * .2]; F.append([o, o + 1, o + 2, o + 3]); o += 4
    wood('palmwood', [tubes(*T[:2], 9, .05, rng)], tw); V = np.array(V); F = np.array(F); mesh('palm', V, F, mat, np.tile([[.5, .5]], (F.size, 1)), {'lr': rng.random(len(F))})
