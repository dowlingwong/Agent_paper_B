#!/bin/bash
cd /ceph/dwong/paperc_a03_20261202/preflight6
ATTEMPT=20261202T2136Z-a03-preflight6 ./run_preflight6.sh
RC=$?
echo "PREFLIGHT6_WRAPPER_EXIT=$RC $(date -u +%FT%TZ)"
exec sleep 7200
