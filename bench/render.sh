#!/usr/bin/env bash
# Render every one-shot answer and every agentic final that has no up-to-date render yet,
# then make 540x720 previews + posters under docs/ and rebuild the two pages.
# usage: bench/render.sh [parallel=4]
set -u; cd "$(dirname "$0")/.."; J=${1:-4}
render() {
  d=$1; rel=${d#runs/}; tier=${rel%%/*}; rest=${rel#*/}; m=${rest%%/*}; t=$(echo "$rest" | cut -d/ -f2)
  out=docs/videos/$tier/$m
  perl -e 'alarm 300; exec @ARGV' node bench/render.mjs "$d" "$d/video.mp4" > "$d/render.log" 2>&1
  [ -f "$d/video.render.json" ] && [ "$d/video.render.json" -nt "$d/index.html" ] || echo '{"ok": false, "errors": ["render timeout/crash"]}' > "$d/video.render.json"
  mkdir -p "$out"; rm -f "$out/$t.mp4" "$out/$t.jpg"
  grep -q '"ok": true' "$d/video.render.json" &&
    ffmpeg -v error -y -i "$d/video.mp4" -vf scale=540:720 -c:v libx264 -crf 26 -preset veryfast -an -movflags +faststart "$out/$t.mp4" &&
    ffmpeg -v error -y -ss 6 -i "$out/$t.mp4" -frames:v 1 -q:v 4 "$out/$t.jpg"
  echo "rendered $d"
}
export -f render
{ find runs/oneshot -name index.html -mindepth 3 -maxdepth 3; find runs/agent -path '*/final/index.html'; } |
  while read f; do d=$(dirname "$f"); [ -f "$d/video.render.json" ] && [ "$d/video.render.json" -nt "$f" ] || echo "$d"; done |
  xargs -P "$J" -I@ bash -c 'render @'
python3 bench/build_site.py
