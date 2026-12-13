# Compute 20261213-16 — batch integration accounting blockers I1, I3, N14 (Compute half)

**Task ID.** `compute/20261213-16` (Compute half; I2 is Local's `local/20261213-17`).
**Base SHA.** `origin/main` `e2dc93b4557dfd7091fa43ca967e8bf265786214`; the integrated code base for
this branch is `c3afae7f45c77f5c5f50a72875a16fc4972c6c83` (`local-20261213-12-batch-integration`).
**Deliverable branch.** `compute-20261213-16-batch-accounting-fixes` (pushed).
**Deliverable tip.** `537f87c6b35ddc7db5ee415e945d911f61833818`; fix commits `824dc5a25a413f7e46b3c6bf94cb6554d481118d` and `123a09ee9fcbd6fefe82f6d68f606462af1a0d4d`, plus the test-only `537f87c6b`.
**Report branch.** `coord/compute`, this directory.
**Queue read.** `origin/coord/coordinator` `86372c9f2` (13 Dec 13:14); `origin/coord/compute` `afb9bcd57`.
**Task source.** `tasks/compute/20261213-16-batch-accounting-fixes.md`; tier-E source review
`docs/r1/reviews/BATCH_ADAPTER_TIER_E_REVIEW_20261213.md` §8 (branch `review-20261213-batch-adapter-claude`
`4650d4dcc`).

## Stated before the work

- **Task ID.** `compute/20261213-16`, resumed from the in-progress checkout
  `.compute-supervisor/wt-20261213-16-1797163946` (branch `compute-20261213-16-batch-accounting-fixes`
  at `c3afae7f4` with ten uncommitted batch files). No new deliverable checkout was started for the
  same task; the report has its own clean checkout at `origin/coord/compute`.
- **Base SHA.** `origin/main` `e2dc93b45`; branch base `c3afae7f4` (the integrated batch tip that the
  coordinator asked to fix). The worktree was already based on it.
- **Next action.** Resume the uncommitted `I1`/`I3`/`N14` implementation, verify it against the
  tier-E review's three findings, commit it, run the batch tests, obtain the card's real tmux
  GPU-hour reconciliation and the reviewer's end-to-end, get a fresh independent review, collect the
  matched full suite, and report.

## Result (five lines)

- **The Compute half is delivered** on `compute-20261213-16-batch-accounting-fixes` at
  `537f87c6b`: hard cap/disk refusals now freeze with their exact reason and reservation; a genuine
  busy lane or failed probe is a bounded transient block that freezes after five consecutive
  refills; the wrapper and host probe measure device time over the whole child session; a failed
  card probe is recorded as `no_sample`, never as a measured zero; a present-but-unprojectable
  driver sidecar freezes and preserves evidence while a genuinely absent sidecar still synthesizes
  the infrastructure stop.
- **339 batch tests pass** (`339 passed in 7.61s`, `evidence/batch-tests-339.txt`) against 316 on
  base `c3afae7f4` — 23 new tests, no base failure. A fresh independent reviewer returned
  **ACCEPTED WITH MINORS** on `824dc5a25`; the two actionable minors were fixed in the delta
  `123a09ee9` and re-reviewed; the reviewer's follow-up test-gap minor was closed by the test-only
  `537f87c6b` (`## Independent review`).
- **Real host reconciliation PASS on TASL-7** (RTX 4090, `GPU-ab72fb4a…`): the wrapper measured
  `0.009475` GPU-h for the whole grandchild process session, the independent host probe measured
  `0.008433` GPU-h, a `3.751 s` sampling gap, and `receipts.reconcile_charge_lower_bound` accepts the
  terminal charge above the observed bound. Engineering use ≈ `0.0095` GPU-h, far under the 1 GPU-h
  cap in the card.
- **The reviewer's two-checkout end-to-end passes with consistent non-zero caps** (`main`: 5/5
  verified, one retry, takeover, three hash-linked batch closes, no freeze). With the generator's
  default caps it now **freezes on tick 2 with the exact CPU-hour cap reason** instead of the old
  59-tick silent stall; the full generator-default pass still needs Local's I2.
- **Matched full suite:** base `c3afae7f4` then tip `537f87c6b`, same Python 3.11.5 / pytest 7.4.0 /
  `AR_HARNESS_ROOT=…/harness-0af0a49c`, the two environment-dependent ignores used by the prior
  matched runs. **Status: RUNNING at report time**; the next round collects
  `.compute-supervisor/suite-16-20261213/` (`base.status`, `tip.status`, `suite-base.txt`,
  `suite-tip.txt`). No suite result is claimed yet.

## Fixes

| Finding | Fix | Regression tests |
|---|---|---|
| **I1** hard cap / disk refusal stalled silently | `receipts.Verdict` gains `transient`; `Monitor._admit` runs `cap_admission` and `disk_admission` **before** the busy-lane check, and a non-transient refusal calls `ledger.freeze(reason, unit=key, detail={problems,reservation})` on the first refill. Only a busy card, a failed disk probe or a failed GPU probe is transient; the streak is durable in the ledger (`transient_blocks`) and freezes at `TRANSIENT_BLOCK_TICKS=5` consecutive refills. | `test_cap_reached_freezes_on_the_first_refill`, `test_disk_shortfall_freezes_without_submitting`, `test_cap_admission_freezes_and_reserves_in_flight_charge`, `test_transient_gpu_busy_block_does_not_freeze_but_does_after_the_bound`, `test_transient_block_bound_survives_a_monitor_restart`, and (delta) `test_busy_lane_does_not_mask_a_breached_hard_cap`, `test_busy_lane_does_not_mask_a_disk_shortfall` |
| **I3** GPU hours came from an env var defaulting to 0, and the probe credited only the direct child | `wrapper.py` now records `child_sid`/`child_pgid` and samples `nvidia-smi` compute PIDs against session/process-group membership for the whole child tree; an absent `BATCH_GPU_HOURS` no longer means zero (only an explicit value overrides). `charge.py` accumulates a both-ends host lower bound over the same session membership. A failed card probe returns `None`, is stamped `gpu_hours_source="no_sample"`, and `Monitor._collect` freezes a GPU unit carrying it. | `test_wrapper_counts_a_driver_only_child`, `test_wrapper_counts_a_grandchild_holding_the_card`, `test_wrapper_counts_the_first_observed_interval`, `test_wrapper_reports_measured_session_gpu_hours`, `test_wrapper_explicit_gpu_hours_override_wins`, `test_host_charge_probe_credits_a_driver_only_child`, `test_host_charge_probe_credits_a_grandchild_holding_the_card`, plus the delta `no_sample` tests |
| **N14** a present-but-unusable sidecar became a zero-resource “no child started” stop | `interop.InteropReceiptAbsent` is split from `InteropError`; only an absent sidecar on an adapter-verified infrastructure terminal may synthesize the stop, while a present sidecar that cannot be projected freezes and leaves the evidence untouched. | `test_present_but_unprojectable_sidecar_freezes_and_preserves_evidence`, `test_absent_sidecar_still_synthesizes_an_infrastructure_stop` |
| Reviewer minor 1 (delta) | Hard cap/disk verdicts precede the transient lane, so a breached cap or disk shortfall is the freeze reason even when the card is also busy. | the two `busy_lane_does_not_mask_*` tests |
| Reviewer minor 2 (delta) | A failed probe is no longer a measured zero; the direct child is still a valid fallback when only `ps` session enumeration fails. | `test_charge_marks_a_failed_probe_as_no_sample`, `test_wait_returns_none_when_no_card_sample_succeeds`, `test_wait_falls_back_to_the_direct_child_when_member_probe_fails`, `test_unit_on_card_is_unknown_when_the_app_probe_fails`, `test_no_sample_gpu_measurement_freezes_instead_of_measured_zero` |

The wrapper still records a measured `0.0` when the card is sampled successfully and the session is
simply not on it (a CPU-only or not-yet-allocated process); that is a measurement, not a failure.

## Real tmux host run showing GPU-hour reconciliation

| Item | Value |
|---|---|
| Host / card | TASL-7, RTX 4090 24,564 MiB, `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`; card empty at start (48 MiB display, no compute apps) |
| Session / intent key | `batch-gpucheck-20261213b03` (journal: `intent` then `submitted`, remote id `tmux:… pane %0 pid 3229188`) |
| Run root | `/home/dowling/r1_tracks/batch_gpucheck_20261213b/run-b03` |
| Command | `python -m r1.batch.wrapper --gpu-uuid … -- /bin/bash runner.sh`; `runner.sh` starts `burn.py`, so the GPU process is a **grandchild** of the wrapper (40 s of `torch` matmul) |
| Wrapper terminal charge | `gpu_hours = 0.009475`, `gpu_hours_source = nvidia_smi_session`, `cpu_hours = 0.009044`, `wall_seconds = 34.151`, `exit = 0` |
| Independent host probe | `gpu_seconds = 30.360`, `gpu_hours = 0.008433` |
| Reconciliation | `wrapper 0.009475 ≥ probe 0.008433`, delta `3.751 s` (inside one 5 s sampling interval); `receipts.reconcile_charge_lower_bound` → `ok=true`, no problems |
| Code hashes on the host | `wrapper.py be479288d8…`, `monitor.py 7aed0ebf96…`, `charge.py 6b99bed96d…`, probe `472ad3a9…`, burn `12062dcb…` (the code files are unchanged by the test-only `537f87c6b`, so they equal both `123a09ee9` and the tip) |
| Receipt hashes | `status.json 91b598d7…`, `probe-b03.json 951ef67a…`, `driver-b03.sh bd9c3a8b…`, `runner.sh 964a0befe…` |

The earlier `824dc5a25` attempt `batch-gpucheck-20261213b`/`b02` gave the same result
(`0.009475` vs `0.008432`); it is kept in `evidence/gpucheck-b03/b02-*`. `b01` is a preserved
operator-error scene: the driver passed an absolute path containing spaces as the script argument, the
wrapper refused (rc 74) before any child or GPU use, and the session was killed; no retry of that
command was made.

## Reviewer's end-to-end

- **Consistent, non-zero caps:** `main` scenario, 5 roots, size 2, two lanes, a SIGKILLed monitor and a
  restart from a second checkout, one lost acknowledgement and one retry — **5/5 verified**, 6 real
  starts (5 + 1 retry), `takeover=true`, three hash-linked closes, `frozen=null`. Charges are non-zero
  (`cpu_hours` from `rusage`); `evidence/e2e/e2e-main-delta-phaseb.json`.
- **Generator-default caps:** after the I1 fix the run now stops on **tick 2** with
  `admission refused: CPU-hour cap: 7e-06+0.0 > 0.0` (`root-0` verified, `root-1` retry-pending),
  instead of the old 59 identical `blocked_cap` events over 60 ticks. This is the intended I1
  behaviour; a full generator-default pass also requires Local's I2 (caps derived from the Local
  budget), which is out of this branch's scope.

## Tests

- **Batch set:** `PYTHONDONTWRITEBYTECODE=1 python3.11 -m pytest -q -p no:cacheprovider
  r1/tests/test_batch_*.py` → **339 passed** at `537f87c6b`; **316 passed** at base `c3afae7f4`
  (the 23 new tests are listed above).
- **Reviewer mutation checks:** reverting the I1 hard freeze fails 3 monitor tests; reverting N14 to
  the base catch-all fails the present-sidecar test; removing wrapper session accounting fails the
  measured-session test; making the host probe direct-child-only fails the grandchild test; the two
  delta mutations (gate order, `no_sample`) fail their new tests.
- **Matched full suite:** base `c3afae7f4` then tip `537f87c6b`; **RUNNING** (detached, job script
  `.compute-supervisor/run-suite-16.sh`, driver PID recorded in the round). Captures
  `suite-base.txt` / `suite-tip.txt`; the next round compares the sorted failure/error node-ID lists
  and records the counts here.

## Independent review

- **First review** (`review-16`, fresh agent, branch checkpoint `824dc5a25`): **ACCEPTED WITH MINORS**;
  no blocking findings. It confirmed the three behaviours and that each regression test fails when
  the fix is reverted. Minors: busy lane masking a hard cap/disk reason; a failed probe recorded as a
  measured zero; the host lower bound resetting across a monitor restart; driver-declared resources
  not cross-checked; a symlinked sidecar treated as absent; several test gaps; and no real host run in
  the commit (this report supplies it).
- **Delta review** of `824dc5a25..123a09ee9` (minors 1 and 2): **ACCEPTED WITH MINORS**, no new
  blocking findings; the pair `824dc5a25`+`123a09ee9` is acceptable to merge as inert code. It
  verified the hard cap/disk reason, the `no_sample` path, the `env_override` path, a successful
  measured zero, and a CPU-only unit not freezing; mutation checks failed the new tests. Its one new
  test-gap minor (the real `_compute_app_pids` failure return) is closed by the test-only
  `537f87c6b`; the remaining new minors are the residual items below.
- **Not claimed:** the card's “driver-declared resources cross-checked against process counters” and
  “reconciliation not only a lower bound” are not implemented; these remain pre-live-stage gaps. The
  matched suite is not finished. I2 is Local's half.

## Hashes (tip `537f87c6b`)

```
batch/adapter.py      d432b201f45b46a94e6a8d47424d75b574b2e7ee59923cc2b53aad567e0e1076
batch/charge.py       6b99bed96d5e7d17f8a53f55700e420ab17d5b81744676e06af96d0f49f1e02b
batch/interop.py      47c823211abbc0ba3863b1970132d0f1f591af82ed4ac1d26761fd4e217b88ce
batch/ledger.py       2663d79674f1202870d28ef95db02f3a90fe9f97680f0b84002b3e77928153d3
batch/monitor.py      7aed0ebf96e5ccde7fbb6db013e55d23e0d270057221a8b2d1ec7992de80925b
batch/receipts.py     cd628016acaacc1169ebb0d70726a0c72c163fd7d63afe93b1c60754eb2f0142
batch/wrapper.py      be479288d87564e64600806a08bdc404bd96dbfb1a34086e036438612ea77818
tests/test_batch_gpu_accounting.py 51c3c2f9f38e3d8ff14dbf37699f924e6f5a1bcf4ca96d07c2c16970db782b96
tests/test_batch_monitor.py        ad9a8d8a1dcd7a0e408188e0c5d85310d437ca3dbf1623a2684262435c5e156d
tests/test_batch_integration.py   89f19e7b30ea89049abdbb27e10bef2299a3e4e6565b432b95199bb0102bd545
```

## Decided alone

Resumed the prior round's uncommitted work rather than restarting it; preserved its code and
attempt receipts. Ran the real GPU check as a fresh attempt (`b03`) after syncing the delta code,
kept the `b01` operator-error scene and the `b02` result, and did not resubmit either. Fixed the two
actionable review minors in a delta commit and sent them back to the same fresh reviewer. Kept I2 out
of scope (Local's half). Added the reviewer's requested test for the real `_compute_app_pids`
failure return as a test-only commit, so no code behaviour changes after the delta review. Kept the M9-specified interpreter/NumPy pins and did not touch the gate, C1,
D.3c or storage scenes.

## Next / running elsewhere / blocked

- **Running now (this report's only long job):** matched full suite, base then tip, detached; collect
  `.compute-supervisor/suite-16-20261213/{base.status,tip.status,suite-base.txt,suite-tip.txt}` and
  compare failure/error IDs. No remote job is running on any host after `b03` (TASL-7 tmux server
  stopped; card empty at end).
- **Pending dependency:** Local `local/20261213-17` (I2) for the full generator-default e2e; the
  coordinator's tier-E delta review of `537f87c6b`; and the matched-suite result.
- **Next ready Compute cards after this:** `compute/20261213-14` (read-only remote storage inventory;
  prior data is in `.compute-supervisor/storage-14/`), `compute/20261213-13` (budget-pilot readiness
  on Ada), `compute/20261213-09` phase B (blocked on the coordinator's PLAN-sync go line),
  `compute/20261213-10` phase 2 (blocked on the D.3c launch-binding addendum), and
  `compute/20261213-08` (gate rerun after the Local fix). None was run in this round.
