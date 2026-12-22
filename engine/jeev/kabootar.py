"""A rock pigeon (kabootar) built from code: a smooth body, head, beak, eyes and feet, covered by about two thousand separate
feathers, and wings and tail made of real flight feathers (10 primaries, 11 secondaries, 12 tail feathers, three rows of coverts)
that fold and spread on a wing skeleton.

Sizes from field guides: 32 cm long, 66 cm wingspan, ~300 g; wild-type colours: pale blue-grey, two black wing bars (tips of the
greater coverts and secondaries), dark grey primaries, white rump, black band at the tail tip, green-purple sheen on the neck,
orange eye in a grey ring, dark bill with a white cere, red-pink feet.

Units cm, z up, the bird faces -y, origin on the ground between the feet.
    from kabootar import Kabootar;  K = Kabootar(seed);  geo = K.pose(P)   # P: dict of pose values (see POSE)
geo holds numpy arrays per part: 'body' (v,f,col,irid), 'feathers' (v,f,uv,col,irid), 'eyes', 'feet' ... for the renderer."""
import numpy as np, os, sys
from skimage.measure import marching_cubes
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kirdaar', 'radha'))
from shareer import smin, capsule, ellipsoid, safai

def smax(a, b, k): return -smin(-a, -b, k)

# ---- colours (linear RGB) ------------------------------------------------------------------------------------------
GREY = np.array([.30, .33, .38]); PALE = np.array([.42, .45, .50]); DARK = np.array([.085, .09, .105]); HEADC = np.array([.13, .14, .17])
BLACK = np.array([.018, .018, .022]); WHITE = np.array([.62, .63, .66]); BREAST = np.array([.20, .21, .25])

# ---- the rest pose: everything the animation can change ---------------------------------------------------------------
POSE = dict(
    feet=None,                                  # optional world ground points of the (left, right) feet, z = lift; overrides step
    pos=(0., 0., 0.), yaw=0., pitch=28.,        # body position (cm) and heading / nose-up tilt (deg); 28 = standing
    neck=(0., 0., 0.),                          # neck offset of the head from its rest place (cm, body frame): head bob and peck
    head_pitch=0., head_yaw=0.,                 # head turn (deg)
    spread=0., flap=0., sweep=0., twist=0.,     # wings: 0 folded .. 1 open; flap: + up / - down (deg); sweep back (deg); twist (deg)
    tail_spread=0., tail_pitch=0.,              # tail fan 0..1, tail up/down (deg)
    legs=1., step=(0., 0.), crouch=0.,          # legs 1 down / 0 tucked; foot forward offsets (cm); crouch before takeoff (cm)
    blink=0., puff=0.,                          # eyelid 0..1; plumage fluffed out 0..1
)

def _rot(axis, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); x, y, z = axis / np.linalg.norm(axis)
    return np.array([[c + x*x*(1-c), x*y*(1-c) - z*s, x*z*(1-c) + y*s], [y*x*(1-c) + z*s, c + y*y*(1-c), y*z*(1-c) - x*s],
                     [z*x*(1-c) - y*s, z*y*(1-c) + x*s, c + z*z*(1-c)]])

def _slerp(a, b, t):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); d = np.clip(a @ b, -1, 1); w = np.arccos(d)
    if w < 1e-4: return a
    return (np.sin((1 - t) * w) * a + np.sin(t * w) * b) / np.sin(w)

# ---- body ------------------------------------------------------------------------------------------------------------
def body_sdf(P):
    """Body in its own frame: chest forward (-y), back up. 0 at the centre of mass, which sits 9 cm above the feet when standing."""
    d = ellipsoid(P, (0, .4, 0), (4.4, 8.6, 4.5))                                                # main body
    d = smin(d, ellipsoid(P, (0, -4.8, .6), (4.3, 3.8, 4.1)), 2.5)                               # full breast
    d = smin(d, ellipsoid(P, (0, 6.5, .9), (2.8, 3.6, 2.0)), 2.0)                                # rump, towards the tail
    d = smin(d, capsule(P, (0, -5.4, 2.4), (0, -7.6, 6.4), 2.5, 1.75), 2.0)                     # neck
    d = smin(d, ellipsoid(P, (0, -8.4, 7.4), (2.0, 2.4, 2.05)), 1.2)                           # head
    d = smin(d, ellipsoid(P, (0, -9.6, 6.6), (1.1, 1.5, 1.0)), .8)                               # face/throat
    return d

HEAD_C = np.array([0, -8.4, 7.4])                                                                # head centre (body frame, rest)

def beak_sdf(P):
    d = capsule(P, (0, -10.05, 7.25), (0, -11.9, 6.75), .48, .17)                               # bill
    return smin(d, ellipsoid(P, (0, -10.0, 7.55), (.42, .55, .30)), .2)                          # cere (white bump)

class Kabootar:
    def __init__(self, seed=1, step=.13):
        self.rng = np.random.default_rng(seed)
        lo, hi = np.array([-6, -13, -6]), np.array([6, 11, 10])
        xs, ys, zs = [np.arange(a, b, step, dtype=np.float32) for a, b in zip(lo, hi)]
        D = np.empty((len(xs), len(ys), len(zs)), np.float32); B = np.empty_like(D); Y, Z = np.meshgrid(ys, zs, indexing='ij')
        for i, x in enumerate(xs):
            Pt = np.stack([np.full_like(Y, x), Y, Z], -1); D[i] = body_sdf(Pt); B[i] = beak_sdf(Pt)
        v, f, _, _ = marching_cubes(D, 0, spacing=(step,) * 3); v += lo; self.bv, self.bf = safai(v, f, weld=.03, smooth=2)
        v, f, _, _ = marching_cubes(B, 0, spacing=(step,) * 3); v += lo; self.kv, self.kf = safai(v, f, weld=.02, smooth=1)
        self.body_col, self.body_irid = self._paint(self.bv)
        self.kcol = np.where((self.kv[:, 1] > -10.4)[:, None] & (self.kv[:, 2] > 7.3)[:, None], WHITE * 1.1, np.array([.03, .028, .03]))
        self._grad()
        self.cover = self._plumage()

    # -- colours by region
    def _paint(self, v):
        y, z = v[:, 1], v[:, 2]; col = np.tile(GREY, (len(v), 1)); irid = np.zeros(len(v))
        neck = (y < -4.5) & (z > 1.5); head = ((v - HEAD_C) ** 2).sum(1) < 2.6 ** 2
        col[y < -3] = BREAST; col[neck] = HEADC; col[head] = HEADC
        sheen = neck & ~head & (z < 6.2); irid[sheen] = 1
        col[(y > 4.8) & (z > .8)] = WHITE * .9                                                    # white rump
        col[(z < -2.5) & (y > -3)] = PALE * .85                                                   # belly
        # the folded wing as seen on the flank: pale grey coverts crossed by two black bars, darker towards the primaries
        x = v[:, 0]; wing = (np.abs(x) > 2.3) & (y > -3.2) & (y < 7.5) & (z > -2.2) & (z < 3.6)
        col[wing] = PALE * 1.02; yy = y - .35 * (z - 1)                                             # bars lean back as they go down
        bar = (np.abs(yy - 2.2) < .26) | (np.abs(yy - 3.7) < .3); col[wing & bar & (z > -1.4)] = BLACK * 2.2
        col[wing & (yy > 5.0)] = GREY * .75
        return col.astype(np.float32), irid.astype(np.float32)

    def _grad(self):
        """Signed distance gradient on the body: lets feathers find the surface and its normal."""
        self._sdf = body_sdf

    def _normal(self, p, e=.05):
        g = np.stack([(body_sdf(p + d) - body_sdf(p - d)) for d in np.eye(3) * e], -1); return g / np.linalg.norm(g, axis=-1, keepdims=True)

    # -- contour feathers: small overlapping cards over the whole body, lying with the flow from head to tail
    def _plumage(self, n=4600):
        r = self.rng; idx = r.choice(len(self.bv), n * 3, replace=False); p = self.bv[idx]
        keep = []; taken = np.zeros(0)
        from scipy.spatial import cKDTree
        pts = []
        for q in p:                                                                               # spread them evenly (dart throwing)
            if len(pts) and cKDTree(np.array(pts)).query(q)[0] < .38: continue
            pts.append(q)
            if len(pts) >= n: break
        p = np.array(pts); p = p[~((p[:, 1] < -9.7) & (p[:, 2] < 7.6))]; nrm = self._normal(p)   # leave the face round the bill bare
        flow = np.tile([0, 1., 0], (len(p), 1))                                                    # from beak to tail
        onneck = p[:, 1] < -4.5; flow[onneck] = (np.array([0, 1., -.9]) / 1.35)                    # down the neck
        onhead = ((p - HEAD_C) ** 2).sum(1) < 2.8 ** 2; flow[onhead] = np.array([0, .8, -.6])
        t = flow - (flow * nrm).sum(1, keepdims=True) * nrm; t /= np.linalg.norm(t, axis=1, keepdims=True)
        size = np.where(onhead, .6, np.where(onneck, .95, 1.5)) * r.uniform(.9, 1.1, len(p))
        col, irid = self._paint(p)
        col = col * r.uniform(.985, 1.015, (len(p), 1))
        return dict(p=p, n=nrm, t=t, size=size, col=col, irid=irid)

    # ---- pose -----------------------------------------------------------------------------------------------------
    def frame(self, P):
        """World matrix of the body: position, heading, pitch. Body centre sits 9 cm above the ground point when standing."""
        R = _rot(np.array([0, 0, 1.]), P['yaw']) @ _rot(np.array([1., 0, 0]), 28 - P['pitch'])
        return R, np.array(P['pos']) + (0, 0, 6.8 - P['crouch'])

    def wing(self, P, s):
        """Wing joints for side s (+1 her left = +x). Returns shoulder, elbow, wrist, tip, the wing-plane normal and bone list."""
        sp = P['spread']; sh = np.array([s * (2.4 + .2 * sp), -3.3, 2.0 + .7 * sp])          # folded the wing tucks just under the flank plumage
        # folded: humerus back along the side, forearm forward, hand back over the back (the Z fold)
        hf, ff, kf = np.array([s * .08, 1, -.12]), np.array([s * .1, -1, .02]), np.array([s * -.1, 1, .02])
        hs, fs, ks = np.array([s * 1, .25, .05]), np.array([s * 1, -.15, 0]), np.array([s * 1, .35, -.02])
        Rs = _rot(np.array([0, 0, 1.]), -s * P['sweep'])
        hd, fd, kd = [_slerp(a, Rs @ b, sp) for a, b in ((hf, hs), (ff, fs), (kf, ks))]
        nf, ns = np.array([s * 1., 0, .15]), np.array([0, 0, 1.]); nn = _slerp(nf, ns, sp)
        F = _rot(np.array([0, 1., 0]), -s * P['flap'])                                              # flap about the body's long axis
        hd, fd, kd, nn = F @ hd, F @ fd, F @ kd, F @ nn
        T = _rot(fd, s * P['twist']); kd, nn2 = T @ kd, T @ nn
        el = sh + 4.4 * hd; wr = el + 5.6 * fd; tip = wr + 4.2 * kd
        return dict(sh=sh, el=el, wr=wr, tip=tip, hd=hd, fd=fd, kd=kd, n=nn, nh=nn2)

    def pose(self, P=None):
        P = {**POSE, **(P or {})}; R, O = self.frame(P); out = {}
        hoff = np.array(P['neck'])
        # head and neck: vertices near the head follow the head offset, fading down the neck
        def bend(v):
            w = np.clip(1 - ((v[:, 1] - HEAD_C[1]) ** 2 + ((v[:, 2] - HEAD_C[2]) * .8) ** 2) ** .5 / 6.0, 0, 1) ** 1.5
            hw = (((v - HEAD_C) ** 2).sum(1) < 3.0 ** 2) | (v[:, 1] < -9.4)
            w = np.where(hw, 1, w); Rh = _rot(np.array([1., 0, 0]), P['head_pitch']) @ _rot(np.array([0, 0, 1.]), P['head_yaw'])
            rel = v - HEAD_C; vh = HEAD_C + hoff + rel @ Rh.T; bend.w, bend.R = w, Rh
            return v + (vh - v) * w[:, None]
        W = lambda v: v @ R.T + O
        puff = 1 + .12 * P['puff']
        out['body'] = dict(v=W(bend(self.bv)), f=self.bf, col=self.body_col, irid=self.body_irid)
        out['beak'] = dict(v=W(bend(self.kv)), f=self.kf, col=self.kcol)
        # eyes: orange iris, black pupil, grey eye ring
        Rh = _rot(np.array([1., 0, 0]), P['head_pitch']) @ _rot(np.array([0, 0, 1.]), P['head_yaw'])
        ev = []
        for s in (-1, 1):
            c = HEAD_C + hoff + Rh @ (np.array([s * 1.45, -.75, .35])); look = Rh @ np.array([s * .92, -.38, .05])
            ev.append((W(c[None])[0], R @ (look / np.linalg.norm(look))))
        out['eyes'] = ev; out['blink'] = P['blink']
        # contour feathers
        C = self.cover; p = bend(C['p']); w = bend.w[:, None]; n = C['n'] + (C['n'] @ bend.R.T - C['n']) * w; t = C['t'] + (C['t'] @ bend.R.T - C['t']) * w
        n /= np.linalg.norm(n, axis=1, keepdims=True); t /= np.linalg.norm(t, axis=1, keepdims=True)
        out['cover'] = self._cards(W(p + n * .05), (R @ n.T).T, (R @ t.T).T, C['size'] * puff, C['size'] * .78 * puff, C['col'], C['irid'], lift=2.5 + 14 * P['puff'], kind=0, curve=.0)
        # wings and tail
        cards = []
        for s in (-1, 1): cards += self._wing_cards(P, s)
        cards += self._tail_cards(P)
        out['feathers'] = self._merge([self._cards(W(c['p']), (R @ c['n'].T).T, (R @ c['d'].T).T, c['L'], c['w'], c['col'], np.zeros(len(c['p'])), lift=0, kind=c['kind'], tip=c.get('tip'), curve=c.get('curve', .06)) for c in cards])
        out['feet'] = self._feet(P, R, O)
        return out

    # -- flight feathers
    def _wing_cards(self, P, s):
        g = self.wing(P, s); sp = P['spread']; out = []
        up = g['n']; r = self.rng
        def row(base0, base1, bone, nrm, n, L0, L1, a_f, a_s, w, col, tip, kind, off, curve=.06):
            t = np.linspace(0, 1, n); base = base0[None] + (base1 - base0)[None] * t[:, None]
            a = np.radians(a_f + (a_s - a_f) * sp)                                                   # angle from the bone, toward the trailing edge
            trail = np.cross(nrm, bone) * s; trail /= np.linalg.norm(trail)
            d = np.cos(a)[:, None] * bone[None] + np.sin(a)[:, None] * trail[None]
            L = (L0 + (L1 - L0) * t) * (1 if kind == 3 else .35 + .65 * min(1, sp * 1.6))   # folded, only the primaries show; the rest tuck under the flank plumage
            return dict(p=base + nrm[None] * off, n=np.tile(nrm, (n, 1)), d=d, L=L, w=w * np.ones(n), col=np.tile(col, (n, 1)),
                        tip=np.tile(tip, (n, 1)), kind=kind, curve=curve)
        sh, el, wr, tip = g['sh'], g['el'], g['wr'], g['tip']
        # primaries: 10 on the hand, outermost first; spread fans them, folded they stack along the hand
        out.append(row(tip - .4 * g['kd'], wr + .3 * g['kd'], g['kd'], g['nh'], 10, 17.5, 13.5,
                       np.linspace(0, 2, 10), np.linspace(6, 46, 10), 3.7, DARK, DARK * .7, 3, -.06, .09))
        # secondaries: 11 on the forearm, pointing back
        out.append(row(wr - .2 * g['fd'], el + .4 * g['fd'], g['fd'], up, 11, 12.0, 11.0,
                       np.linspace(172, 176, 11), np.linspace(98, 102, 11), 3.4, GREY * 1.05, BLACK, 2, -.1, .05))
        # tertials near the body, then the coverts in rows on top
        out.append(row(el - .5 * g['hd'], el - 4.0 * g['hd'], -g['hd'], up, 4, 9.5, 8.0, np.linspace(168, 174, 4), np.linspace(40, 55, 4), 3.0, PALE, PALE, 2, .0))
        out.append(row(wr - .3 * g['fd'], el + .6 * g['fd'], g['fd'], up, 11, 6.0, 5.6, np.linspace(168, 172, 11), np.linspace(100, 104, 11), 2.6, PALE, BLACK, 1, .14))   # greater coverts: 2nd bar
        out.append(row(wr - .2 * g['fd'], el + .9 * g['fd'], g['fd'], up, 12, 3.6, 3.4, np.linspace(166, 170, 12), np.linspace(104, 108, 12), 2.2, PALE * 1.05, PALE, 1, .26))  # median coverts
        out.append(row(wr, el + .4 * g['fd'], g['fd'], up, 9, 2.3, 2.2, np.linspace(160, 166, 9), np.linspace(112, 116, 9), 1.9, GREY * 1.1, GREY, 0, .36))                   # lesser coverts
        out.append(row(tip - 4.0 * g['kd'], wr + .2 * g['kd'], g['kd'], g['nh'], 7, 6.0, 5.0, np.linspace(10, 16, 7), np.linspace(20, 60, 7), 2.4, GREY * .8, GREY * .7, 1, .12))  # primary coverts
        out.append(row(sh + .3 * g['hd'], el - .3 * g['hd'], g['hd'], up, 6, 5.0, 6.0, np.linspace(6, 14, 6), np.linspace(95, 100, 6), 2.8, PALE, PALE, 1, .3))             # scapulars/arm coverts
        return out

    def _tail_cards(self, P):
        n = 12; sp = P['tail_spread']; base = np.array([0, 7.6, .9]); out = []
        ang = np.linspace(-1, 1, n) * (6 + 56 * sp)                                                 # fan half-angle 6 deg folded .. 62 open
        pitch = _rot(np.array([1., 0, 0]), -10 + P['tail_pitch'])
        d = np.array([pitch @ (_rot(np.array([0, 0, 1.]), a) @ np.array([0, 1., 0])) for a in ang])
        nrm = np.tile(pitch @ np.array([0, 0, 1.]), (n, 1)); off = np.abs(np.linspace(-1, 1, n))[:, None] * -.08   # centre pair on top
        p = base[None] + np.c_[np.linspace(-1.3, 1.3, n), np.zeros(n), np.zeros(n)] + nrm * off
        col = np.tile(GREY * 1.0, (n, 1)); col[[0, -1]] = WHITE * .8                               # outer tail feathers pale-edged
        out.append(dict(p=p, n=nrm, d=d, L=np.full(n, 11.5), w=np.full(n, 3.3), col=col, tip=np.tile(BLACK, (n, 1)), kind=4, curve=.03))
        # upper tail coverts over the base
        m = 7; a2 = np.linspace(-1, 1, m) * (10 + 25 * sp); d2 = np.array([pitch @ (_rot(np.array([0, 0, 1.]), a) @ np.array([0, 1., 0])) for a in a2])
        p2 = np.array([0, 5.8, 2.0])[None] + np.c_[np.linspace(-1., 1., m), np.zeros(m), np.zeros(m)]
        out.append(dict(p=p2, n=np.tile(nrm[0], (m, 1)), d=d2, L=np.full(m, 6.0), w=np.full(m, 3.0), col=np.tile(GREY * 1.05, (m, 1)), tip=np.tile(GREY, (m, 1)), kind=1, curve=.04))
        return out

    # -- feather cards: a strip of quads along the feather, slightly curved, coloured from base to tip
    def _cards(self, p, n, d, L, w, col, irid, lift=0., kind=0, tip=None, curve=.06, seg=4):
        p, n, d = (np.asarray(x, float).reshape(-1, 3) for x in (p, n, d))
        N = len(p); L = np.broadcast_to(L, (N,)); w = np.broadcast_to(w, (N,))
        side = np.cross(n, d); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        a = np.radians(lift); dd = d * np.cos(a) + n * np.sin(a)                                        # tip lifted off the surface
        V, UV, Cl, Ir, Fc, Nn = [], [], [], [], [], []
        for k in range(seg + 1):
            u = k / seg; c = p + dd * (L * u)[:, None] - n * (curve * L * (u * u - u) * 2)[:, None] * -1   # gentle arch
            for sgn in (-1, 1):
                V.append(c + side * (sgn * .5 * w)[:, None]); UV.append(np.c_[np.full(N, (sgn + 1) / 2), np.full(N, u)])
                cc = col if tip is None else (tip if u > .8 else col)
                Cl.append(cc); Ir.append(irid); Nn.append(n)
        V = np.stack(V, 1); UV = np.stack(UV, 1); Cl = np.stack(Cl, 1); Ir = np.stack(Ir, 1); Nn = np.stack(Nn, 1)       # (N, 2(seg+1), .)
        base = (np.arange(N) * 2 * (seg + 1))[:, None]
        q = []
        for k in range(seg):
            a0, a1, b0, b1 = 2 * k, 2 * k + 1, 2 * k + 2, 2 * k + 3; q += [(a0, b0, b1), (a0, b1, a1)]
        F = (base[:, None, :] + np.array(q)[None]).reshape(-1, 3)
        UV[..., 0] = UV[..., 0] * .2 + .2 * kind                                                    # five feather shapes side by side in the atlas
        return dict(v=V.reshape(-1, 3), f=F, uv=UV.reshape(-1, 2), col=Cl.reshape(-1, 3), irid=Ir.reshape(-1), nrm=Nn.reshape(-1, 3))

    def _merge(self, parts):
        o = 0; out = {k: [] for k in ('v', 'f', 'uv', 'col', 'irid', 'nrm')}
        for p in parts:
            for k in ('v', 'uv', 'col', 'irid', 'nrm'): out[k].append(p[k])
            out['f'].append(p['f'] + o); o += len(p['v'])
        return {k: np.concatenate(v) for k, v in out.items()}

    # -- legs and feet: short red-pink legs, three toes forward, one back, dark claws
    def _feet(self, P, R, O):
        segs = []
        for i, s in enumerate((-1, 1)):
            hip = np.array([s * 1.6, .6, -3.4]); hipw = hip @ R.T + O
            fwd = np.array([np.sin(np.radians(P['yaw'])), -np.cos(np.radians(P['yaw'])), 0])          # the way the body faces
            ground = np.array(P['pos']) + np.array([s * 1.8, 0, 0]) + fwd * P['step'][i]
            if P.get('feet') is not None: ground = np.array(P['feet'][i], float)
            if P['legs'] < 1:                                                                        # tucked: feet pulled up under the body
                ground = ground + (hipw - ground) * (1 - P['legs']) * .75 + R @ np.array([0, 2.5, 0]) * (1 - P['legs'])
            ank = ground + np.array([0, 0, 1.6 * P['legs'] + .5])
            segs.append((hipw, ank, .6, .4)); segs.append((ank, ground + (0, 0, .3), .36, .3))
            for a in (-28, 0, 28):
                dirn = _rot(np.array([0, 0, 1.]), a) @ fwd; segs.append((ground + (0, 0, .3), ground + dirn * 3.2 + (0, 0, .18), .22, .14))
            segs.append((ground + (0, 0, .3), ground - fwd * 1.8 + (0, 0, .2), .2, .13))
        return segs
