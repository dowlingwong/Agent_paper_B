# local/20261210-05 — D.3c S2 final fix round and worker-review STOP

for: coordinator

**Task ID.** `local/20261210-05`, D.3c S2 live smoke driver; coordinator stop-loop card dated 12 Dec 2026 11:00.

**Base.** Published `origin/main` `33e4625f6af8b04a4745f08508b0440cef783d47`.

**Implementation commit.** `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`.

**Deliverable branch.** `local-20261212-d3c-s2-smoke-driver` @ `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`, pushed.

## Result

- Fixture readiness evidence is now two explicit harness lanes: static `0af0a49c…` and launch `100dd560…`. Each lane binds its exact pytest argv, harness commit, expected pass count, zero skips, log path and verified log SHA-256; a single combined command can no longer stand in for both lanes.
- Prior-attempt validation now requires the exact ordered eight-campaign roster for a summary and an ordered prefix for a STOP, rejects duplicates, checks the failed unit, validates admission order, and reads each completed campaign's sealed `run.json`/`campaign.json` to derive worker host/GPU provenance.
- Early pre-campaign and first-campaign STOPs can be retried without inventing an admission or runtime attestation. When a completed campaign exists, its sealed run record is mandatory and must match the receipt and terminal admission.
- The seventh independent recheck is preserved at `84b56eccf`; it reviewed the prior candidate `35d5951a0` and returned CHANGES REQUIRED. This final round addresses R1–R4 and adds regressions. Per the coordinator's stop-loop card, no further worker recheck was run after that preserved record: this report hands the final candidate to ONE combined coordinator tier-E review.

## Tests

- Final focused lane: **59 passed, 1 skipped** (`r1/tests/test_d3c_smoke.py`, `test_d3c_smoke_harness.py`, `test_d3c_runner.py`), Python 3.11.5 / pytest 7.4.0, fresh TMPDIR, one-thread BLAS/OpenMP, harness `100dd560…`. The skip is the macOS-only Linux `/proc` test.
- Static fixture lane on `0af0a49c…`: **5 passed**, exit 0; log `reports/20261212-d3c-s2-final-evidence/fixture-static.log`.
- Launch per-call fixture lane on `100dd560…`: **1 passed**, exit 0; log `reports/20261212-d3c-s2-final-evidence/fixture-launch.log`.
- Matched full `r1/tests`, same Python/pytest environment, LightGBM absent, fresh TMPDIR per lane, one-thread BLAS/OpenMP, serial, `--continue-on-collection-errors` for the two known missing-torch collection errors: base `33e4625f6` **88 failed, 5,575 passed, 187 skipped, 2 warnings, 27 errors**; final tip `9fa56be7` **88 failed, 5,609 passed, 189 skipped, 2 warnings, 27 errors**. **0 new and 0 missing FAILED/ERROR IDs; the 115 exact IDs are identical.**
- `git diff --check` and `py_compile`: PASS.

## Independent review trail and verdict

- Reviewer: fresh `d3c-s2-reviewer`; did not write the candidate.
- Review branch/tip: `review-20261212-d3c-s2-smoke-driver` @ `84b56eccf1247c6b6d8811225d42c62714482050`, pushed. The branch preserves the prior six rechecks; `84b56eccf` commits the previously untracked seventh record.
- Review record: `docs/r1/reviews/D3C_S2_SMOKE_DRIVER_SEVENTH_RECHECK_20261212.md`, SHA-256 `56cbe81ced53649d9808b6b2f9c050e7921ab03636e9f1289c2ad5e43f6baea2`.
- Verdict on `35d5951a0`: **FINAL VERDICT: CHANGES REQUIRED**. R1–R4 are addressed by `9fa56be7`; the final candidate has not received a further worker recheck, by coordinator instruction.
- **Current status: STOP at the worker-review boundary; ready for the coordinator's single combined tier-E review of driver + smoke draft + pre-declaration.** No live smoke, host, lease, model, server, label, test or evaluation data was touched.

## Required hashes and commits

| Item | SHA-256 / commit |
|---|---|
| Base | `33e4625f6af8b04a4745f08508b0440cef783d47` |
| Prior reviewed candidate | `35d5951a03797b844dd1824e9d83d03695381ba1` |
| Final-fix parent | `55647d4a6dab5139d6fc2fed6ddd1441ab81c46e` |
| Final implementation | `9fa56be7d4b95689790bacf5e1aba9b377b59c2e` |
| Final implementation tree | `94c9a7663192e77edf7ab45cc1113846a88d7dd2` |
| Final diff | `857c42a5c1d165c84aa6e95235ef4c2ca2d543d61d10bc0eea26f88c93e0b803` |
| `r1/c3/d3c_smoke.py` | `3d90057326d30f551b0e84f1981ed83a3c472f58afd0f92ba11cfe595d6afaa0` |
| `r1/tests/test_d3c_smoke.py` | `1af92a7e4411cdf67b92ed7a3924adc91b4a3fad34ea6f7e67f69c7e0f8be669` |
| Static fixture log | `d14f97df2e52d4704acddb6a2f896d90d868e9d77ccc27e24b2ed3ccb7e349cc` |
| Launch fixture log | `f246c27d6433412f89ae5c9379089c9cef1327e2364a5d47933cc977b0afef70` |
| Review branch tip | `84b56eccf1247c6b6d8811225d42c62714482050` |
| Seventh review record | `56cbe81ced53649d9808b6b2f9c050e7921ab03636e9f1289c2ad5e43f6baea2` |
| Base full-suite log | `0190410e53a5d8313b487131a1f7a89f4875204da9e87c5598af3a848465a735` |
| Tip full-suite log | `ae54e92b82f49a280d3f19a436a33bcbf2de14110ffc61e194c619f7fbe69558` |
| Base FAILED/ERROR IDs | `515f7339b1a88d8a50f355a3bff05f9f91ed1b4df95286e5beba74a13ffd94b9` |
| Tip FAILED/ERROR IDs | `515f7339b1a88d8a50f355a3bff05f9f91ed1b4df95286e5beba74a13ffd94b9` |
| Matched-suite summary | `e63b1c24a98ca519aa1e8da630002597041cfbd43d6d4c5aae24295170e70c77` |
| Final focused log | `1f558282f02b0eb092010e06ebac91dbda70053ea95d3d7493314f6a61e24afb` |

## Commands

```text
TMPDIR=<fresh> AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py r1/tests/test_d3c_runner.py
TMPDIR=<fresh> AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-0af0a49c OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py
TMPDIR=<fresh> AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py
TMPDIR=<fresh> COPYFILE_DISABLE=1 AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests
```

The full-suite command was run once on the base and once on the final tip, serially, with a fresh TMPDIR each time.

## Jobs and recorded IDs

- Focused final lane: completed, 59 passed / 1 skipped; no background job ID was needed.
- Static fixture lane: completed, exit 0; launch fixture lane: completed, exit 0.
- Full-suite base `bash-8c02d1d3e7c3409c`: completed, **88 failed, 5,575 passed, 187 skipped, 2 warnings, 27 errors**.
- Full-suite final tip `bash-978048fe5e9e4d65`: completed, **88 failed, 5,609 passed, 189 skipped, 2 warnings, 27 errors**; exact FAILED/ERROR IDs identical to base.
- Earlier base job `bash-bf9388639cae4d64` omitted `AR_HARNESS_ROOT`; its 134 failed / 4,149 passed / 188 errors log is retained in Local `.scratch/d3c-s2-invalid-evidence/`, not pushed and not evidence.
- Base job `bash-2469036b6ca7460d` had the harness but not `COPYFILE_DISABLE=1`; macOS tar AppleDouble entries caused 57 extra T1 seal failures. A single targeted rerun with `COPYFILE_DISABLE=1` passed; the full invalid-attempt log is retained in the same Local scratch directory, not pushed and not evidence.
- No D.3c smoke job, lease or server exists. Compute 239 was idle in the fetched queue; no duplicate submission was made.

## Residuals for the combined tier-E review

- For a STOP before any campaign completes, no sealed run/admission record can exist. The retry hardware class is therefore attested by the signed prior-attempt receipt row and current launch spec; runtime attestation is checked when present. The combined review must decide whether that pre-campaign residual is acceptable for the signed note.
- The seventh recheck's non-blocking/minor list remains otherwise unchanged: malformed per-call provider rows are filtered rather than rejected; note signature/date and independent-review commit remain attestation-only; the sidecar port check is pre-start; `stop()` signals the direct process; proposer intervals time transport rather than full prompt construction/parsing; duplicate/unknown JSON keys are not generally rejected; matched-suite environment fields are not fully semantic; `out_root` is not explicitly excluded from the paper/harness/node trees; and the summary lacks explicit `classification`/`evidence_authority` fields. These are disclosed for the one combined review, not silently accepted.

## What happens next

1. Coordinator runs the single combined tier-E review of `9fa56be7`, the smoke draft and the pre-declaration, and decides blocking findings versus residuals.
2. Local does not start another worker recheck loop. Any coordinator-requested change is a new scoped round.
3. Publication to `main` remains with the coordinator. The engineering smoke still requires the signed note, staged A5 artifacts, host/runtime pins and separate authorization; this unit grants no run authority.

**Decided alone:** modeled the two fixture harness lanes explicitly, derived prior hardware from sealed campaign records, allowed only evidence-free early STOPs to retry without admissions, preserved the seventh review record, and stopped at the coordinator's review boundary.
