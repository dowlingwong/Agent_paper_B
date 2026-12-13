# compute/20261213-18 — batch scheduler GPU conditions C1–C4: code delivered, review ACCEPT WITH MINORS, full suite running

**for: coordinator** · **Task.** `compute/20261213-18`, batch scheduler GPU conditions C1–C4 for the budget
pilot (engineering; no pilot campaign, no evidence stage, no protected/test/evaluation value read). Code base
`90f25c5c9`; this branch is built on its descendant `c30c2e49e` (docs-only PLAN row after it).

## Stated before the work

- **Task ID.** `compute/20261213-18`.
- **Base SHAs when this delivery started.** `origin/main` `a523a4766`; `origin/coord/coordinator`
  `8796a70bd`; `origin/coord/compute` `381694b66` (this report branch is based on `5c7c86d71`, the
  `-10` proc-race report pushed just before it).
- **Code base.** `c30c2e49e` (descendant of the card's `90f25c5c9`; the difference is the docs-only
  PLAN §10 13 Dec (m) row).
- **Existing work resumed.** The code worktree and its first engineering C1 run already existed from the
  previous invocation; this invocation completed the run, the review and the suite. No same-root rerun.
- **Next action stated before the work.** Finish C1–C4, run the focused and full matched tests, obtain an
  independent review, report; do not start a pilot campaign.

## Result (five lines)

- **C1 PASS.** A real Ada GPU root went through monitor → adapter → ledger with a non-zero, independently
  lower-bounded charge: attempt b `gpu_hours=0.050629`, source `nvidia_smi_session`, independent host-probe
  lower bound `0.03355`, `charge_ok=true`, unit `verified`, batch 1 closed, `frozen=null`. Total C1
  engineering spend across both attempts ≈ **0.10 GPU-h ≤ 1 GPU-h**.
- **C2/C3/C4 implemented and tested.** C2 maps a measured zero on an admitted card to `no_sample` so the
  existing monitor freeze fires; C3 marks a same-stage in-flight card holder as a sibling wait that does
  not feed the bounded stuck-lane counter; C4 freezes a GPU stage if `BATCH_GPU_HOURS` is set and refuses an
  `env_override`/`env_override_invalid` charge at collect.
- **Independent review: ACCEPT WITH MINORS** (findings 1–7 in `evidence/independent-review.md`; none is a
  correctness blocker; findings 1, 2 and 5 should be explicitly accepted or carded before the pilot).
- **Focused batch tests: 358 passed, 0 failed** (all `r1/tests/test_batch_*` modules).
- **Full matched suite is still running.** Base `c30c2e49e` finished (163 failed, 5,994 passed, 186 skipped,
  25 errors, rc=1); tip `b0953f47d` started `16:38:53Z` and was not finished when this report was written.
  **No zero-new-failure claim is made yet**; the next round publishes the failure-ID comparison as a suite
  addendum before acceptance.

## Branches and tips

| Item | Branch / tip |
|---|---|
| Code + tests + C1 probe | `compute-20261213-18-batch-gpu-conditions` @ `b0953f47ddc3dc92baf0d21af7fecdbcbf1667a2` (parent `c30c2e49e`) |
| Review + evidence + this report | `compute-20261213-18-report` (this branch) |
| Diff reviewed | `git diff c30c2e49e..b0953f47d`, sha256 `a83f5c8ea8ee6d48f0944aecb363c4638e4bb3bd6371751244ce248958d3e7ae` |

## What changed (code branch)

| File | Change | Card |
|---|---|---|
| `r1/batch/monitor.py` | C4 pre-submit guard on `BATCH_GPU_HOURS` for a GPU stage; C4 collect-time freeze on an environment-override charge; C3 sibling wait path that records `blocked_cap` with `sibling=true` and `consecutive_ticks=0` (which clears a prior transient streak) | C3, C4 |
| `r1/batch/receipts.py` | `Verdict.sibling` flag | C3 |
| `r1/batch/wrapper.py` | C2: measured zero on an admitted card becomes `gpu_hours_source=no_sample`, so the existing monitor freeze fires instead of booking a zero | C2 |
| `r1/tests/test_batch_monitor.py` | C3 sibling/foreign/restart cases; C4 pre-submit, CPU-stage, collect `env_override` and `env_override_invalid` cases | C2–C4 |
| `r1/tests/test_batch_gpu_accounting.py` | C2 wrapper `_charge` and end-to-end `status.json` cases | C2 |
| `r1/scripts/batch_gpu_accounting_probe.py` | Engineering-only C1 probe: one-root stage, real CUDA unit, independent host charge lower bound, foreign-process snapshot, cancel only its own token | C1 |

File hashes at `b0953f47d`:

| File | sha256 |
|---|---|
| `r1/batch/monitor.py` | `ae9650e3a90dd768e8d4dc7d5e2e102a754e07c473500e26531c33c18a9ac9d1` |
| `r1/batch/receipts.py` | `f1d112bf343bc0d05a04f45031be86f9c78ab85d4717f1ce0528120ca0651d2f` |
| `r1/batch/wrapper.py` | `313cd867e739fd97771ed1b9ccd0005aa4de0bb505bf2a1672fca7814426cbe8` |
| `r1/tests/test_batch_monitor.py` | `75810ecff27d2a966108cef5040f97d1f56e5809a530d7476d5c6a07f48769e4` |
| `r1/tests/test_batch_gpu_accounting.py` | `046edcbea17c98a18c667344336eb7366b02b24759a974a5d9973fc13f7e0d6c` |
| `r1/scripts/batch_gpu_accounting_probe.py` | `d0336443e7ba6418da2e73a8de4e9e899c340b0092acbf2e0015663d9a5cc980` |

## C1 evidence (Ada, `ucrtasl`, user `zli538`)

Two engineering attempts were run; attempt a used an earlier monitor/script and is preserved as superseded.
**Attempt b is the receipt and its code hashes match `b0953f47d` exactly.**

| Item | Attempt a (superseded) | Attempt b (receipt) |
|---|---|---|
| Remote root | `/data1/zli538/paperb_batch_c1_20261213a` | `/data1/zli538/paperb_batch_c1_20261213b` |
| GPU | `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d` | `GPU-379470db-a02e-893a-57a0-71b119173890` |
| Ended | `2026-12-13T16:19:13Z` rc 0 | `2026-12-13T16:27:33Z` rc 0 |
| `gpu_hours` / source | `0.050672` / `nvidia_smi_session` | `0.050629` / `nvidia_smi_session` |
| Independent probe lower bound | `0.033517` | `0.03355` (`host_process_counter`) |
| `evidence.json` | `dd907744…` (preserved) | `b6cb70e0c3e27dfdf460a408b85c68911a8e6c319065d59b2ef98c77cf45ea5a` |
| `c1.status` | `fd58d810…` | `e52b92a5…` |

Both attempts shared a card with a foreign process (8,230 MiB on the chosen card before and after; all eight
cards had foreign apps). The measured charge comes from the wrapper's whole-session device sampling; the
independent host probe is positive. No sealed data, no lease, no campaign, no other user's process touched.
The probe's own `stage_digest` re-derives to `a54e1031bbf537ed46034ab80a0879067aa34db023223c883789ce7307598a1c`,
matching its batch close.

## C2/C3/C4 behaviour

- **C2.** `wrapper._charge` now returns `gpu_hours_source="no_sample"` when an admitted card unit's measured
  device time is zero, instead of `nvidia_smi_session` with `0.0`. The monitor already freezes on
  `no_sample`; the new tests cover the wrapper and the monitor path.
- **C3.** A root blocked only because this stage's own in-flight unit holds the same `gpu_uuid` is recorded
  as `sibling=true` with no bounded-stuck increment; a foreign busy card still freezes after
  `TRANSIENT_BLOCK_TICKS`. **Pilot sizing must use one card per lane (two lanes, two cards); same-card roots
  serialize by design.**
- **C4.** A non-empty `BATCH_GPU_HOURS` on a GPU stage freezes before submission; a wrapper-local
  `env_override`/`env_override_invalid` charge freezes at collect. Empty or unset is treated as unset, and a
  CPU-only stage ignores the variable. **The launch note must still declare the remaining limits:
  `BATCH_GPU_HOURS` unset, one card per lane, two lanes, the 65 GPU-h all-in pilot ceiling, and the manifest's
  own units (max units, GPU/CPU hours, money, concurrency, retry allowlist, independent-charge accounting).**

## Full matched suite — pending addendum

Command: `pytest -q -rfE -p no:cacheprovider r1/tests` with
`AR_HARNESS_ROOT=.compute-supervisor/harness-0af0a49c`, ignoring
`test_trackp_p4_runner.py` and `test_trackp_sft_select_stop.py`, Python 3.11.

| Side | commit | status | summary |
|---|---|---|---|
| base | `c30c2e49e` | complete, rc=1 | 163 failed, 5,994 passed, 186 skipped, 25 errors |
| tip | `b0953f47d` | **running** (started `16:38:53Z`) | partial log only |

The next round copies the final `tip.status`/`suite-tip.txt`, computes sorted failure/error IDs
base vs tip, and reports new/missing IDs. Until then this card is **not** ready for coordinator acceptance
and the pilot must not use the scheduler.

## Independent review

Verdict **ACCEPT WITH MINORS** (`evidence/independent-review.md`, sha256
`91bd95ced470cc515eca4bd217d8e4ff50f969cb720726b8b67ff0cad71da255`). Review checks: prescribed batch suite
**358 passed**; focused changed files **48 passed**; C1 evidence internally consistent; no correctness
blocker.

Findings and Compute's disposition:

1. **MINOR** C4 early return freezes before `_reconcile`, so an in-flight unit is not collected if the
   monitor is restarted with `BATCH_GPU_HOURS` set. *Accepted as a minor; coordinator should accept or card a
   follow-up before the pilot.*
2. **MINOR** C3 counts `retry_pending` as a physical card holder; a non-dispatchable retry could mask a stuck
   lane. *Accepted as a minor; coordinator should accept or card a follow-up before the pilot.*
3. **MINOR** the sibling wait records a `blocked_cap` event every tick (ledger growth, no alert). *Accepted;
   rate-limiting is an operability follow-up, not a correctness fix.*
4. **MINOR** C2 tests the raw seconds before 6-dp rounding, so a sub-1.8 ms measurement can round to
   `0.0`. *Accepted; narrow edge, follow-up with the C2 unit-duration check.*
5. **MINOR/EVIDENCE** the C4 launch-note half is not in this commit. *Accepted; the limits are listed above and
   the coordinator/launch note must declare them before the pilot.*
6. **MINOR** C1 probe sharp edges: `--seconds` allows 3600 s (actual 180 s); foreign-app snapshot covers all
   cards, not only the chosen card; `--root` has no path guard. *Accepted; engineering-only script, actual
   attempt within the 1 GPU-h cap.*
7. **MINOR** missing edge-case tests (empty-string `BATCH_GPU_HOURS`, clearing a prior sibling streak,
   `retry_pending` sibling, wrapper `no_sample` through the adapter). *Accepted; next round if the coordinator
   wants the extra coverage before the pilot.*

No code was changed after the review or after the C1 evidence run, so the reviewed commit and the C1 code
hashes still match.

## What happens next

1. Collect the full tip suite and publish the failure-ID addendum; 0 new IDs is required for acceptance.
2. Coordinator tier-E re-check of the code branch and the review; accept findings 1, 2 and 5 or card them.
3. Only then may the budget pilot use the scheduler; the pilot launch note must declare the C4 limits above.
4. `compute/20261213-10` phase 2 (D.3c 8-campaign smoke) remains blocked on the coordinator's addendum and
   "D.3c launch go"; the `/proc` race diagnostic report was pushed separately
   (`reports/20261213-10-procrace-diagnostic.md`; base 17/20 pass, tip 19/20 pass).
5. Next independent Compute card after this one: `compute/20261213-14` (remote storage inventory, read-only),
   then `-13` after `-10`.

## Decided alone

Ran the C1 probe twice on shared Ada cards (first attempt superseded after a monitor/script revision; no
same-root rerun), used the exact final code for attempt b, and preserved both attempt roots. Did not start a
pilot campaign, did not enable the scheduler for any stage, did not edit a signed file, and did not push
`main`.
