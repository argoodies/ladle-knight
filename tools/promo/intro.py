"""Cold open for the 16:9 promo (MELO 2026-12-23): a few seconds of the chef in the thicket with his ladle, before the pillar of fire,
no music, only the fire burning and the pillar's roar; sound and picture fade to black, then the promo as it was (its own fade-in and score).
  1. node rec60i.cjs jungle 10 190 hans        -> /dev/shm/ladle/w/i_jungle_hans (60 fps, 2048x1152)
  2. python3 intro.py <promo.mp4> <out.mp4> [lang]
"""
import sys, glob, subprocess, wave
import numpy as np
from PIL import Image
sys.path.insert(0, '/dev/shm/ladle/w'); from ell import make, W, H
PROMO, OUT = sys.argv[1], sys.argv[2]; LG = sys.argv[3] if len(sys.argv) > 3 else 'hans'
FPS = 60; N = 150                     # 2.5 s (MELO 2026-12-23: was 5.5 s, too long)
FIN, FOUT0, FOUT1 = 24, 96, 141       # fade in 0.4 s; fade out 1.6 s -> 2.35 s; black to 2.5 s
fr = sorted(glob.glob(f'/dev/shm/ladle/w/i_jungle_{LG}/*.jpg'))[:N]; assert len(fr) == N, len(fr)
MASK = make(1500, 1300, .55)[..., None]; BG = np.array((7, 6, 11), np.float32)
def ss(a): a = min(max(a, 0), 1); return a * a * (3 - 2 * a)
def frame(i):
    im = Image.open(fr[i]).convert('RGB'); w0, h0 = im.size
    z = 1 + 0.03 * ss(i / (N - 1))                                 # a slow push in
    w, h = w0 / z, h0 / z; cx, cy = min(w0 * 0.575, w0 - w / 2), h0 * 0.5      # towards the middle of chef and fire, as far as the frame allows
    im = np.asarray(im.resize((W, H), Image.LANCZOS, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)), np.float32)
    sh = int((w0 * 0.575 - cx) / w * W)          # chef and fire together in the vignette's light: the picture moved left, the bare right edge falls outside the mask
    a = np.empty_like(im); a[:] = BG; a[:, :W - sh] = im[:, sh:]
    a = a * MASK + BG * (1 - MASK)
    k = ss((i + 1) / FIN) * (1 - ss((i - FOUT0) / (FOUT1 - FOUT0)))
    return (a * k + BG * (1 - k)).astype(np.uint8)
# ---- sound: the fire, nothing else
SR = 48000; T = N / FPS; L = int(T * SR); rng = np.random.default_rng(11); f = np.fft.rfftfreq(L, 1 / SR); f[0] = 1
def shaped(resp, seed):
    x = np.fft.rfft(np.random.default_rng(seed).standard_normal(L)) * resp; y = np.fft.irfft(x, L); return y / np.abs(y).max()
def slow(rate, seed):                 # a smooth random wobble, about `rate` Hz
    n = int(T * rate) + 4; p = np.random.default_rng(seed).standard_normal(n); t = np.arange(L) / SR * rate
    return np.interp(t, np.arange(n), p)
lp = lambda fc, o=2: 1 / np.sqrt(1 + (f / fc) ** (2 * o)); hp = lambda fc, o=2: 1 / np.sqrt(1 + (fc / f) ** (2 * o))
out = np.zeros((2, L))
for ch in range(2):
    roar = shaped(lp(520) / np.sqrt(f / 40), 1 + ch) * (1 + 0.28 * slow(4, 20 + ch))                      # the fire's soft roar, flickering
    rumble = shaped(lp(110, 3) / np.sqrt(f / 30), 3 + ch) * (0.8 + 0.2 * slow(.6, 30))                      # the pillar's weight, low
    whoosh = shaped(hp(240) * lp(900) / np.sqrt(f / 200), 5 + ch) * (0.55 + 0.45 * np.clip(slow(.5, 40) * .7 + .4, 0, 1))  # the pillar breathing up
    cr = np.zeros(L)
    for k in range(int(T * 22)):      # the crackle: ticks, now and then the pop of a knot
        i0 = rng.integers(0, L - 2000); big = rng.random() < .12; a = (.7 + .3 * rng.random()) if big else (.15 + .4 * rng.random())
        n = int(SR * ((.006 + .008 * rng.random()) if big else (.001 + .003 * rng.random()))); e = np.exp(-np.arange(n) / (n * .3))
        cr[i0:i0 + n] += rng.uniform(-1, 1, n) * a * e
    cr = np.fft.irfft(np.fft.rfft(cr) * hp(900), L)
    pan = (.9, 1.1)[ch]               # the pillar a little right of centre
    out[ch] = 0.9 * roar + 0.75 * rumble * pan + 0.5 * whoosh * pan + 0.55 * cr / max(np.abs(cr).max(), 1e-9)
t = np.arange(L) / SR
env = np.array([ss(x / 0.4) for x in t[::480]]); env = np.interp(t, t[::480], env)           # up over 0.4 s
fo = np.array([1 - ss((x - FOUT0 / FPS) / ((FOUT1 - FOUT0) / FPS + .1)) for x in t[::480]]); env *= np.interp(t, t[::480], fo)
out *= env; out /= np.abs(out).max() * 1.12
with wave.open('/dev/shm/ladle/w/intro_raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out.T * 32767).astype(np.int16).tobytes())
# loudness: under the score (promo -19.7 LUFS integrated); measured on the steady part, then one gain for the whole
st = subprocess.run(['ffmpeg', '-hide_banner', '-ss', '0.4', '-t', '1.2', '-i', '/dev/shm/ladle/w/intro_raw.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(st.rsplit('I:', 1)[1].split('LUFS')[0]); gain = -21.0 - I; print('fire LUFS', I, 'gain', round(gain, 1))
ff = subprocess.Popen(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/dev/shm/ladle/w/intro_raw.wav',
                       '-af', f'volume={gain:.2f}dB,alimiter=limit=0.89', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '/dev/shm/ladle/w/intro.mp4'], stdin=subprocess.PIPE)
for i in range(N): ff.stdin.write(frame(i).tobytes())
ff.stdin.close(); ff.wait()
# the cold open, then the promo untouched (re-encoded once so both halves join cleanly)
subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', '/dev/shm/ladle/w/intro.mp4', '-i', PROMO, '-filter_complex', '[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]',
                '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '60', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', OUT], check=True)
print('ok', OUT)
