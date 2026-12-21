"""Radha's skeleton, skin weights and a first walk, all in numpy (no Blender rig).
Bones are pivots with parents; each frame builds world matrices down the chain (forward kinematics) and bends the mesh
with linear blend skinning. Weights come from how close a vertex is to each bone's segment.
    from dhaancha import Dhaancha;  D = Dhaancha(v);  V = D.pose(angles, root_offset)
    python dhaancha.py  ->  out/chaal/####.png (a walk on a treadmill, rendered by chalao.py)"""
import numpy as np

# name: (parent, pivot (cm), segment end used for weights)
B = {
 'kamar':   (None,      (0, 1.0, 88), (0, 1.0, 76)),          # pelvis (root)
 'pet':     ('kamar',   (0, .8, 95), (0, .2, 113)),           # lower spine
 'seena':   ('pet',     (0, .2, 113), (0, .5, 127)),          # chest
 'gardan':  ('seena',   (0, .6, 127), (0, .4, 136)),
 'sir':     ('gardan',  (0, .4, 136), (0, .8, 156)),
}
for s, n in ((1, 'b'), (-1, 'd')):                             # b = baayaan (her left, +x), d = daayaan
    B.update({
     'kandha_' + n:  ('seena',          (s * 4, .8, 127.5), (s * 14.5, .6, 123.5)),   # clavicle
     'baanh_' + n:   ('kandha_' + n,    (s * 16.0, .6, 122.0), (s * 20.8, 1.6, 101)),
     'kohni_' + n:   ('baanh_' + n,     (s * 20.8, 1.6, 101), (s * 24.2, .4, 77)),
     'haath_' + n:   ('kohni_' + n,     (s * 24.2, .4, 77), (s * 25.0, -.6, 63)),
     'jangh_' + n:   ('kamar',          (s * 8.3, .8, 82), (s * 7.4, .2, 44)),
     'ghutna_' + n:  ('jangh_' + n,     (s * 7.4, .2, 44), (s * 6.6, 1.6, 8.6)),
     'panja_' + n:   ('ghutna_' + n,    (s * 6.6, 1.6, 8.6), (s * 7.0, -14, 2)),
    })
NAMES = list(B); IDX = {n: i for i, n in enumerate(NAMES)}
# segments used only for skin weights, where they must differ from pivot->end: the spine runs on without gaps, and a thigh
# starts at the crotch so the hip flesh above it moves with the pelvis instead of swinging with the leg
WSEG = {'kamar': ((0, 1.0, 74), (0, 1.0, 95)), 'pet': ((0, .8, 95), (0, .2, 113))}
for s_, n_ in ((1, 'b'), (-1, 'd')): WSEG['jangh_' + n_] = ((s_ * 8.4, .8, 84), (s_ * 7.4, .2, 44))
RAD = {'kamar': 11, 'pet': 9, 'seena': 10, 'gardan': 4, 'sir': 8, 'jangh_b': 6, 'jangh_d': 6}          # thick bones: measure from their surface, not their axis
BLEND = {'pet': 6, 'seena': 6, 'gardan': 4, 'sir': 3, 'kandha_b': 4, 'kandha_d': 4, 'baanh_b': 5, 'baanh_d': 5, 'kohni_b': 3, 'kohni_d': 3,
         'haath_b': 2, 'haath_d': 2, 'jangh_b': 7, 'jangh_d': 7, 'ghutna_b': 4, 'ghutna_d': 4, 'panja_b': 3, 'panja_d': 3}   # cm over which a joint blends (keyed by the child bone)

def seg_dist(P, a, b):
    a, b = np.array(a, np.float32), np.array(b, np.float32); ba = b - a
    t = np.clip(((P - a) @ ba) / (ba @ ba), 0, 1); return np.linalg.norm(P - a - t[:, None] * ba, axis=1), t

def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[ax]

class Dhaancha:
    def __init__(self, v, f, spread=60, dq=True):
        """Each vertex starts fully on its nearest bone (measured from thick bones' surfaces). The weights are then diffused over
        the mesh surface, so every joint blends over a few centimetres and both sides of a joint always agree: nothing tears,
        and flesh that only touches across a gap (thigh against thigh, hand against hip) never shares a bone."""
        import scipy.sparse as sp
        self.v = v.astype(np.float64); n = len(v); D = np.empty((n, len(NAMES)))
        for i, k in enumerate(NAMES): a, b = WSEG.get(k, (B[k][1], B[k][2])); D[:, i] = seg_dist(v, a, b)[0] - RAD.get(k, 0)
        W = np.zeros((n, len(NAMES))); W[np.arange(n), D.argmin(1)] = 1
        e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; A = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr()
        A = A + A.T; A.data[:] = 1; A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
        for _ in range(spread): W = .5 * W + .5 * (A @ W)
        W[W < 1e-3] = 0; self.W = W / W.sum(1, keepdims=True); self.A = A; self.dq = dq

    def pose(self, ang, root=(0, 0, 0)):
        """ang: {bone: [(axis, degrees), ...]} in the parent's frame, applied at the bone's pivot. root: pelvis offset (cm)."""
        M = {}
        for k in NAMES:                                       # parents come before children in B
            p, piv, _ = B[k]; piv = np.array(piv, float); R = np.eye(3)
            for ax, d in ang.get(k, ()): R = R @ rot(ax, d)
            L = np.eye(4); L[:3, :3] = R; L[:3, 3] = piv - R @ piv
            if p is None: L[:3, 3] += root
            M[k] = L if p is None else M[p] @ L
        T = np.stack([M[k] for k in NAMES])                   # (bones, 4, 4)
        if self.dq: out = self._dqs(T)
        else:
            vh = np.c_[self.v, np.ones(len(self.v))]
            out = np.einsum('vb,bij,vj->vi', self.W, T[:, :3, :], vh, optimize=True)
        dv = out - self.v                                     # smooth the displacement a little: removes tiny folds from blending
        for _ in range(8): dv = .5 * dv + .5 * (self.A @ dv)
        self.M = M; return (self.v + dv).astype(np.float32)

def _quat(R):                                             # rotation matrices (n,3,3) -> unit quaternions (n,4) w,x,y,z
    w = np.sqrt(np.maximum(0, 1 + R[:, 0, 0] + R[:, 1, 1] + R[:, 2, 2])) / 2
    x = np.sqrt(np.maximum(0, 1 + R[:, 0, 0] - R[:, 1, 1] - R[:, 2, 2])) / 2
    y = np.sqrt(np.maximum(0, 1 - R[:, 0, 0] + R[:, 1, 1] - R[:, 2, 2])) / 2
    z = np.sqrt(np.maximum(0, 1 - R[:, 0, 0] - R[:, 1, 1] + R[:, 2, 2])) / 2
    x = np.copysign(x, R[:, 2, 1] - R[:, 1, 2]); y = np.copysign(y, R[:, 0, 2] - R[:, 2, 0]); z = np.copysign(z, R[:, 1, 0] - R[:, 0, 1])
    return np.stack([w, x, y, z], 1)

def _qmul(a, b):
    w1, x1, y1, z1 = a[..., 0], a[..., 1], a[..., 2], a[..., 3]; w2, x2, y2, z2 = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([w1*w2 - x1*x2 - y1*y2 - z1*z2, w1*x2 + x1*w2 + y1*z2 - z1*y2, w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2], -1)

def _dqs(self, T):
    """Dual quaternion skinning (Kavan et al. 2007): blend each bone's rotation+translation as a dual quaternion, so a bent
    knee, hip or elbow keeps its volume instead of pinching like the plain matrix average does."""
    q0 = _quat(T[:, :3, :3]); t = np.c_[np.zeros(len(T)), T[:, :3, 3]]; qe = .5 * _qmul(t, q0)
    W = self.W.copy(); ref = q0[W.argmax(1)]                                # keep every bone's quaternion in the same hemisphere
    sgn = np.sign(np.einsum('vk,bk->vb', ref, q0)); sgn[sgn == 0] = 1; W = W * sgn
    b0 = W @ q0; be = W @ qe; n = np.linalg.norm(b0, axis=1, keepdims=True); b0 /= n; be /= n
    w, v3 = b0[:, :1], b0[:, 1:]; p = self.v
    r = p + 2 * np.cross(v3, np.cross(v3, p) + w * p)                       # rotate by the blended real part
    tr = 2 * (w * be[:, 1:] - be[:, :1] * v3 + np.cross(v3, be[:, 1:]))      # translation from the dual part
    return r + tr

Dhaancha._dqs = _dqs

def chaal(t, period=1.1):
    """A relaxed walk in place. Returns (angles, root offset). Positive x-rotation swings a limb backward (+y)."""
    f = 2 * np.pi * t / period; s, c = np.sin(f), np.cos(f); A = {}
    for n, sg in (('b', 1), ('d', -1)):
        th = -21 * sg * s                                     # thigh swing, the two legs opposite
        kn = 6 + 48 * max(0., sg * c) ** 1.6                  # knee bends while that leg swings forward
        A['jangh_' + n] = [('x', th)]; A['ghutna_' + n] = [('x', kn)]
        A['panja_' + n] = [('x', -.55 * (th + kn) + 4 * sg * c)]
        A['baanh_' + n] = [('x', 14 * sg * s), ('y', sg * -4)]  # arm swings against its own leg, hangs a little in
        A['kohni_' + n] = [('x', -(10 + 6 * sg * s))]          # elbow keeps a soft bend, more on the forward swing
        A['haath_' + n] = [('y', sg * -6)]
    A['kamar'] = [('z', 5 * s), ('y', 1.5 * c)]               # pelvis turns with the legs and drops on the swinging side
    A['pet'] = [('z', -3 * s)]; A['seena'] = [('z', -3.5 * s), ('x', -2)]
    A['gardan'] = [('z', 1.5 * s)]; A['sir'] = [('z', .8 * s), ('x', 2)]
    root = (1.2 * s, 0, -1.4 + 1.4 * np.cos(2 * f))           # sway over the standing foot, bob twice per step cycle
    return A, root
