# Compute handoff — C1 replacement label-free chain check

for: compute

**Task.** `local/20261213-03` follow-up.  
**Proposed code pin.** Detach `local-20261213-03-c1-chain-rebind` at immutable execution commit `63824c96380b4771e7bde3bff45a56aa063539bb`. Later branch commits are documentation-only and are not execution inputs.  
**Binding.** byte-identical `docs/r1/reports/c1_chain_check_20261210/binding-r9.json`, sha256
`d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f`.

No C1 rate, test label, evaluation value, release or retry is authorized. Run only the label-free chain check.

## Preconditions — refuse rather than repair

1. Confirm with the coordinator that no C1/gate/release job or conflicting writer is active. Preserve every old attempt.
2. The binding's `paper_root` is `/work/dwong/s2_audit_20261122/paper`. It must be a full Git checkout with the signed sweep-1/sweep-2 objects and the existing train/dev data. Record its current HEAD and `git status --porcelain`; if dirty, STOP without reset, clean or deletion.
3. Fetch the proposed branch and current `origin/main`. Verify the proposed commit is `63824c96380b4771e7bde3bff45a56aa063539bb`, the binding hash is `d17f4d22…`, and published main is the coordinator-approved current pin (expected `9e44891ca0d98675095dc4ad465e47160c8616fe`).
4. Detach the data-root checkout at the proposed commit so its code and `paper_root` agree. Do not move or rewrite data. The side branch changes no PLAN row; the restored chain `dataset.py` requires exact published PLAN/authority bytes.
5. Use a new output directory that does not exist. Do not reuse attempt-06 or any prior output path.

## Exact command

```bash
set -euo pipefail
cd /work/dwong/s2_audit_20261122/paper
test -z "$(git status --porcelain)"
test "$(git rev-parse HEAD)" = "63824c96380b4771e7bde3bff45a56aa063539bb"
test "$(sha256sum docs/r1/reports/c1_chain_check_20261210/binding-r9.json | cut -d' ' -f1)" = "d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f"
tmp=$(mktemp -d /tmp/c1rebind.XXXXXX)
TMPDIR="$tmp" PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  AR_HARNESS_ROOT=/work/dwong/paperb/src/autoresearch_harness \
  /ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.scripts.c1_chain_check_run \
  --binding /work/dwong/s2_audit_20261122/paper/docs/r1/reports/c1_chain_check_20261210/binding-r9.json \
  --out-dir /work/dwong/c1_chain_rebind_20261213/attempt-01
```

If any precondition fails, preserve the scene and report a STOP. Do not invoke `r1.c3.c1_rates analyze`.

## Required return

Return `chain_check.json`, `SHA256SUMS`, `run_record.json`, the exact command/environment, HEADs and hashes. Verify:

- 576/576 campaigns, 10,011 proposals and 963 kept proposals;
- `campaigns`, `counts`, `pass`, `mode`, both false read attestations and `input_bindings` equal attempt-06;
- only `code_bindings` differs, with restored `dataset.py` and current `release.py`/`audit.py`;
- `label_values_read=false` and `evaluation_values_read=false`.

Commit the values-free receipt under `docs/r1/reports/c1_chain_rebind_20261213/attempt-01/` on a Compute-owned branch and report to `coord/compute` with `for: local`. Local will update the unsigned decision row and obtain review; the author still decides before any formal C1 read.
