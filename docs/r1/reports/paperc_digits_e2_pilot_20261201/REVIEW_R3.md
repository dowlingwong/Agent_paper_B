# Independent review R3 — Paper C digits E2 pilot resource STOP

**Reviewed unit.** `compute-20261201-09-e2-pilot-stop` at
`fb715c1880f409c0b401f45b08abb2dfdba7d8a8` (parent `cf1c0b31a`, merge-base
`53b4c98e8c6137163356ee22be3f163b0eca3f38`, `origin/main`).
**Review branch.** `compute-20261201-09-e2-pilot-stop-review-r3`, based on the new unit tip; this
file is the only addition. The r1 branch (`99ac0ad64`) and r2 branch (`f1629361d`) are untouched.
**Reviewer.** Independent reviewer; did not author the unit or run the pilot. No sealed label value
was read and no relevance estimate was computed.

## R2 precision notes — both fixed

### 1. Full dispatch admission hash

`STOP_SUMMARY.json` now stores the full 64-hex value:

```json
"admission_sha256": "88c9349b3ff6516564a1a115e52034d7f245c3f67f37f252c2827f3a2719b642",
"admission_dispatch_sha256": "45b83b343a0695ecb5f3beafc69e80b5885e928e3c12134c648f280709596cd3",
```

The dispatch-side value is the actual hash of
`/ceph/dwong/paperc_digits_e2_dispatch_20261201/admission.json` (1,547 bytes); the attempt-side
compact copy remains `88c9349b...` (1,251 bytes). Fixed.

### 2. Earlier-failed-wrapper timeline line

`STOP_RECORD.md` line 35 now reads that the failed wrapper `e2-pilot-20261201-a` was followed by
the successful invocation `e2-pilot-20261201-a2` in the same dispatch directory, with admission
`compute_job_id` `e2-pilot-20261201-a`, after the origin was repointed to GitHub at main
`88ff2ec0`. This is supported:

```text
.compute-supervisor/round.json:
  key "e2-pilot-20261201-a"   failed 19:15:29Z; stale clone main 577fadab; no attempt root;
                               zero calls/executions; replaced by key e2-pilot-20261201-a2
                               after repointing origin to GitHub (main 88ff2ec0)
  key "e2-pilot-20261201-a2"  wrapper 1777395, runner 1777447; start 19:16:52Z;
                               attempt 20261201T1430Z-a01; admission sha256 45b83b34...;
                               log .../run_wrapper.log
```

`88ff2ec0` is a real commit, is an ancestor of `origin/main`, and contains the signed note
(`docs/r1/authorizations/paperc_digits_e2_pilot_20261201.md`; the publishing commit `9121fefbd`
is its ancestor). Fixed.

## Substantive r2 checks still hold

- **F1:** `SHA256SUMS` still verifies 13/13 after regeneration; new `STOP_RECORD.md` hash is
  `8a004111...` and new `STOP_SUMMARY.json` hash is `bdda3244...`, both matching the manifest.
- **Seal:** 262 receipt entries, 0 missing, 0 mismatches, 6,340,889 bytes; the output tree matches
  the same receipt with 0 missing/0 mismatches. `STOP.json` is still `33375320...`.
- **Roots and charges:** 20 complete roots (`s54000`–`s54019`), `s54020` partial, 39 not started;
  totals remain 413 manager calls, 412 candidate runs, 21 start runs, 911 audit runs, 1,344 CPU
  executions. Partial root: 12 ledger rows, 13 `llm_call`, 13 `trial_started`, 12
  `worker_started`, one audit record.
- **Cause:** `watcher/close.json` and `watcher/status.json` still match the captures;
  `forward_unavailable`, `forward_ok: false`, `server_model: null`, `checked_utc
  2026-12-01T20:19:33Z`; the runner traceback still ends in `FileNotFoundError:
  /proc/1773104/stat` -> `WindowClosed`. Wrapper `run_done.json` remains rc=1 at `20:20:14Z`.
- **Release:** Ada pids `3885944/3885945/3885947` and `llama-server` are gone; `/health` refuses;
  no 18095 listener; `gpu2.lock` has no holder; GPU 2 is 12,203 MiB with only foreign pids. Mac has
  no 18095 listener and no `e2-pilot-forward-20261201` tmux session.
- **No duplicate/new attempt:** deepthought2 still has only the `20261201T1430Z-a01` output and
  seal trees; `roster.lock` has no holder; no e2 process. The earlier failed wrapper claimed no
  attempt, output, charge, or seal. Ada has no new attempt tree.
- **No overclaim:** the record still states a resource STOP, `relevance unevaluated`, not an
  evidence-validity STOP, and no relaunch authorization. No relevance result, test/evaluation
  partition read, or label value is present.
- **Branch shape:** parent `cf1c0b31a`, merge-base `53b4c98e8`; the unit diff adds 14 files, all
  under `docs/r1/reports/paperc_digits_e2_pilot_20261201/`. No code or signed file changed.

## Verdict

Both r2 precision notes are fixed, the manifest verifies, and the substantive STOP/seal/charge/
cause/release claims still check out. No remaining findings.

FINAL VERDICT: ACCEPTED @ fb715c1880f409c0b401f45b08abb2dfdba7d8a8
