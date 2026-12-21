"""Turn Nano Banana pictures into clean rig parts: run this before rig_check.py.

Reads   characters/<name>/inbox/*.(png|jpg|webp)   the pictures as they came: any size, green screen or transparent
        characters/<name>/master.png (or inbox/master.png, which is cleaned into master.png first)
Writes  characters/<name>/raw/<part>.png           transparent, on the master's canvas, lined up with the design
        characters/<name>/qa/prep.png              every part laid over the faded design: LOOK AT IT

 - keys out a flat green background and the green light on the edges
 - brings every picture to the master's canvas size
 - finds the scale (94 to 106 %) and shift at which the part fits the design, and corrects it
 - pair_<part>.png (both eyes, both earrings...) becomes <part>_R and <part>_L; her right is the viewer's left
Usage:  python3 anime25/tools/part_prep.py characters/radha [--only iris,ear]
"""
import argparse, os, sys
import cv2
import numpy as np

# drawn new, so there is nothing on the design to line them up with: only the canvas size is corrected
NEW = ('eye_closed', 'eye_smile', 'eye_star', 'mouth_cavity', 'mouth_tongue', 'mouth_teeth', 'hand_R_open', 'hand_R_point', 'hand_grip')


def key(path):
    """-> BGRA uint8, background removed"""
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None: sys.exit(f'{path}: not a picture')
    if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    if im.shape[2] == 4 and (im[..., 3] < 250).mean() > 0.02: return im, 'transparent'
    im = im[..., :3]; h, w = im.shape[:2]; m = max(6, w // 100)
    b = np.concatenate([im[:m].reshape(-1, 3), im[m:-m, :m].reshape(-1, 3), im[m:-m, -m:].reshape(-1, 3)]).astype(int)
    g = b[(b[:, 1] > 110) & (b[:, 1] > b[:, 0] * 1.35) & (b[:, 1] > b[:, 2] * 1.35)]
    if len(g) < 0.5 * len(b): return None, 'NO GREEN AND NO TRANSPARENCY: ask again for the flat green background'
    bg = np.median(g, 0); f = im.astype(np.float32); other = np.maximum(f[..., 0], f[..., 2]); full = bg[1] - max(bg[0], bg[2])
    a = np.clip(1 - ((f[..., 1] - other) - 0.08 * full) / (0.72 * full), 0, 1)
    a = np.where(a < 0.04, 0, a)
    # what the green added to soft edge pixels is taken out again, then the colour is kept free of green
    af = np.maximum(a, 0.05)[..., None]; col = np.where(a[..., None] < 0.995, (f - bg * (1 - a[..., None])) / af, f); col[..., 1] = np.where(a < 0.995, np.minimum(col[..., 1], np.maximum(col[..., 0], col[..., 2]) + 4), col[..., 1])
    return np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), 'green'


def to_canvas(im, W, H):
    h, w = im.shape[:2]
    if (w, h) == (W, H): return im, ''
    s = W / w; note = f'{w}x{h} -> {W}x{H}'
    if abs(h * s - H) > 0.02 * H: note += ', OTHER SHAPE: it was cropped'
    p = im.astype(np.float32); p[..., :3] *= p[..., 3:] / 255
    p = cv2.resize(p, (W, round(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    out = np.zeros((H, W, 4), np.float32); n = min(H, p.shape[0]); out[:n] = p[:n]
    out[..., :3] = out[..., :3] * 255 / np.maximum(out[..., 3:], 1)
    return np.clip(out, 0, 255).astype(np.uint8), note


def fit(part, master, s, dx, dy):
    """the part scaled by s about the canvas centre, then moved"""
    H, W = master.shape[:2]; p = part.astype(np.float32); p[..., :3] *= p[..., 3:] / 255
    M = np.float32([[s, 0, W / 2 * (1 - s) + dx], [0, s, H / 2 * (1 - s) + dy]])
    q = cv2.warpAffine(p, M, (W, H), flags=cv2.INTER_CUBIC if s >= 1 else cv2.INTER_AREA); q[..., :3] = q[..., :3] * 255 / np.maximum(q[..., 3:], 1)
    return np.clip(q, 0, 255).astype(np.uint8)


def detail(bgr): return cv2.GaussianBlur(cv2.Laplacian(cv2.GaussianBlur(bgr, (0, 0), 1.2), cv2.CV_32F), (0, 0), 1.0) + 0.15 * bgr


def register(part, master):
    """best (scale, dx, dy, share of the part that then matches the design). Hidden, newly painted areas never match, so the
    score counts matching pixels instead of averaging the error"""
    H, W = master.shape[:2]; k = min(1.0, 900 / W)
    sm = lambda im: cv2.resize(im, (round(W * k), round(H * k)), interpolation=cv2.INTER_AREA).astype(np.float32)
    P, M = sm(part), sm(master); h, w = P.shape[:2]
    det = cv2.morphologyEx(P[..., :3].max(-1), cv2.MORPH_GRADIENT, np.ones((3, 3))) * (cv2.erode(P[..., 3], np.ones((3, 3))) > 200)
    ys, xs = np.where(det > 22)
    if len(xs) < 40: ys, xs = np.where(P[..., 3] > 200)
    if len(xs) < 20: return 1, 0, 0, 0, 0
    if len(xs) > 2500: i = np.random.default_rng(1).choice(len(xs), 2500, replace=False); ys, xs = ys[i], xs[i]
    col = P[ys, xs, :3]

    def score(s, dx, dy, tol=20):
        X = np.round((xs - w / 2) * s + w / 2 + dx).astype(int); Y = np.round((ys - h / 2) * s + h / 2 + dy).astype(int); ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
        if ok.mean() < 0.9: return 0
        m = M[Y[ok], X[ok]]; d = np.abs(m[:, :3] - col[ok]).max(-1)
        return float(np.where(m[:, 3] > 200, np.exp(-(d / tol) ** 2), 0).sum() / len(xs))
    # a picture that came back a little off is far more likely than one that came back far off: distance costs a little
    R = 0.035 * w; pull = lambda s, dx, dy: 0.10 * (((s - 1) / 0.05) ** 2 + (dx / R) ** 2 + (dy / R) ** 2)
    at0 = score(1, 0, 0); grid = np.arange(-round(R / 2) * 2, round(R / 2) * 2 + 1, 2); tops = []
    for s in np.arange(0.94, 1.0601, 0.01):
        tops.append(max((score(s, dx, dy, 34) - pull(s, dx, dy), s, dx, dy) for dy in grid for dx in grid))
    best = (-9, 1, 0, 0)
    for _, s0, x0, y0 in sorted(tops, reverse=True)[:4] + [(0, 1.0, 0.0, 0.0)]:        # refine the few best starts, keep the winner
        b = (-9, s0, x0, y0)
        for st_s, st in ((0.005, 1), (0.0025, 0.5)):
            _, s0, x0, y0 = b
            b = max((score(s0 + a * st_s, x0 + c * st, y0 + e * st) - pull(s0 + a * st_s, x0 + c * st, y0 + e * st), s0 + a * st_s, x0 + c * st, y0 + e * st) for a in (-2, -1, 0, 1, 2) for c in (-2, -1, 0, 1, 2) for e in (-2, -1, 0, 1, 2))
        best = max(best, b)
    _, s, dx, dy = best; v = score(s, dx, dy)
    if v < at0 + 0.05 or v < 0.2: return 1, 0, 0, at0, at0
    return s, dx / k, dy / k, v, at0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folder'); ap.add_argument('--only', default=''); o = ap.parse_args()
    root = o.folder.rstrip('/'); box = f'{root}/inbox'; raw = f'{root}/raw'; mp = f'{root}/master.png'
    os.makedirs(raw, exist_ok=True); os.makedirs(f'{root}/qa', exist_ok=True)
    files = {os.path.splitext(f)[0]: f'{box}/{f}' for f in sorted(os.listdir(box)) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')) and '_try' not in f}
    if 'master' in files:
        m, how = key(files.pop('master'))
        if m is None: sys.exit('master: ' + how)
        cv2.imwrite(mp, m); print(f'master: {how}, {m.shape[1]}x{m.shape[0]}' + ('' if m.shape[1] >= 1600 else '   SMALL: close-ups will look soft'))
    master = cv2.imread(mp, cv2.IMREAD_UNCHANGED)
    if master is None: sys.exit('no master picture yet')
    H, W = master.shape[:2]; xs = np.where(master[: H // 3, :, 3] > 128)[1]; mid = float(np.median(xs)) if len(xs) else W / 2
    want = [w for w in o.only.split(',') if w]; tiles = []
    for name, path in files.items():
        if want and not any(w in name for w in want): continue
        im, how = key(path)
        if im is None: print(f'  REDO  {name:18} {how}'); continue
        im, note = to_canvas(im, W, H); base = name.removeprefix('pair_'); s = dx = dy = 0; msg = ''
        if not base.startswith(NEW):
            s, dx, dy, v, v0 = register(im, master)
            if (s, dx, dy) != (1, 0, 0): im = fit(im, master, s, dx, dy); msg = f'moved ({dx:+.1f}, {dy:+.1f}) px, scale {s:.4f}, '
            msg += f'match {v:.0%}' + ('   LOW: look at it, it may be redrawn' if v < 0.4 else '')
        im[im[..., 3] < 6] = 0
        outs = {base: im}
        if name.startswith('pair_'):
            outs = {}
            n, lab, st, cen = cv2.connectedComponentsWithStats((im[..., 3] > 20).astype(np.uint8)); side = np.zeros(n, bool); side[1:] = cen[1:, 0] > mid   # whole pieces go to one side
            isL = side[lab]; isL = np.where(lab > 0, isL, np.arange(W)[None] > mid)
            for sd, pick in (('R', ~isL), ('L', isL)): q = im.copy(); q[~pick] = 0; outs[f'{base}_{sd}'] = q
            if min((q[..., 3] > 128).sum() for q in outs.values()) < 30: print(f'  REDO  {name:18} only one side is in the picture'); continue
        for k, q in outs.items(): cv2.imwrite(f'{raw}/{k}.png', q); tiles.append((k, q))
        print(f'  ok    {name:18} {how}; ' + '; '.join(x for x in (note, msg) if x))
    if tiles:
        T = 300; faded = (master[..., :3].astype(np.float32) * 0.25 + 178 * 1.0).clip(0, 255); hh = round(T * H / W); rows = []
        for i in range(0, len(tiles), 6):
            r = []
            for k, q in tiles[i:i + 6]:
                a = q[..., 3:].astype(np.float32) / 255; t = cv2.resize((faded * (1 - a) + q[..., :3] * a).astype(np.uint8), (T, hh), interpolation=cv2.INTER_AREA); cv2.putText(t, k, (6, 18), 0, 0.5, (30, 30, 200), 1, cv2.LINE_AA); r.append(t)
            r += [np.full((hh, T, 3), 178, np.uint8)] * (6 - len(r)); rows.append(np.hstack(r))
        cv2.imwrite(f'{root}/qa/prep.png', np.vstack(rows)); print(f'look at {root}/qa/prep.png')


if __name__ == '__main__': main()
