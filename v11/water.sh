#!/usr/bin/env bash
set -euo pipefail
outdir=${WATER_DIR:-cache}
mkdir -p "$outdir"
g++ -std=c++17 -O3 liquid.cpp -o cache/liquid
ids=(066 145 095)
if [[ -n "${1:-}" ]]; then ids=(066); fi
for id in "${ids[@]}";do
 pids=()
 for n in 0 1 2; do
  if [[ $id != 066 && $n = 2 ]];then continue; fi
  cache/liquid "cache/$id-$n.bin" "$outdir/$id-$n.rgba" &
  pids+=($!)
 done
 for p in "${pids[@]}";do wait "$p";done
done
