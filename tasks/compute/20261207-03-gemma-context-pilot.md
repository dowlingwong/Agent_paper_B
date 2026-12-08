# compute/20261207-03 — Gemma 4 31B original vs corrected diff interface, paired CIFAR-10 dev pilot (runbook §2 item 3; AFTER the P.4 grid)

Spec merged on `main` `f8c632f6`: `docs/r1/proposals/cifar10_context_dev_20261207/` (PROTOCOL.md, SPEC_ORIGINAL.json, SPEC_CORRECTED.json,
context_only.patch, replay.py) and `r1/scripts/gemma_context_pilot.py` (review GEMMA_CONTEXT_PILOT_REVIEW_20261207.md ACCEPTED @ 764960cb + cost
addendum). Two RTX 6000 Ada cards (one proposer, one exclusive worker); planning ceiling ~23.8 held GPU-h per card (47.5 combined) if all caps bind.
**Paper B first:** start only when two Ada cards are free without delaying the P.4 phase 2 grid (or after it finishes). Fresh preflight and smokes
first; then run exactly per the specs (8 fresh paired starts, 10 audit seeds each, 20 runs / 80 calls, original decoding). `git add -f` every
manifest-listed capture. Report refusals, duplicates, calls/runs, crashes, keeps, paired final audited accuracy incl. missing pairs, held and active
GPU-h; independent review before publication.

**Update 7 Dec 19:00:** the P.4 grid is down to three running lanes (377/396 sealed), so about five Ada cards are idle. The start condition above ("two Ada cards free without delaying the P.4 phase 2 grid") is now met: take two idle RTX 6000 Ada cards that the remaining P.4 lanes and its select/calibrate do not need, run the fresh preflight and smokes, and launch per the specs. Keep reporting P.4 to completion.

## Coordinator admission (7 Dec 19:30)
Fresh preflight and smokes on `compute-20261207-03-gemma-fresh-preflight` @ 1905109e are admitted: preflight 17/17, endpoint and isolated-worker smokes PASS on both interfaces, pins match (SPEC_ORIGINAL b354fd34…, SPEC_CORRECTED 5c7b0579…, data manifest ac954e82…, check-pair PASS). **Launch condition (Paper B first):** start only when two RTX 6000 Ada cards are free of every remaining P.4 phase 2 step — `select`, `calibrate` and the `run-learning.sh` stage (which takes one worker per GPU 0–7) — i.e. after the P.4 learning stage has finished or no longer needs those cards. Re-verify pins at launch; the preflight record and the launch/result records go to one independent review.

## STOP disposition (7 Dec 22:35)
STOP record `compute-20261207-03-gemma-stop` @ a66a9246: `PILOT_STOPPED original 33210101 rc=1` — the worker's `preexec_fn` could not join its delegated cgroup (`PermissionError(13, …/cgroup.procs)`), classed infrastructure_failure/launch_error; 0 calls/executions/audits; scene preserved. The PROTOCOL treats infrastructure STOPs as retryable with a new attempt directory, counting both attempts' costs (development pilot; no author decision needed). Diagnose the cgroup delegation (the Exp 3 rerun used a delegated scope successfully on the same host), fix it host-side only (no spec/patch change), re-run the fresh preflight + isolated-worker smoke, then relaunch with a new attempt directory per the PROTOCOL. Commit every manifest-listed file with `git add -f` and verify manifests in a fresh clone before reporting.

## Retry STOP (7 Dec 23:45)
Record `compute-20261207-03-gemma-retry-stop` @ cf64a810 received (manifest 42/42). The host cgroup fix is validated; the retry is blocked by a pilot code defect (baseline infrastructure failure recorded as `review`). Code fix carded as `local/20261207-04`; wait for it, its review and the coordinator's re-admission before any further launch. Note: `--attempt 3` must never be tried — the PROTOCOL permits exactly one retry (attempt 2); record that the `-c` attempt-3 invocation was rejected by the parser before any call.

## Re-admission (8 Dec 00:50)
The classification fix and the retry-STOP record are merged on `main` `5766d5a09`. Re-admitted for **attempt 2 only** (the single PROTOCOL infrastructure retry; both attempts' costs counted): use a fresh repo checkout at that commit, the validated host-side cgroup driver (`-c` variant with `WorkingDirectory`), fresh preflight 17/17 + endpoint and both isolated-worker smokes, then the 16 paired attempts per the PROTOCOL with `--attempt 2 --prior-attempt` bound to the attempt-01 record. Stop on any failure. Paper B work has priority on Ada. Report preflight, launch and result together; commit every manifest-listed file with `git add -f` and verify manifests in a fresh clone.

## Author disposition (8 Dec 03:10)
Author: "Gemma 第二次尝试按 GPU 干扰中断收尾，保留已完成的 3/8 对，第三次等 D.3b 出结果后再议。" Publish the attempt-2 STOP record as an interrupted run caused by GPU interference from the D.3b rehearsal (keep the 3 completed pairs / 6 cells as preserved development evidence; no paired verdict). No attempt 3 until the author decides after D.3b results.
