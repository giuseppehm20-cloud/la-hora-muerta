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
rng = np.random.default_rng(4)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def env(pts): xs, ys = zip(*pts); return np.interp(t, xs, ys)
def place(buf, snd, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(snd))
    if j > i: buf[i:j] += snd[:j - i] * g
def tt_(d): return np.arange(int(SR * d)) / SR
amb = np.zeros(N)
Q = ST[8]  # "el silbido se calló": the jungle goes silent
# insects: pulsing high band noise + cricket tones
ins = bp(rng.normal(0, 1, N), 4000, 7500) * (.6 + .4 * (np.sin(2 * np.pi * 7 * t) > .2))
cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > .6) * (np.sin(2 * np.pi * .7 * t) > 0)
jun = ins / np.abs(ins).max() * .7 + cr * .25
amb += jun * env([(0, .09), (Q, .09), (Q + .25, 0), (ST[12], 0), (ST[13], .05), (DUR, .05)])
# frogs
def croak():
    s = tt_(.22); f = 180 + rng.uniform(-40, 60)
    return np.sin(2 * np.pi * f * s) * (np.sin(2 * np.pi * 30 * s) > 0) * np.exp(-s * 8)
for x in rng.uniform(0, DUR, 45):
    if Q < x < ST[13]: continue
    place(amb, lp(croak(), 1200), x, .12)
# river water
wv = lp(rng.normal(0, 1, N), 500) * (.6 + .4 * np.sin(2 * np.pi * t / 3.1)); wv /= np.abs(wv).max()
amb += wv * env([(0, .1), (ST[12], .1), (ST[12] + .1, .02), (ST[13], .08), (DUR, .06)])
def whistle(d=1.6, f0=1900, f1=1450, vib=6):
    s = tt_(d); f = f0 + (f1 - f0) * (s / d) ** 1.4 + 18 * np.sin(2 * np.pi * vib * s)
    e = np.clip(s / .15, 0, 1) * np.clip((d - s) / .3, 0, 1)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + bp(rng.normal(0, 1, len(s)), 1200, 2600) * .15) * e
def far(x, g): return lp(x, 2500) * g
place(amb, far(whistle(1.8), .25), 1.4, 1)  # hook: distant whistle at start
place(amb, far(whistle(1.6, 1850, 1400), .3), ST[1] + .9, 1)
place(amb, far(whistle(1.8), .22), ST[3] + DURS[3] - 1.9, 1)
place(amb, whistle(1.6) * .3, ST[6] + .15 + DURS[6] - 1.75, 1)                             # entre los árboles
s2 = np.concatenate([whistle(.5, 1500, 1700, 3), np.zeros(int(SR * .1)), whistle(.7, 1700, 1500, 3)])  # his reply
place(amb, s2 * .35, ST[7] + DURS[7] - 1.35, 1)
def boom(d=3.0, f=38):
    s = tt_(d); return np.sin(2 * np.pi * f * s * (1 - .15 * s)) * np.exp(-s * 1.6) + lp(rng.normal(0, 1, len(s)), 2500) * np.exp(-s * 9) * .5
place(amb, boom(3), ST[1] + .3, .55)
# rustle in branches
s = tt_(DURS[9]); ru = bp(rng.normal(0, 1, len(s)), 800, 5000) * (np.abs(np.sin(2 * np.pi * 3.3 * s)) ** 2) * np.clip((s - .4) / 1.2, 0, 1)
place(amb, ru, ST[9], .35)
place(amb, lp(rng.normal(0, 1, int(SR * 2)), 300) * np.linspace(0, 1, int(SR * 2)) ** 2, ST[9] + DURS[9] - 2, .35)
# heartbeat + paddles (row)
x = ST[10]
while x < ST[11] + DURS[11]:
    s = tt_(.3); place(amb, bp(rng.normal(0, 1, len(s)), 300, 2500) * np.exp(-s * 14), x, .4); x += .5
place(amb, far(whistle(1.6), .35), ST[11] + .5, 1)
# window: whistle right outside, loud and dry
place(amb, whistle(1.9, 2000, 1500) * .6, ST[12] + 1.0, 1)
place(amb, boom(3.5, 32), ST[12] + DURS[12] - .4, .7)
place(amb, far(whistle(1.4), .15), ST[14] + 1.4, 1)
amb = lp(amb, 10000)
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
