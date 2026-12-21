"""The pieces, each built around its hanging point (or lying flat on z=0). Sizes in mm (u) from real pieces.
Materials by name: sona (22k gold), chandi (oxidised silver), moti (pearl), manik (ruby), panna (emerald), polki (flat diamond),
firoza (turquoise), kaanch_<colour> (glass), dori (silk cord), lakh (lac). Each piece also says where its swinging parts hang
(swing lists) so the film can move them with physics."""
from rupa import *
u = .001
def granules(R, z, n, r, phase=0.):
    a = np.linspace(0, TAU, n, endpoint=False) + phase; return balls(np.stack([R * np.cos(a), R * np.sin(a), 0 * a + z], -1), r, 8)

def jhumka_top():
    """The stud: a flower (ruby in the middle, eight petals of polki, a ring of gold grains) and the hook behind it. Faces +y."""
    g = G(); R = rot((1, 0, 0), np.pi / 2)                                                                                  # flower faces the viewer (-y)
    g.add(*lathe([(0, -1.2 * u), (7.4 * u, -1.2 * u), (7.6 * u, 0), (7.2 * u, .9 * u), (0, 1.1 * u)], 40), 'sona')
    v, f = cab(2.6 * u, .6); g.add(v + [0, 0, 1. * u], f, 'manik')
    for i in range(8):
        a = i * TAU / 8; v, f = stone(1.5 * u, 12, flat=True); v[:, 0] *= 1.45; v = v @ rot((0, 0, 1), a).T + [4.6 * u * np.cos(a), 4.6 * u * np.sin(a), 1. * u]; g.add(v, f, 'polki', False)
    g.add(*granules(6.9 * u, .9 * u, 26, .55 * u), 'sona'); g.add(*granules(3.0 * u, 1.1 * u, 12, .35 * u), 'sona')
    g.xf(R)
    v, f = tube(np.stack([0 * np.linspace(0, 1, 12), np.linspace(1, 9, 12) * u, 2.5 * u * np.sin(np.linspace(0, 2.6, 12))], -1), .45 * u, 8); g.add(v, f, 'sona')   # the ear post
    v, f = ring(1.7 * u, .42 * u, 8, 24); g.add(v + [0, 0, -8.6 * u], f, 'sona')                                                  # jump ring the bell hangs from
    return g
def jhumka_bell():
    """The bell, hanging from its top (origin) down -z: dome with grain rows and a ruby band, beaded rim. Returns G and the rim points for the pearls."""
    g = G(); z = np.linspace(0, 1, 22); Rb = 11.5 * u; H = 19 * u
    r = 1.6 * u + (Rb - 1.6 * u) * np.sin(z * np.pi / 2) ** .62 * (1 + .06 * z ** 6); zz = -1.8 * u - H * z ** 1.1     # a round dome that falls nearly straight, flaring a little at the mouth
    out = np.stack([r, zz], -1); inn = np.stack([r[::-1] - .6 * u, zz[::-1] + .3 * u], -1); g.add(*lathe(np.concatenate([[[0, 0], [1.6 * u, 0]], out, [[Rb + .1 * u, zz[-1] - .4 * u]], inn[:-2]]), 56), 'sona')
    v, f = ring(1.5 * u, .4 * u, 8, 20); g.add(v, f, 'sona')                                                                     # top loop
    for q, n, rr in ((.32, 22, .42), (.55, 30, .46)):
        i = int(q * 21); g.add(*granules(r[i] + .25 * u, zz[i], n, rr * u), 'sona')
    i = int(.78 * 21); a = np.linspace(0, TAU, 18, endpoint=False)
    for k_, ang in enumerate(a):
        v, f = cab(1.25 * u, .6, 12); n_ = np.array([np.cos(ang), np.sin(ang), .35]); v = v @ look(-n_).T + [(r[i] + .1 * u) * np.cos(ang), (r[i] + .1 * u) * np.sin(ang), zz[i]]; g.add(v, f, 'manik' if k_ % 2 else 'panna')
    g.add(*granules(Rb + .5 * u, zz[-1] - .3 * u, 40, .75 * u), 'sona')
    n = 16; a = np.linspace(0, TAU, n, endpoint=False) + .2; rim = np.stack([(Rb + .6 * u) * np.cos(a), (Rb + .6 * u) * np.sin(a), 0 * a + zz[-1] - 1. * u], -1)
    return g, rim, np.array([0, 0, zz[-1] + 4 * u])
def moti_drop(L=3.6 * u, r=1.35 * u, pearl='moti'):
    """A pearl on a little gold wire: hangs from origin down -z."""
    g = G(); v, f = ring(.8 * u, .25 * u, 6, 14); g.add(v + [0, 0, -.6 * u], f, 'sona'); v, f = tube([[0, 0, -1.2 * u], [0, 0, -L]], .22 * u, 6); g.add(v, f, 'sona')
    g.add(*balls([[0, 0, -L - r * 1.05]], r, 16, (1, 1, 1.12)), pearl); g.add(*balls([[0, 0, -L + .1 * u]], .55 * u, 8), 'sona'); return g
def jhumka():
    """Whole earring at rest (bell straight down). swing: bell on the stud ring, pearls on the rim, clapper inside."""
    t = jhumka_top(); b, rim, cl = jhumka_bell(); g = G().put(t).put(b, t=(0, 0, -10.2 * u)); d = moti_drop()
    for p in rim: g.put(d, t=p + [0, 0, -10.2 * u])
    g.put(moti_drop(9 * u, 2.4 * u), t=cl + [0, 0, -10.2 * u]); return g

def tikka():
    """Maang tikka: hook, 16 cm of chain, a round pendant (polki centre, emerald petals, ruby ring, grains) and five pearl drops."""
    g = G(); P = np.stack([0 * np.linspace(0, 1, 30), 0 * np.linspace(0, 1, 30), -np.linspace(0, 160, 30) * u], -1); v, f, _ = chain(P, 3.4 * u, .45 * u); g.add(v, f, 'sona')
    v, f = tube(np.stack([np.zeros(14), np.sin(np.linspace(0, 3.6, 14)) * 6 * u, np.linspace(0, 16, 14) * u], -1), .7 * u, 8); g.add(v, f, 'sona')   # the hook that goes in the hair
    pd = G(); Rr = 16 * u; pd.add(*lathe([(0, -1.5 * u), (Rr, -1.5 * u), (Rr + .3 * u, 0), (Rr, 1.2 * u), (0, 1.4 * u)], 64), 'sona')
    v, f = stone(5.2 * u, 16, flat=True); pd.add(v + [0, 0, 1.2 * u], f, 'polki', False); pd.add(*granules(6.4 * u, 1.3 * u, 20, .5 * u), 'sona')
    for i in range(8):
        a = i * TAU / 8 + TAU / 16; v, f = stone(2.4 * u, 14); v[:, 0] *= 1.7; v = v @ rot((0, 0, 1), a).T + [10.4 * u * np.cos(a), 10.4 * u * np.sin(a), 1.4 * u]; pd.add(v, f, 'panna', False)
        b = a + TAU / 16; v, f = cab(1.2 * u, .6, 12); pd.add(v + [10.9 * u * np.cos(b), 10.9 * u * np.sin(b), 1.2 * u], f, 'manik')
    pd.add(*granules(Rr + .4 * u, .1 * u, 64, .8 * u), 'sona'); v, f = ring(2 * u, .5 * u, 8, 20); pd.add(v + [0, 0, Rr + 2 * u], f, 'sona')
    pd.xf(rot((1, 0, 0), np.pi / 2)); c = np.array([0, 0, -160 * u - Rr - 4 * u]); g.put(pd, t=c)
    drops = np.array([[x * u, 0, c[2] - Rr * np.cos(np.arcsin(x * u / Rr * 1.05)) - .8 * u] for x in (-9, -4.6, 0, 4.6, 9)])
    for p in drops: g.put(moti_drop(4.5 * u, 2.1 * u), t=p)
    return g

def choodi(R=31 * u, kind='choodi_laal', r=2.4 * u, twist=0):
    """One bangle lying in the xy plane. Glass bangles are a thin round section; a gold kada is thicker with a twisted rope surface."""
    g = G(); a = np.linspace(0, TAU, 160, endpoint=False); P = np.stack([R * np.cos(a), R * np.sin(a), 0 * a], -1)
    if twist: g.add(*tube(P, r, 12, True, prof=lambda k: (lambda t: np.stack([np.cos(t) * (1 + .13 * np.cos(4 * t)), np.sin(t) * (1 + .13 * np.cos(4 * t))], -1))(np.linspace(0, TAU, k, endpoint=False))), kind)
    else: g.add(*tube(P, r, 12, True, prof=lambda k: (lambda t: np.stack([np.cos(t) * .55, np.sin(t)], -1))(np.linspace(0, TAU, k, endpoint=False))), kind)
    if twist:                                                                                                                 # rope twist: turn the section along the ring
        V = g.P[0][0]; k = 12; n = len(V) // k; ang = np.repeat(np.linspace(0, TAU * 40, n, endpoint=False), k); c = np.repeat(P, k, 0); d = V - c; rr = np.linalg.norm(d[:, :2], axis=1); rad = nrm(c * [1, 1, 0])
        x = (d * rad).sum(1); z = d[:, 2]; x2 = x * np.cos(ang) - z * np.sin(ang); z2 = x * np.sin(ang) + z * np.cos(ang); g.P[0][0] = c + rad * x2[:, None] + [0, 0, 1] * z2[:, None]
    return g
def choodiyan():
    g = G(); seq = [('choodi_laal', 0), ('choodi_hara', 0), ('sona', 1), ('choodi_laal', 0), ('lakh', 0), ('choodi_laal', 0), ('sona', 1), ('choodi_hara', 0)]
    for i, (m, tw) in enumerate(seq):
        b = choodi(31 * u + (.6 * u if tw else 0), m, 3.0 * u if tw else 2.3 * u, tw); b.xf(rot((0, 1, 0), .03 * np.sin(i * 2.1)), (0, 0, (2.4 + i * 4.9) * u)); g.put(b)
    return g

def ghungroo(r=4.2 * u):
    """A little bell: hollow ball split at the bottom, a loose shot inside, loop on top. Hangs from origin."""
    g = G(); t = np.linspace(.03, .92, 14) * np.pi; out = np.stack([r * np.sin(t), -r - r * np.cos(t)], -1); g.add(*lathe(np.concatenate([[[0, 0]], out, out[::-1] * [.88, 1] + [0, -.05 * r]]), 24), 'chandi')
    v, f = ring(1.1 * u, .35 * u, 6, 14); g.add(v + [0, 0, .3 * u], f, 'chandi'); g.add(*balls([[0, 0, -r * 1.25]], r * .42, 10), 'chandi'); return g
def paayal(n=18, R=38 * u):
    """Anklet lying open on z=0: a chain loop with a bell every link group, and little leaf danglers."""
    g = G(); a = np.linspace(0, TAU, 220); P = np.stack([R * np.cos(a) * 1.15, R * np.sin(a), 0 * a + 1.6 * u], -1); v, f, C = chain(P, 4.2 * u, .55 * u); g.add(v, f, 'chandi')
    bell = ghungroo(); k = np.linspace(0, len(C) - 1, n, endpoint=False).astype(int)
    for j, i in enumerate(k):
        p = C[i]; out = nrm(p * [1, 1, 0]); b = bell.copy().xf(look(-out * .95 + [0, 0, -.31]) @ rot((0, 0, 1), 0), p + out * 1.5 * u); g.put(b)
    return g

def squash_blossom():
    """Navajo: two strands of round silver beads with blossoms (beads flaring into three petals, turquoise at the cup) and the naja,
    a crescent hanging at the front with turquoise stones. Lying on z=0, naja towards -y."""
    g = G(); P = cat([-90 * u, 120 * u, 0], [90 * u, 120 * u, 0], 420 * u, 200, (0, -1, 0)); P[:, 2] = 4 * u
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.arange(4 * u, L[-1], 8.3 * u); C = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], -1)
    for j, c in enumerate(C):
        if j % 4 == 2 and 3 < j < len(C) - 4:
            d = nrm(np.gradient(C, axis=0)[j]); out = nrm(np.cross(d, [0, 0, 1])) * np.sign(np.cross(d, [0, 0, 1]) @ (c - [0, 40 * u, 0]) + 1e-9)
            bl = G(); t = np.linspace(0, 1, 10); bl.add(*lathe(np.stack([1.2 * u + 5.4 * u * t ** 1.6 * (1 + .25 * np.cos(t * 9)), -16 * u * t], -1), 3 * 6 * 2), 'chandi')
            V = bl.P[0][0]; ang = np.arctan2(V[:, 1], V[:, 0]); V[:, :2] *= (1 + .35 * np.cos(3 * ang))[:, None] ** (-V[:, 2:] / (16 * u))   # three petals
            bl.add(*cab(2.6 * u, .6, 16), 'firoza'); bl.P[-1][0][:, 2] -= 15.5 * u; bl.P[-1][0] = bl.P[-1][0] @ rot((1, 0, 0), np.pi).T + [0, 0, -31 * u]
            bl.xf(look(out * .9 + [0, 0, -.15]), c + out * 4 * u); g.put(bl)
        g.add(*balls([c], 3.7 * u, 18), 'chandi')
    nj = G(); a = np.linspace(.18 * np.pi, 1.82 * np.pi, 60); Rn = 26 * u; P2 = np.stack([Rn * np.cos(a + np.pi / 2), 0 * a, -Rn * np.sin(a + np.pi / 2)], -1)
    nj.add(*tube(P2, 5.2 * u, 14, prof=lambda k: (lambda t: np.stack([np.cos(t) * .45, np.sin(t)], -1))(np.linspace(0, TAU, k, endpoint=False))), 'chandi')
    for q in np.linspace(.12, .88, 7):
        i = int(q * 59); p = P2[i]; v, f = cab(3.3 * u, .55, 16); v = v @ rot((1, 0, 0), -np.pi / 2).T; nj.add(v + p + [0, -2.4 * u, 0], f, 'firoza'); rv, rf = ring(3.6 * u, .5 * u, 6, 24); nj.add(rv + p + [0, -2.4 * u, 0], rf, 'chandi')
    for e in (P2[0], P2[-1]): nj.add(*balls([e], 6 * u, 16), 'chandi')
    rv, rf = ring(4 * u, .9 * u, 8, 24); nj.add(rv @ rot((0, 0, 1), np.pi / 2).T + [0, 0, 4 * u], rf, 'chandi')
    nj.xf(rot((1, 0, 0), -np.pi / 2), (0, 0, 0)); lo = C[np.argmin(C[:, 1])]; nj.xf(np.eye(3), lo + [0, -8 * u, 1 * u]); g.put(nj); return g

def maasai(rows=13):
    """Maasai beaded collar: a flat disc of glass seed beads in coloured bands, open at the back, a fringe of bead strings at the edge."""
    g = G(); R0, R1 = 68 * u, 128 * u; rb = 1.9 * u; cols = ['kaanch_safed', 'kaanch_laal', 'kaanch_laal', 'kaanch_neela', 'kaanch_safed', 'kaanch_naranji', 'kaanch_laal', 'kaanch_hara', 'kaanch_safed', 'kaanch_laal', 'kaanch_neela', 'kaanch_peela', 'kaanch_laal']
    rng = np.random.default_rng(4); byc = {}
    for i in range(rows):
        R = R0 + (R1 - R0) * i / (rows - 1); n = int(TAU * R * .93 / (2.05 * rb)); a = np.linspace(.21, TAU - .21, n) + np.pi / 2
        blk = (np.floor((a - np.pi / 2) / (TAU / 24)) % 2).astype(int)
        for j in range(n):
            c = cols[i] if not (i in (4, 8) and blk[j]) else ('kaanch_laal' if i == 4 else 'kaanch_neela')
            byc.setdefault(c, []).append([R * np.cos(a[j]), R * np.sin(a[j]), rb * .85 + rng.normal(0, .08 * u)])
    a = np.linspace(.3, TAU - .3, 70) + np.pi / 2
    for k_, aa in enumerate(a):
        for j in range(9): byc.setdefault(['kaanch_laal', 'kaanch_safed', 'kaanch_neela'][(j + k_) % 3], []).append([(R1 + 4 * u + j * 3.6 * u) * np.cos(aa), (R1 + 4 * u + j * 3.6 * u) * np.sin(aa), rb * .85])
    for c, P in byc.items(): g.add(*balls(np.array(P), rb, 8, (1, 1, .8)), c)
    v, f = tube(np.stack([R0 * .985 * np.cos(np.linspace(.2, TAU - .2, 120) + np.pi / 2), R0 * .985 * np.sin(np.linspace(.2, TAU - .2, 120) + np.pi / 2), np.full(120, rb * .8)], -1), .6 * u, 6); g.add(v, f, 'dori')
    return g

def torc():
    """Celtic/Iron Age torc: six gold strands twisted into one rope, bent open, ending in two big round terminals with ring grooves."""
    g = G(); a = np.linspace(.5, TAU - .5, 260); R = 72 * u; C = np.stack([R * np.cos(a - np.pi / 2) * 1.08, R * np.sin(a - np.pi / 2), 0 * a + 8 * u], -1)
    T, N, B = frames(C); s = np.linspace(0, 1, len(C)); tw = s * TAU * 26
    for k in range(6):
        ph = tw + k * TAU / 6; P = C + 3.6 * u * (np.cos(ph)[:, None] * N + np.sin(ph)[:, None] * B); g.add(*tube(P, 2.5 * u, 8), 'sona')
    for e, t in ((C[0], -T[0]), (C[-1], T[-1])):
        z = np.linspace(0, 1, 18); prof = np.stack([(6 * u + 7 * u * np.sin(z * np.pi) ** .6) * (1 - .1 * (np.sin(z * np.pi * 7) > .6)), z * 20 * u], -1); v, f = lathe(prof, 40); v = v @ look(-t).T; g.add(v + e, f, 'sona')
    return g
KHAZANA = dict(jhumka=('Jhumka', 'India'), tikka=('Maang tikka', 'India'), choodiyan=('Choodiyan aur kada', 'India'), paayal=('Paayal, ghungroo', 'India'),
               squash_blossom=('Squash blossom', 'Navajo, USA'), maasai=('Beaded collar', 'Maasai, Kenya/Tanzania'), torc=('Torc', 'Celtic, Europe'))
