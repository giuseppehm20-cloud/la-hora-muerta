"""Corta la narración (episodios/<ep>/voz.mp3) en una pista por frase de lines.json.
Uso: python3 motor/split_voice.py episodios/<ep>
Detecta silencios con ffmpeg y agrupa los tramos de voz en N frases con programación dinámica,
de modo que la duración de cada grupo se parezca a la esperada por su número de letras.
Imprime cada frase con su tramo: REVÍSALO. Si un corte cae mal, ajusta el umbral (--db) o la pausa (--min).
"""
import sys, json, re, subprocess, argparse
ap = argparse.ArgumentParser(); ap.add_argument("ep"); ap.add_argument("--db", default="-38"); ap.add_argument("--min", default="0.25")
a = ap.parse_args(); EP = a.ep
lines = json.load(open(f"{EP}/lines.json")); N = len(lines)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{EP}/voz.mp3"]).decode())
log = subprocess.run(["ffmpeg", "-i", f"{EP}/voz.mp3", "-af", f"silencedetect=noise={a.db}dB:d={a.min}", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]; en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
segs, cur = [], 0.0
for s, e in zip(st, en):
    if s > cur + 0.05: segs.append((cur, s))
    cur = e
if dur > cur + 0.05: segs.append((cur, dur))
M = len(segs)
if M < N: sys.exit(f"Solo hay {M} tramos para {N} frases: baja --min o sube --db")
chars = [len(l["say"]) for l in lines]; speech = sum(e - s for s, e in segs)
exp = [c / sum(chars) * speech for c in chars]
INF = 1e18; cost = [[INF] * (M + 1) for _ in range(N + 1)]; back = [[0] * (M + 1) for _ in range(N + 1)]; cost[0][0] = 0
for i in range(1, N + 1):
    for j in range(i, M + 1):
        for k in range(i - 1, j):
            if cost[i - 1][k] == INF: continue
            d = sum(e - s for s, e in segs[k:j]); c = cost[i - 1][k] + (d - exp[i - 1]) ** 2
            if c < cost[i][j]: cost[i][j] = c; back[i][j] = k
groups, j = [], M
for i in range(N, 0, -1):
    k = back[i][j]; groups.append((segs[k][0], segs[j - 1][1])); j = k
groups.reverse()
meta = []
for i, (s, e) in enumerate(groups):
    s = max(0, s - 0.08); e = min(dur - 0.01, e + 0.18); out = f"{EP}/pv{i:02d}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(s), "-to", str(e), "-i", f"{EP}/voz.mp3",
                    "-af", "aecho=0.85:0.45:60|120:0.12|0.07,loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-ac", "1", out], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]).decode())
    meta.append({"i": i, "pdur": d}); print(f"{i:02d} {s:6.2f}-{e:6.2f} ({d:4.2f}s, esperado {exp[i]:4.2f}s)  {lines[i]['say']}")
json.dump(meta, open(f"{EP}/vmeta.json", "w"))
