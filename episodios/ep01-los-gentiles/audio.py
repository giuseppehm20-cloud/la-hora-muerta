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
rng = np.random.default_rng(1)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def env(pts): xs, ys = zip(*pts); return np.interp(t, xs, ys)
def place(buf, snd, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(snd))
    if j > i: buf[i:j] += snd[:j - i] * g
CUT = ST[14]
amb = np.zeros(N)
wind = bp(lp(rng.normal(0, 1, N), 500), 120, 900); wind *= .5 + .5 * np.sin(2 * np.pi * t / 7.3) ** 2; wind /= np.abs(wind).max()
amb += wind * env([(0, .12), (CUT, .14), (CUT + .1, .02), (ST[15], .18), (DUR, .1)])
dr = lp(np.sin(2 * np.pi * 55 * t) + .6 * np.sin(2 * np.pi * 55.4 * t) + .4 * np.sin(2 * np.pi * 82.4 * t), 300); dr /= np.abs(dr).max()
amb += dr * env([(0, .08), (ST[6], .12), (ST[10], .16), (CUT, .26), (CUT + .05, 0), (CUT + 1.5, 0), (ST[15], .1), (DUR, .05)])
# fiesta
fi = np.zeros(N)
def drum():
    tt = np.arange(int(SR * .35)) / SR
    return np.sin(2 * np.pi * 70 * tt * (1 - .3 * tt)) * np.exp(-tt * 12) + lp(rng.normal(0, 1, len(tt)), 900) * np.exp(-tt * 40) * .4
beat = 60 / 112; pat = [1, 0, .6, 1, 0, .6, .8, 0]; x = 0; k = 0
D = drum()
while x < CUT:
    if pat[k % 8]: place(fi, D, x, pat[k % 8])
    x += beat / 2; k += 1
notes = [440, 523.25, 587.33, 659.25, 783.99]; mel = [3, 2, 1, 0, 1, 2, 3, 3, 4, 3, 2, 1, 2, 1, 0, 0]; x = 0; k = 0
while x < CUT:
    f = notes[mel[k % 16]]; d = beat * (2 if k % 4 == 3 else 1); tt = np.arange(int(SR * d)) / SR
    ph = 2 * np.pi * np.cumsum(f + np.sin(2 * np.pi * 5.5 * tt) * 4) / SR
    place(fi, (np.sin(ph) + .25 * np.sin(2 * ph)) * np.minimum(1, tt * 30) * np.exp(-tt * 1.5), x, .5); x += d; k += 1
fi = lp(fi, 1800); e = np.zeros(N); dl = int(.32 * SR); e[dl:] = fi[:-dl] * .45; fi += e; fi /= np.abs(fi).max()
amb += fi * env([(0, 0), (.4, .07), (ST[1] - .1, .07), (ST[1], 0), (ST[7] + 1, 0), (ST[7] + 2.5, .05), (ST[9], .08), (ST[9] + 1.5, .16),
                 (ST[11], .2), (CUT - .01, .3), (CUT, 0), (DUR, 0)])
# heartbeat
def th(f=50):
    tt = np.arange(int(SR * .18)) / SR; return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 25)
x = ST[11]
while x < CUT - .2:
    r = 70 + 45 * (x - ST[11]) / (CUT - ST[11]); place(amb, th(), x, .55); place(amb, th(45), x + .22, .4); x += 60 / r
# crackle in abuelo
for c in rng.uniform(ST[2], ST[3], 90):
    n_ = int(SR * .012); place(amb, bp(rng.normal(0, 1, n_), 1500, 6000) * np.exp(-np.arange(n_) / 120), c, rng.uniform(.05, .2))
# hooves + steps in arriero
x = ST[8] + .1
while x < ST[9]:
    for o, g in ((0, .25), (.12, .18)):
        n_ = int(SR * .06); tt = np.arange(n_) / SR
        place(amb, (np.sin(2 * np.pi * 300 * tt) + lp(rng.normal(0, 1, n_), 2000)) * np.exp(-tt * 70), x + o, g)
    x += .43
# booms
def boom(d=3.0, f=38):
    tt = np.arange(int(SR * d)) / SR
    return np.sin(2 * np.pi * f * tt * (1 - .15 * tt)) * np.exp(-tt * 1.6) + lp(rng.normal(0, 1, len(tt)), 2500) * np.exp(-tt * 9) * .5
place(amb, boom(2.5), ST[1], .6); place(amb, boom(3), ST[3], .55)
thunder = lp(rng.normal(0, 1, int(SR * 3)), 400) * np.exp(-np.arange(int(SR * 3)) / SR * 1.2); place(amb, thunder / np.abs(thunder).max(), ST[3] + .05, .35)
place(amb, boom(2), ST[6] + .1, .35); place(amb, boom(2), ST[12], .4); place(amb, boom(4, 32), CUT, .95)
tt = np.arange(int(SR * 2)) / SR; place(amb, bp(rng.normal(0, 1, len(tt)), 300, 4000) * (tt / 2) ** 3, CUT - 2, .25)
# sunrise swell
sw = lp(rng.normal(0, 1, int(SR * 5)), 1200); sw = sw / np.abs(sw).max() * np.sin(np.linspace(0, np.pi, len(sw))) ** 2
place(amb, sw, ST[5], .12)
amb = lp(amb, 9000)
# voice
voice = np.zeros(N)
for i in range(len(LINES)):
    sr, v = wavfile.read(WD + f"/pv{i:02d}.wav"); v = v.astype(np.float32) / 32768
    if v.ndim > 1: v = v.mean(1)
    place(voice, v, ST[i] + PRE, 1.0)
# duck ambience under voice
venv = lp(np.abs(voice), 4); venv = np.clip(venv / (venv.max() + 1e-9) * 6, 0, 1)
mix = amb * (1 - .35 * venv) + voice * .95
mix /= np.abs(mix).max() / .9
fl = int(SR * 1.2); mix[-fl:] *= np.linspace(1, 0, fl)
wavfile.write(WD + "/mix.wav", SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16)); print("ok", DUR)
