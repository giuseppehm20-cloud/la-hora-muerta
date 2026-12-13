import numpy as np, json
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
import os, sys
WD = os.path.abspath(sys.argv[1])
LINES = json.load(open(WD + "/lines.json")); VM = json.load(open(WD + "/vmeta.json"))
PRE = 0.15
PADS = json.load(open(WD + "/meta.json"))["pads"]
DURS = [round((PRE + VM[i]["pdur"] + PADS[i]) * 30) / 30 for i in range(len(LINES))]
ST = list(np.cumsum([0] + DURS[:-1])); DUR = sum(DURS)
SR = 44100; N = int(SR * DUR) + 1; t = np.arange(N) / SR
rng = np.random.default_rng(3)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def env(pts): xs, ys = zip(*pts); return np.interp(t, xs, ys)
def place(buf, snd, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(snd))
    if j > i: buf[i:j] += snd[:j - i] * g
def tt_(d): return np.arange(int(SR * d)) / SR
amb = np.zeros(N)
# cave drone (low hum + filtered rumble)
dr = lp(np.sin(2 * np.pi * 41 * t) + .5 * np.sin(2 * np.pi * 41.6 * t) + .3 * np.sin(2 * np.pi * 61.7 * t), 250); dr /= np.abs(dr).max()
rb = lp(rng.normal(0, 1, N), 180); rb /= np.abs(rb).max()
cave = dr * .7 + rb * .5
amb += cave * env([(0, .16), (ST[1], .05), (ST[2], .16), (ST[6], .05), (ST[7], .18), (ST[10], .28), (ST[11], .02), (ST[12], .04), (ST[14], .14), (DUR, .06)])
# outside wind at title / mock / found / prints
w = bp(lp(rng.normal(0, 1, N), 700), 120, 1000); w *= .5 + .5 * np.sin(2 * np.pi * t / 5.3) ** 2; w /= np.abs(w).max()
amb += w * env([(0, 0), (ST[1] - .1, 0), (ST[1], .14), (ST[2], .0), (ST[6] - .1, 0), (ST[6], .1), (ST[7], 0), (ST[12] - .1, 0), (ST[12], .14), (ST[14], .1), (ST[14] + .3, 0), (DUR, 0)])
# water drips
def drip():
    s = tt_(.25); f = 1400 + rng.uniform(-300, 400)
    return np.sin(2 * np.pi * f * s * (1 + s * 2)) * np.exp(-s * 30)
for x in np.arange(.8, DUR, 1.7) + rng.uniform(0, 1, len(np.arange(.8, DUR, 1.7))):
    if ST[10] < x < ST[12]: continue
    place(amb, drip(), x, .08)
# footsteps behind (hook)
for k, x in enumerate(np.arange(1.0, ST[1] - .2, .55)):
    n_ = int(SR * .09); place(amb, lp(rng.normal(0, 1, n_), 700) * np.exp(-tt_(.09) * 40), x, .25 + .1 * k)
def boom(d=3.0, f=38):
    s = tt_(d); return np.sin(2 * np.pi * f * s * (1 - .15 * s)) * np.exp(-s * 1.6) + lp(rng.normal(0, 1, len(s)), 2500) * np.exp(-s * 9) * .5
place(amb, boom(3), ST[1] + .3, .6)
# eyes reveal: low swell
s = tt_(2.5); place(amb, lp(rng.normal(0, 1, len(s)), 400) * (s / 2.5) ** 2, ST[3] - 1.2, .4)
# candle crackle offering
for c in rng.uniform(ST[4], ST[5] + 1.2, 50):
    n_ = int(SR * .012); place(amb, bp(rng.normal(0, 1, n_), 1500, 6000) * np.exp(-np.arange(n_) / 120), c, rng.uniform(.04, .14))
for c in rng.uniform(ST[14], DUR - 1, 60):
    n_ = int(SR * .012); place(amb, bp(rng.normal(0, 1, n_), 1500, 6000) * np.exp(-np.arange(n_) / 120), c, rng.uniform(.03, .1))
# snuff at forget (t=1.1 in shot)
s = tt_(.4); place(amb, bp(rng.normal(0, 1, len(s)), 400, 3000) * np.exp(-s * 12), ST[5] + 1.05, .35)
# mocking: distant echoing laughs (low murmur)
s = tt_(1.6); lm = bp(rng.normal(0, 1, len(s)), 200, 900) * (np.abs(np.sin(2 * np.pi * 4.5 * s)) ** 3) * np.exp(-s * 1.2)
place(amb, lm, ST[6] + .3, .25)
# descend footsteps
x = ST[7] + .1
while x < ST[8]:
    n_ = int(SR * .08); place(amb, lp(rng.normal(0, 1, n_), 800) * np.exp(-tt_(.08) * 45), x, .3); x += .45
# lamp flicker buzz
bz = (np.sin(2 * np.pi * 120 * t) > 0).astype(float) - .5; bz = bp(bz, 100, 3000)
amb += bz * env([(0, 0), (ST[8], 0), (ST[8] + .05, .05), (ST[9] - .3, .05), (ST[9], 0), (DUR, 0)]) * (np.sin(t * 9) > -.3)
# hammering approaching (2.2 Hz like the visuals)
def clink(g=1.0):
    s = tt_(.35); return (np.sin(2 * np.pi * 2300 * s) * .5 + np.sin(2 * np.pi * 3170 * s) * .3) * np.exp(-s * 18) + lp(rng.normal(0, 1, len(s)), 1200) * np.exp(-s * 40)
x = ST[9]; k = 0
while x < ST[10]:
    place(amb, clink(), x, .08 + .25 * (x - ST[9]) / (ST[10] - ST[9])); x += 1 / 2.2
for o in (.27, 1.27, 2.19):
    place(amb, clink(), ST[10] + o, .55); place(amb, boom(1.2, 50), ST[10] + o, .35)
# silence: heartbeat only
def thump(f=50):
    s = tt_(.18); return np.sin(2 * np.pi * f * s) * np.exp(-s * 25)
x = ST[11] + .3
while x < ST[12] - .2:
    place(amb, thump(), x, .5); place(amb, thump(45), x + .22, .35); x += .8
# cta: soft clink far away
place(amb, clink(), ST[15] + 1.2, .12); place(amb, clink(), ST[15] + 1.65, .1)
amb = lp(amb, 9000)
voice = np.zeros(N)
for i in range(len(LINES)):
    sr, v = wavfile.read(WD + f"/pv{i:02d}.wav"); v = v.astype(np.float32) / 32768
    if v.ndim > 1: v = v.mean(1)
    place(voice, v, ST[i] + PRE)
venv = lp(np.abs(voice), 4); venv = np.clip(venv / (venv.max() + 1e-9) * 6, 0, 1)
mix = amb * (1 - .35 * venv) + voice * .95
mix /= np.abs(mix).max() / .9
fl = int(SR * 1.2); mix[-fl:] *= np.linspace(1, 0, fl)
wavfile.write(WD + "/mix.wav", SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16)); print("ok", DUR)
