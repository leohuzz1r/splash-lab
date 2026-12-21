#!/usr/bin/env bash
set -euo pipefail
ffmpeg -nostdin -loglevel error -y -ss 52 -i Splash-Lab-V11.mp4 -ss 52 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 8 -movflags +faststart Splash-Lab-V11-Outro.mp4
DETAIL=1 START=1680 END=1800 node film.js | ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt rgba -s 1300x730 -r 30 -i pipe:0 -ss 56 -i mix.wav -map 0:v -map 1:a -vf 'scale=1280:720:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos,format=yuv420p' -r 30 -threads 4 -c:v libx264 -preset fast -crf 15 -g 60 -profile:v high -level:v 4.0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 224k -t 4 -movflags +faststart Splash-Lab-V11-Lulu.mp4
