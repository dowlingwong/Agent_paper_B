# compute/20261219-77 addendum 12 — C SGD-DL 64-root pilot submitted once on TASL-7

- **Task ID / base.** `compute/20261219-77` addendum 11 (released). Fetched
  `origin/coord/coordinator` `222fea31fb67969a8cc111617f39d99f99201a05` (release card; D.3c PLAN
  freeze recorded at `a275df6dcf35bec7ed287876aa360adcc1688068`), `origin/main`
  `3c2aeae8bccafa124b7fd19142f0010e8a2bc41a` (`R1-C-SGDDL-PILOT`), base
  `origin/coord/compute` `798a5b89b26889fc67c95ffea1c6bebb12fb67d2`. **Pause/holder checked:**
  `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` =
  `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same holder; tmux pane
  `%40` live (`claude`); queue RUNNING. **-63 first and untouched:** watcher line
  `2026-12-19T06:26:28Z` iteration 84 (234 complete attempts, 78 pairs, 14.1436 pair-h);
  sessions unchanged.

## Result (five lines)

- **Submitted once.** Job/run ID **`pbc-20261219-77-pilot-01`**, host `tasl7`, tmux session
  `pbc-20261219-77-pilot-01`, pane `%0`, pane PID `982701`, scratch
  `/home/dowling/r1_tracks/pbc-20261219-77-pilot-01`, log `pilot.log`. Durable journal intent
  then submitted recorded with the same key; state RUNNING at 06:39:53Z (child PID `982819`).
  **No retry/resume/replacement.**
- **Deployment verified.** Deployed repo HEAD = `395783f8d43a9c5d87d6ddd41cc095f15c4a5abe`;
  fetch `origin/main` = `3c2aeae8bccafa124b7fd19142f0010e8a2bc41a`; PLAN commit
  `3c2aeae8bccafa124b7fd19142f0010e8a2bc41a`, PLAN sha256
  `2038aa642434301ab47d0bfe10b792c3f5cb4a81ddd69a9890d94ba3a9803340`. Wrapper
  `e442373d7c5b42c741759a862daa7499ea46c3073192c2db3bfe80f253539337`, verifier
  `ab99002b98434d56b73b46acc7d9dcbdf1abb1fd4a4d5b6b503f0c86480d28be`, pilot
  `7cb9b75711c8c64153f5971da2125677b75d8c0f2d6b46c826af5f0ba13c26d2`, restore
  `9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d`; all verified on TASL-7.
- **Admission v3 passed immediately before launch.** `checked_utc` `2026-12-19T06:39:53Z`,
  `d3c_stage_accept=false`, `d3c_plan_row=false`, all four current D.3c Science cases `REVISE`
  and verified against the staged authoritative Science inbox (57 cases), manifest
  `7cd70cce075fe706e8055305f2b3f8b726f344b6a6a03e4bbdfc30d5047abb66`; wrapper admission
  `ok`/`ok`.
- **Inputs and lease verified.** Training-only CIFAR-10 copy (`data_batch_1..5` only; MD5 and
  SHA-256 verified; no `test_batch`, no `batches.meta`, no symlinks; staging
  `1.650... s` measured inside lease). GPU
  `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`, 24,025 MiB free, 0 foreign compute apps; CPUs
  4–7 locked (`cpus-4-7.lock`), GPU lock `gpu0.lock` held; MemAvailable 60,744 MiB; disk free
  295 GiB; cgroup v2 `MemoryMax=8G`, `MemorySwapMax=0`, task timeout 1,800 s, watchdog
  1,830 s. Attempt ledger empty; remaining C §4E balance `2.232126748` GPU-h (booked
  `0.017873252`, worst-case bound 0.508333 ≤ 2.25).
- **Outcome not yet read.** The wrapper is RUNNING with 64 planned roots; after it finishes,
  Compute runs the verifier, publishes raw-trace manifest, classification, receipts and
  whole-lease charge. No outcome values were read at submission. No HTCondor submission;
  `-63` unchanged.

## Changed inputs, decisions, delivery and next

- **Changed inputs:** `-77` addendum 11 and D.3c PLAN freeze at coordinator `222fea31f`/`a275df6dc`;
  Science ACCEPT r6; PLAN `R1-C-SGDDL-PILOT` on main `3c2aeae8b`.
- **Decided alone:** launch in a fresh scratch directory with the committed wrapper/verifier
  bytes, staged Science inbox read-only, admission v3 regenerated on TASL-7 from the deployed
  repo's fetched `origin/main` and the staged inbox; whole-lease charge starts at lock
  acquisition; stage CIFAR inside the lease; no change to pins, stage request or D.3c freeze.
- **Delivery / slots:** pushed from detached HEAD of reused slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  to `HEAD:refs/heads/coord/compute` without force; advertised SHA verified. Zero new
  worktrees/local branches created; worktrees 321/32 (full, inherited excess), local branches
  24/20 (over-limit inherited); inherited worker-home local name
  `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged.
- **Next:** wait for the one invocation to finish; run verifier, preserve all evidence, publish
  manifest and whole-lease charge; no retry. `-75` addendum 27 code branch
  `compute-20261219-75-b4f-launch-binding` @ `46eb604328dea08f111faba172193af966d1f3bd` was
  pushed (canonical `d3c_audit_isolation.py` `f7468b4f…`, 15 affected tests; report follows);
  `-76` waits Local; `-63` continues first.
- **Artifacts:** `reports/20261219-77-addendum-12-launch/` with `SHA256SUMS`.
