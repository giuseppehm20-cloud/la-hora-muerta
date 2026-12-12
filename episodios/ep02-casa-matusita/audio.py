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
rng = np.random.default_rng(2)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def env(pts): xs, ys = zip(*pts); return np.interp(t, xs, ys)
def place(buf, snd, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(snd))
    if j > i: buf[i:j] += snd[:j - i] * g
def tt_(d): return np.arange(int(SR * d)) / SR
amb = np.zeros(N)
# city wind + distant traffic rumble
w = bp(lp(rng.normal(0, 1, N), 600), 80, 900); w *= .55 + .45 * np.sin(2 * np.pi * t / 6.1) ** 2; w /= np.abs(w).max()
amb += w * env([(0, .12), (ST[3], .06), (ST[5], .12), (DUR, .1)])
dr = lp(np.sin(2 * np.pi * 49 * t) + .6 * np.sin(2 * np.pi * 49.5 * t) + .4 * np.sin(2 * np.pi * 73.4 * t), 300); dr /= np.abs(dr).max()
amb += dr * env([(0, .07), (ST[4], .14), (ST[5], .1), (ST[13], .16), (ST[14] + .5, .28), (ST[14] + .55, 0), (ST[15] + .5, .08), (DUR, .03)])
# music box (family + dinner), detunes at madness
mb = np.zeros(N); notes = [659.3, 587.3, 523.3, 493.9, 440.0, 493.9, 523.3, 392.0]
x = ST[2]; k = 0
while x < ST[4] + 1.6:
    f = notes[k % 8] * (1 - .06 * max(0, x - ST[4]) / 1.6); d = .45; s = tt_(1.2)
    place(mb, (np.sin(2 * np.pi * f * s) + .3 * np.sin(2 * np.pi * 2 * f * s)) * np.exp(-s * 3.5), x, .35)
    x += d; k += 1
mb = lp(mb, 5000); amb += mb * env([(0, 0), (ST[2], .5), (ST[4] + 1.5, .5), (ST[4] + 1.6, 0), (DUR, 0)])
# candle crackle in dinner
for c in rng.uniform(ST[3], ST[5], 70):
    n_ = int(SR * .012); place(amb, bp(rng.normal(0, 1, n_), 1500, 6000) * np.exp(-np.arange(n_) / 120), c, rng.uniform(.04, .15))
# madness: screech sweep
s = tt_(2.0); sw = np.sin(2 * np.pi * np.cumsum(300 + 900 * s) / SR) * np.exp(-s * 1.2) * .5 + hp(rng.normal(0, 1, len(s)), 2000) * np.exp(-s * 2) * .3
place(amb, sw, ST[4] + 1.2, .35)
def boom(d=3.0, f=38):
    s = tt_(d); return np.sin(2 * np.pi * f * s * (1 - .15 * s)) * np.exp(-s * 1.6) + lp(rng.normal(0, 1, len(s)), 2500) * np.exp(-s * 9) * .5
place(amb, boom(3), ST[1] + .5, .55)
th = lp(rng.normal(0, 1, int(SR * 3)), 400) * np.exp(-tt_(3) * 1.2); place(amb, th / np.abs(th).max(), ST[1] + .05, .35)
place(amb, boom(2.5), ST[4] + 1.2, .5)
# TV static
def static(d): return hp(rng.normal(0, 1, int(SR * d)), 800) * .5
place(amb, static(DURS[6]), ST[6], .05); place(amb, static(DURS[9]), ST[9], .08)
off_at = ST[10] + 1.2; place(amb, static(off_at - ST[10]), ST[10], .14)
s = tt_(.08); place(amb, np.sin(2 * np.pi * 1200 * s) * np.exp(-s * 60), off_at, .4)  # tv off blip
# REC beep in enter
s = tt_(.12); place(amb, np.sin(2 * np.pi * 1800 * s) * (s < .1), ST[7] + .3, .15)
# running footsteps
x = ST[8] + .1
while x < ST[9]:
    n_ = int(SR * .07); place(amb, lp(rng.normal(0, 1, n_), 900) * np.exp(-tt_(.07) * 50), x, .45); x += .21
# car pass in today
s = tt_(2.5); cp = lp(rng.normal(0, 1, len(s)), 700) * np.sin(np.pi * s / 2.5) ** 2; place(amb, cp / np.abs(cp).max(), ST[11] + .2, .2)
# heartbeat neighbor -> peek
def thump(f=50):
    s = tt_(.18); return np.sin(2 * np.pi * f * s) * np.exp(-s * 25)
x = ST[13]
while x < ST[14] + .4:
    place(amb, thump(), x, .55); place(amb, thump(45), x + .22, .4); x += .7
tt2 = tt_(2.0); place(amb, bp(rng.normal(0, 1, len(tt2)), 300, 4000) * (tt2 / 2) ** 3, ST[14] + .5 - 2, .2)
place(amb, boom(4, 32), ST[14] + .55, .9)
# door creak cta
s = tt_(2.2); cr = np.sin(2 * np.pi * np.cumsum(180 + 60 * np.sin(s * 9)) / SR) * (s / 2.2) * np.exp(-(s - 1.8).clip(0) * 6)
place(amb, bp(cr, 150, 2000), ST[15] + .1, .25)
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
