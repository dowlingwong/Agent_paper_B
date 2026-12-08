set -u
B=/data1/zli538/paperb_d3b_smoke_20261208
C=$B/code-ee80538c
P=$B/preflight-20261208c
rm -rf "$P"; mkdir -p "$P"
export PATH=/home/zli538/.local/bin:$PATH
export AR_HARNESS_ROOT=/data1/zli538/paperb_d3a_20261129/repo/harness
export HF_HUB_CACHE="$(realpath /data1/zli538/paperb_p4_20261129/runs/p4-fix2-labelfree-20261129-g/hf/hub)"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
PY4=/data1/zli538/paperb_p4_20261127/venv/bin/python
PYC=/data1/zli538/paperb_d3a_20261129/venv/bin/python
cd "$C"
echo "HEAD=$(git rev-parse HEAD)"; echo "ORIGIN_MAIN=$(git rev-parse refs/remotes/origin/main)"
$PY4 -c 'import torch; print(torch.__version__)' >"$P/p4-import.out" 2>"$P/p4-import.err"; echo "P4_IMPORT_RC=$?" >"$P/p4-import.rc"
$PY4 -m r1.c3.d3.learned --help >"$P/p4-entry.out" 2>"$P/p4-entry.err"; echo "P4_ENTRY_RC=$?" >"$P/p4-entry.rc"
PYTHONPATH=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada:/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208 $PYC -c 'import r1.c3.d3.d3b_smoke; print("CAMPAIGN_IMPORT_OK")' >"$P/campaign-import.out" 2>"$P/campaign-import.err"; echo "CAMPAIGN_IMPORT_RC=$?" >"$P/campaign-import.rc"
$PY4 -m pytest r1/tests/test_d3_learned.py -k frozen_a5_uses_sft_input -q >"$P/torch-test.out" 2>"$P/torch-test.err"; echo "TORCH_TEST_RC=$?" >"$P/torch-test.rc"
bash -n docs/r1/proposals/d3b_same_job_smoke_20261208/run.sh >"$P/bash-n.out" 2>&1; echo "BASH_N_RC=$?" >"$P/bash-n.rc"
( cd /data1/zli538/paperb_arms_frozen_20261208/staging-20261208a && sha256sum --check --strict STATIC.sha256 ) >"$P/static.out" 2>"$P/static.err"; echo "STATIC_RC=$?" >"$P/static.rc"
for f in p4-import p4-entry campaign-import torch-test bash-n static; do echo "--- $f ---"; cat "$P/$f.rc"; tail -3 "$P/$f.out"; done
( cd "$P" && sha256sum * > SHA256SUMS )
echo PREFLIGHT_DONE
