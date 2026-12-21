#!/usr/bin/env bash
set -euo pipefail
ffmpeg -v error -nostdin -y -f concat -safe 0 -i cache/join.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -ar 48000 -b:a 256k -movflags +faststart -t 60 Splash-Lab-V11.mp4
