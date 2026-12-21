"""Radha's body, step 1: a smooth mannequin from measurements taken off the turnaround sheet.

The body is a signed distance field (capsules and ellipsoids joined with a smooth union), meshed with marching cubes,
then lit and rendered in Blender from the front and the side with orthographic cameras, so it can be laid over the sheet.
Units are centimetres, z up, she faces -y.   python shareer.py  ->  out/shareer.npz, out/front.png, out/side.png, out/milan.jpg
"""
import numpy as np, os, json
from skimage.measure import marching_cubes
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/out'; os.makedirs(OUT, exist_ok=True)

# ---- measurements (cm above the floor), read off ref/2_turnaround: crown 345 px, sole 2085 px, 158 cm tall -> 0.0908 cm/px
H = 158.0
J = dict(crown=158, chin=136, neck0=128, shoulder=125.5, bust=116.5, underbust=110, waist=97, hip=86, crotch=74,
         elbow=101, wrist=77, finger=63, knee=44, ankle=8.6)

def smin(a, b, k):                                   # polynomial smooth minimum: joins two shapes with a fillet of size k
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)

def capsule(P, a, b, ra, rb):                        # cone-ish capsule from a (radius ra) to b (radius rb)
    a, b = np.array(a, np.float32), np.array(b, np.float32); ba = b - a; pa = P - a
    t = np.clip((pa @ ba) / (ba @ ba), 0, 1); r = ra + (rb - ra) * t
    return np.linalg.norm(pa - t[..., None] * ba, axis=-1) - r

def ellipsoid(P, c, r):                              # good-enough ellipsoid distance (scaled sphere, corrected by the gradient length)
    q = (P - np.array(c, np.float32)) / np.array(r, np.float32); k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / np.array(r, np.float32), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)

def torso(P):                                        # elliptic cross sections stacked from hip to neck, radii interpolated along z
    z = P[..., 2]; zs = [J['crotch'] - 1, J['hip'] - 5, J['hip'] - 2, J['waist'], J['underbust'], J['bust'], J['shoulder'] - 1.5, J['neck0'] + 1]
    rx = [8.0, 14.4, 14.4, 11.2, 12.2, 13.0, 13.5, 6.0]; ry = [6.5, 9.8, 10.2, 8.0, 8.6, 8.8, 7.2, 5.0]; cy = [.8, 1.2, 1.2, .3, 0, -.2, .6, .5]
    X = np.interp(z, zs, rx); Y = np.interp(z, zs, ry); C = np.interp(z, zs, cy)
    e = np.sqrt((P[..., 0] / X) ** 2 + ((P[..., 1] - C) / Y) ** 2); d = (e - 1) * np.minimum(X, Y)
    return np.maximum(d, np.maximum(zs[0] - z, z - zs[-1]))     # capped at both ends; the smooth union rounds the caps

def body(P):
    d = torso(P)
    d = smin(d, ellipsoid(P, (0, 1.6, J['crotch'] + 7.5), (12.5, 9.6, 8.5)), 5)                     # seat and lower belly
    for s in (-1, 1):
        d = smin(d, ellipsoid(P, (s * 5.2, -5.6, J['bust'] - .5), (5.4, 4.2, 5.0)), 3)         # bust
        sh = (s * 16.0, .6, J['shoulder'] - 3.5); el = (s * 20.8, 1.6, J['elbow']); wr = (s * 24.2, .4, J['wrist'])
        d = smin(d, ellipsoid(P, (s * 15.8, .6, J['shoulder'] - 3.5), (4.0, 4.6, 5.6)), 3.5)    # deltoid
        d = smin(d, capsule(P, (s * 4, .8, J['neck0'] + .5), (s * 14.5, .6, J['shoulder'] - 1.5), 3.2, 3.6), 3)  # trapezius: sloping shoulder line
        arm = smin(capsule(P, sh, el, 4.3, 3.3), capsule(P, el, wr, 3.3, 2.35), 1.5)              # upper arm + forearm
        arm = smin(arm, ellipsoid(P, (s * 25.0, -.6, (J['wrist'] + J['finger']) / 2 + .8), (1.5, 4.1, 7.4)), 1.2)  # hand, palm to leg
        d = smin(d, arm, 2.5)                    # the arm joins the body at the shoulder only: forearm and hand stay clear of the hip
        hp = (s * 8.4, .8, J['crotch'] + 7); kn = (s * 7.4, .2, J['knee']); an = (s * 6.6, 1.6, J['ankle'])
        d = smin(d, capsule(P, hp, kn, 8.0, 4.8), 4)                                            # thigh
        d = smin(d, capsule(P, kn, an, 4.6, 2.6), 1.5)                                          # shin
        d = smin(d, ellipsoid(P, (s * 6.7, 1.4, J['knee'] - 10), (4.0, 4.2, 8)), 2.5)            # calf (behind the shin bone)
        d = smin(d, ellipsoid(P, (s * 7.0, -5.2, 3.0), (3.9, 11.0, 3.2)), 2)                    # foot
        d = smin(d, ellipsoid(P, (s * 6.5, 3.6, 4.0), (2.6, 3.0, 3.6)), 1.5)                    # heel
    d = smin(d, capsule(P, (0, .6, J['neck0'] - 2), (0, .2, J['chin'] + 1), 4.3, 4.0), 2.5)    # neck
    head = ellipsoid(P, (0, .8, 147.6), (7.6, 9.4, 10.6))                                        # skull
    head = smin(head, ellipsoid(P, (0, -3.0, 140.2), (5.6, 5.6, 5.0)), 3)                        # jaw and chin
    for s in (-1, 1): head = smin(head, ellipsoid(P, (s * 7.6, .8, 145.0), (.9, 1.8, 2.8)), .8)  # ears
    return smin(d, head, 1.5)

def mesh(step=.45):
    xs = np.arange(-30, 30, step, dtype=np.float32); ys = np.arange(-20, 16, step, dtype=np.float32); zs = np.arange(-1, 160, step, dtype=np.float32)
    D = np.empty((len(xs), len(ys), len(zs)), np.float32)
    for i, x in enumerate(xs):                                                                 # one slab at a time keeps memory small
        Y, Z = np.meshgrid(ys, zs, indexing='ij'); P = np.stack([np.full_like(Y, x), Y, Z], -1); D[i] = body(P)
    v, f, n, _ = marching_cubes(D, 0, spacing=(step,) * 3)
    v += np.array([xs[0], ys[0], zs[0]]); return safai(v, f)

def safai(v, f, weld=.12, smooth=6):
    """Marching cubes leaves slivers (triangles with almost no area) that flip when the body bends and show as specks.
    Weld near points, drop degenerate faces, relax the vertices a little along the surface, then re-triangulate."""
    import bpy, bmesh
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in v.tolist()]; bm.verts.ensure_lookup_table()
    for a, b, c in f.tolist():
        try: bm.faces.new((vs[a], vs[b], vs[c]))
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=weld * .5)
    for _ in range(smooth): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    V = np.array([p.co[:] for p in bm.verts], np.float32); F = np.array([[p.index for p in t.verts] for t in bm.faces], np.int32); bm.free()
    return V, F

if __name__ == '__main__':
    v, f = mesh(); np.savez(OUT + '/shareer.npz', v=v, f=f); print('verts', len(v), 'faces', len(f), 'height', v[:, 2].max() - v[:, 2].min())
