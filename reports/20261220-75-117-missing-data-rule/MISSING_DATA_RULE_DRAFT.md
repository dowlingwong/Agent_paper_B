# DRAFT rev 2 for Science · §4F foreign-occupancy missing-data rule

Status: **draft by Compute, not in force.** It replaces rev 1 (`reports/20261220-75-116-occupancy/MISSING_DATA_RULE_DRAFT.md`,
coord/compute acf7f11cb) and adopts items 1–7 of Science ruling `20261220-4f-missing-data-rule` (REVISE; request digest
`ee2be801…06875b7`; ruling file sha256 `0a29c275…ffa306878`). It is prospective only. Nothing below authorizes a run,
a retry, a replacement, protected access or a release. It must be frozen in the stage record **before any exposure**.

Removed from rev 1: the 10 % threshold and the "not estimable above m" clause (now m = 0, item 5); the proposal that
post-release detection never invalidates (now item 4); the separate listing of unknown occupancy (it invalidates,
item 2). The 16 MiB tolerance is **not** carried over (see field F6).

## Frozen fields (to fill before exposure; each `TO FILL` blocks exposure)

| # | Field | Value | Note |
|---|---|---|---|
| F1 | Clock | TO FILL | One host clock for monitor samples, span starts and endpoints. Candidate: Ada `CLOCK_REALTIME` (Python `time.time()`), the clock the containment plan already uses for t0 and F. |
| F2 | Bound UUID | TO FILL per placement | The GPU UUID bound by the lease, the hold and billing. The monitor watches only this UUID. |
| F3 | Cadence | TO FILL (≤ 1 s) | Candidate 0.5 s (`b4f_occupancy.Monitor` default; maximum 1.0 s). |
| F4 | Gap definition | TO FILL | Candidate (code at 3ad517e9c): a gap is any failed sample, or two successive good samples more than cadence + 0.5 s apart, or no good sample within cadence + 0.5 s of the monitor end. |
| F5 | Idle baseline | TO FILL per bound UUID | Card `memory.used` with no listed process, from a frozen idle record on the bound UUID taken at cadence F3 before placement. Snapshots so far read 5 MiB on every idle card (facts below); no record at monitor cadence exists. |
| F6 | Unattributed-memory tolerance | **OPEN** | Needs a measured justification from idle-baseline records. No such record exists yet. Facts below show the snapshots cannot justify 16 MiB. |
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
   - unattributed memory above the tolerance F6 (while F6 is open, any unattributed memory above the baseline F5
     invalidates);
   - a failed or missing sample;
   - a monitoring gap (F4) overlapping the span;
   - incomplete monitor coverage of the span;
   - unresolved isolation.

   This is decided **from occupancy and coverage records alone, before any outcome is read**, using fields F1–F6
   frozen beforehand. Every dependent unit is also invalid through the next verified clean reset (F7). Individual
   calls or prefixes are **never** salvaged.

3. **Paired omission, no replacement.** If either K or P is invalid, the whole matched unit is missing for both. The
   same mask applies to every dependent comparison.
   - Clean counterpart records are retained, and the report separates **direct invalidation** from **paired
     omission**.
   - A unit is never replaced, rerun, reseeded or extended.
   - The ordinary failure and divergence rules still apply to uncontaminated observations.

4. **Late detection.** An incident detected after the span leaves the span timing-eligible **only** when affirmative
   evidence places the entire incident strictly after the timing endpoint: a good, clean sample taken wholly after
   the endpoint, before the first contaminated sample, with no gap between the endpoint and that sample. Uncertain
   overlap invalidates. The whole-card containment, settlement and post-release criteria stay binding on their own.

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
`memory_facts.py` (output `memory_facts.out`). The residual is card `memory.used` minus the sum of per-pid
`Used GPU Memory`.

| Card state | Observations | Residual |
|---|---|---|
| No process listed | 5 (cards 0, 1, 5, 6) | **5 MiB** each |
| One compute (C) context | 8 (cards 2, 4, 7 at 11:50; 1, 2, 4, 5, 7 at 12:53) | **13 MiB** each, so 8 MiB above the 5 MiB idle level |
| One C+G context | 1 (card 0) | 42 MiB |
| 11 contexts | 2 (card 3) | 67 MiB |

What this shows:
- Each live context leaves memory that its per-pid figure does not report. Under the rev 1 code definition
  (`unattributed = used − idle − Σ per-pid`), each of **our own** compute contexts adds about 8 MiB of
  "unattributed" memory. A 16 MiB tolerance would therefore be passed or failed depending on how many own contexts a
  job holds. It is not a measure of foreign memory.
- These are point snapshots of other users' cards, not an idle-baseline record on a bound UUID at cadence F3.
  They cannot justify a tolerance. **F6 stays open.**
- A justification would need a frozen idle record on the bound UUID (F5) and the per-context residual of our own
  job's contexts on that UUID. That second item needs a GPU run, which is not authorized; Compute did not do one.

## Implementation gaps against this draft (for Local, after the owner's route; no code change now)

The inactive code at 3ad517e9c (`r1/c3/b4f_occupancy.py`) decides one interval. It does not yet:
- apply item 4 (affirmative after-endpoint evidence) or item 2's dependent invalidation through F7;
- raise the campaign STOP of item 5 (its output only marks one interval invalid);
- take F5 and F6 from a frozen record (the idle baseline is a parameter and the tolerance a 16 MiB constant);
- produce the paired mask and counts of items 3 and 6.
