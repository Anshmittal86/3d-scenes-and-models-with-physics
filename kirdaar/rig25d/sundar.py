"""Make the flat drawing hold light. radha3 (cel art) -> radha4 (same art, soft coloured lines instead of black ones) and radha4n (the same
parts painted as surface normals). Rendering a shot with both gives colour + shape, so any scene can light her: sun, sky, lightning, rim."""
import cv2, json, numpy as np, os, sys
S, A, N = 'characters/radha3', 'characters/radha4', 'characters/radha4n'; J = json.load(open(S + '/rig.json')); f4 = np.float32
el = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)); HC, HR = np.array(J['landmarks']['headCenter'], float), np.array(J['landmarks']['headRadius'], float)
FACE = ('eye', 'iris', 'highlight', 'lash', 'brow', 'mouth', 'bindi', 'nose', 'blush'); KEEP = ('eye', 'iris', 'highlight', 'lash', 'brow', 'mouth', 'bindi')
def face_n(X, Y):
    """A head: an egg, with a nose ridge, brow and cheeks."""
    x, y = (X - HC[0]) / (HR[0] * 1.30), (Y - HC[1] - 20) / (HR[1] * 1.22); nx, ny = x * .95, y * .72; u, v = (X - HC[0]) / HR[0], (Y - HC[1]) / HR[1]
    nose = np.exp(-(u / .13) ** 2 - ((v - .22) / .30) ** 2); nx = nx + 1.0 * u / .13 * .30 * nose; tip = np.exp(-(u / .16) ** 2 - ((v - .43) / .07) ** 2); ny = ny + .55 * tip * np.sign(v - .40) * np.clip(np.abs(v - .40) / .05, 0, 1)
    for sx in (-1, 1): e = np.exp(-((u - sx * .42) / .24) ** 2 - ((v - .06) / .13) ** 2); ny = ny + e * (v - .06) / .13 * -.28; c = np.exp(-((u - sx * .48) / .26) ** 2 - ((v - .42) / .22) ** 2); nx = nx + c * (u - sx * .48) / .26 * .22; ny = ny + c * (v - .42) / .22 * .18
    ch = np.exp(-(u / .22) ** 2 - ((v - .88) / .13) ** 2); ny = ny + ch * (v - .88) / .13 * .25; return nx, ny
done = set()
for p in J['parts']:
    src = p['src']; f = os.path.basename(src); 
    if f in done: continue
    done.add(f); id_ = f[:-4]; q = cv2.imread(f'{S}/{src}', -1); a = q[..., 3].astype(f4) / 255; c = q[..., :3].astype(f4); m = (a > .5).astype(np.uint8); h, w = a.shape; hair = 'hair' in id_ or id_ == 'bangs'
    if not id_.startswith(KEEP) and id_ != 'nose':
        k = (15 if id_ in ('body', 'veil_back', 'veil_top') or id_.startswith('arm') else 9) if min(h, w) > 250 else 5; d = cv2.dilate((c * m[..., None]), el(k)); e = cv2.erode(np.where(m[..., None] > 0, d, 255.), el(k)); e = np.maximum(cv2.GaussianBlur(e, (0, 0), 1.), c); diff = (e - c).max(-1); ln = np.clip((diff - 14) / 46, 0, 1); hs = cv2.cvtColor(np.uint8(np.clip(e, 0, 255)), cv2.COLOR_BGR2HSV); gold = ((hs[..., 0] > 12) & (hs[..., 0] < 34) & (hs[..., 1] > 118)).astype(f4); gold = cv2.GaussianBlur(gold, (0, 0), 2)
        s_ = (.30 if hair else .86) * (1 - .62 * gold); lab = e * np.array([.70, .72, .82], f4); tgt = e * (1 - .30 * ln[..., None]) * .55 + lab * .45                      # the line stays as a soft, warmer fold of its own colour
        c = c + (tgt - c) * (ln * s_)[..., None]
        if id_ in ('arm_L', 'arm_R_fore', 'arm_R_upper', 'arm_R_fore_front', 'body'):          # the hard kite-shaped elbow mark goes: light will shape the elbow
            b_ = p['bounds']; yy, xx = np.mgrid[0:h, 0:w]
            for ex in (J['landmarks']['elbowR'], [2048 - J['landmarks']['elbowR'][0], J['landmarks']['elbowR'][1]]):
                q_ = np.exp(-(((xx + b_[0] - ex[0]) / 62) ** 4 + ((yy + b_[1] - ex[1] + 45) / 100) ** 4)).astype(f4) * (cv2.erode(m, el(31)) > 0)
                if q_.max() > .3: big_ = cv2.GaussianBlur(cv2.erode(np.where(m[..., None] > 0, cv2.dilate(c * m[..., None], el(61)), 255.), el(61)).astype(f4), (0, 0), 9); q_ = cv2.GaussianBlur(q_, (0, 0), 5)[..., None]; c = c * (1 - q_) + big_ * .97 * q_
        c = cv2.bilateralFilter(c.astype(f4), 5, 16, 3) if not hair else c
    o = np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8); cv2.imwrite(f'{A}/{src}', o)
    # normals
    b = p.get('bounds', [0, 0, w, h]); Y, X = np.mgrid[0:h, 0:w].astype(f4); X = b[0] + X * b[2] / w if len(b) == 4 and b[2] <= 2048 else X; Y = b[1] + Y * b[3] / h
    if id_.startswith(FACE) or id_ == 'face_base': nx, ny = face_n(X, Y)
    else:
        lum = cv2.cvtColor(np.uint8(np.clip(c, 0, 255)), cv2.COLOR_BGR2GRAY).astype(f4) / 255; pm = cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_CONSTANT); 
        if id_ == 'body': pm[-1] = 1
        dt = cv2.distanceTransform(pm, cv2.DIST_L2, 5)[1:-1, 1:-1]; R = {'body': 210, 'veil_back': 90, 'veil_top': 45, 'rear_hair': 120}.get(id_, max(10, dt.max())); t = np.clip(dt / R, 0, 1); H = R * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * (.55 if id_.startswith('veil') else .85); H = cv2.GaussianBlur(H, (0, 0), max(2, R * .06))
        det = lum - cv2.GaussianBlur(lum, (0, 0), 7); big = cv2.GaussianBlur(lum, (0, 0), 3) - cv2.GaussianBlur(lum, (0, 0), 26); H = H + (det * (7 if hair else 9) + big * (26 if hair else 34)); H = cv2.GaussianBlur(H, (0, 0), 1.); nx = -cv2.Sobel(H, cv2.CV_32F, 1, 0, scale=1 / 8); ny = -cv2.Sobel(H, cv2.CV_32F, 0, 1, scale=1 / 8)
        if id_.startswith('arm'):                                               # an arm is a tapering cylinder: no bump where two pieces meet
            mm = m.astype(bool); xl = np.where(mm.any(1), mm.argmax(1), 0).astype(f4); xr = np.where(mm.any(1), w - 1 - mm[:, ::-1].argmax(1), w).astype(f4); xl, xr = (cv2.GaussianBlur(q_[:, None], (0, 0), 14)[:, 0] for q_ in (xl, xr)); u_ = ((np.arange(w)[None] - (xl + xr)[:, None] / 2) / np.maximum((xr - xl)[:, None] / 2, 1)).astype(f4); cyl = np.clip(u_, -.97, .97); dn = det * 9; dn = cv2.GaussianBlur(dn, (0, 0), 1.); nx = cyl / np.sqrt(1 - cyl ** 2) * .9 - cv2.Sobel(dn, cv2.CV_32F, 1, 0, scale=1 / 8); ny = -cv2.Sobel(dn, cv2.CV_32F, 0, 1, scale=1 / 8)
        if id_ == 'body':                                                       # the torso as a whole is a rounded column; neck behind the chin
            cx = 1024; bw = 330; nx = nx * .8 + np.clip((X - cx) / bw, -1.2, 1.2) * .45; ny = ny * .8 + .10
    ln_ = np.sqrt(nx * nx + ny * ny); k = np.minimum(1, 1.9 / np.maximum(ln_, 1e-6)); nx, ny = nx * k, ny * k; z = 1 / np.sqrt(1 + nx * nx + ny * ny); n = np.stack([z, -ny * z, nx * z], -1) * .5 + .5      # stored BGR = (z, up, right)
    cv2.imwrite(f'{N}/{src}', np.dstack([np.clip(n * 255, 0, 255), a * 255]).astype(np.uint8))
for D in (A, N): j = json.loads(json.dumps(J)); json.dump(j, open(D + '/rig.json', 'w'))
print('parts', len(done))
