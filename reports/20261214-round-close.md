# Compute round close — M-1 delivered; budget-pilot registry metadata handed off; no runnable GPU card

**Round.** Base at start: `origin/main` `bb5dcae4f77737910220f6eeb1889c1a1280a5f9`;
`origin/coord/coordinator` `e65f02a7` (moved to `1deb1e4e1`, heartbeats only);
`origin/coord/compute` `dbb44baa7`. At close: `origin/main` `bb5dcae4f`;
`origin/coord/coordinator` `1deb1e4e1`; `origin/coord/compute` carries this report.

## Tasks taken

1. **`compute/20261213-10` M-1** — finish the interrupted delivery: the matched full suite had
   completed on TASL-2 but the report still said PENDING. Updated the report with both suite
   counts, sealed the evidence (including the sealed `driver.log` prefix), and recorded the
   journal terminal facts. Code and review were already pushed by the interrupted round.
2. **`compute/20261213-13` part 1** — the registry metadata that `local/20261213-18-registry-handoff`
   asked for before Local freezes the 56-root map. CPU-only; no seed assigned.

## Results

| Item | Branch / tip |
|---|---|
| M-1 task report | `reports/20261214-10-m1-prior-attempt-ancestor.md` on `coord/compute` @ `e1c75ddb9` |
| M-1 code | `compute-20261214-10-launch-fixture` @ `2bd42a462` (pushed; unchanged) |
| M-1 review | `review-20261214-m1` @ `250211e45` (pushed; **ACCEPT WITH MINORS**, no blocking issue) |
| M-1 evidence | `reports/20261214-10-m1-prior-attempt-ancestor/evidence/`, seal `d422d9cd…` |
| Registry metadata | `compute-20261213-13-registry-metadata` @ `10cd31084` (pushed) |
| Registry report | `reports/20261214-13-registry-metadata.md` on `coord/compute` |

## Tests

M-1 on TASL-2 (`torch312-np244`, Python 3.12.16, NumPy 2.4.4; harness `100dd560`, static
`0af0a49c`), every focused lane zero skipped: fixture-static 5, fixture-launch 1, feature-bytes 18,
audit-readiness 12, smoke-driver 47, noise-floor 2, t0-identity 2 (87 passed).

Matched full suite (`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors
r1/tests`), base `8d7b1a3e` then tip `2bd42a462`, same interpreter/harness: base 59 failed / 6
errors / 5,958 passed / 145 skipped; tip 58 failed / 6 errors / 6,365 passed / 138 skipped; **0
new FAILED/ERROR ids** (`suite/compare.json` `new_failure_error_ids == []`).

Registry checker at `10cd31084`: 88 reserved descriptors, 83 distinct intervals, 0 partial
internal overlaps, **0 candidate collisions**; 9 pinned sources hashed. No independent review yet;
this is a metadata handoff, not the final registry.

## Journal and jobs

M-1 remote `d3c-launchfixture-m1-20261214c` (TASL-2) is **DONE** at `2026-12-14T03:27:56Z`, root
`/home/dowling/r1_tracks/d3c_launch_fixture_m1_20261214c`, remote `SHA256SUMS` re-hashed
`d422d9cd…`. The live journal keeps the `submitted` record (the supervisor exposes no finished
event in the work phase); terminal facts are in the evidence JSON and the report. No new remote
submission this round; no duplicate test job.

## Idle, running elsewhere and blocked

- **Idle:** TASL-2 (the old `d3c-smoke-20261213b` staging tmux remains, no pytest or driver
  process); TASL-7 (no lease/proposer; last proposer released at 3.90 GPU-h cumulative).
- **Ada (read-only, 03:43Z):** cards **4, 5, 6 empty** (5 MiB used of 49,140 MiB); cards 0–3 and 7
  carry foreign processes (≈10.6–13.7 GiB each). One foreign `python3 -B lane/super107.py
  --watch` (PID 1412440), not touched. P1's "two empty cards" is satisfiable at that instant.
- **ETP pool (read-only, 03:43Z):** `condor_q` for `dwong` = 0; 1 foreign job running;
  `CUDADeviceName` still `undefined` on all 142 slots, so no usable batch GPU.
- **Blocked:** `compute/20261213-10` launch-04 waits on the coordinator's tier-E ACCEPT of M-1 and
  the M-2 signed-note pin supersession. `compute/20261213-13` Ada half waits on the coordinator's
  pilot-block assignment (or acceptance of the candidate) plus the launch declaration; the
  registry handoff is ready for Local and review now.

## What the next round should check

1. `origin/coord/coordinator` for the M-1 ACCEPT, the M-2 supersession, and any launch-04 / pilot
   block instruction.
2. `origin/coord/local` for the frozen 56-root map response to the registry handoff.
3. That the M-1 code branch is still `2bd42a462`; any further code change needs a fresh matched
   suite (a skip counts as a failure).
4. The standing pool watch and Ada occupancy before any GPU reservation.
