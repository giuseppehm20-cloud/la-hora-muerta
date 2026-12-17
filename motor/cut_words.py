"""Corta voz.mp3 en una pista por frase usando los tiempos por palabra de ElevenLabs.
Uso: python3 motor/cut_words.py episodios/<ep> '[[ini,fin],...]'  (un par por frase de lines.json)
"""
import sys, json, subprocess
EP = sys.argv[1]; T = json.loads(sys.argv[2])
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{EP}/voz.mp3"]).decode())
lines = json.load(open(f"{EP}/lines.json")); assert len(lines) == len(T)
meta = []
for i,(s,e) in enumerate(T):
    a = 0 if i == 0 else (T[i-1][1] + s) / 2
    b = dur - .01 if i == len(T)-1 else (e + T[i+1][0]) / 2
    a = max(a, s - .12); b = min(b, e + .25)
    out = f"{EP}/pv{i:02d}.wav"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(a),"-to",str(b),"-i",f"{EP}/voz.mp3","-af","aecho=0.85:0.45:60|120:0.12|0.07,loudnorm=I=-16:TP=-1.5","-ar","44100","-ac","1",out],check=True)
    d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out]).decode())
    meta.append({"i":i,"pdur":d}); print(f"{i:02d} {a:6.2f}-{b:6.2f} {d:.2f}s {lines[i]['say']}")
json.dump(meta, open(f"{EP}/vmeta.json","w"))
