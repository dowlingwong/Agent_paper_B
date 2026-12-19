# compute/20261219-75 addendum 20 — corrected qualification attempt submitted once: HTCondor 760392.0

- **Task ID / base.** `compute/20261219-75` addendum 20 (tier 2 engineering qualification).
  Review diff posted at `coord/compute` `919fc7de05212d79900ebb1373d195d688826cb6` (commit
  `919fc7de0`, 02:34:03Z); **no review arrived within 20 minutes** (checked
  `origin/coord/coordinator`, `origin/coord/infra`, `origin/coord/local`, `origin/coord/writer`
  through 02:55:10Z; heads unchanged). Proceeded under addendum 20. Pause/holder checked:
  `PAUSED` absent; holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` pane `%40` live; queue RUNNING.

## Submitted job (one attempt)

- **Job:** `760392.0` (cluster 760392), journal key `pbc-20261219-75-a100-qual-r2`,
  host `c03-001-175.gridka.de`, kind `htcondor`. Journal `intent` recorded
  `2026-12-19T02:55:23Z`; `submitted` recorded `2026-12-19T02:55:30Z` with remote_id
  `htcondor:760392.0;host=c03-001-175.gridka.de;key=pbc-20261219-75-a100-qual-r2;log=/tmp/pbc-75-check-WePzKD/eng-qual-r2/pbc-20261219-75-a100-qual-r2.log`.
  Submit output: `Submitting job(s). 1 job(s) submitted to cluster 760392.` Verified job ad:
  `ClusterId=760392 ProcId=0 JobStatus=1 RemoteHost=undefined ProbeName=pbc-20261219-75-a100-qual-r2
  RequestCpus=2 RequestGPUs=1 NumJobStarts=0`.
- **Pre-submit reconciliation (02:55:19Z):** `condor_q -submitter dwong` = 0 jobs;
  no job in queue with this ProbeName; `760391.0` history terminal (`JobStatus=4`, `ExitCode=2`,
  `RemoteWallClockTime=447.0`); live `c03-001-175` `slot1@...` Unclaimed Idle, 4 CPUs, 2
  `NVIDIA A100-PCIE-40GB`; `condor_submit -dry-run` passed; fresh remote directory
  `/tmp/pbc-75-check-WePzKD/eng-qual-r2` with no receipt/result from any prior attempt;
  `checks.sha256` and `files.sha256` verify on deepthought; `support.tar` sha256
  `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159` (3,871 members,
  `src/` prefix); all three model source paths present with expected sizes.
- **Fixed job inputs staged:** `replay75.py`
  `15abc1c988662959b7a019e5fa18c83d7089a6b3a6897cff857b6a0e2596a479`; `sidecar_qual.py`
  `14bda6b47ab2e75ddcc500c667828a10211dd3b51e7d9cadca0e323b38934557`; `replay75.jdl`
  `d07e4c642628c6550702782a0891a92a71d97474e69a1cd6984f0bf928fde723`; `replay75.sh`
  `8a9a77073da481795b12288d8c2355435da758677ec569554949e10d36a6462b`; fixture unchanged
  `4c6a0eb4dd24fa5cc23c8e7ae844dd1c69a8a89f548b45688f51e23643bdb3a0`. Same configuration,
  image, build `620d2225c`, bundle v3, model digests, tolerances, pre-spec and fixture; one
  attempt, no automatic retry (`max_retries=0`, periodic hold on restart/budget).
- **Budget:** §4F engineering spent 1,554 s = 0.4316667 GPU-h of 2.0; remaining 1.5683333 GPU-h
  = 5,646 s. This job reserves ≤2,400 s = 0.6667 GPU-h, leaving ≥3,246 s. Actual charge will be
  booked from history at terminal.
- **`-63` untouched and healthy:** read-only check 02:42Z: watcher iteration 61 at 02:36:05Z,
  `complete_attempts=174`, `attempt_dirs=175`, `pair_checks_pass=58`, `pair_checks_nonpass=0`,
  `retried_arms=0`, `stopped_terminals=0`, `pair_hours_used=10.303716215160158` of 243.313125,
  `services_alive=2`, `return_code=null`; tmux continuation/watch/anchor and Mac relay alive;
  relay last `SHARED_VERIFIED` 02:37:54Z for `openml_breast_w__s11100058`. No audit, no outcome
  read, no §4A file/pair/root/service/charge touched.
- **Other blockers/next:** `-76` r2 delivered, Local `-79` pending; TASL-2 unreachable at last
  check (SSH alias/TCP failed); `-77` bounds delivered, pilot waits for Local `-78`, Science
  ACCEPT and PLAN; `-69` v3 delivered; `-68` parked; old STOPs preserved. Next: monitor
  `760392.0` every ≤60 s to terminal, collect `receipt/` (HTTP status/body/exception chains,
  placement check/device counts/profiler events, proposer/forecast/ledger comparisons, timing
  and charge), compute `c` and `N`, verify GPU return and slot release, and report. If it fails
  for the same reason class, stop for the joint root-cause check; no retry. Report slot reused
  clean detached at `919fc7de0`; zero new worktrees/local branches; inherited
  `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged.
