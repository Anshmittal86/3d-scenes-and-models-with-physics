"""The rooftop reel: python banao.py draw K N (frames K, K+N, ...) | sound | join out.mp4.  One wide shot, 12 s."""
import sys, os, subprocess, numpy as np, cv2
from kaagaz import *
import film_kapde as m
SEC = 12.0; os.makedirs('fr', exist_ok=True)
def sim(): w = m.duniya(); w.run(SEC, log=False, sweeps=8); return w
c = sys.argv[1]
if c == 'draw':
    k, N = int(sys.argv[2]), int(sys.argv[3]); w = sim(); F = Film('set_chhat', w, half=3.4, centre=(0, 1.4, 1.0)); F.extra = m.rassi(F, w)
    for f in range(k, int(SEC * FPS), N): cv2.imwrite(f'fr/{f:04d}.jpg', F.frame(f), [1, 95])
    print('done', k, flush=True)
if c == 'sound':
    from scipy.signal import butter, sosfilt; import wave
    S = 44100; r = np.random.default_rng(5); w = sim(); N = int(SEC * S); t = np.arange(N) / S; ft = np.arange(len(w.H)) / FPS
    T = w.arr['ti'][::9]; V = np.diff(w.H, axis=0, prepend=w.H[:1]) * FPS; Vt = V[:, T]
    be = np.linalg.norm(Vt[:, :, 0] - Vt[:, :, 1], axis=-1) + np.linalg.norm(Vt[:, :, 1] - Vt[:, :, 2], axis=-1)
    x = w.H[:, T[:, 0], 0]; pn = np.clip(.5 + x / 5., .1, .9); st = np.zeros((2, N))
    for ch in range(2):
        e = (be ** 1.5 * (pn if ch else 1 - pn)).mean(1); e = np.interp(t, ft, e); e /= 1e-6 + np.percentile(e, 97)
        nz = r.normal(size=N); b = sosfilt(butter(2, [250, 3200], 'band', fs=S, output='sos'), nz); b /= b.std()      # cloth: softer, lower than paper
        cr = sosfilt(butter(2, 22, 'low', fs=S, output='sos'), r.normal(size=N)); cr = np.clip(cr / cr.std(), 0, 3) ** 2
        snap = (r.random(N) < .0005 * np.clip(e - .6, 0, 1.5)) * r.uniform(.3, 1, N)                                   # a heavy cloth slapping now and then
        snap = sosfilt(butter(2, [120, 1500], 'band', fs=S, output='sos'), np.convolve(snap, np.exp(-np.arange(1600) / 260.), 'same') * nz)
        st[ch] = .17 * b * np.clip(e, 0, 1.5) ** 1.1 * (.3 + cr * .45) + .9 * snap
    g = np.interp(t, np.arange(len(w.gt)) * w.gdt, w.gt); g = (g / g.max()) ** 1.4
    for ch in range(2):
        q = sosfilt(butter(2, [60, 480], 'band', fs=S, output='sos'), r.normal(size=N)); q /= q.std(); st[ch] += .06 * q * (.15 + g)
        bird = np.zeros(N)                                                                                                       # far sparrows, very quiet
        for t0 in (1.3, 1.45, 4.9, 8.2, 8.33, 10.6):
            i0 = int(t0 * S); n = int(.07 * S); tt = np.arange(n) / S; bird[i0:i0 + n] += np.sin(2 * np.pi * (4200 + 900 * np.sin(tt * 60)) * tt) * np.sin(np.pi * tt / tt[-1]) ** 2
        st[ch] += .025 * bird * (.7 if ch else 1.)
    fd = np.clip(np.minimum(t / .3, (SEC - t) / .5), 0, 1); a = st * fd; a = np.tanh(a / np.percentile(np.abs(a), 99.7) * .8) * .8
    wv = wave.open('awaaz.wav', 'wb'); wv.setparams((2, 2, S, 0, 'NONE', '')); wv.writeframes((a.T * 32767).astype('<i2').tobytes()); wv.close(); print('sound ok')
if c == 'join':
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'fr/%04d.jpg', '-i', 'awaaz.wav', '-vf', f'fade=t=in:d=0.5,fade=t=out:st={SEC-.7}:d=0.7,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sys.argv[2]]); print('film ok')
