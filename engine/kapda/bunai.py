"""Bunai: cloth from around the world, woven and printed by code, with the numbers that make each one move like itself.

Every design is a function returning a Kapda: front and back pictures (linear RGBA, alpha cuts fringe and holes) and the
physics of that cloth: weight (g/m2), bending stiffness B (N m), stretch and shear give, how much wind passes through
an open weave, how much light passes through, sheen.
    from bunai import KAPDE;  k = KAPDE['saree'](seed)      # k.front, k.back, k.w, k.h, k.phys
    python bunai.py  ->  out/bunai_namoone.jpg (all designs side by side)

Bending stiffness: fabric testers (Kawabata KES) report B in gf.cm2/cm; 1 gf.cm2/cm = 9.8e-5 N m. Silk-like cottons sit near
0.015-0.04, sheers lower, wool suiting ~0.1, heavy wool and denim higher. Weights: chiffon/georgette under 100 g/m2,
cotton poplin 120-150, wool suiting 200-300, heavy wool and blankets 350+."""
import numpy as np, cv2, os
HERE = os.path.dirname(os.path.abspath(__file__)); PPM = 800                       # pixels per metre of cloth
def lin(h):                                                                        # sRGB hex -> linear
    h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.
    return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

class Kapda:
    def __init__(s, name, origin, w, h, front, back, gsm, B, cs=1.5e-6, csh=4e-5, por=0., trans=.2, gloss=.03, wr=.0010, fold=.5):
        s.name, s.origin, s.w, s.h, s.front, s.back = name, origin, w, h, front.astype(np.float32), back.astype(np.float32)
        s.phys = dict(gsm=gsm, B=B, cs=cs, csh=csh, por=por, trans=trans, gloss=gloss, wr=wr); s.fold = fold

# ---- shared helpers ---------------------------------------------------------------------------------------------------
def canvas(w, h):
    W, H = int(w * PPM), int(h * PPM); y, x = np.mgrid[0:H, 0:W].astype(np.float32) / PPM; return x, y, W, H

def threads(W, H, rng, amp=.05, scale=(1, 40)):
    """Yarn unevenness: streaks along warp and weft plus a little fibre noise."""
    a = cv2.resize(rng.normal(0, 1, (1, max(2, W // 2))).astype(np.float32), (W, H)); b = cv2.resize(rng.normal(0, 1, (max(2, H // 2), 1)).astype(np.float32), (W, H))
    n = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7)
    return 1 + amp * (.5 * a + .5 * b) + amp * .5 * n

def soft(d, r): return np.clip(.5 - d / r, 0, 1)                                    # antialiased edge: 1 inside, 0 outside

def fringe(alpha, y, top, bottom, rng, length=.07, pitch=.006):
    """Twisted fringe at the cloth ends: strands every few mm, uneven lengths."""
    H, W = alpha.shape; xs = np.arange(W) / PPM; k = (xs / pitch).astype(int); L = length * (.75 + .5 * rng.random(k.max() + 2))[k]
    strand = np.abs((xs / pitch) % 1 - .5) < .28
    for at, sgn in ((top, -1), (bottom, 1)):
        if at is None: continue
        d = (y - at) * sgn; zone = d > 0; alpha[zone & ((d > L[None]) | ~strand[None])] = 0
    return alpha

def rgba(col, alpha=None): a = np.ones(col.shape[:2] + (1,), np.float32) if alpha is None else alpha[..., None]; return np.concatenate([col, a], -1)

def faded(front, k=.82):
    """Back of a printed cloth: the dye goes through, a little paler and duller."""
    c = front[..., :3]; L = c.mean(-1, keepdims=True); b = (L + (c - L) * .75) * k + .04 * (1 - k); return np.concatenate([b, front[..., 3:]], -1)

# ---- India ----------------------------------------------------------------------------------------------------------
def saree(seed=1, w=2.6, h=1.1):
    """Bandhani saree, Gujarat/Rajasthan: red georgette tie-dyed in dots, green borders with a zari line, a striped pallu at one end."""
    rng = np.random.default_rng(seed); x, y, W, H = canvas(w, h)
    red, yel, grn, gold, white = lin('#a3122a'), lin('#f2b632'), lin('#1f6b3a'), lin('#c9a227'), lin('#f4ead2')
    c = np.ones((H, W, 3)) * red
    # dots: each a pale centre with a yellow ring, set on a diamond lattice; the tie makes them slightly irregular
    p = .016; gx, gy = x / p, y / p; ix, iy = np.round(gx), np.round(gy); keep = ((ix + iy) % 2 == 0)
    jit = rng.normal(0, .08, (int(iy.max()) + 3, int(ix.max()) + 3)); dx = gx - ix - jit[iy.astype(int), ix.astype(int)]; dy = gy - iy
    r = np.hypot(dx, dy) * p; diamond = (np.abs(((ix // 6) % 2) * 2 - 1) > 0) | ((np.abs((ix % 12) - 6) + np.abs((iy % 12) - 6)) < 5)
    ring = soft(np.abs(r - .0024) - .0011, .0006) * keep * diamond; cen = soft(r - .0013, .0006) * keep * diamond
    c = c * (1 - ring[..., None]) + yel * ring[..., None]; c = c * (1 - cen[..., None]) + white * cen[..., None]
    # borders along both long edges, a zari line inside each
    for e in (np.minimum(y, h - y),):
        b = e < .055; c[b] = grn; z = (e > .038) & (e < .046); c[z] = gold * 1.15; z2 = (e > .012) & (e < .016); c[z2] = gold
    # pallu: last 45 cm, wide stripes and bigger dot rosettes
    pl = x > w - .45; st = ((x - (w - .45)) / .03).astype(int) % 5
    c[pl & (st == 0)] = gold; c[pl & (st == 2)] = grn * 1.1; c[pl & (st == 4)] = yel * .9
    c *= threads(W, H, rng, .04)[..., None]
    f = rgba(c.astype(np.float32)); return Kapda('Bandhani saree', 'Bharat (Gujarat, Rajasthan)', w, h, f, faded(f, .9), 60, 6e-7, cs=2e-6, csh=7e-5, por=.30, trans=.42, gloss=.06, wr=.0008)

def dhoti(seed=2, w=2.2, h=1.1):
    """Mulmul dhoti: fine off-white cotton, thin red and black lines near the long edges (kinara)."""
    rng = np.random.default_rng(seed); x, y, W, H = canvas(w, h); c = np.ones((H, W, 3)) * lin('#eee6d4'); e = np.minimum(y, h - y)
    for a, b_, col in ((.020, .026, '#8c1c13'), (.031, .033, '#1c1c1c'), (.036, .038, '#8c1c13')): c[(e > a) & (e < b_)] = lin(col)
    c *= threads(W, H, rng, .05)[..., None]; f = rgba(c.astype(np.float32))
    return Kapda('Mulmul dhoti', 'Bharat', w, h, f, f.copy(), 70, 1.2e-6, cs=1.5e-6, csh=5e-5, por=.22, trans=.48, gloss=.02, wr=.0012)

def dupatta(seed=3, w=2.25, h=1.0):
    """Georgette dupatta: rose pink, small gold buti flowers, gota (gold ribbon) on all edges."""
    rng = np.random.default_rng(seed); x, y, W, H = canvas(w, h); c = np.ones((H, W, 3)) * lin('#d9467a'); gold = lin('#d4af37')
    p = .07; ix, iy = np.round(x / p), np.round(y / p + .5 * (np.round(x / p) % 2)); dx = x - ix * p; dy = y - (iy - .5 * (ix % 2)) * p
    ang = np.arctan2(dy, dx); r = np.hypot(dx, dy); petal = .0045 * (1 + .55 * np.cos(5 * ang)); m = soft(r - petal, .0007); c = c * (1 - m[..., None]) + gold * m[..., None]
    e = np.minimum(np.minimum(y, h - y), np.minimum(x, w - x)); g = e < .02; tw = (np.sin((x + y) / .003) > .3) & g; c[g] = gold * .95; c[tw] = gold * 1.25
    c *= threads(W, H, rng, .03)[..., None]; f = rgba(c.astype(np.float32))
    return Kapda('Georgette dupatta', 'Bharat, Pakistan', w, h, f, faded(f, .92), 50, 5e-7, cs=2e-6, csh=8e-5, por=.35, trans=.5, gloss=.05, wr=.0007, fold=None)

# ---- Africa ---------------------------------------------------------------------------------------------------------
def kente(seed=4, w=1.6, h=2.4):
    """Kente, Ghana: narrow hand-woven strips (about 10 cm) sewn side by side; each strip alternates warp stripes with woven
    blocks, offset strip to strip so the cloth reads as a checkerboard."""
    rng = np.random.default_rng(seed); x, y, W, H = canvas(w, h)
    gold, grn, red, blk, blu = (lin(k) for k in ('#e3b505', '#1e7b3a', '#b22222', '#141414', '#1d4e89'))
    sw = .10; si = (x / sw).astype(int); u = (x % sw) / sw; bl = .12; bi = ((y / bl).astype(int) + si) % 2; v = (y % bl) / bl
    c = np.zeros((H, W, 3))
    P = np.array([gold, gold, grn, gold, red, gold, blk]); warp = P[(u * 14).astype(int) % 7]; c[bi == 0] = warp[bi == 0]   # warp-faced stripes
    pat = si % 3; blk_ = bi == 1
    zig = (np.abs(((u * 6) % 2) - 1) * .5 + v * 3) % 1 < .5                       # zigzag block
    chk = ((u * 6).astype(int) + (v * 6).astype(int)) % 2 == 0                      # small checks
    bars = (v * 8).astype(int) % 2 == 0
    for k, (m, a_, b_) in enumerate(((zig, gold, blk), (chk, red, gold), (bars, grn, gold))):
        s_ = blk_ & (pat == k); c[s_ & m] = a_; c[s_ & ~m] = b_
    seam = (x % sw) < .0012; c[seam] *= .6
    c = c * threads(W, H, rng, .07)[..., None]; f = rgba(c.astype(np.float32))
    return Kapda('Kente', 'Ghana', w, h, f, f.copy(), 260, 2.5e-5, cs=1e-6, csh=2e-5, por=.04, trans=.07, gloss=.05, wr=.0012)

def kanga(seed=5, w=1.5, h=1.1):
    """Kanga, East Africa: a printed cotton rectangle with a bold border all round and a central motif (the printed saying is left out)."""
    rng = np.random.default_rng(seed); x, y, W, H = canvas(w, h); yel, red, blk, wht = lin('#f2c200'), lin('#c8102e'), lin('#111111'), lin('#f5efe0')
    c = np.ones((H, W, 3)) * yel; e = np.minimum(np.minimum(y, h - y), np.minimum(x, w - x)); band = e < .14
    t = np.where(np.minimum(y, h - y) < np.minimum(x, w - x), x, y); m = ((t / .07) % 1); cash = (np.abs(m - .5) * 2) ** 1.5 + (np.abs(e - .07) / .05) ** 2 < .7
    c[band] = red; c[band & cash] = blk; c[(e > .135) & (e < .145)] = blk
    cx, cy = x - w / 2, y - h / 2; r = np.hypot(cx / 1.3, cy); a = np.arctan2(cy, cx); flower = r < .2 * (.75 + .25 * np.cos(8 * a)); c[flower] = red; c[r < .07] = blk; c[(np.abs(r - .26) < .008)] = blk
    sp = ((x / .05).astype(int) + (y / .05).astype(int)) % 2 == 0; dots = (np.hypot((x % .05) - .025, (y % .05) - .025) < .006) & ~band & (r > .3); c[dots & sp] = wht
    c *= threads(W, H, rng, .03)[..., None]; f = rgba(c.astype(np.float32))
    return Kapda('Kanga', 'Kenya, Tanzania', w, h, f, faded(f, .7), 110, 4e-6, cs=1.2e-6, csh=4e-5, por=.06, trans=.25, gloss=.02, wr=.0011, fold=None)

# ---- Europe ---------------------------------------------------------------------------------------------------------
def tartan(seed=6, w=1.4, h=2.6):
    """Tartan wool, Scotland: a sett of coloured threads repeated in both directions and woven in 2/2 twill, so crossings mix."""
    rng = np.random.default_rng(seed); x, y, W, H = canvas(w, h)
    sett = [('#0b2545', 24), ('#111111', 4), ('#0b2545', 4), ('#111111', 4), ('#1f5130', 28), ('#c9a227', 2), ('#1f5130', 28), ('#111111', 4)]   # an invented sett
    cols = np.concatenate([[lin(c)] * n for c, n in sett + sett[::-1]]); n = len(cols); th = .0011                        # 1.1 mm per thread
    wx = cols[(x[0] / th).astype(int) % n]; wy = cols[(y[:, 0] / th).astype(int) % n]
    tw = (((x / th).astype(int) + (y / th).astype(int)) // 2) % 2; mixc = np.where(tw[..., None] == 0, wx[None], wy[:, None])
    c = .55 * mixc + .45 * (.5 * wx[None] + .5 * wy[:, None]); c *= threads(W, H, rng, .06)[..., None]; f = rgba(c.astype(np.float32))
    return Kapda('Tartan', 'Scotland', w, h, f, f.copy(), 380, 4.5e-5, cs=2e-6, csh=3e-5, por=.03, trans=.04, gloss=.01, wr=.0015)

# ---- Middle East ------------------------------------------------------------------------------------------------------
def keffiyeh(seed=7, w=1.2, h=1.2):
    """Keffiyeh / shemagh: square cotton, white with a black woven net in the field, bands of lines and a wave near the edges, tasselled ends."""
    rng = np.random.default_rng(seed); x, y, W, H = canvas(w, h); c = np.ones((H, W, 3)) * lin('#f1eee6'); blk = lin('#161616')
    e = np.minimum(np.minimum(y, h - y), np.minimum(x, w - x)); field = e > .16; p = .012
    net = ((np.abs(((x + y) / p) % 1 - .5) < .12) | (np.abs(((x - y) / p) % 1 - .5) < .12)) & field; c[net] = blk
    for a, b in ((.06, .067), (.075, .079), (.14, .147)): c[(e > a) & (e < b)] = blk
    wave = np.abs((e - .108) - .012 * np.sin(np.where(np.minimum(y, h - y) < np.minimum(x, w - x), x, y) / .02)) < .003; c[wave & (e < .13)] = blk
    c *= threads(W, H, rng, .04)[..., None]; al = fringe(np.ones((H, W), np.float32), y, .03, h - .03, rng, .03, .008)
    f = rgba(c.astype(np.float32), al); return Kapda('Keffiyeh', 'Arab duniya', w, h, f, f.copy(), 150, 7e-6, cs=1.2e-6, csh=4e-5, por=.10, trans=.22, gloss=.01, wr=.0012, fold=None)

# ---- Americas -------------------------------------------------------------------------------------------------------
def serape(seed=8, w=1.0, h=2.0):
    """Saltillo serape, Mexico: wool striped across in bright bands, finer stripes in between, twisted fringe at both ends."""
    rng = np.random.default_rng(seed); x, y, W, H = canvas(w, h)
    pal = [lin(k) for k in ('#c8102e', '#ff8c00', '#ffd700', '#2e8b57', '#1e90ff', '#8a2be2', '#ff1493', '#111111', '#f5f5dc')]
    seq = []; t = 0; r2 = np.random.default_rng(seed + 1)
    while t < h / 2 + .1:
        k = r2.integers(len(pal)); wd = r2.choice([.004, .008, .02, .045]); seq.append((t, t + wd, k)); t += wd
    c = np.zeros((H, W, 3)); d = np.abs(y - h / 2)                                     # mirror the bands about the middle
    for a, b, k in seq: c[(d >= a) & (d < b)] = pal[k]
    dia = (np.abs(x - w / 2) / .28 + np.abs(y - h / 2) / .4) < 1; band = ((np.abs(x - w / 2) / .28 + np.abs(y - h / 2) / .4) * 14).astype(int) % len(pal); c[dia] = np.array(pal)[band[dia]]
    c *= threads(W, H, rng, .08)[..., None]; al = fringe(np.ones((H, W), np.float32), y, .07, h - .07, rng, .07, .007)
    f = rgba(c.astype(np.float32), al); return Kapda('Saltillo serape', 'Mexico', w, h, f, f.copy(), 300, 3.5e-5, cs=2e-6, csh=3e-5, por=.05, trans=.05, gloss=.01, wr=.0015)

# ---- South-East Asia ----------------------------------------------------------------------------------------------------
def batik(seed=9, w=1.1, h=2.0):
    """Batik sarong, Indonesia (Java): kawung motif, four ovals round a point, wax-resist brown and indigo on cream, fine wax crackle."""
    rng = np.random.default_rng(seed); x, y, W, H = canvas(w, h); cream, brn, ind = lin('#efe2c4'), lin('#6b3e1f'), lin('#1c2d5a')
    p = .085; u, v = (x % p) / p - .5, (y % p) / p - .5; c = np.ones((H, W, 3)) * brn                  # one kawung unit per cell
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                                     # four petals round the cell centre, along the diagonals
        du, dv = u - sx * .2, v - sy * .2; a_ = (du * sx + dv * sy) / 1.4142; b_ = (du * sy - dv * sx) / 1.4142
        q = (a_ / .19) ** 2 + (b_ / .11) ** 2; c[q < 1] = cream; c[(q < 1) & (q > .78)] = brn * 1.6; c[q < .12] = ind
    c[np.hypot(u, v) < .05] = ind; c[(np.abs(u) > .47) | (np.abs(v) > .47)] = brn * .8
    n = cv2.GaussianBlur(rng.random((H // 4, W // 4)).astype(np.float32), (0, 0), 6); cr = cv2.Canny((n * 255).astype(np.uint8), 3, 6); cr = cv2.resize(cr, (W, H), interpolation=cv2.INTER_NEAREST) > 0
    keep = rng.random((H, W)) < .6; c[cr & keep] = c[cr & keep] * .55 + ind * .45                    # wax crackle where dye crept in
    e = np.minimum(y, h - y); c[e < .07] = ind; c[(e > .02) & (e < .03)] = cream
    c *= threads(W, H, rng, .04)[..., None]; f = rgba(c.astype(np.float32))
    return Kapda('Batik sarong', 'Indonesia', w, h, f, faded(f, .85), 115, 4e-6, cs=1.2e-6, csh=4e-5, por=.06, trans=.24, gloss=.02, wr=.0011)

KAPDE = dict(saree=saree, dhoti=dhoti, dupatta=dupatta, kente=kente, kanga=kanga, tartan=tartan, keffiyeh=keffiyeh, serape=serape, batik=batik)

if __name__ == '__main__':
    os.makedirs(HERE + '/out', exist_ok=True); tiles = []
    for k, fn in KAPDE.items():
        K = fn(); a = K.front; s = 360 / max(a.shape[:2]); im = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        c = im[..., :3] * im[..., 3:] + .2 * (1 - im[..., 3:]); c = np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, 1) ** (1 / 2.4) - .055)
        t = np.full((420, 380, 3), 50, np.uint8); h_, w_ = c.shape[:2]; t[10:10 + h_, 10:10 + w_] = (c[..., ::-1] * 255).clip(0, 255)
        cv2.putText(t, f'{K.name} - {K.origin}', (10, 405), 0, .42, (230, 230, 230), 1, cv2.LINE_AA); tiles.append(t); print(k, a.shape)
    while len(tiles) % 5: tiles.append(np.full_like(tiles[0], 50))
    cv2.imwrite(HERE + '/out/bunai_namoone.jpg', np.vstack([np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]), [1, 90])
