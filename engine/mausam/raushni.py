"""Light for Radha: the drawing (colour) + the drawing's shape (normals) + the scene's own sky and sun = a painted figure that belongs in the picture."""
import numpy as np, cv2
f4 = np.float32; lin = (np.where((x := np.arange(256) / 255.) < .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)).astype(f4)
def amb(pr, nx, ny): h = pr.shape[0]; l = np.maximum(np.hypot(nx, ny) / .95, 1); return cv2.remap(pr, ((nx / l * .5 + .5) * (h - 1)).astype(f4), ((.5 - ny / l * .5) * (h - 1)).astype(f4), cv2.INTER_LINEAR)
def shade(c, n, pr, L, LC, R, dapple=1., flash=0.):
    """c: BGRA colour, n: BGRA normals (z, up, right). pr: white ball under this sky. L: sun in camera space (right, up, back). Returns linear RGB (straight) and alpha."""
    a = c[..., 3].astype(f4) / 255; C = c[..., 2::-1]; A = lin[C]; N = n[..., :3].astype(f4) / 127.5 - 1; nz, ny, nx = N[..., 0], N[..., 1], N[..., 2]; l = 1 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-6); nx, ny, nz = nx * l, ny * l, nz * l
    hs = cv2.cvtColor(C, cv2.COLOR_RGB2HSV); h, s, v = hs[..., 0].astype(int), hs[..., 1].astype(f4) / 255, hs[..., 2].astype(f4) / 255
    gold = ((h > 11) & (h < 32)) * np.clip((s - .47) / .12, 0, 1) * np.clip((v - .35) / .2, 0, 1); hair = np.clip((.30 - v) / .10, 0, 1) * (s < .55); cloth = ((h > 160) | (h < 4)) * np.clip((s - .30) / .15, 0, 1) * np.clip((v - .25) / .15, 0, 1); skin = np.clip(1 - gold - hair - cloth, 0, 1) * ((h < 22) & (s > .2)); gold, hair, cloth, skin = (cv2.GaussianBlur(q.astype(f4), (0, 0), 1.2) for q in (gold, hair, cloth, skin))
    A = A ** 1.22; E = amb(pr, nx, ny); m = float(pr[pr.shape[0] // 2 - 20:pr.shape[0] // 2 + 20, pr.shape[0] // 2 - 20:pr.shape[0] // 2 + 20].mean()); E = E * .66 + m * .10
    k = np.array(R['key'], f4); k /= np.linalg.norm(k); kd = nx * k[0] + ny * k[1] + nz * k[2]; kw = np.clip((kd + .25) / 1.25, 0, 1) ** 1.25; kc = np.array(R['kc'], f4) * m * R.get('kg', .56)                       # a soft key, as if light bounced off the open sky on one side
    D = E + kw[..., None] * kc; sss = np.clip(1 - np.abs(kd - .12) / .38, 0, 1) * skin; D = D * (1 + sss[..., None] * np.array([.16, .015, -.05], f4))                       # skin: light creeps past the edge of the shadow, warm
    ld = nx * L[0] + ny * L[1] + nz * L[2]; D = D + (np.clip(ld, 0, 1) * dapple)[..., None] * LC; back = max(0., -L[2]); thru = cloth * back * (.30 + .35 * (1 - nz)); D = D + thru[..., None] * LC * np.array([1., .55, .62], f4) * .55
    o = A * D * 1.02; hv = np.array([k[0], k[1], k[2] + 1]); hv /= np.linalg.norm(hv); nh = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1); hs_ = np.array([L[0], L[1], L[2] + 1]); hs_ /= np.linalg.norm(hs_) + 1e-6; ns = np.clip(nx * hs_[0] + ny * hs_[1] + nz * hs_[2], 0, 1)
    sp = nh ** 40 * 2.2 + nh ** 9 * .35; o = o + (gold * sp)[..., None] * np.clip(A * 2.2, 0, 1) * kc * 1.5 + (gold * ns ** 24 * dapple)[..., None] * LC * np.array([1., .8, .45], f4) * .5; o = o + (hair * (nh ** 18 * .10 + ns ** 12 * .05))[..., None] * (kc * np.array([1., .92, .85], f4) + LC * .3); o = o + (skin * nh ** 22 * .055)[..., None] * kc + (cloth * nh ** 6 * .05)[..., None] * kc * np.array([1., .7, .8], f4)
    fr = np.clip(1 - nz, 0, 1) ** 2.2; side = np.clip(nx * np.sign(L[0] or 1) * .75 + ny * .45 + .30, 0, 1); rm = fr * side * R['rim']; o = o + rm[..., None] * LC * (.55 + 1.2 * A) * .55 * back + rm[..., None] * m * (.10 + .5 * A) * .5
    if flash: fd = np.clip(nx * -.55 + ny * .42 + nz * .10 + .12, 0, 1); o = o + (A * .9 + .06) * fd[..., None] * np.array([.72, .82, 1.], f4) * flash
    return (o * R.get('tej', 1.)).astype(f4), a
