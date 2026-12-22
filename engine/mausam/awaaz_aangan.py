"""Sound of the courtyard: sparrows, a far temple bell and stove crackle by day; crickets, fire and each lamp catching by night; flute over all. -> awaaz_aangan.wav"""
import re, os
src = open(os.path.dirname(os.path.abspath(__file__)) + '/awaaz.py').read(); exec(src[:src.index("m = int(L * S)")].replace("T = 5 * L - 4 * X", "T = 4 * L - 3 * X"))
m = int(L * S); t = np.arange(m) / S; KR = ['aangan_subah', 'chulha_subah', 'aangan_raat', 'chulha_raat']
def crackle(rate, lo=900, hi=6000):
    o = np.zeros((2, m))
    for q in np.sort(r.uniform(0, L - .1, int(rate * L))): c = int(r.uniform(.002, .014) * S); y = r.normal(size=c) * np.exp(-np.arange(c) / (c * .25)) * np.clip(r.pareto(2.2), .1, 5); i = int(q * S); p = r.uniform(.2, .6); o[0, i:i + c] += y * (1 - p); o[1, i:i + c] += y * p
    o = np.stack([sosfilt(butter(2, [lo, hi], 'band', fs=S, output='sos'), v) for v in o]); return o / np.abs(o).max()
def ghanti(f0, d): u = np.arange(int(d * S)) / S; return sum(a * np.sin(2 * np.pi * f0 * k * u) * np.exp(-u / (d * dk)) for k, a, dk in ((1, 1, .28), (2.01, .6, .2), (2.76, .45, .15), (4.1, .25, .08), (5.4, .15, .05))) * np.clip(u / .004, 0, 1)
for k, nm in enumerate(KR):
    Q = MAUSAM[nm]; t0 = k * (L - X); g = (Q['hawa'] + sum(a * np.exp(-((t - .8 - c) / w) ** 2) for c, a, w in Q['jhonke'])) / 5.; a = band(120, 700, m); a /= a.std(); put(a * np.clip(g, 0, 2) ** 1.2, t0, -27); a = band(1500, 6500, m); a /= a.std(); put(a * np.clip(g, 0, 2) ** 1.5, t0, -34)
    near = nm.startswith('chulha'); put(crackle(26 if near else 14), t0, -9 if near else -18); a = band(60, 320, m); a /= a.std(); put(a * (1 + .3 * np.sin(t * 9 + np.sin(t * 5))), t0, -31 if near else -40)
    if nm.endswith('subah'):
        o = np.zeros((2, m))
        for q in np.sort(r.uniform(.3, 7.5, 15)): c = int(r.uniform(.05, .11) * S); u = np.arange(c) / c; f = r.uniform(3300, 4700) + r.uniform(-900, 900) * u + 260 * np.sin(u * 19); y = np.sin(2 * np.pi * np.cumsum(f) / S) * np.sin(np.pi * u) ** 1.5; i = int(q * S); p = r.random(); e = min(m, i + c) - i; o[0, i:i + e] += y[:e] * (1 - p); o[1, i:i + e] += y[:e] * p
        put(o, t0, -26)
        if k == 0:
            for q in (.9, 2.6, 4.3): y = ghanti(620, 2.6); put(np.stack([y * .8, y]) , t0 + q, -33, .001, .5)
    else:
        for f, p, rt in ((4300, .25, 2.6), (4750, .75, 3.1), (3900, .5, 1.9)): e = np.clip(np.sin(2 * np.pi * rt * t + p * 9), 0, 1) ** .6 * (np.sin(2 * np.pi * 38 * t) * .5 + .5); y = np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 38 * t)) * e; put(np.stack([y * (1 - p), y * p]), t0, -34)
        if nm == 'aangan_raat':                                              # each lamp catches with a small breath
            a_, b_ = Q['lau']['jalna']
            for i in range(24): c = int(.22 * S); u = np.arange(c) / c; y = sosfilt(butter(2, [250, 1800], 'band', fs=S, output='sos'), r.normal(size=c)) * np.sin(np.pi * u ** .5) ** 2; p = r.uniform(.2, .8); put(np.stack([y * (1 - p), y * p]), t0 + a_ + (b_ - a_) * i / 23, -20, .001, .01)
fl = load(B + 'flute.mp3'); f0 = int(1.2 * S); a = fl.copy()
while a.shape[1] < n - S: w = np.linspace(0, 1, 2 * S); a = np.concatenate([a[:, :-2 * S], a[:, -2 * S:] * np.sqrt(1 - w) + fl[:, f0:f0 + 2 * S] * np.sqrt(w), fl[:, f0 + 2 * S:]], 1)
put(a, .4, -23, 1.2, 2.4); out = np.tanh(out / np.sqrt((out ** 2).mean()) * db(-20)); w = wave.open('awaaz_aangan.wav', 'wb'); w.setparams((2, 2, S, 0, 'NONE', '')); w.writeframes((np.clip(out, -1, 1).T * 32767).astype('<i2').tobytes()); w.close(); print('sound', round(T, 1), 'peak', round(float(np.abs(out).max()), 2))
