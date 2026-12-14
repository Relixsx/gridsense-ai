#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=.
python -m unittest discover -s tests -v
node tests/browser_math.js
"${RUNTIME:-python}" -V
"${RUNTIME:-python}" -m unittest discover -s tests -p test_runtime.py -v
"${RUNTIME:-python}" tests/latency.py
node tests/guard.js
