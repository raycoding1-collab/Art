#!/bin/bash
# originals -> aligned data -> score -> 4480 frames (28 lossless parts, four at a time; about 26 GB) -> film
set -e; cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENCV_FOR_THREADS_NUM=1
python3 src/fetch.py; python3 src/branch.py; python3 src/labels.py; python3 src/score.py; python3 src/render.py
for i in $(seq -w 0 27); do echo "file 'p$i.mkv'"; done > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i build/score.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -profile:v high -preset medium -crf 18 -maxrate 12M -bufsize 24M -g 48 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -movflags +faststart variations_full.mp4
