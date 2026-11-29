# Independent review R2 — D.3a driver card-binding fix and live proof (compute/20261129-20)

**Verdict: ACCEPTED WITH MINORS.**

The R1 blocker is closed: all five `captures/*/SHA256SUMS` verify from a clean `git archive` of the
R2 tip, the a01 scene copies are committed, the wrong-card evidence still verifies, and the code is
unchanged from the reviewed R1 driver. The remaining items are record-evidence quality, not
technical defects; the two most important are a cited-but-absent `supplement_preconditions.txt`
(M3) and an a01 log inference that is not distinctive (M2). Neither changes the technical
conclusion, and neither is a seal or wrong-card failure.

| Item | Value |
|---|---|
| Task | `compute/20261129-20` item 1 |
| Base | `origin/main` `fe181bac5055d29e0e3f13543e4a56eb1f4b2871` |
| R2 deliverable | `origin/compute-20261129-20-d3a-driverfix` @ `67ab7906aec39d66902fe8bb4c1127b9c54521e7` |
| Code fix | `65d8f619f5cb6c3b6fde0380080e82dda3b64e69` (unchanged; driver `02505155…`) |
| R2 record commits | `cfa19390` (seals/a01/empty-CVD), `67ab7906` (full-suite capture) |
| R1 review | `fa069b61fa5a9e8ef878c4d2928a46a54f6fe855`, verdict NOT ACCEPTED (seals only) |
| Review branch | `compute-20261129-20-driverfix-review`, new commit on `fa069b61` (R1 retained) |
| Method | clean `git archive` of `67ab7906`; seals/hashes recomputed; no host access; no live rerun |

## 1. Scope and code — PASS

`git diff --name-status fe181bac..67ab7906` touches only `docs/r1/reports/d3a_driverfix_20261129/`
and the already-reviewed driver change. `git diff --name-only fe181bac..67ab7906 -- r1/`,
`-- docs/r1/authorizations/`, and `-- docs/r1/reports/d3a_launch_binding_20261129/` are all empty.
The driver is still `025051551371da01c7335b9873a7b1563b0de95456bf588a2772c82e64cc0402`; no code
change since R1. `bash -n` on `production_driver.sh`, `proof_20261129.sh`, and
`proof_supplement_20261129.sh` all return 0.

## 2. R1 seal blocker — FIXED

From a clean `git archive 67ab7906`, `cd <capture> && sha256sum -c SHA256SUMS`:

| Capture | Entries | Result |
|---|---|---|
| `a01` | 6 | 6/6 OK, rc 0 |
| `refusal_uuid` | 5 | 5/5 OK, rc 0 |
| `refusal_wrongcard` | 15 | 15/15 OK, rc 0 |
| `success_empty_cvd` | 20 | 20/20 OK, rc 0 |
| `success` | 21 | 21/21 OK, rc 0 |

The 10 previously missing gitignored `.log`/`.out` files are committed. The a01 byte copies also
verify (`server.log` `1c47255411d53f5ae24425bff74a7662287548b6b7044dba3ad3e3609db12d74`,
`launch.status` `6c54524b7adba7f5029cdd794c401c03c5ae3b8c717c9f0cfc65906275afd804`,
`STOP.json` `8b7180…`, `endpoint_check_ready.json` `051a97f5…`).

## 3. a01 diagnosis and M2 — diagnosis correct, log inference overstated (minor)

The committed a01 evidence supports the diagnosis:

- `endpoint_check_ready.json` `ok:false`, reason `compute_app_pid: nvidia-smi must list the server
  PID exactly once as a compute process`; `STOP.json` rc 90;
- `launch.status` `cuda_visible_devices=unset`, `driver_rc=90`;
- `server.log` shows `llama threadpool init, n_threads = 48` and no `ggml_cuda`/device line.

The direct evidence is the guard's `compute_app_pid` failure: the server was alive, served the
listener and `/props`, but was not a GPU compute process. On that evidence the CPU-fallback
diagnosis is sound.

**Minor:** the log line is not distinctive. The successful GPU runs' logs
(`success/server.log`, `success_empty_cvd/server.log`, `refusal_wrongcard/server.log`) also show
`n_threads = 48` and no `ggml_cuda`/device line; the older P7/production-route logs likewise lack
a CUDA/device line (they show `n_threads = 8`). The a01 log is consistent with CPU fallback but
does not prove it; §1 should rely on the guard failure and describe the log as consistent, not as
the CPU-fallback proof.

## 4. M3 empty-CVD repeat — PASS, with a missing cited file (minor)

`captures/success_empty_cvd/`:

- `endpoint_check_ready.json` (`8529cc2f…`): `ok:true`, 13/13 checks true, `server_pid 1935952`,
  `compute_app_pid` lists PID 1935952 on `GPU-3719bd35…` (card 7), `compute_app_uuid` the same,
  and `observed_sha256` equals `observed_card7.json`;
- `gpu_binding.json` (`3c5f7859…`): `ok:true`, index 7; `DRIVER_EXIT` 0; `driver.log` shows
  `gpu_binding index=7` and `endpoint_check_pass`;
- `proof_supplement_20261129.sh:25` is `export CUDA_VISIBLE_DEVICES=""`, i.e. the explicit empty
  inherited value; `proof_supplement.out` shows `supplement_driver_rc=0`.

**Minor:** the record (§3.1) says `supplement_preconditions.txt` records the inherited/exported
value, but that file is not committed at `67ab7906` (only `captures/preconditions.txt` and the test
logs are at the captures top level). The capture seal therefore does not record the empty
precondition; only the unsealed proof script and `proof_supplement.out` do. Commit the file (and
seal it) or remove/redirect the citation.

## 5. Wrong-card evidence — PASS

`refusal_wrongcard` seal 15/15. `endpoint_check_wrongcard.json` is `ok:false` with reason
`compute_app_uuid: the server PID must compute on the manifest GPU UUID`, `server_pid 1885882`;
`GUARD_EXIT` 90; `compute_apps.txt` lists PID 1885882 on `GPU-3b36edea…`; `card6_uuid.txt` is that
UUID and `card7_uuid.txt` is the manifest card-7 UUID; `server.pid` 1885882. The guard's `failed`
field is `"guard"` and `compute_app_uuid` is the reason; the record's "`failed: compute_app_uuid`"
describes the reason, not the JSON field (minor precision).

## 6. Full-suite capture — PASS

I independently recomputed the sorted `FAILED`/`ERROR` diff from the committed logs: empty
(`diff` rc 0), 131 failing/erroring tests on each side. Summaries match the record:
`128 failed, 5127 passed, 165 skipped, 3 warnings, 3 errors, 71 subtests passed` at both sides.
Quoted hashes match: `tests_tip.log` `fdf8fc75…`, `tests_base.log` `2713cbcd…`,
`tests_diff.txt` `f7868ce4…`.

**Minor:** `tests_diff.txt` records the "tip" as `cfa19390`, one docs-only commit before the final
tip `67ab7906`. No code changed in that step
(`git diff cfa19390..67ab7906 -- r1/ docs/r1/reports/d3a_production_ada_20261129/production_driver.sh`
is empty), so the result applies, but the record's "at the tip" should name `cfa19390` or the
capture should be re-run at `67ab7906`.

## 7. Honesty, ids, and the other R1 items

- R1's NOT ACCEPTED (seals only) is accurately recorded; R2 is pending; no review is claimed.
- Engineering ids `d3a-eng-driverfix-20261129-a`/`-b` and production id `d3a-prod-20261128-a` are
  separated. The production id remains unconsumed (no a02 run, chunk, campaign or audit).
- **Minor:** the header says the production id is "not recorded or consumed", but the committed
  `run_production_a02.sh:19` writes `production_run_id=d3a-prod-20261128-a` for the unexecuted
  a02 launcher. It is not consumed; clarify "not consumed" vs "named in the unexecuted launcher".
- R1-M4 is documented in §2 (guard is the single authority for lease inode/path; same-card
  different-path is refused at rc 90 before any chunk; no assertion relaxed). PASS.
- R1-M5 is fixed: the record says "diagnosed and fixed", not "reproduced". PASS.

## Remaining minors

1. **R2-M1 (M3 evidence):** `supplement_preconditions.txt` is cited but absent; commit it (and seal
   it) or cite `proof_supplement_20261129.sh:25` plus `proof_supplement.out` explicitly.
2. **R2-M2 (a01 evidence):** the a01 `server.log` line is not distinctive; successful GPU logs
   also lack a CUDA/device line. Rely on the guard's `compute_app_pid` failure; describe the log as
   consistent.
3. **R2-M3 (id wording):** `run_production_a02.sh:19` names the production id; say "not consumed"
   rather than "not recorded", or omit the id from the unexecuted launcher.
4. **R2-M4 (test provenance):** the suite was run at `cfa19390`; the final tip `67ab7906` is
   docs-only. Note the tested commit or re-run at the final tip.
5. **R2-M5 (precision):** wrong-card JSON `failed` is `"guard"`; `compute_app_uuid` is the reason.
6. **R2-M6 (consistency, optional):** `proof.status.log` lacks the supplement line present in
   `proof_supplement.out`; the file appears stale.

## What I could not verify

- The live host run itself (git objects only; no host access).
- The exact a01 inherited value (`empty` is inferred from the guard failure and `unset` label); the
  M3 run does prove the fixed driver works with an explicit empty value.
- The missing `supplement_preconditions.txt`.
- The unexecuted a02 launcher (no a02 capture/run exists in this branch).

## Tests run

```
$ cd <review worktree; r1/ identical to 67ab7906>
$ PYTHONDONTWRITEBYTECODE=1 AR_HARNESS_ROOT=/private/var/folders/.../opencode/harness9bb \
  .venv/bin/python -m pytest -q -p no:cacheprovider r1/tests/test_d3_endpoint_guard.py
22 passed, 1 skipped in 7.31s   (rc 0)
```

`bash -n` passes on the driver and both proof scripts. The focused test file is unchanged
(`6f23da…` at base, R1, and R2; no `r1/` diff).

## Verdict

**ACCEPTED WITH MINORS.** The R1 seal blocker is closed, the wrong-card evidence verifies, the
driver is unchanged and correct, and the live success/empty-CVD/refusal evidence is consistent.
The remaining minors are record-evidence quality (R2-M1/M2 are the important ones); no new code
change or live rerun is required for the acceptance, but the record should be cleaned up before
the a02 relaunch cites it.
