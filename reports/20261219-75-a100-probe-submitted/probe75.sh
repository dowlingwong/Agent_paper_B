#!/bin/bash
set -euo pipefail
export PATH=/opt/r1/envs/trackp/bin:/opt/uv:/opt/r1/llama/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1
IWD="$(pwd)"
echo "[$(date -u +%FT%TZ)] probe start iwd=$IWD host=$(hostname -f)"
if [ ! -f support.tar ]; then echo "STOP: support.tar missing" >&2; exit 2; fi
tar -xf support.tar -C .
rm -f support.tar
exec /opt/r1/envs/trackp/bin/python3 -B probe75.py > probe.log 2>&1
