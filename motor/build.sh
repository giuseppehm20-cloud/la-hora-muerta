#!/usr/bin/env bash
# Uso: bash motor/build.sh episodios/<ep> <nombre-salida-sin-extension>
# Renderiza las escenas, mezcla el audio y deja videos/<nombre>.mp4 (<= ~40 MB para GitHub y Metricool)
set -euo pipefail
EP="$(cd "$1" && pwd)"; NAME="$2"; ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$ROOT/motor/engine.py" "$EP" video
python3 "$EP/audio.py" "$EP"
ls "$EP"/scenes/??.mp4 | sort | sed "s#^#file '#; s#\$#'#" > "$EP/list.txt"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$EP/list.txt" -c copy "$EP/video.mp4"
mkdir -p "$ROOT/videos"
ffmpeg -y -loglevel error -i "$EP/video.mp4" -i "$EP/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 27 \
  -maxrate 4500k -bufsize 9000k -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "$ROOT/videos/$NAME.tmp.mp4"
mv "$ROOT/videos/$NAME.tmp.mp4" "$ROOT/videos/$NAME.mp4"
ls -la "$ROOT/videos/$NAME.mp4"
