"""Radha's face, step 1: head and neck as a fine signed distance field, eyeballs as their own spheres (so they can turn and
the lids can blink), and colour painted onto the vertices (brows, lips, bindi, cheeks). A dark cap stands in for the hair.
Measurements come from ref/3_chehra (front and profile): 0.0431 cm per pixel there, chin at z=136, eyes 7.3 cm apart.
Units cm, z up, she faces -y.     python chehra.py  ->  out/chehra.npz  (skin v,f,col; eyes; hair cap)
Every number lives in P so the face can be tuned (eye size, nose, lips) without touching the code."""
import numpy as np, os, sys
from skimage.measure import marching_cubes
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/out'; sys.path.insert(0, HERE)
from shareer import smin, capsule, ellipsoid, safai

P = dict(
    eye_x=3.62, eye_z=145.85, eye_y=-8.8, eye_r=1.74,        # eyeball centre and size (big, as on the sheet)
    open_w=2.2, open_up=1.12, open_lo=1.02, open_lift=.16, blink=0.,   # eye opening: half width, lid heights above/below the centre (cm), outer-corner lift, 0..1 closed
    nose_tip=(0, -12.15, 142.3), nose_r=.95, ala_x=1.15, nose_root=(0, -10.35, 146.6),
    lip_z=139.45, lip_y=-11.0, mouth_w=2.45,
    chin=(0, -9.45, 137.0), jaw_w=5.2,
    cheek=(4.3, -7.6, 143.6),
    skull=(0, -1.4, 149.3), skull_r=(7.3, 8.9, 8.7),
)

def lid_lines(u, arc, p=P):
    """Heights (cm from the eye centre) of the upper and lower lid edges across the eye: an almond, lifted at the outer corner."""
    lift = p['open_lift'] * (u + 1) / 2; cl = 1 - p['blink']
    up = (p['open_up'] * arc ** .8 * (1 - .12 * u)) * cl + lift - .05
    lo = -(p['open_lo'] * arc ** 1.1) * cl + lift * .6 + .05 * (1 - cl)
    return up, np.minimum(lo, up - .02)

def smax(a, b, k): return -smin(-a, -b, k)                    # smooth intersection / subtraction helper

def head(Pt, p=P):
    ex, ez, ey, er = p['eye_x'], p['eye_z'], p['eye_y'], p['eye_r']
    d = ellipsoid(Pt, p['skull'], p['skull_r'])                                                   # skull
    d = smin(d, ellipsoid(Pt, (0, -4.6, 149.6), (6.4, 6.6, 4.8)), 2.0)                              # forehead
    d = smin(d, ellipsoid(Pt, (0, -5.2, 142.6), (5.9, 5.8, 5.6)), 2.5)                              # mid face mass
    for s in (-1, 1):
        cx, cy, cz = p['cheek']; d = smin(d, ellipsoid(Pt, (s * cx, cy, cz), (3.0, 2.8, 2.7)), 2.2)    # cheeks
        d = smin(d, ellipsoid(Pt, (s * 4.3, -5.2, 140.4), (2.6, 3.2, 2.6)), 2.4)                  # lower cheek: rounds the jaw
        d = smin(d, capsule(Pt, (s * p['jaw_w'], -.6, 140.4), (s * 2.2, -8.6, 136.9), 1.25, 1.35), 1.8)  # jaw line
        d = smin(d, ellipsoid(Pt, (s * 4.2, -9.0, 148.2), (2.4, 1.3, .9)), 1.2)                       # brow ridge
    d = smin(d, ellipsoid(Pt, p['chin'], (1.9, 1.3, 1.25)), 1.4)                                    # chin
    d = smin(d, ellipsoid(Pt, (0, -8.7, 139.8), (3.1, 2.3, 2.3)), 1.5)                              # muzzle: the mouth sits on it
    # eye sockets: carve a hollow a little bigger than the eyeball, so lids can sit on it
    for s in (-1, 1):
        c = np.array((s * ex, ey, ez)); d = smax(d, -ellipsoid(Pt, c + (0, -.9, .1), (er * 1.25, er * 1.05, er * 1.05)), .5)
    # nose: bridge, tip, wings
    nt = np.array(p['nose_tip']); nr = np.array(p['nose_root'])
    d = smin(d, capsule(Pt, nr, nt + (0, .55, .35), .5, .5), .8)
    d = smin(d, ellipsoid(Pt, nt, (p['nose_r'] * .95, p['nose_r'] * .85, p['nose_r'] * .8)), .6)
    for s in (-1, 1): d = smin(d, ellipsoid(Pt, (s * p['ala_x'], nt[1] + 1.25, nt[2] - .25), (.62, .75, .55)), .55)
    d = smax(d, -ellipsoid(Pt, (0, nt[1] + .55, nt[2] - .85), (.95, .55, .28)), .25)                  # nostril shadow under the tip
    # lips: upper with a cupid's bow, lower fuller; a thin cut between them
    lz, ly, mw = p['lip_z'], p['lip_y'], p['mouth_w']
    d = smin(d, ellipsoid(Pt, (0, ly, lz + .52), (mw * .92, .62, .5)), .45)
    d = smin(d, ellipsoid(Pt, (0, ly + .12, lz - .5), (mw * .8, .7, .55)), .45)
    d = smax(d, -ellipsoid(Pt, (0, ly - .4, lz + .02), (mw * .95, .9, .07)), .08)
    # eyelids: a thin shell on the eyeball, kept only above the upper cut and below the lower cut
    for s in (-1, 1):
        c = np.array((s * ex, ey, ez)); q = Pt - c; u = s * q[..., 0] / p['open_w']                 # u: -1 inner corner .. +1 outer corner
        arc = np.sqrt(np.clip(1 - u * u, 0, 1)); up_t, lo_t = lid_lines(u, arc, p)
        shell = np.abs(np.linalg.norm(q, axis=-1) - (er + .16)) - .14
        up = smax(shell, up_t - q[..., 2], .12); lo = smax(shell, q[..., 2] - lo_t, .12)
        front = q[..., 1] < .4 * er                                                                 # only the front of the eyeball
        lid = np.where(front, np.minimum(up, lo), 9); d = smin(d, lid, .25)
        d = smin(d, ellipsoid(Pt, (s * 7.35, .4, 144.4), (.75, 1.65, 2.5)), .6)                      # ear
    d = smin(d, capsule(Pt, (0, 1.2, 124), (0, -.2, 138.0), 3.6, 3.4), 2.2)                            # neck
    return np.maximum(d, 124.5 - Pt[..., 2])                                                           # cut the bust at the neck

def grid(fn, lo, hi, step):
    xs, ys, zs = [np.arange(a, b, step, dtype=np.float32) for a, b in zip(lo, hi)]
    D = np.empty((len(xs), len(ys), len(zs)), np.float32); Y, Z = np.meshgrid(ys, zs, indexing='ij')
    for i, x in enumerate(xs): D[i] = fn(np.stack([np.full_like(Y, x), Y, Z], -1))
    v, f, _, _ = marching_cubes(D, 0, spacing=(step,) * 3); v += np.array([xs[0], ys[0], zs[0]]); return v, f

def paint(v, p=P):
    """Vertex colours (linear RGB): skin, cheeks, lips, brows, bindi."""
    skin = np.array([.62, .29, .16]); col = np.tile(skin, (len(v), 1))
    x, y, z = v[:, 0], v[:, 1], v[:, 2]; front = y < -6
    for s in (-1, 1):                                                   # a soft warm blush on the cheek
        w = np.exp(-((x - s * 4.0) ** 2 + (z - 142.3) ** 2) / 3.0) * front; col += w[:, None] * (np.array([.62, .26, .18]) - skin) * .35
    lz, mw = p['lip_z'], p['mouth_w']                                    # lips: rose, darker at the parting line
    lip = (np.abs(x) < mw * (1 - ((z - lz) / 1.15) ** 2).clip(0) ** .5) & (np.abs(z - lz) < 1.1) & (y < p['lip_y'] + .6)
    col[lip] = np.array([.50, .14, .13]); col[lip & (np.abs(z - lz) < .12)] *= .45
    for s in (-1, 1):                                                   # brows: a thick arch, fading at the outer end
        u = (s * x - .95) / 4.9; arch = 148.2 + .95 * np.sin(np.pi * np.clip(u, 0, 1) * .78) - .35 * u
        th = .55 * (1 - .5 * u); b = (u > 0) & (u < 1) & (np.abs(z - arch) < th) & (y < -7.5)
        col[b] = np.array([.012, .009, .008])
    for s in (-1, 1):                                                   # lid edges: lashes and liner, with a small wing at the outer corner
        q = v - np.array((s * p['eye_x'], p['eye_y'], p['eye_z'])); u = s * q[:, 0] / p['open_w']; arc = np.sqrt(np.clip(1 - u * u, 0, 1))
        up_t, lo_t = lid_lines(u, arc, p); near = (np.linalg.norm(q, axis=1) < p['eye_r'] + .45) & (q[:, 1] < .3)
        liner = near & (np.abs(u) < 1.05) & (q[:, 2] > up_t - .02) & (q[:, 2] < up_t + .16 + .1 * np.clip(u, 0, 1))
        wing = (u > .85) & (u < 1.28) & (np.abs(q[:, 2] - (up_t + .05 + .5 * (u - .85))) < .08) & (np.linalg.norm(q, axis=1) < p['eye_r'] + .7)
        low = near & (np.abs(u) < 1.0) & (q[:, 2] < lo_t + .02) & (q[:, 2] > lo_t - .07)
        col[liner | wing] = [.012, .008, .007]; col[low] = col[low] * .45
    bindi = (np.hypot(x, z - 148.5) < .36) & (y < -9); col[bindi] = np.array([.45, .02, .03])
    return col.astype(np.float32)

def aankh(r, n=48):
    """An eyeball mesh looking down -y, with sclera, iris (dark brown, ringed) and pupil painted by angle from the front."""
    th, ph = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n, endpoint=False), indexing='ij')
    pts = np.stack([np.sin(th) * np.cos(ph), -np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3) * r
    f = []
    for i in range(n - 1):
        for j in range(2 * n):
            a = i * 2 * n + j; b = i * 2 * n + (j + 1) % (2 * n); c = a + 2 * n; d = b + 2 * n; f += [(a, c, b), (b, c, d)]
    ang = th.ravel(); col = np.tile([.78, .74, .70], (len(pts), 1)).astype(float)
    iris = ang < .86; col[iris] = np.array([.16, .07, .03]) * (.6 + .9 * (ang[iris] / .86)[:, None] ** 2)       # darker centre, lighter rim
    col[(ang > .80) & (ang < .86)] = [.05, .025, .015]                                                       # limbal ring
    col[ang < .36] = [.008, .006, .005]                                                                      # pupil
    return pts.astype(np.float32), np.array(f, np.int32), col.astype(np.float32)

def baal(p=P):
    """Hair stand-in: a shell over the skull behind the hairline, with a centre parting."""
    def fn(Pt):
        d = ellipsoid(Pt, np.array(p['skull']) + (0, .3, .35), np.array(p['skull_r']) + (.55, .5, .45))
        line = Pt[..., 1] - (-8.6 + .9 * ((Pt[..., 2] - 151.4) / 4))                                      # hairline: front edge leans back up the forehead
        d = smax(d, -line * 1, .3); d = smax(d, -(Pt[..., 2] - (143.8 + 3.2 * (Pt[..., 1] < -2))), .5)   # only above ear level, lower behind
        return smax(d, -ellipsoid(Pt, p['skull'], np.array(p['skull_r']) - .05), .1)
    return grid(fn, (-9, -12, 138), (9, 11, 160), .22)

if __name__ == '__main__':
    v, f = grid(head, (-9.5, -14.5, 124), (9.5, 11.5, 160), .16); v, f = safai(v, f, weld=.04, smooth=3)
    out = dict(v=v, f=f, col=paint(v))
    ev, ef, ec = aankh(P['eye_r'])
    for s, n in ((1, 'b'), (-1, 'd')): out['eye_' + n] = ev + np.array([s * P['eye_x'], P['eye_y'], P['eye_z']], np.float32)
    out['eye_f'] = ef; out['eye_col'] = ec
    hv, hf = baal(); hv, hf = safai(hv, hf, weld=.05, smooth=3); out['hair_v'] = hv; out['hair_f'] = hf
    np.savez(OUT + '/chehra.npz', **out); print('skin', len(v), 'hair', len(hv))
