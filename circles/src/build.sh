#!/bin/bash
# fetch.py once, then this. Four parallel parts, then the encode.
set -e; cd "$(dirname "$0")"; mkdir -p out; [ -f score.wav ] || python3 score.py
i=0; for r in "0 270" "270 480" "480 630" "630 768"; do set -- $r; python3 render.py $1 $2 out/part$i.mkv & i=$((i+1)); done; wait
printf "file 'part%d.mkv'\n" 0 1 2 3 > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i score.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -profile:v high -preset medium -crf 18 -maxrate 12M -bufsize 24M -g 48 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 256k -ar 48000 -t 32 -movflags +faststart ../circles.mp4
