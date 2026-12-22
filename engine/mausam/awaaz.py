"""Sound of the five weathers: wind and leaf noise follow the same gusts as the picture; rain, thunder, birds, paper; flute on top. -> awaaz.wav"""
import numpy as np, subprocess, wave, sys
from scipy.signal import butter, sosfilt
from mausam import MAUSAM, KRAM
S = 44100; X = .6; L = 8.; T = 5 * L - 4 * X; n = int(T * S); out = np.zeros((2, n)); r = np.random.default_rng(5); R = B = 'aawaz/'      # rain.mp3, rain-heavy.mp3, thunder.mp3, thunder-crack.mp3, flute.mp3 (your own recordings)
def load(f): a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(S), '-']), np.float32).reshape(-1, 2).T.astype(float); return a / (np.sqrt((a ** 2).mean()) + 1e-9)
def loop(a, m):
    f = int(.4 * S); a = a[:, :]; o = a.copy(); w = np.linspace(0, 1, f)
    while o.shape[1] < m: o = np.concatenate([o[:, :-f], o[:, -f:] * np.sqrt(1 - w) + a[:, :f] * np.sqrt(w), a[:, f:]], 1)
    return o[:, :m]
def db(v): return 10 ** (v / 20)
def put(a, t0, g, fi=.6, fo=.6):
    i = int(t0 * S); a = a[:, :max(0, n - i)].copy(); m = a.shape[1]; u = np.arange(m) / S; a *= np.clip(u / max(fi, 1e-3), 0, 1) * np.clip((m / S - u) / max(fo, 1e-3), 0, 1); out[:, i:i + m] += a * db(g)
def band(lo, hi, m): return np.stack([sosfilt(butter(2, [lo, hi], 'band', fs=S, output='sos'), r.normal(size=m)) for _ in range(2)])
m = int(L * S); t = np.arange(m) / S
for k, nm in enumerate(KRAM):
    Q = MAUSAM[nm]; t0 = k * (L - X); g = Q['hawa'] + sum(a * np.exp(-((t - .8 - c) / w) ** 2) for c, a, w in Q['jhonke']); g = g / 5.; lf = np.abs(sosfilt(butter(2, 12, 'low', fs=S, output='sos'), r.normal(size=m))); lf /= lf.mean()
    a = band(90, 620, m); a /= a.std(); put(a * np.clip(g, 0, 2) ** 1.2, t0, -27 if nm != 'aandhi' else -22)
    a = band(1500, 7000, m); a /= a.std(); put(a * np.clip(g, 0, 2) ** 1.5 * (.4 + .6 * lf), t0, {'aandhi': -31, 'barf': -40}.get(nm, -31))
    if nm in ('dhoop', 'kohra'):                                                    # birds: sparrows in the sun, one slow bird in the fog
        o = np.zeros((2, m))
        for q in (np.sort(r.uniform(.4, 7.4, 13)) if nm == 'dhoop' else (1.6, 2.1, 5.2, 5.75)):
            d = r.uniform(.05, .11) if nm == 'dhoop' else .30; c = int(d * S); u = np.arange(c) / c; f = (r.uniform(3400, 4700) + r.uniform(-900, 900) * u + 260 * np.sin(u * 19)) if nm == 'dhoop' else 1500 - 260 * u; y = np.sin(2 * np.pi * np.cumsum(f) / S) * np.sin(np.pi * u) ** 1.5; i = int(q * S); p = r.random(); e = min(m, i + c) - i; o[0, i:i + e] += y[:e] * (1 - p); o[1, i:i + e] += y[:e] * p
        for dl, gg in ((.11, .35), (.23, .18)): c = int(dl * S); o[:, c:] += o[::-1, :-c] * gg
        put(o, t0, -27 if nm == 'dhoop' else -31)
    if nm == 'baarish':
        put(loop(load(R + 'rain.mp3'), m), t0, -21); put(loop(load(R + 'rain-heavy.mp3'), m), t0, -27); put(load(R + 'thunder-crack.mp3'), t0 + 5.15, -19, .02, 1.2); put(load(R + 'thunder.mp3')[:, :int(3.6 * S)], t0 + 5.5, -23, .3, 1.8)
    if nm in ('dhoop', 'aandhi', 'barf'):                                           # paper and cloth flapping
        a = band(700, 4200, m); a /= a.std(); fl = np.clip(np.sin(2 * np.pi * np.cumsum(5 + 5 * np.clip(g, 0, 1.6)) / S + 2 * np.sin(t * 3)), 0, 1) ** 3; put(a * fl * np.clip(g - .12, 0, 1.5) ** 1.2 * lf ** .5, t0, -27 if nm == 'aandhi' else -31)
fl = load(B + 'flute.mp3'); f0 = int(1.2 * S); a = fl.copy()
while a.shape[1] < n - S: w = np.linspace(0, 1, 2 * S); a = np.concatenate([a[:, :-2 * S], a[:, -2 * S:] * np.sqrt(1 - w) + fl[:, f0:f0 + 2 * S] * np.sqrt(w), fl[:, f0 + 2 * S:]], 1)
u = np.arange(a.shape[1]) / S; duck = 1 - .45 * ((u > L - X) & (u < 3 * (L - X))); duck = np.convolve(duck, np.ones(S // 2) / (S // 2), 'same') if 0 else duck; put(a * np.interp(u, [0, 7, 8, 21.5, 23, 99], [1, 1, .6, .6, 1, 1]), .4, -23, 1.2, 2.4)
pk = np.abs(out).max(); out = np.tanh(out / np.sqrt((out ** 2).mean()) * db(-19)); w = wave.open('awaaz.wav', 'wb'); w.setparams((2, 2, S, 0, 'NONE', '')); w.writeframes((np.clip(out, -1, 1).T * 32767).astype('<i2').tobytes()); w.close(); print('sound', round(T, 1), 'peak', round(float(np.abs(out).max()), 2))
