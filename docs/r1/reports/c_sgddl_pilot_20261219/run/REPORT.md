# compute/20261219-77 addendum 13 — C SGD-DL 64-root pilot COMPLETE on TASL-7 (one invocation)

- **Task ID / base.** `compute/20261219-77` addendum 11 (pilot submission/report addendum 12),
  base `origin/coord/compute` `c1ae3e86e3cadc8148d6a7aa4687c487aa88762f`, coordinator
  `222fea31fb67969a8cc111617f39d99f99201a05`, research `main`
  `3c2aeae8bccafa124b7fd19142f0010e8a2bc41a` (`R1-C-SGDDL-PILOT`). **Pause/holder checked:**
  `PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; `COORDINATOR` names the
  same holder; pane `%40` live; queue RUNNING. **-63 first and untouched:** handoff updated to
  watcher iteration 86 at `2026-12-19T06:46:31Z` (240 complete attempts, 80 pairs, 14.4775
  pair-h used of 243.313125; 0 nonpass/retried/stopped; services alive, no wake).

## Result (five lines)

- **PASS — 64/64 planned roots complete eligible, one invocation, no retry/resume/replacement.**
  Job/run ID **`pbc-20261219-77-pilot-01`**, host `tasl7`, tmux session exited rc 0, scratch
  `/home/dowling/r1_tracks/pbc-20261219-77-pilot-01`. Wrapper `status=COMPLETE`,
  `returncode=0`, elapsed `866.973692 s`, child PID `982819`, no STOP/STOP_WRAPPER; verifier
  rc 0, `classification_ok=true`: complete `[0..63]` (64 eligible, 0 empty, 0 interrupted,
  0 unstarted), `interrupted_scored=false`, errors `[]`.
- **Raw-trace manifest published.** `trace_manifest.json` file sha256
  `4577996050c30cf03d7d43b81897e0c761f7449a50f1582213c8317e5b6ca7a3`; internal
  `files_sha256` `4e59980d4164c83bd0386ab845f691968c21850263a9054ec8fbe990653a6770`
  (1,731 files, 64 roots); raw output tree on TASL-7 has 1,731 files, 164,716,231 bytes,
  sorted tree digest sha256 `580d113c64a8da6ebcbaa52b515d2803db39bc99cc7ce61bfa1d7397469d5fc9`.
  Raw tree retained at `/home/dowling/r1_tracks/pbc-20261219-77-pilot-01/out`; no outcome
  values were read here beyond verifier classification metadata.
- **Deployment/admission/inputs unchanged and verified.** Deployed HEAD
  `395783f8d43a9c5d87d6ddd41cc095f15c4a5abe`; fetched `origin/main`
  `3c2aeae8bccafa124b7fd19142f0010e8a2bc41a`; PLAN commit
  `3c2aeae8bccafa124b7fd19142f0010e8a2bc41a` sha256
  `2038aa642434301ab47d0bfe10b792c3f5cb4a81ddd69a9890d94ba3a9803340`; wrapper
  `e442373d7c5b42c741759a862daa7499ea46c3073192c2db3bfe80f253539337`, verifier
  `ab99002b98434d56b73b46acc7d9dcbdf1abb1fd4a4d5b6b503f0c86480d28be`, pilot
  `7cb9b75711c8c64153f5971da2125677b75d8c0f2d6b46c826af5f0ba13c26d2`, restore
  `9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d`. Admission v3
  `checked_utc` `2026-12-19T06:39:53Z`, flags false, four D.3c cases all `REVISE` verified
  against staged inbox manifest
  `7cd70cce075fe706e8055305f2b3f8b726f344b6a6a03e4bbdfc30d5047abb66`; wrapper admission
  ok/ok. Training-only CIFAR-10 copy: 5 files, 155,178,342 bytes, staging wall `0.636353 s`;
  MD5/SHA-256 verified; no test_batch/batches.meta/symlink. Resource checks: GPU
  `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`, 24,025 MiB free, 0 foreign compute apps;
  CPUs 4–7 lock + gpu0 lock held then released; 60,744 MiB available; 307 GB free; cgroup
  `MemoryMax=8G`, `MemorySwapMax=0`; 1,800 s timeout, 1,830 s watchdog.
- **Whole-lease charge and remaining C §4E balance.** Lease acquisition
  `2026-12-19T06:39:49Z` → release `2026-12-19T06:54:20Z`: held `870.406399711 s` =
  **0.241779555475 GPU-h** (includes deployment verify 1.99 s, CIFAR staging 0.636 s, wrapper
  invocation 866.974 s, verifier/closure). Prior booked `0.017873252` (qualification) →
  total C §4E used **0.259652807475 GPU-h** of 2.25, remaining **1.990347192525 GPU-h**.
  Worst-case admission bound 0.508333 GPU-h was not exceeded. No paid API/external calls.
- **No STOP, no retry, no resubmission.** Sessions/processes ended; no TASL-7 tmux session or
  own process remains; GPU compute-app count 0; both lock files free. D.3c PLAN freeze remains
  until Coordinator records terminal record; `-63` untouched. No HTCondor submission.

## Changed inputs, decisions, delivery and next

- **Changed inputs during round:** `-77` addendum 11/PLAN `R1-C-SGDDL-PILOT`; D.3c PLAN
  freeze; Science ACCEPT r6; `-63` watcher iteration 86; `-75` addendum 27 (separate report
  already pushed at `c1ae3e86e`).
- **Decided alone:** launched once from fresh scratch with exact wrapper/verifier bytes and
  admission v3 regenerated on TASL-7; charged whole lease including staging/closure; kept raw
  output and all metadata on TASL-7; did not read or summarize outcomes; updated the `-63`
  live handoff.
- **Review verdict:** none requested here; Coordinator independently recomputes Class A/B
  frozen fields and requests Local scoring/report and one Science result verdict. No
  acceptance or claim is made here.
- **Delivery / slots:** report, artifacts and `-63` handoff update pushed from detached HEAD of
  reused slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  (base `c1ae3e86e`) to `HEAD:refs/heads/coord/compute` without force; advertised SHA verified.
  **Zero new worktrees/local branches created;** worktrees **321/32** (full, inherited excess),
  local branches **24/20** (over-limit inherited); no prune/delete/detach of another worker.
  Inherited worker-home local name `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged. Remote task branches:
  `compute-20261219-75-b4f-launch-binding` @ `46eb604328dea08f111faba172193af966d1f3bd`;
  `compute-20261219-76-d3c-budget` @ `d791ec17e82099bcf9d89388f2e693aab96586c8`.
- **Next:** Coordinator recomputes frozen fields from raw traces then Local scores/writes;
  `-75` addendum 27 pushed (Local `-80` review next); `-76` waits Local; `-63` continues first.
- **Artifacts:** `reports/20261219-77-addendum-13/` contains classification, trace manifest,
  wrapper receipt, deployment/staging/resources/lease metadata, logs and `SHA256SUMS`.
