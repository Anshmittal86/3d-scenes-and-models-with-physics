"""Mix a film's sound from a cue sheet and, if a silent video is given, put it under the picture.
   python3 mix.py cues.json out.wav [silent.mp4 final.mp4]
cues.json (times in seconds, gain in dB, files relative to the cue sheet):
  {"dur": 24, "master": -16,
   "vo":    [["vo1.mp3", 1.0]],                                    voice: levelled, always on top
   "beds":  [["rain.mp3", 0, 24, -30, 1, 2]],                      file, from, to, LUFS, fade in, fade out: loops, stays under the voice
   "music": [["music.mp3", 0, 24, -24, 1.5, 2, 0]],                the same, plus where in the file to start; ducks 7 dB under the voice
   "sfx":   [["bell.mp3", 4.2, -8, 3]]}                            file, at, peak dB, seconds to use
A file that is not there yet is left out and named, so the mix can be made before every sound has arrived.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter, sosfilt

SR = 48000
cue_file = Path(sys.argv[1]); C = json.loads(cue_file.read_text(encoding='utf8')); N = int(C['dur'] * SR); HERE = cue_file.parent
db = lambda d: 10 ** (d / 20)
missing = []

def load(name, start=0.0):
    p = HERE / name
    if not p.exists(): missing.append(name); return None
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(p), '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float64) / 32768

def fades(x, a, b):
    x = x.copy(); na, nb = min(int(a * SR), len(x)), min(int(b * SR), len(x))
    if na: x[:na] *= (np.linspace(0, 1, na) ** 1.5)[:, None]
    if nb: x[-nb:] *= (np.linspace(1, 0, nb) ** 1.5)[:, None]
    return x

def lufs(x):                                             # integrated loudness, BS.1770 at 48 kHz
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    y = lfilter([1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621], y, axis=0)
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    z = np.array([np.mean(y[i:i + blk] ** 2, axis=0).sum() for i in range(0, max(1, len(y) - blk), hop)]); L = lambda v: -0.691 + 10 * np.log10(v + 1e-12)
    z = z[L(z) > -70]
    if not len(z): return -70.0
    z = z[L(z) > L(z.mean()) - 10]; return L(z.mean())

def loop(x, n, cross=0.4):                               # long enough by overlapping its own ends (equal power, no bump)
    k = min(int(cross * SR), len(x) // 4); out = x
    if len(x) >= n: return x[:n]
    up, dn = np.sin(np.linspace(0, np.pi / 2, k))[:, None], np.cos(np.linspace(0, np.pi / 2, k))[:, None]
    while len(out) < n: out = np.concatenate([out[:-k], out[-k:] * dn + x[:k] * up, x[k:]])
    return out[:n]

def place(buf, x, at):
    i = int(at * SR)
    if i < 0: x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n]

vo, bed, music, sfx = (np.zeros((N, 2)) for _ in range(4))
for name, at in C.get('vo', []):
    x = load(name)
    if x is None: continue
    x = sosfilt(butter(2, 80, 'high', fs=SR, output='sos'), x, axis=0)
    x = x + 0.25 * sosfilt(butter(2, [2500, 6000], 'band', fs=SR, output='sos'), x, axis=0)
    place(vo, fades(x * db(-16.5 - lufs(x)), 0.005, 0.08), at)
for buf, rows in ((bed, C.get('beds', [])), (music, C.get('music', []))):
    for name, a, b, level, fi, fo, *src in rows:
        x = load(name, src[0] if src else 0)
        if x is None: continue
        x = loop(x, int((b - a) * SR)); place(buf, fades(x * db(level - lufs(x)), fi, fo), a)
for name, at, peak, *rest in C.get('sfx', []):
    x = load(name)
    if x is None: continue
    x = x[:int(rest[0] * SR)] if rest else x
    place(sfx, fades(x / (np.abs(x).max() + 1e-9) * db(peak), 0.01, min(0.6, len(x) / SR / 3)), at)

def smooth(x, sec):
    k = max(1, int(sec * SR)); c = np.concatenate([[0.0], np.cumsum(x)]); i = np.arange(len(x)); lo, hi = np.clip(i - k // 2, 0, len(x)), np.clip(i + k // 2 + 1, 0, len(x))
    return (c[hi] - c[lo]) / (hi - lo)
gate = smooth(np.clip(smooth(np.abs(vo).max(axis=1), 0.1) / 0.02, 0, 1), 0.5)
music *= (1 - gate * (1 - db(-7)))[:, None]; bed *= (1 - gate * (1 - db(-3)))[:, None]
mix = vo + bed + music + sfx
mix *= db(C.get('master', -16) - lufs(mix)); pk = np.abs(mix).max()
if pk > db(-1.5): mix = np.where(np.abs(mix) > 0.6, np.sign(mix) * (0.6 + (db(-1.5) - 0.6) * np.tanh((np.abs(mix) - 0.6) / (db(-1.5) - 0.6))), mix)
wavfile.write(sys.argv[2], SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
print(f'{sys.argv[2]}: {N / SR:.2f} s, {lufs(mix):.1f} LUFS, peak {20 * np.log10(np.abs(mix).max() + 1e-9):.1f} dB' + (f'  NOT THERE YET: {", ".join(dict.fromkeys(missing))}' if missing else ''))
if len(sys.argv) > 4:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[3], '-i', sys.argv[2], '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(C['dur']), '-movflags', '+faststart', sys.argv[4]], check=True)
    print('wrote', sys.argv[4])
