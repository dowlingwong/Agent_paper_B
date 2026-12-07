# Gemma 4 31B context-only diff pilot — STOP at the first baseline (compute/20261207-03)

**Task ID.** `compute/20261207-03` (Gemma original-vs-corrected diff interface, paired CIFAR-10
development pilot; runbook §2 item 3).
**Base.** `origin/main` `042623a94`; card `origin/coord/coordinator` `386a6349b`.
**Host / run root.** Ada (`ucrtasl`, user `zli538`),
`/data1/zli538/paperb_gemma_context_20261207/launch-20261207`.
**Status.** **STOP** (infrastructure, at the first shot); scene preserved; no campaign value.

## Result (five lines)

- **STOP at the first paired shot.** `PILOT_STOPPED original 33210101 rc=1` at
  `2026-12-07T20:49:26Z`; the driver stopped before any second shot, so 1 of 16 attempt dirs
  exists and 15 intended shots were never started.
- **Cause: the worker could not join its cgroup.**
  `AR_RUNNER child setup failed: PermissionError(13, 'join
  …/gemma-context-launch-cg-20261207.service/ar_s000_baseline_1201442_198354571/cgroup.procs:
  Permission denied')`; the baseline is recorded as `infrastructure_failure` / `launch_error`.
- **No campaign value exists.** `search` calls 0, valid 0, parsed 0, executed 0, crashes 0,
  `audit_runs` 0; the single baseline run has `value: null`; no proposal, label or evaluation
  value was read.
- **Everything before the shot passed.** Fresh checkouts, cgroup, server `SERVER_READY`,
  preflight `original` and `corrected` PASS, endpoint smoke PASS, server receipt, `check-pair`
  and the 729-distinct-seed check all passed; the pins match the admitted preflight.
- **Cost ≈ 0.01 held GPU-h** (server up 33 s on GPU 5; worker lease 2.1 s on GPU 6; 0 calls).

## Timeline (`logs/launch.log`, 79 lines)

| Time (UTC) | Event |
|---|---|
| 19:24:56 | `LAUNCH_START`; `WAIT_LEARNING` (P.4 learning stage) |
| 20:48:26 | `P4_LEARNING_DONE DONE learning …` |
| 20:48:27 / 20:48:48 | `WAIT_GPUS` / `GPUS_FREE` |
| 20:48:48–51 | fresh `repo` and `harness-original` / `harness-corrected` checkouts at `cbf7a003`; both patches applied; `CHECKOUTS` |
| 20:48:51–53 | `CGROUP`; `SERVER_START` (pid 1199641), GPU 5 |
| 20:49:04 | `SERVER_READY`; `PREFLIGHT`; `PREFLIGHT_original_PASS`; `PREFLIGHT_corrected_PASS` |
| 20:49:09 | `SMOKE`; `SMOKE_PASS`; server receipt `9c0c52c4…` |
| 20:49:22 | server receipt written (model file hash, q8_0 K/V, ctx 32768, thinking off) |
| 20:49:23 | `SHOT_START original 33210101` (worker GPU 6) |
| 20:49:26 | `SHOT_DONE original 33210101 rc=1`; `PILOT_STOPPED original 33210101 rc=1` |

`logs/launch.status` is `EXIT=1 STEP=original/33210101 2026-12-07T20:49:26Z`. The driver then
stopped the server and the cgroup; a read-only process check found no `llama-server`, `gemma`
or driver process left.

## Diagnosis (read-only; no repair attempted)

The failure is in `trackg`'s isolated-worker launch: the parent creates
`ar_s000_baseline_1201442_198354571/` under the delegated user-service cgroup, and the child's
`preexec_fn` cannot write its pid to that child's `cgroup.procs` (EACCES). The run record still
reports `cgroup.migration_possible: true`, `nsdelegate: true`, `euid: 1008`, and
`worker_sandbox.effective: true`; the failure is the join, not a missing sandbox.

This is a **host-state/infrastructure** failure, not a model or proposal result. The same
isolated-worker and endpoint smokes passed in the admitted fresh preflight at 19:30, so the
condition changed after the P.4 learning stage (which used systemd/cgroup scopes on the same
account). A fix belongs in the host driver's cgroup delegation/ownership handling, or in the
worker launcher; it must be reviewed before any new attempt. **Nothing was waived, patched or
rerun**, and the pinned harness `cbf7a003`, the two specs and the data manifest are unchanged.

## Evidence

| File | Content |
|---|---|
| `logs/launch.log`, `logs/launch.status` | full timeline and final exit |
| `logs/attempt-original-33210101.out` | traceback of the first shot |
| `attempts/gemma4_31b-33210101-original-r1/attempt.json` | zero counts, stop kind/text, occupancy, runtime hashes |
| `…/search/campaign_ledger.jsonl` | one baseline entry, `decision: baseline_failed`, `value: null` |
| `…/search/s000_baseline/run.log` | `AR_RUNNER child setup failed: PermissionError(13, … cgroup.procs …)` |
| `…/search/s000_baseline/run_record.json` | full run record, `infrastructure_failure` / `launch_error` |
| `lease.jsonl`, `worker_charges.jsonl` | GPU 6 start/end at 20:49:24–26Z, no other processes |
| `preflight/`, `smoke/`, `servers/gemma/` | both preflights PASS, endpoint smoke, server receipt and command |
| `logs/check-pair.out` | 729 distinct seeds, neither spec collides with prior assignments |

The server receipt records model file `2959c1b0…` (`google_gemma-4-31B-it-Q4_K_M.gguf`, revision
`619aca75`), binary `4abcf320…`, q8_0 K/V, `context_tokens 32768`, `thinking false`, and
`worker_gpu_uuid GPU-3b36edea…`.

## Review verdict

**No independent review yet.** This STOP record is evidence-only; the coordinator should route
it with the Gemma pilot's review set. No publication or retry is requested here.

## What happens next

1. Coordinator: a fix card for the cgroup join (host driver / worker launcher), reviewed before
   any new attempt; a retry would be a **new attempt directory**, not a resume of this scene.
2. The Gemma pilot has no result and contributes no Paper B evidence; the P.4 learning readout
   is a separate record (`p4_phase2_learning_readout_20261207`).
3. This scene stays preserved on Ada; no process is running and no data was removed.

## Decided alone

Stopped the line at the driver's `PILOT_STOPPED` and preserved the scene rather than patching the
cgroup or widening the run; exported only launch/preflight/receipt/ledger records (no code tree,
no `work/` data, no label body); and reported the failure as infrastructure, leaving the fix and
any retry authorization to the coordinator and an independent reviewer. No signed binding, spec,
pin, seed, budget or host rule was changed.
