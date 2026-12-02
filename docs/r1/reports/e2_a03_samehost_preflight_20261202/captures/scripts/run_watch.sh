#!/bin/bash
set -euo pipefail
D=/ceph/dwong/paperc_a03_20261202
exec taskset -c 0-62 env PYTHONPATH="$D/paper/paperC/src" PYTHONDONTWRITEBYTECODE=1 python3 "$D/paper/paperC/scripts/e2_route_watch.py" --receipt "$D/receipts/admission.json" --identity "$D/receipts/identity.json" --base-url http://127.0.0.1:18095/v1 --attempt-id 20261202T2040Z-a03-preflight --expected-model gemma4_31b --load-ceiling 64 --affinity-size 63 --interval 3
