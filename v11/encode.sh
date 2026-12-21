#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
flags=(-threads 3 -c:v libx264 -preset veryfast -crf 15 -maxrate 18M -bufsize 32M -g 60 -profile:v high -level:v 4.1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an)
part() {
  START=$2 END=$3 node film.js | ffmpeg -nostdin -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgba -video_size 1920x1080 -r 30 -i pipe:0 -vf 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p' "${flags[@]}" "cache/part-$1.mp4"
}
if [[ -n "${1:-}" ]]; then
  # V10 has a closed GOP boundary at exactly 52.000 seconds.
  ffmpeg -v error -nostdin -y -i "$1" -map 0:v:0 -frames:v 1560 -c:v copy -an cache/part-0.mp4
  printf "file 'part-%s.mp4'\n" 0 4 > cache/join.txt
else
  part 1 0 555 & a=$!
  part 2 555 1155 & b=$!
  part 3 1155 1560 & c=$!
  wait "$a"; wait "$b"; wait "$c"
  printf "file 'part-%s.mp4'\n" 1 2 3 4 > cache/join.txt
fi
if [[ ${RENDER_LULU:-1} = 1 ]];then blender -b -t 6 model/Lulu.blend --python-exit-code 1 -P animate_lulu.py;fi
part 4 1560 1800
bash mux.sh
