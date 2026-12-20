# §4F decision-boundary pauses: prospective allocation and analysis amendment (DRAFT for Science)

Status: **DRAFT, not in force.** Local -83 add. 7 item 3, 20 Dec 2026. It answers Science ruling
`20261220-4f-checkpoint-packet-review` Q8. Nothing here authorizes a pause, a submission, a protocol
change or spending. Science decides every item. Items marked **(value proposed)** are numbers for
Science to fix; the structure is what Q8 asks to be frozen. The numbers must be fixed before the first
§4F start that can pause, and before any outcome exists.

## 0 · What does not change

- **Roster**: `paperb_b4f_roster/v1`, n = 14, seed 20261219: seven tasks with two starts each. Per
  task, one start runs `K P L X` and one runs `P K L X` (orders 0–13, start seeds 11300001–11300014,
  audit block 11400001–11400140). It stays as it is, digest included.
- **X runs last** in all 14 starts. X exposure is last-position exposure. The two cannot be
  separated within this roster, and this amendment does not try to (§5).
- **Estimator**: the seven-task, equal-weight, paired, audited K−P contrast stays unchanged. So do
  its missingness rule and the L/X secondary contrasts (frozen `b4f_analysis`).
- **Banned**: exposure-conditioned selection, reweighting or replacement. A start is never re-drawn,
  re-ordered, re-weighted, dropped or replaced because it paused, waited, was evicted or failed.
- **Limits**: every existing limit stays: caps, the 3,600 held card-second unit allowance, the 600 s
  worker cutoff and its charged `limit_hit` STOP, the single 60 s liability allowance, and the
  t0 / rung / F / B / release deadlines. Q4 says how they carry across segments; they are never
  renewed.

## 1 · Trigger (prospective, outcome-independent)

A pause may be requested only by a trigger frozen before the first start and bound by digest into
every checkpoint (`ProspectiveTrigger.spec()`). It reads only these resource fields:
`next_index`, `held_card_seconds`, `lease_remaining_s`, `wall_s_since_segment_start`,
`worker_runs_used` and `llm_calls_used`. Any other field is a STOP (`outcome_dependent_trigger`).
Allowed causes, in this order:

1. **External notice.** An eviction or preemption notice from the site, or a scheduled end of the
   reservation window. The site sends it; we do not choose it.
2. **Lease remainder.** Pause when `lease_remaining_s` is below the worst case for one more decision
   plus hand-back: the 600 s search run, plus 4 × 600 s of verification runs (`verify_runs` = 2:
   two candidate and two incumbent runs), plus 60 s release = **3,060 s (value proposed)**.
3. **Segment ceiling.** Pause when the held card-seconds of the segment reach a fixed ceiling of
   **1,200 card-s (value proposed)**. The ceiling is always below the carried unit allowance
   remainder.

The trigger never sees a metric, decision, keep, proposal, forecast, score, arm label, or the
position of the current arm. It is evaluated only at a verified I1 boundary.

## 2 · Eligibility

A boundary is eligible only if all of these hold:

- It comes after a decision is durably committed, as verified by the I1 observer: cursor, state,
  ledger and event digests, no outstanding effect, no terminal cause.
- It is a within-arm decision boundary, as Q8 retains them for qualification. It is never before the
  first decision of a start, never at a terminal boundary (budget or cap exhausted, STOP) and never
  inside a decision.
- Arm-transition boundaries (after an arm's last decision, before the next arm's first) are
  **eligible on the same terms**. Q8 notes that arm-only pauses would not establish neutrality
  either, so they get no special status. Both kinds are counted separately in the tables.
- The start has paused at most **3 times (value proposed)**. The next trigger after that is not
  honoured. If the resource condition makes it impossible to continue, the start settles `stopped`
  with `unit_stop = pause_limit` and is all-missing (Q7 semantics).

## 3 · Finite pause and waiting bounds

- **Waiting consumes absolute slack.** Time between the confirmed release and the next segment's
  admission is charged against the start's original absolute deadlines (Q4). The held card-second
  allowance carries through confirmed release. Admission is checked against
  `3,600 − prior held card-s` and every tighter bound. No allowance is renewed.
- **Maximum wait.** A paused start must be readmitted within **24 h (value proposed)** of its
  confirmed release and before its earliest absolute deadline, whichever comes first. Otherwise it
  settles `stopped` with `unit_stop = pause_wait_exceeded`, all-missing, including its earlier arms
  (Q7).
- **Resume conditions.** Same attempt, fenced generation, the original card class and runtime (Q3),
  and one atomic claimant across routes (Q6). No replay, no uncontrolled requeue and no route
  switch for started work. If a failed recovery happens, the start settles stopped with the first
  `unit_stop` cause. It never settles as interrupted (Q7).

## 4 · Balanced task/order blocks, K/P precedence, lanes, placement, fallback

- **Blocks.** One block is the two starts of one task: the `K P L X` start and the `P K L X` start.
  Blocks run in roster task order: digits_mlp, openml_breast_w, openml_climate,
  openml_credit_approval, openml_ionosphere, openml_sonar, tabular_mlp. The two starts of a block are
  admitted together, under the same trigger values and in the same wave. A resource condition
  therefore meets both K/P precedences of a task under the same conditions.
- **K/P precedence.** As rostered: 7 starts K-first and 7 P-first, one of each per task. Pauses do
  not change it. The tables report pause exposure for each precedence (§6). The batch-3 model shows
  the arm run second carries the within-start pause exposure. Only the per-task pairing makes the
  totals equal, and that is not neutrality.
- **Lanes.** Within a block, the lower roster `order` takes lane 0 and the other takes lane 1. A wave
  is one block, or several whole blocks when more cards are cleared. The lane sequence is fixed by
  roster order and never chosen after an outcome.
- **Placement.** A start is placed once, at its first admission, on a card of the cleared class.
  Every later segment of that start resumes on the same card class and runtime (Q3). Placement is
  recorded per start and segment: platform, card UUID, lane and wave. **No platform pooling** without
  an accepted prospective bridge (A100 ruling).
- **Fallback.** If a lane's card is lost or not cleared, the block waits within its §3 bounds. If a
  start cannot be readmitted on its original card class and runtime in time, it settles stopped and
  is all-missing (Q7). It is never moved to another platform, never replaced and never reordered.
  The other start of the block continues. Its K/P contrast for that task then follows the frozen
  missingness rule: a missing K or P suppresses the primary, and the affected L/X contrasts are
  omitted.

## 5 · What exposure cannot be fixed by allocation

- **X and last position.** They are inseparable within this roster, and that is reported, not
  adjusted. Pause exposure of X is reported as last-position exposure.
- **Asymmetric slowdowns.** A slower arm accumulates held time faster and meets more triggers. On
  fixtures (batch 3, declared model), K ×1.5 versus reversed P ×1.5 moved the rates (0.053 vs 0.026)
  and flipped the K−P exposure gap. The amendment requires the same examination of reversed
  slowdowns on fixtures before release. The real-site opportunity rates are reported (§6), never
  used to correct the estimate.
- **Mid-decision interference.** Interference that changes an outcome cannot be repaired by rolling
  a decision back. Pauses only move the process boundary between committed decisions. A
  split-induced failure fails equivalence even when it is safely contained (A100 ruling).

## 6 · Exposure reporting tables (frozen layout)

Every table is reported for the whole run and per wave. Each table has:

- **Rows**: opportunities (eligible boundaries reached), triggers fired, pauses honoured, pauses
  refused (limit), waits (count, total s, max s), delays (release → readmission, s), held
  card-seconds per segment, occupancy (card-seconds held while paused, expected 0), failures by
  first cause, and incremental costs (release s, restart s, card-s, checkpoint bytes and s).
- **Columns**: task × arm × position (0–3) × K/P precedence × history (decision-index quartile) ×
  wave × placement (platform, lane, card).

In addition:

- arm-transition and within-arm boundaries are counted apart;
- a missingness table gives starts and arms all-missing by cause (`pause_limit`,
  `pause_wait_exceeded`, failed recovery cause, other STOP);
- precision is reported twice: as frozen, and with lane/card clustering as a sensitivity. Two starts
  of one block share a wave and may share placement effects. The point estimate never changes.

## 7 · What Science is asked to decide

1. Adopt §0–§6 as the prospective amendment, or revise it.
2. Fix the proposed values: the lease-remainder bound (3,060 s), the segment ceiling (1,200 card-s),
   the maximum pauses per start (3) and the maximum wait (24 h).
3. Confirm that arm-transition boundaries are eligible on the same terms as within-arm boundaries
   (§2), or restrict them.
4. Confirm the clustering sensitivity for shared placement (§6) as the precision account Q8 asks
   for.

Basis: -83 consolidated packet (coord/local `64c1ec009`, code `ce5cfafdc`), batch-3 exposure model
(`r1/tests/local_83_exposure.py`, declared durations, not measurements), Science ruling Q1–Q8, owner
decisions B4F-SEGMENT-20 and B4F-A100-20. CPU only; no GPU measurement exists for any rate above.
