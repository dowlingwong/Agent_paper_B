# Delta list under B4F-SHARE-1 (compute/20261219-75 add. 123, item 4)

**What would have to change, and nothing has been changed.** No code change until Science rules (card add. 123). Each item names what it touches and the trace row it comes from (`TIMING_TRACE.md`).
- "Exclusive stages" keep today's whole-card rules.
- "Shared stages" are only those Science clears as timing-insensitive.

## D1 · Unit deadline vs priced spans (trace B8, B10). Needed for any production or rehearsal classification
- **Fact.** `b4f_guards.py` `U_MAX_GPU_H = 1.0` (L37) makes the runner stop a four-arm unit at **3,600 held card-seconds** (L49, L784). The 8h r3 envelope prices a unit at **24,489–30,604 s**. The containment F of a span is a second, independent deadline.
- **Needed.**
  - One deadline per stage, derived from that stage's sealed plan (R/T), not a module constant. The deadline must also be justified to hold the stage's expected time with margin for the slowdown Science tolerates (e.g. ×3), so that it bounds spend without binding outcomes in normal running.
  - The rule for a start cut by a deadline. The code already gives every arm of such a start no audit (fixtures `umax_*`, `monitoring_invalid`). Freeze this as: **the whole start is missing for all four arms, cause `deadline`**, counted once, never rerun or replaced.
- **Touches:** `b4f_guards.py` constants and `watchdog`; the stage record; PLAN rows; missing-data rule (new cause).

## D2 · Arm-level wall-clock STOPs must not create co-tenant-induced arm-specific missingness (trace B1, B3, B4, B7; directive item 3)
- **Fact.** A 600 s run-limit hit (B1, scientific `limit_hit`), a proposer timeout, 5xx or OOM (B3/B4, `INFRASTRUCTURE_STOP`) or a lost sidecar (B7) ends **one arm**. The other arms are audited (fixtures `run_limit_*`, `proposer_timeout_*`).
- **Needed, frozen before exposure:** identical cross-arm handling.
  - **Proposal:** any arm-level STOP or INFRA_STOP whose interval overlaps recorded foreign occupancy, headroom loss or a monitoring gap is **co-tenancy-uncertain**. Its **whole start** (four arms) is then missing, by paired omission extended from K–P to the four-arm unit.
  - Without such an overlap, today's rules apply (`limit_hit` scientific STOP; INFRA_STOP retry within attempt limits).
  - Never a selective rerun.
- **Touches:** missing-data rule (items 2 and 3); `b4f_analysis` missingness causes; terminal fields (overlap flag); the occupancy record joined to arm intervals.

## D3 · Sidecar fallback asymmetry, K and P only (trace B6)
- **Fact.** A CUDA OOM in the K/P sidecar answers HTTP 500, the A1 fallback prior answers instead, and one fallback in at most 80 forecasts exceeds the 1 % rule. The arm STOPs as `fallback_stop` (fixtures `sidecar_oom_K/P`).
- L and X have no sidecar, so under GPU sharing **only K and P carry this risk**.
- **Needed (Science chooses one):**
  - (a) classify a sidecar non-200 caused by resource exhaustion as infrastructure (like `SidecarLost`), giving INFRA_STOP plus D2's whole-start handling;
  - (b) admit shared K/P work only with verified headroom for the sidecar's peak memory, and yield (D6) before the headroom is lost;
  - (c) keep the rule and add `fallback_stop` under co-tenancy to D2's whole-start causes.
- In every option the fallback forecast itself must never be scored.
- **Touches:** `d3_sidecar.py` failure split, or the admission headroom rule; `b4f_executor._evaluate_fallback_rule`; the missing-data rule.

## D4 · Missing-data rule rev 3 (`reports/20261220-75-118-…` draft) for shared stages
- **Item 2 (whole-span invalidation on foreign/unknown occupancy, `U > T`):**
  - Keep it for exclusive stages.
  - For shared stages, foreign occupancy alone does **not** invalidate. Invalidation comes only from the D1–D3 causes, from a failed attributed cleanup, or from uncertain impact on a decision-relevant event.
  - F5/F6 (idle baseline, tolerance T) apply only to exclusive stages. Shared stages use attribution plus headroom instead of `U`.
- **Item 4 (late detection):** unchanged for exclusive stages. For shared stages it applies only to timings used in comparisons (D5).
- **Item 5 (campaign STOP at the first invalid span, m = 0):**
  - Keep it for exclusive stages.
  - For shared stages, foreign arrival is expected and is not a STOP.
  - Keep the STOP for: a failed attributed cleanup; unknown ownership of a resource we would have to act on; invalid telemetry.
- **F7 (verified clean reset):** shared stages use a verified attributed release.
- **New field:** the stage class per span (exclusive or shared), frozen in F8 (unit roster).
- **Item 7 (reporting):** add the D1/D2 causes to the counts by arm, contrast, phase, length and cause.

## D5 · Timings (directive item 3: flag affected or uncertain timings, exclude them from performance comparisons)
- Production and rehearsal endpoints are gains, not times. Timing is used only for pricing, the ×1.25 checks and `c`→`m`→N.
- **Needed:**
  - Timings from shared spans are flagged and never used for sizing, the ×1.25 checks or performance claims. Sizing uses exclusive calibration only.
  - "Identical ledger transitions" comparisons use timing-stripped decision fields, because full ledger and snapshot digests differ between identical runs (trace E1; fixture `base_repeat`).

## D6 · Occupancy monitor, admission and yield
- **`b4f_occupancy.py` (inactive at 182da5b23).**
  - Shared stages need *continuous privacy-preserving recording* (utilization, memory, occupancy, coverage gaps, affected intervals; no other-user payload), not a verdict.
  - The F1–F4 code fixes stay.
  - Output per interval: own / foreign / unknown memory and utilization, gaps, and the overlap with arm intervals (feeding D2 and D3).
- **Lane binder (`b4f_lane.py` `choose`, idle-only, hold on busy).**
  - Shared stages: prefer a fully idle card in the frozen order; otherwise **permitted capacity with verified headroom**, i.e. free memory ≥ the measured peak of our planned contexts (proposer, plus the sidecar for K/P) plus a frozen margin.
  - Never preempt, signal or wait for others to exit.
  - Exclusive stages keep idle-only entry plus the reservation admission guard.
- **Reservation admission guard (`b4f_reservation.py`, 21dfb92d8, inactive):** binds only exclusive stages that use the reservation. Shared stages must not require it.
- **Safe yield (new).** When headroom falls below the margin, stop at the next decision boundary, with attributed cleanup. The start is missing under D2 and never resumed. Nothing waits on another user.

## D7 · Containment and settlement
- **Whole-card criteria** (`card_idle_after`, card-level drain; 2b's FAIL item) stay for exclusive stages.
- **Shared stages** use the attributed cleanup:
  - our pids, descendants, CUDA contexts and allocations (NVML rows for our pids only), lease and marker;
  - settlement within R.
- Unknown ownership never authorizes a kill.
- **Touches:** `b4f_containment.py` settlement checks, `b4f_lane_services.py` stop and drain, and the proof verdict schema (separate `cleanup` and `timing_isolation` sections).

## D8 · PLAN
For each stage, one PLAN row naming:
- the class (exclusive or shared) and Science's ruling id;
- the placement route (reservation, or shared with headroom);
- the cleanup criterion (whole-card or attributed);
- the monitoring fields;
- the frozen cross-arm handling table (D1–D3);
- the timing-exclusion rule (D5).

Ceilings, attempts, debits and budgets stay unchanged.

## D9 · Tests to add after the ruling (none now apart from this turn's fixtures)
- Shared entry with headroom and with insufficient headroom (refuse, no waiting).
- A foreign process arriving mid-span: recorded, with no invalidation for a shared stage.
- Attributed cleanup with an unrelated residual (pass), with our own residual (fail), and with unknown ownership (no action).
- D3's chosen sidecar-OOM handling.
- Deadline truncation giving a whole-start missing, with the cause recorded.
- An arm-level STOP overlapping contention giving a whole-start missing.
- The same scenarios across all 24 arm orders (symmetry).
- A monitoring gap flagged on the affected arm intervals.
- Safe yield at a decision boundary.
- This turn's `test_b4f_timing_fixtures.py` kept as the regression for the timing-invariance of the decision path.
