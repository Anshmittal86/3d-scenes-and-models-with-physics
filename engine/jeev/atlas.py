"""Feather atlas: five feather shapes side by side (contour, covert, secondary, primary, tail), RGBA 1280x256.
RGB is a grey detail layer (rachis, barbs, soft edge) that multiplies the feather's own colour; alpha is the outline.
python atlas.py -> pankh_atlas.png"""
import numpy as np, cv2
H, Wd = 512, 256; out = np.zeros((H, Wd * 5, 4), np.float32)
v, u = np.mgrid[0:H, 0:Wd] / np.array([H - 1, Wd - 1])[:, None, None]; x = (u - .5) * 2          # x: -1..1 across, v: 0 base .. 1 tip
rng = np.random.default_rng(3)
def feather(width, tipround, asym=0., taper=0., notch=0.):
    half = width(v); edge = np.abs(x - asym * (x > 0) * 0) / np.maximum(half, 1e-3)
    tipcut = (v > 1 - tipround) & (((v - (1 - tipround)) / tipround) ** 2 + (x / np.maximum(half, 1e-3)) ** 2 > 1)
    a = np.clip((1 - edge) * 18, 0, 1) * (~tipcut) * (v > .02)
    rach = np.exp(-(x / .035) ** 2) * (v < .97)
    barbs = .95 + .05 * np.sin((v * 140 + np.abs(x) * 40) + rng.normal(0, .2, v.shape))
    g = barbs * (.92 + .25 * rach) * (.85 + .15 * (1 - edge))
    fluff = (v < .18) * .35; a = a * (1 - fluff * (1 - v / .18))
    return np.dstack([g, g, g, a])
def soft(width, tipround):
    half = width(v); e = np.abs(x) / np.maximum(half, 1e-3); tip = np.clip((v - (1 - tipround)) / tipround, 0, 1)
    a = np.clip((1 - np.sqrt(e * e + tip * tip)) * 3.5, 0, 1) * (v > .02)
    g = .97 + .03 * np.sin(v * 140 + np.abs(x) * 40); return np.dstack([g, g, g, a])
shapes = [
    soft(lambda v: .97 * np.sqrt(np.clip(v * 3, 0, 1)), .6),                 # contour: soft-edged, no visible shaft
    feather(lambda v: .9 * np.sqrt(np.clip(v * 5, 0, 1)), .45),             # covert
    feather(lambda v: .85 * np.sqrt(np.clip(v * 8, 0, 1)), .2),             # secondary: square-ish, round end
    feather(lambda v: (.75 - .25 * v) * np.sqrt(np.clip(v * 8, 0, 1)), .35),# primary: narrowing to a rounded point
    feather(lambda v: .88 * np.sqrt(np.clip(v * 10, 0, 1)), .18),           # tail
]
for i, s_ in enumerate(shapes): out[:, i * Wd:(i + 1) * Wd] = s_
cv2.imwrite('pankh_atlas.png', (np.clip(out[::-1], 0, 1) * 255).astype(np.uint8)[..., [2, 1, 0, 3]])
