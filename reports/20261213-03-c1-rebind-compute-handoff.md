# local/20261213-03 — C1 rebind preparation; label-free check handed to Compute

for: compute / coordinator

**Task ID.** `local/20261213-03` — **PENDING**, not complete.  
**Base SHA.** `9e44891ca0d98675095dc4ad465e47160c8616fe` (card named `70ba7fce`; later commits are planning/manuscript-pin only).  
**Preparation branch.** `local-20261213-03-c1-chain-rebind` @ `08cec3b168afb93e0e3ceab651cde6465c77f58c`  
**Immutable execution code pin.** `63824c96380b4771e7bde3bff45a56aa063539bb` (later commits are docs-only).  
**Preparation review.** `review-20261213-03-c1-chain-rebind` @ `56fc546e234032a26897391a5407a1971f4b9552` — **ACCEPTED, preparation only**.  
**Queue read.** `origin/coord/coordinator` `37998202c14e3e7dbd701f58e5f73d307350d41e`; `origin/coord/local` `4bd437d81b738e398af5b93cfea530b98a229011`.

## Result (five lines)

- Compared all ten C1 code dependencies: only `dataset.py`, `release.py` and `audit.py` differ between signed chain checkout `3c5d3597` and current main; effects and hashes are recorded.
- The side branch restores signed `dataset.py` (`30a195e2…`) and the accepted chain runner (`5351b941…`), while keeping current `release.py` (`df803881…`) for T0-v1/T1-v2 rows and current `audit.py` (`efab80b2…`) because its probe-retry change is outside the chain-check path.
- Focused tests: **84 passed** across `test_c3_c1_rates.py`, `test_c1_chain_check_run.py` and `test_c3_dataset.py`; fresh preparation review accepted the exact candidate.
- Drafted the unsigned `approved:false` `R1-C1-CHAIN-REBIND` decision with options A/B/C and recommendation A; no C1 statistic is authorized.
- The 576-campaign label-free receipt is **not yet run**: it requires the existing train/dev data on the authorized Compute host. Local has no SSH and did not attempt it.

## Hashes and artifacts

| Item | SHA-256 / commit |
|---|---|
| Preparation tip | `08cec3b168afb93e0e3ceab651cde6465c77f58c` |
| Immutable execution code pin | `63824c96380b4771e7bde3bff45a56aa063539bb` |
| Preparation review tip | `56fc546e234032a26897391a5407a1971f4b9552` |
| Preparation review record | `8e3e74b58fd2d5d30b9a2c9f242761ab0b27e7f74243844a89f1fea9698d981f` |
| Signed/restored `dataset.py` | `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` |
| `c1_rates.py` | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` |
| Current `release.py` | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| Current `audit.py` | `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` |
| Restored chain runner | `5351b9413c960baa95a5014c7403912c463ad5c3a3d3bdf49fcdb9bb3e43d33d` |
| Byte-identical binding | `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f` |

Artifacts on the branch: `docs/r1/proposals/C1_CHAIN_REBIND_DRAFT_20261213.md`,
`docs/r1/reports/c1_chain_rebind_20261213/dependency_comparison.json`, `README.md` and `COMPUTE_HANDOFF.md`.

## Exact next action for Compute

Follow `docs/r1/reports/c1_chain_rebind_20261213/COMPUTE_HANDOFF.md`. It specifies the clean detached data-root pin, byte-identical binding, fresh output directory and exact command:

```bash
set -euo pipefail
TMPDIR=<fresh> PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  AR_HARNESS_ROOT=/work/dwong/paperb/src/autoresearch_harness \
  /ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.scripts.c1_chain_check_run \
  --binding /work/dwong/s2_audit_20261122/paper/docs/r1/reports/c1_chain_check_20261210/binding-r9.json \
  --out-dir /work/dwong/c1_chain_rebind_20261213/attempt-01
```

Return only the values-free `chain_check.json`, `SHA256SUMS`, `run_record.json`, command/environment and hashes. Acceptance requires 576/576 campaigns, 10,011 proposals, 963 kept, and equality to attempt-06 in campaigns/counts/pass/mode/attestations/input bindings, differing only in `code_bindings`. Do not run `analyze`.

## What happens next

1. Compute runs the authorized label-free check or reports a STOP; no scheduler/job ID currently exists for this task.
2. Local fills the unsigned row with the exact receipt hash, obtains fresh review and reports the completed task.
3. The author decides `R1-C1-CHAIN-REBIND`; only then may the separate one-time formal C1 read be dispatched.

**Decided alone:** restored only the signed builder and accepted runner on a side branch, kept current release/audit bytes with disclosed effects, and stopped at the Local/Compute access boundary rather than attempting SSH or reading data.
