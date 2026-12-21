#!/usr/bin/env bash
# Linux x86-64. Run python3 study.py demo or full first.
set -euo pipefail
g++ -std=c++17 -O3 liquid.cpp -o work/liquid
for scene in 02 00; do
  for n in 0 1 2; do
    work/liquid "work/main-$scene-$n.bin" "work/$scene-$n.rgba"
  done
done
python3 make_sound.py
node film.js | ffmpeg -hide_banner -nostdin -loglevel error -y -f rawvideo -video_size 1080x1800 -r 30 -pix_fmt rgba -i pipe:0 -i mix.wav -vf 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p' -threads 4 -c:v libx264 -preset veryfast -crf 15 -maxrate 14M -bufsize 20M -g 60 -movflags +faststart -profile:v high -level:v 4.1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -ar 48000 -b:a 192k -t 18 -metadata title='铺一张纸，水花就小了？' Splash-Lab-V2.mp4
