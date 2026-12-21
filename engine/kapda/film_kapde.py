"""Washing on a rooftop: cloth from around the world on four lines, in a late-afternoon breeze. Each fabric moves by its own
numbers (weight, bending, stretch, open weave). Folded garments hang over the line in two layers kept apart; light ones are
pegged by their corners.     python film_kapde.py 0 60 120 -> /tmp/k<frame>.png
from film_kapde import duniya; w = duniya(); w.run(sec)  -> the simulated World for any set with lines at the same place."""
import sys, numpy as np, cv2
from kaagaz import *
from bunai import KAPDE
LINES = (0., .95, 1.9, 2.85); X1 = 2.35; ZL = 2.02
# what hangs where: (design, line, centre x, 'over' = folded over the line, or a list of peg positions along the top edge)
TANGA = [('tartan', 0, -1.45, 'over'), ('serape', 0, .05, 'over'), ('batik', 0, 1.5, 'over'),      # heavy ones near the camera
         ('dhoti', 1, -1.0, 'over'), ('kente', 1, 1.3, 'over'),
         ('saree', 2, -.85, 'over'), ('keffiyeh', 2, 1.45, (.04, .96)),
         ('dupatta', 3, -1.05, (.03, .5, .97)), ('kanga', 3, 1.25, (.04, .96))]              # light ones far, against the sky
GUST = [(0, .35), (1.2, .55), (2.4, 1.3), (3.4, .7), (4.6, .45), (5.6, 1.7), (6.8, .9), (8.0, .5), (9.2, 1.2), (10.5, .6), (12, .4)]   # m/s: light cloth needs very little

def duniya(cell=.034, only=None):
    w = World(GUST, (1., .45), seed=31, trav=.45, turb=.38, drag=.3, ground=0.)
    w.lines = []; w.pegs = []
    for li, y in enumerate(LINES):
        n = 70; xs = np.linspace(-X1, X1, n); zs = ZL - .06 * (1 - (xs / X1) ** 2); R = [w.node((x, y, z), .004) for x, z in zip(xs, zs)]
        for i in range(n - 1): w.tie(R[i], R[i + 1], float(np.hypot(xs[1] - xs[0], zs[i + 1] - zs[i])), 0, 1e-6)
        w.pin(R[0]); w.pin(R[-1]); w.lines.append((R, xs, zs, y))
    for name, li, xc, how in TANGA:
        if only and name not in only: continue
        K = KAPDE[name](); R, xs, zs, y = w.lines[li]; ph = K.phys; tex = ('k', (K.front, K.back), name)
        kw = dict(gsm=ph['gsm'], B=ph['B'], cs=ph['cs'], csh=ph['csh'], por=ph['por'], trans=ph['trans'], gloss=ph['gloss'], wr=ph['wr'], yield_=95., off=.0015, tag=name)
        nx = max(8, int(round(K.w / cell))); ny = max(8, int(round(K.h / cell))); ny += ny % 2
        x0 = xc - K.w / 2; zline = lambda x: np.interp(x, xs, zs)
        if how == 'over':                                                    # folded over the line: first half down the front, second half down the back
            d = .007
            def shape(U, V, X, x0=x0, K=K, y=y, d=d):
                x = x0 + U * K.w; z0 = zline(x) - .004; front = V <= .5; s_ = np.abs(V - .5) * K.h
                return np.stack([x, np.where(front, y - d, y + d) + .0 * U, z0 - s_], -1)
            I = w.grid(tex, (x0, y, ZL), (1, 0, 0), (0, 0, -1), K.w, K.h, nx, ny, shape=shape, **kw)
            mid = ny // 2
            for i in range(nx + 1):
                x = x0 + K.w * i / nx; j = int(np.argmin(np.abs(xs - x))); L = float(np.hypot(xs[j] - x, .004)); w.tie(int(I[mid, i]), R[j], L, 0, 1e-6)
            w.apart(I[:mid].ravel(), I[::-1][:mid].ravel(), .010)                # the two layers slide on each other, never through
        else:                                                                # pegged by the top edge
            I = w.grid(tex, (x0, y + .004, zline(xc) - .01), (1, 0, 0), (0, 0, -1), K.w, K.h, nx, ny, **kw)
            for u in how:
                i = int(round(u * nx)); x = x0 + u * K.w; j = int(np.argmin(np.abs(xs - x))); w.tie(int(I[0, i]), R[j], float(np.hypot(xs[j] - x, .012)), 0, 1e-7); w.pegs.append((int(I[0, i]), R[j], li))
    print('nodes', w.n)
    return w

def rassi(F, w):
    """Lines as blue nylon rope, pegs as plastic clips."""
    rope = F.solid((.03, .09, .30)); cols = [F.solid(c) for c in ((.55, .08, .06), (.05, .35, .10), (.65, .45, .02), (.06, .15, .55))]
    def e(f):
        X = w.H[min(f, len(w.H) - 1)].astype(float); o = []
        for R, *_ in w.lines: o.append(F.tube(X[R], .0035, rope, 6))
        for k, (i, j, li) in enumerate(w.pegs):
            p = X[j] + [0, 0, .018]; q = X[i] + [0, 0, -.045]
            o += [F.tube(np.linspace(p + [0, sg * .006, 0], q + [0, sg * .004, 0], 4), .0042, cols[k % 4], 5) for sg in (-1, 1)]
        return o
    return e

if __name__ == '__main__':
    sec = float(sys.argv[1]) if sys.argv[1].startswith('s') is False and '.' in sys.argv[1] else None
    w = duniya(); w.run(float(__import__("os").environ.get("SEC", 4.0)), sweeps=8); F = Film('set_chhat', w, half=3.4, centre=(0, 1.4, 1.0)); F.extra = rassi(F, w)
    for i in map(int, sys.argv[1:]): cv2.imwrite(f'/tmp/k{i}.png', F.frame(i))
