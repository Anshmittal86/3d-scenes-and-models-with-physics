"""Sound from the simulation: each ghungroo rings when its loose shot is thrown against the shell (big jerk of the bell), pearls
tick against the jhumka rim, the clapper chimes the gold bell, and the two taps knock on the wood. python awaaz.py -> awaaz.wav"""
import pickle, wave, numpy as np
from scipy.signal import butter, sosfilt
from film_gehne import FPS, SEC, WARM
S = 44100; r = np.random.default_rng(7); d = pickle.load(open('jhoola.pkl', 'rb')); X = d['X']; names = d['names']; N = int(SEC * S); out = np.zeros((2, N))
def bellnote(f0, dur, amp, ratios=(1, 1.59, 2.14, 2.65, 3.24), decay=(1, .7, .5, .4, .3)):
    n = int(dur * S); t = np.arange(n) / S; y = sum(np.sin(2 * np.pi * f0 * q * t + r.random() * 6) * np.exp(-t / (dur * dk / 3)) / (1 + i) for i, (q, dk) in enumerate(zip(ratios, decay)))
    return amp * y * np.minimum(1, t / .0008)
def add(y, t0, pan):
    i = int(t0 * S); j = min(N, i + len(y))
    if i < N: out[0, i:j] += y[:j - i] * (1 - pan); out[1, i:j] += y[:j - i] * pan
acc = lambda p: np.linalg.norm(np.diff(X[:, p], 2, axis=0), axis=1) * FPS * FPS
# which particle is each part's end: recompute from the rig in the same order
from film_gehne import rig
J, D = rig(); ends = [p['b'] for p in J.parts]; xs = X[:, :, 0]
for k, nm in enumerate(names):
    b = ends[k]; a = acc(b); pan = float(np.clip(.5 + X[0, b, 0] / .25, .1, .9))
    if nm == 'ghungroo':
        f0 = r.uniform(3100, 4300)
        for f in range(len(a)):
            p = np.clip((a[f] - 1.2) / 6, 0, 1.2)
            for _ in range(r.poisson(p * 1.6)): add(bellnote(f0 * r.uniform(.99, 1.01), r.uniform(.12, .3), .05 * min(1, .2 + a[f] / 10)), (f + 1 + r.random()) / FPS, pan)
    if nm == 'moti':
        for f in range(len(a)):
            p = np.clip((a[f] - 2.5) / 10, 0, 1)
            for _ in range(r.poisson(p * .7)):
                n = int(.004 * S); y = r.normal(size=n) * np.exp(-np.arange(n) / (.0007 * S)); y = sosfilt(butter(2, [2500, 9000], 'band', fs=S, output='sos'), y) * .03; add(y, (f + 1 + r.random()) / FPS, pan)
for k, nm in enumerate(names):                                                                                                  # clapper pearl inside each bell: a soft gold ting
    if nm == 'moti' and isinstance(J.parts[k]['a'], tuple) and np.linalg.norm(J.parts[k]['a'][1][:2]) < 1e-4:
        a = acc(ends[k]); pan = float(np.clip(.5 + X[0, ends[k], 0] / .25, .1, .9))
        for f in range(len(a)):
            if a[f] > 6 and r.random() < .35: add(bellnote(r.uniform(5200, 5600), .35, .02, (1, 2.76, 5.4), (1, .5, .3)), (f + 1 + r.random()) / FPS, pan)
for t0 in (2.5 - WARM, 5.1 - WARM):                                                                                              # knuckle on rosewood
    n = int(.25 * S); t = np.arange(n) / S; y = (np.sin(2 * np.pi * 190 * t) * np.exp(-t / .03) + .5 * np.sin(2 * np.pi * 455 * t) * np.exp(-t / .018) + .3 * r.normal(size=n) * np.exp(-t / .003)) * .5; add(y, t0, .5)
room = sosfilt(butter(2, [80, 1200], 'band', fs=S, output='sos'), r.normal(size=(2, N))) * .004; out += room
fd = np.clip(np.minimum(np.arange(N) / S / .3, (SEC - np.arange(N) / S) / .6), 0, 1); out *= fd; out = np.tanh(out / max(1e-6, np.percentile(np.abs(out), 99.95)) * .7) * .85
w = wave.open('awaaz.wav', 'wb'); w.setparams((2, 2, S, 0, 'NONE', '')); w.writeframes((out.T * 32767).astype('<i2').tobytes()); w.close(); print('ok', np.abs(out).max())
