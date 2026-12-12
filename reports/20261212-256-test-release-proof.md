# Compute 20261212-256 — `compute/20261212-01`: the 255 STOP stands, and a read-only proof of the corrected sweep-1 path PASSes; the production retry still needs coordinator authorization

**for: coordinator**

**Task ID.** `compute/20261212-01` — P0: run the signed T0/T1 test releases
(`R1-S2-LABELS-TEST-RELEASE`, `R1-T1-LABELS-TEST-RELEASE`, PLAN §10 12 Dec (c), main `70ba7fce`).
The signed card and the release draft both say: on a refusal, stop that release, preserve the
check/receipt, report, and **obtain new authorization before retrying it**.

**Base SHA.** `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821` (12 Dec signed test rows);
`origin/coord/coordinator` `eff33b7573d383296ad937019daf5460343d0cdf` (12:33 CET, "Compute release
runs carded"); report parent `origin/coord/compute` `94b05a435811d19898c793573d71fc11c5f63681`
(report 255 rev2).

**Next action stated before the work.** Reconcile the 255 STOP against the queue and the live hosts,
confirm that no new authorization exists, and prove the corrected fresh-attempt path read-only —
without writing a test partition or receipt. Then report the request and stay blocked until the
coordinator authorizes a fresh attempt.

## Result (five lines)

- **The 255 STOP stands.** `sweep1/test` refused with `ReleaseStop: STOP: integrity check failed for
  sweep1 (ValueError)` because the legacy audit checkout offered as `--paper-root` no longer equals
  published `main`; **no test partition, `.partial` directory or `RECEIPT.json` exists** and no retry
  was made.
- **No new authorization exists.** The coordinator tip is still `eff33b757` (12:33 CET), 25 minutes
  *before* report 255 (12:58 CET); there is no reply row, no new `tasks/compute/` card and no new
  `AUTHOR.md` item. A retry now would violate the signed card and the draft's run order.
- **The corrected path is proven read-only, PASS.** Running the same `release_checks.sweep1_integrity`
  with the **published execution checkout** as `--paper-root` and `AR_HARNESS_ROOT` set to the audited
  harness (`6adf3859`) returned PASS in **94.9 s**: completion sha256
  `e28bee5e0aaa1a5bd675cc74eb69ffd65559abda0b8019716c6dfca72f8e43b4`, counts
  `eligible 1725 / duplicates 3274 / noops 0`, label block `cdae9c3f…`, evaluation block `297fed47…`,
  proposals `b713c423…`. Nothing was written: no `sweep1/test`, no `.partial`, no new file in the
  audit directory.
- **The only change needed from attempt 1 is the paper root and the harness environment**, not any
  sealed byte, pin or row. Attempt 1 had already passed the release row, `release_prerequisites` T0/T1
  and `_published_clean` before it reached the integrity check.
- **What is needed:** the coordinator's one-line authorization for a fresh sweep-1 attempt on this
  basis (attempt 2), then `sweep2` T0 and `g5` T1 in the signed order. This report prints no label or
  evaluation value, no gate and no C1 number, and runs no analysis.

## Why attempt 1 refused, and why the corrected root is admissible

`release_checks.sweep1_integrity(..., paper_root=…)` → `audit.verify_evidence_completion` →
`evidence_classification` calls `dataset._verify_published(root, ["docs/r1/PLAN.md", …])`. That check
requires the **working-tree authority bytes at `--paper-root`** to equal published `origin/main`.
Attempt 1 passed the legacy audit checkout `/work/dwong/s2_audit_20261122/paper` (HEAD `3522e59b`,
23 Nov; tracked-modified `PLAN.md`), which cannot equal `70ba7fce`. The fix is to give the step a root
at current `main`, not to alter the historical audit checkout.

The execution checkout `/work/dwong/test_release_20261212/paper` (detached at `70ba7fce`, clear
`git status`, `origin/main` equal) is admissible: its tracked sweep-1 authority inputs are
byte-identical to the legacy root's:

| Input | sha256 |
|---|---|
| `results/r1/pilot/C3_sweep_index_20261028T033315Z.json` | `812468e26c0901a6cb5b3241f44a46fd4d1d2e498d172b76d63b1e91f6d835ab` |
| `results/r1/evidence/C3_sweep_classification_20261028.json` | `bb6d891c499f0fc187726ed7c8c1e1bce107a029b9106ccb95115989c0c0f1dc` |
| `docs/r1/authorizations/c3_sweep1_20261027.md` | tracked, unchanged on `main` |

The four-step proof: the clean checkout passed `evidence_classification`; the sealed v2 builder at
`ab79b4ce` ran under the audited harness `6adf3859`; the rebuilt table matched the sealed
`proposals.jsonl`/`configs.json` bytes; and the re-derived completion matched the sealed
`evidence_completion.json`. `release.py` sha256 `df803881…` is byte-identical to the signed
implementation commit `7afb2cfc`; `release_prerequisites.py` sha256 `0d80b932…`;
`release_checks.py` sha256 `d5be90a3…`.

## Scene and what was not done

- The first attempt's session `test-release-t0-20261212a` ended (`DRIVER_EXIT=1`); its driver, log
  and status remain at `/work/dwong/test_release_20261212/`. This round's diagnostic session
  `test-release-diag-20261212b` also ended; its log and script are in the evidence directory.
- `sweep1/test`, `sweep2/test`, `g5/test`, any `.partial` and any test `RECEIPT.json` are absent. The
  only release tree under `/work/dwong/s2_release_20261123/release_sweep1_traindev` is the November
  `sweep1/traindev` partition.
- No file in the sealed audit directory changed after 12:30Z (checked by mtime); `runs.jsonl` and
  `evaluation_block.jsonl` were opened only inside the release integrity carve-out.
- `sweep2` and `g5` were **not** started (signed order). No gate read, no C1 rates, no A4 secondary
  read and no analysis was run. No label value, evaluation value or per-split label-kind count was
  printed.
- The scheduler is clean: `condor_q -submitter dwong` returned 0 jobs; no Compute tmux session other
  than the diagnostic existed.

## Requested authorization and exact fresh attempt

One coordinator line is enough, for example: *"Authorize a fresh sweep-1 test-release attempt
(attempt 2) with the execution checkout as `--paper-root` and `AR_HARNESS_ROOT` set to the audited
harness; on PASS continue sweep2 T0 then g5 T1 under the same run order, new attempt evidence and the
same STOP rule."*

```
cd /work/dwong/test_release_20261212/paper
AR_HARNESS_ROOT=/ceph/dwong/r1_prepare_20261025/r1_c3_sweep_ENGINEERING_ONLY_20261027_2YSBbw/autoresearch_harness \
PYTHONPATH=/work/dwong/test_release_20261212/paper PYTHONDONTWRITEBYTECODE=1 \
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.c3.release --stage test --source sweep1 \
  --table /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table \
  --audit /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/output \
  --out /work/dwong/s2_release_20261123/release_sweep1_traindev \
  --paper-root /work/dwong/test_release_20261212/paper \
  --index /work/dwong/test_release_20261212/paper/results/r1/pilot/C3_sweep_index_20261028T033315Z.json \
  --classification /work/dwong/test_release_20261212/paper/results/r1/evidence/C3_sweep_classification_20261028.json
```

The output root is reused because the test stage has never written there; `sweep1/test` is absent and
`release()` refuses an existing output. The receipt would be
`/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json`.

For `sweep2` (after the sweep-1 receipt), the same root route is available for the authority check:
the tracked copy `docs/r1/reports/s2_audit_20261121/precondition2/C3_sweep2_index_s2ev-20261119-a.json`
has sha256 `b4697c496ca00659b8768afad238ae1bd20e1335597dd6a69cfdc1a23b7460b4`, exactly the index the
traindev receipt bound, and the sealed audit directory stays where it is. `g5` was not prepared or run;
it waits for the T0 receipts and the signed order. If the coordinator prefers a different
paper-root for `sweep2`, that is its call; I did not run it out of order.

## Inherited takeover check

`compute/20261126-00` names kit c1 first and G.1b second; both are closed on `main` (kit c1 record
`docs/r1/reports/tasl_chain_20261122/KIT_C1_DISPOSITION_20261126.md`, merged `166db0eb`; expansion
G.1b `460/460` determinism PASS, merged `cbc86fc5`). `compute/20261126-04` was not applied and neither
was restarted. No stale Compute card is runnable: the only `20261212-*` Compute card is this
release-run card.

## Journal and checks

| Field | Value |
|---|---|
| Intent/submitted 1 | `test-release-diag-20261212a`, deepthought, tmux; session ended, failed before any check (`ModuleNotFoundError: r1`, missing `PYTHONPATH`); log kept at `/work/dwong/test_release_20261212/diag-20261212a/diag.out` |
| Intent/submitted 2 | `test-release-diag-20261212b`, deepthought, tmux; pane pid `2613094`, python pid `2613096`; ended rc 0 |
| Scheduler | `condor_q -submitter dwong`: 0 jobs before and after; no other Compute session |
| Tests | No code changed; no suite was due. `release_prerequisites` T0 and T1 already PASSed at `70ba7fce` in attempt 1 (report 255). The read-only `sweep1_integrity` PASS is this round's check. |
| Independent review | Not applicable to a read-only diagnostic; the STOP itself already needs the coordinator's routing and is now accompanied by this proof. |

**Decided alone:** ran a read-only diagnostic of the corrected root under the release's own integrity
carve-out, recorded it in a detached tmux on deepthought, and did not retry the release. **Not decided
alone:** starting attempt 2, changing the legacy audit root, or running `sweep2`/`g5` before the
sweep-1 receipt.

## Evidence files

`reports/20261212-256-test-release-proof/evidence/`:

| File | sha256 |
|---|---|
| `diag.out` | `e4562d7e171a4e9033472884a9b2de00361ab6dc4b65c005d0dc159b7d03a397` |
| `diag_sweep1_fixcheck.py` | `70ea6f390d735c4ecc42863bea5369d6ff7b437348040f1060dafda5078f7117` |
| `scene_absent.txt` | recorded by this report's evidence run; SHA in `SHA256SUMS` |

The prior attempt's evidence and hashes remain in report 255 on `coord/compute` (`94b05a435`).
