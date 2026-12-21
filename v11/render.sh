#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
python3 verify.py
bash water.sh "${1:-}"
python3 make_sound.py
bash encode.sh "${1:-}"
