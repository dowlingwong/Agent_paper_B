#!/bin/bash
set -u
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python
CODE=/home/dowling/r1_tracks/batch_gpucheck_20261213a/code
"$PY" "$CODE/burn.py"
