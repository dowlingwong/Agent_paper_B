# DRAFT rev 3 for Science · §4F foreign-occupancy missing-data rule

Status: **draft by Compute, not in force.** It replaces rev 2 (`reports/20261220-75-117-missing-data-rule/MISSING_DATA_RULE_DRAFT.md`,
coord/compute 1d9604744) and makes only the two amendments of Science ruling `20261220-4f-missing-data-rule-r2`
(REVISE; request digest `8f240b16…9ef31f8f`; ruling file sha256 `95a823d7…13cc5417`): **F6 / item 2** and **item 4**.
Everything else is rev 2 unchanged, which in turn adopted items 1–7 of ruling `20261220-4f-missing-data-rule`
(ruling file sha256 `0a29c275…ffa306878`). It is prospective only. Nothing below authorizes a run, a retry, a
replacement, protected access or a release. It must be frozen in the stage record **before any exposure**.

Removed from rev 1: the 10 % threshold and the "not estimable above m" clause (now m = 0, item 5); the proposal that
post-release detection never invalidates (now item 4); the separate listing of unknown occupancy (it invalidates,
item 2). The 16 MiB tolerance is **not** carried over (see field F6).

Changed from rev 2 (ruling r2): every unresolved field, including OPEN, blocks exposure; the memory test is
`U > T` with `U` defined below; the interim fallback ("while F6 is open, any unattributed memory above the baseline
invalidates") is **deleted**; the 8 MiB figure is described as a single-context snapshot observation only; late
detection needs independent onset evidence in addition to a clean post-endpoint sample.

## Frozen fields (to fill before exposure)

**Every field F1–F9 that is unresolved — `TO FILL` or `OPEN` — blocks exposure.** There is no interim value and no
fallback for any field.

| # | Field | Value | Note |
|---|---|---|---|
| F1 | Clock and timing uncertainty | TO FILL | One host clock for monitor samples, span starts and endpoints. Candidate: Ada `CLOCK_REALTIME` (Python `time.time()`), the clock the containment plan already uses for t0 and F. Also freeze the timing-uncertainty allowance used by item 4 (sample timestamp resolution and sampling latency on that clock). |
| F2 | Bound UUID | TO FILL per placement | The GPU UUID bound by the lease, the hold and billing. The monitor watches only this UUID. |
| F3 | Cadence | TO FILL (≤ 1 s) | Candidate 0.5 s (`b4f_occupancy.Monitor` default; maximum 1.0 s). |
| F4 | Gap definition | TO FILL | Candidate (code at 3ad517e9c): a gap is any failed sample, or two successive good samples more than cadence + 0.5 s apart, or no good sample within cadence + 0.5 s of the monitor end. |
| F5 | Idle baseline | TO FILL per bound UUID | Card `memory.used` with no listed process, from a frozen idle record on the bound UUID taken at cadence F3 before placement. Snapshots so far read 5 MiB on every idle card (facts below); no record at monitor cadence exists. |
| F6 | Unattributed-memory tolerance T | **OPEN** (blocks exposure) | A frozen, justified tolerance `T` (MiB) for the bound UUID **and** the planned context configuration (the number and kind of our own contexts on that UUID). Used only in the test `U > T` of item 2. Needs a measured justification; none exists yet (facts below). |
| F7 | Verified clean reset | TO FILL | The event that ends dependent invalidation (item 2), e.g. a completed release with whole-card post-release idle, empty lane cgroup, and a clean monitor record through hand-back. |
| F8 | Unit roster | TO FILL | Item 1 fields, frozen as one table with a digest. |
| F9 | Estimator and endpoint limits | TO FILL | The frozen estimator per contrast, and justified finite lower and upper limits per endpoint for item 7. Where none is justified, the bound is reported as unbounded. |

## Rule

1. **Roster frozen before exposure.** Freeze the matched K–P unit roster: the constituent calls and spans, placement
   boundaries, phase, length, workload, seed, block, order and shared-state dependencies (F8). A **span** runs from
   placement start through the last timing-relevant endpoint, including the gaps between calls.

2. **Whole-span invalidation.** The entire affected arm span is invalid on any of:
   - foreign occupancy;
   - unknown occupancy;
   - unattributed memory `U > T` at any sample, where
     `U = card memory.used − F5 frozen idle baseline − Σ verified own-process memory`
     on the bound UUID (F2). "Verified own-process memory" is the per-process GPU memory of processes positively
     reconciled as ours (uid, start identity and lane cgroup); memory of foreign or unknown processes is never
     subtracted. `T` is the frozen tolerance F6;
   - a failed or missing sample;
   - a monitoring gap (F4) overlapping the span;
   - incomplete monitor coverage of the span;
   - unresolved isolation.

   Foreign or unknown occupancy invalidates **independently** of `U`: a span with foreign or unknown occupancy is
   invalid even when `U ≤ T`.

   This is decided **from occupancy and coverage records alone, before any outcome is read**, using fields F1–F6
   frozen beforehand. Every dependent unit is also invalid through the next verified clean reset (F7). Individual
   calls or prefixes are **never** salvaged.

3. **Paired omission, no replacement.** If either K or P is invalid, the whole matched unit is missing for both. The
   same mask applies to every dependent comparison.
   - Clean counterpart records are retained, and the report separates **direct invalidation** from **paired
     omission**.
   - A unit is never replaced, rerun, reseeded or extended.
   - The ordinary failure and divergence rules still apply to uncontaminated observations.

4. **Late detection.** An incident first detected after the span's timing endpoint leaves the span timing-eligible
   **only** when both of the following hold:
   - **(a) clean post-endpoint sample — necessary, not sufficient:** a good, clean sample taken wholly after the
     endpoint, before the first contaminated sample, with no gap (F4) between the endpoint and that sample;
   - **(b) independent onset evidence:** isolation and coverage evidence, independent of (a), that establishes the
     **earliest possible onset** of the incident is **strictly after the endpoint**, after allowing for the timing
     uncertainty frozen with F1. A transient that could have started and ended between two nominally gap-free polls
     around the endpoint is not excluded by (a) and must be excluded by (b).

   A clean poll alone is never enough. Any uncertain overlap leads to whole-span invalidation (item 2), dependent
   invalidation through the next verified clean reset (F7), paired omission (item 3) and the first-invalid-span
   STOP (item 5). The whole-card containment, settlement and post-release criteria stay binding on their own.

5. **Campaign STOP at the first invalid span (m = 0)**, in any phase or length:
   - stop useful work safely, with bounded cleanup of our own resources only;
   - never signal or wait on foreign work;
   - preserve the incident evidence (monitor log, rule output, settlement) and charge actual usage to the ledger;
   - escalate to the owner for disposition. There is **no automatic resumption**.

6. **Sample-size freeze.** Before the freeze, any invalid calibration unit **blocks** the freeze; sizing never uses
   surviving units. After the freeze, the planned N is kept without replacement or adaptation. The report gives
   planned, attempted, directly invalid, paired-omitted, complete and unstarted counts, by arm, contrast, phase,
   length and cause. Each missing unit is counted once.

7. **Reporting.**
   - Complete-pair summaries are reported only as **conditional descriptions**, with the actual complete n.
   - With any missing unit, the planned full-population point estimate is **withheld**.
   - Worst-case and best-case bounds are reported over all N planned units, using the frozen estimator and the
     justified endpoint limits (F9). For a mean paired difference: add the missing differences' lower (or upper)
     limits to the complete sum and divide by N.
   - Without justified finite limits, sensitivity is reported as unbounded.
   - No complete pairs means no paired estimate.

## Measured facts for F5 and F6 (no new Ada contact)

Source: the two published read-only probe captures of 20 Dec (11:50:38Z, 1b; 12:53:53Z, 2b pre-submit), parsed by
`memory_facts.py` (rev 2 directory, output `memory_facts.out`). The residual is card `memory.used` minus the sum of
per-pid `Used GPU Memory`. All listed processes were other users' processes.

| Card state | Observations | Residual |
|---|---|---|
| No process listed | 5 (cards 0, 1, 5, 6) | **5 MiB** each |
| One compute (C) context | 8 (cards 2, 4, 7 at 11:50; 1, 2, 4, 5, 7 at 12:53) | **13 MiB** each, i.e. 8 MiB above the 5 MiB idle level |
| One C+G context | 1 (card 0) | 42 MiB |
| 11 contexts | 2 (card 3) | 67 MiB |

What this shows, and what it does not:
- The 8 MiB excess is a **single-context snapshot observation only**: point snapshots of cards holding one other
  user's compute context. It is not a measurement of the residual left by **our own** contexts, and it does not show
  that residuals add across contexts. **Own-context residuals and additivity remain unverified.**
- None of these is an idle-baseline record on a bound UUID at cadence F3. They justify neither F5 nor any tolerance
  T, and in particular not 16 MiB. **F6 stays OPEN, which blocks exposure.**
- A justification of T would need a frozen idle record on the bound UUID (F5) and the measured residual of our own
  job's planned context configuration on that UUID. That needs a GPU run, which is not authorized; Compute did not
  do one.

## Implementation gaps against this draft (for Local, after the owner's route; no code change now)

The inactive code at 3ad517e9c (`r1/c3/b4f_occupancy.py`) decides one interval. It does not yet:
- compute `U` as defined in item 2: its `unattributed` subtracts the memory of **every** listed pid (own, foreign
  and unknown), not only verified own-process memory, and the tolerance is a 16 MiB constant instead of the frozen
  `T` (F6). Exposure must refuse while F6 is OPEN; there is no fallback;
- apply item 4: it has no late-detection path, and in particular no check of independent onset evidence against
  the F1 timing allowance;
- apply item 2's dependent invalidation through F7;
- raise the campaign STOP of item 5 (its output only marks one interval invalid);
- take F5 and T from frozen records (the idle baseline is a parameter);
- produce the paired mask and counts of items 3 and 6.
