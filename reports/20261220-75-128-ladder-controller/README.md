# compute/20261219-75 add. 128 · ladder, durable journals, independent controller, order rule, scoring gate (all inactive)

Science ruling `B4F_SHARE1_TRACE_R3_SCIENCE_RULING.md` (REVISE, request digest `a2cbc758…`), addendum 128 items 1–6.
CPU only. **No GPU, no Ada contact, no submission, no external contact, no spending.** Route B, every proof
deadline, the owner pause, 1b PASS, 2b FAIL/STOP, the unique 2c allowance and every hold are unchanged.
D.3c stays deferred (P2).

- **Code.** Task branch `compute-20261219-75-b4f-launch-binding` moves `889b8d0ac` → **`2b14dd15f`** (fast-forward).
  - New modules: `r1/c3/b4f_ladder.py`, `r1/c3/b4f_durable.py`, `r1/c3/b4f_controller.py`. **No launch path imports
    them.**
  - Hooks: `B4FUnitRunner(controller_link=None)`. Every existing path passes `None` and keeps its behaviour, with
    two exceptions:
    - `b4f_analysis` now refuses to score a start whose settlement records a unit stop (D14 closed). See item 2.
    - `b4f_guards` records `first_stop_reason` and `stop_incidents`. This is additive; `stop_reason` is
      unchanged (D16).
  - The roster's paired order rule is opt-in. The default rule and the frozen stage roster (`d42d8af1…`) are
    byte-identical.
- **Tests (Tier 2).**
  - New `r1/tests/test_b4f_controller.py`: **31 passed** (`t-new.log`).
  - Affected modules (controller, fixtures r1–r3, `test_b4f`, executor): **116 passed** (`t-aff.log`). This ran
    before the 31st controller test (the transport linkage) was appended; the full suite below covers the final tree.
  - Full b4f suite on the final tree, committed unchanged: **873 passed, 5 host-only skips, 0 failed** (`b4f-suite-final.log`).
- **Activation needs** Local's review of the hooks and the wiring, then Science's recheck. Nothing here
  activates anything.

## Answers

### 1 · Deadline ladder (ruling item 1) — `b4f_ladder.py`

For an audited span with sealed (t0, T, R), the ladder keeps `F = t0 + 4 + T` and `F + 21 ≤ t0 + R` unchanged.
It adds:
- **`B = F − 60 − S − δ`**, the latest audit finish;
- **`B − A`**, the latest search finish.

An orderly stop at B (detect and interrupt δ, settle S, release 60 s) ends exactly at F. F remains the
independent hard kill.

**Bounds** (provisional; each must be measured on the bound Ada card before activation):

| Bound | Value | Basis | Measured here (Mac) |
|---|---|---|---|
| A (audit elapsed) | **606 s** | 50 fits × 9.2136 s ceiling × 1.25 tolerated slowdown + 30 s staging and per-file cache re-checks | — (Ada) |
| S (durable settlement) | **10 s** | fsynced terminal, settlement, seal journal and finalization | max 2.8 ms over 20 settlements (`c128_settlement_write_time`, final-tree run) |
| δ (detection + interruption, hung requests included) | **6 s** | controller poll 1 s + process-group TERM, GRACE 3 s, KILL, confirmed exit 2 s | **3.02 s** for a hung loopback request that ignores SIGTERM (`c128_hung_request_delta`) |

A hung proposer or sidecar request is never awaited. At the deadline the independent controller kills the unit's
whole process group. The cut start is then all-missing.

**Deadlines on the three clocks** (t0 = 0, acquisition at t0 + 4 s, one held card; `c128_ladder_table`):

| Plan (T / R) | search by | audit by (B) | release by | F | admission reserve |
|---|---|---|---|---|---|
| ×1.00 (24,464 / 24,489) | span 23,786 · acq/held 23,782 | 24,392 · 24,388 | 24,462 | 24,468 | 28,149 GPU-s |
| ×1.25 (30,579 / 30,604) | span 29,901 · acq/held 29,897 | 30,507 · 30,503 | 30,577 | 30,583 | **34,264 GPU-s** |

- The admission reserve is the full enforceable span liability through release (R), plus the distinct residual
  guard reserves (`R_GPU_H + H_GPU_H` = 3,660 s). All units are GPU-s.
- The balance stop, the release bound and the dead-man of `b4f_guards` stay active. The ladder is checked in
  addition, and the first cause governs (it is retained).

**Headroom at the declared pace** (four serial arms at the modelled envelope 80·W = 5,844.163 s per arm):

| Plan | ×1.00 | ×1.25 | ×1.5 |
|---|---|---|---|
| ×1.00 plan | **+405 s** | −5,439 s | −11,283 s |
| ×1.25 plan | +6,520 s | **+676 s** | −5,168 s (35,064.98 s needed) |

- The declared ×1.25 pace is feasible in its own plan with 676 s of headroom.
- **That headroom must also absorb lane service start-up on the acquisition clock.** It is not measured for the
  production span.
- At ×1.5 the search deadline binds outcomes whatever its value, as Science noted.

**Not yet wired.** The guards' module constant U_max = 3,600 held card-s still governs every existing path.
Activation means three steps:
1. the watchdog takes the ladder's held-card ceiling for ladder spans;
2. the stage uses the ladder's admission reserve;
3. the billing rule follows the Coordinator's reconciliation (ruling item 2).

None of these is done here.

### 2 · Persistence and the independent controller (item 4) — `b4f_durable.py`, `b4f_controller.py`

**Durable writes.**
- `atomic_json_durable`: the file is written and fsynced, renamed, and then the directory is fsynced.
- `DurableLog`: append-only, hash-chained and fsynced per append.
- A torn final line (a kill inside `write`) is never a record. It is truncated at the next append. Any other damage
  is a STOP.
- On the controller path the following are durable:
  - each arm's seal, when the arm ends;
  - the first unit stop, and later causes as incidents (never an overwrite);
  - every audit fit and the audit completion;
  - the settlement and its digest;
  - every controller decision.

**The controller is a separate process**, the only writer of `controller.jsonl`. Its scope table (`CAUSE_SCOPE`) is
frozen; an unknown cause is treated as span (uncertain).

| Scope | Causes | Effect |
|---|---|---|
| arm | sidecar fallback STOP, sidecar lost, run limit, proposer transport loss or service lost, arm budget stop | that arm missing, charges kept, span valid |
| unit | search / audit / settlement deadline, F, U_max, balance, invalid telemetry, dead-man, parent loss, compromised isolation, pin drift, absent audit or settlement, settlement mismatch, unit error | start **cut**: exactly one all-missing record, first cause kept |
| span | shared or uncertain impact, occupancy invalid, co-tenant on the bound card | every start of the span cut |

- A span with any cut start is invalid. The controller then writes, in order:
  1. `span_invalid`;
  2. the **campaign STOP** (`begin_span` of the next span refuses);
  3. one `not_run` record for every later roster start.
- Nothing is retried or replaced.
- **Scoring gate.** A finalization is written only for starts of a valid span that meet all three conditions:
  - a durable settlement matching its journaled digest;
  - no unit stop through settlement, including during or after the last audit fit;
  - a complete audit.

  `b4f_analysis.authenticated_finalization` checks:
  - the finalization's own digest;
  - the unit and the attempt;
  - the SHA-256 of the exact settlement;
  - `scorable`, `unit_stop = None`, `audit_complete` and `span_valid`.
- **No blanket complete-status filter.** A unit interrupted only by isolated arm failures keeps its other arms.
  - On the controller path, such a unit does not persist a budget STOP (`_isolated_only`).
  - **On the default path it does:** the existing settle path persists `budget_stop_interrupted` after any
    interrupted unit, so one isolated arm failure stops the stage (new D18). This shows as "Recorded stop:
    interrupted" in add. 127 `PER_ARM_RECORDS.md`.

**Proofs** (real processes, SIGKILL; `test_b4f_controller.py`):

| Boundary | Result |
|---|---|
| unit SIGKILL after 2 seals / mid-audit (fit 10) / after audit, before settlement | cut `parent_loss` (+ `absent_audit` / `absent_settlement`); 1 record; campaign STOP; 13 `not_run`; 14 records |
| unit SIGKILL after the durable settlement | finalized; the settlement governs |
| torn unit-journal write, then SIGKILL | torn tail ignored; cut `parent_loss` |
| unit stop inside the audit, a later dead-man cause | cut, first cause `budget_stop_held_card_seconds_deadline`; the dead-man cause kept as an incident |
| isolated K sidecar fallback STOP | start settled; K missing; span valid; campaign continues |
| hung loopback request, SIGTERM ignored | killed at the search deadline; δ measured 3.02 s; release callback once; cut `search_deadline` |
| **controller SIGKILL after each of its 17 appends, then restart** | journal identical to the uncrashed run in every case: each record exactly once, chain valid |
| torn controller-journal tail, restart | ignored and truncated; one campaign STOP |
| span-scope incident (co-tenant) on a two-start span | both starts cut `span_invalidated: …`; campaign STOP |
| real runner, U_max inside the audit (the r3 D14 case) | next fit refused (`B4FUnitStop`), settlement `stopped`, `first_stop_reason` kept, cut; analysis scores nothing |
| real runner, U_max before the audit (×1.5) | cut once, first cause `held_card_seconds_deadline`, `absent_audit` |
| real runner, K sidecar OOM fallback | K seal ineligible + arm incident; no unit STOP; finalized |
| real runner, ladder audit deadline passed | first fit refused; cut `ladder_audit_deadline` |

**Also shown on the default path** (the r3 test was updated): U_max inside the audit now scores **no** endpoint
(`MISSING_PRIMARY`, 4 × `unit_stop: …`), and the dead-man no longer loses the first cause.

### 3 · Prospective order correction (D15, item 5) — `b4f_roster.ORDER_RULE_PAIRED`

The rule `williams_mirror_pairs_v1` is deterministic and outcome-independent:
- consecutive starts form mirror pairs: a Williams row, then its reverse;
- rows start at `task_index mod 4`;
- the orientation alternates with task parity.

What it guarantees:
- every even prefix gives each arm mean position 1.5, with K before P in exactly half;
- every 8 starts use each arm in each position twice;
- the single residual row of an odd per-task count rotates across tasks.

`check_order_rule` recomputes and verifies a roster before exposure (freeze check). `check_roster` enforces it
whenever the roster declares the rule.

| N | rule | K before P | mean positions K/P/L/X (0-based) | worst task: K/P excess, mean spread |
|---|---|---|---|---|
| 21 | cycle (today) | 14/21 | 0.67 / 1.00 / 1.33 / 3.00 | 1, 2.33 |
| 21 | **paired** | 11/21 | 1.43 / 1.48 / 1.57 / 1.52 | 1, 1.00 (one residual row) |
| 28 | cycle | 21/28 | 0.75 / 1.25 / 1.75 / 2.25 | 2, 1.50 |
| 28 | **paired** | 14/28 | 1.5 each | 0, 0 |
| 364 | paired | 182/364 | 1.5 each | 0, 0 |

- Even starts per task balance exactly. Odd counts leave one rotated residual row per task.
- **Freeze N at an even starts-per-task count** where the budget allows. N and the roster digest are frozen at the
  sample-size freeze; nothing is frozen here.

### 4 · Sidecar rule (item 6)

- An isolated fallback STOP is arm scope: the arm is missing and its charges are kept.
- The analysis already blocks every affected planned complete-pair claim, and any missing K or P suppresses the
  primary (`MISSING_PRIMARY`).
- **New in the analysis output:**
  - `missingness.by_arm_cause` and `by_scope` (arm / unit / span / campaign);
  - per contrast, `paired_denominators` (planned starts, complete pairs, missing-pair starts) and
    `unconditional_comparison_supported` (false unless the plan is complete).
- Shared or uncertain impact invalidates the span. Parent loss and compromised isolation are unit scope.
- End to end (`c128_analysis_gate`, 14 starts):
  - starts 0–2 complete;
  - start 3 isolated K fallback;
  - start 4 a unit stop inside the audit;
  - then the campaign STOP.
- The resulting analysis:
  - `MISSING_PRIMARY`;
  - missing endpoints 41 = 1 (arm) + 4 (unit) + 36 (campaign);
  - K−P complete pairs 3/14, L−X 4/14.
- A tampered settlement loses its start: `no_authenticated_finalization`.

### 5 · Prediction binding (item 3 of the ruling)

**Published r4** is `034b15561` on main, `PREDICTION_AND_ANALYSIS.md` SHA-256 `3395b95a…`. The **r5 candidate** is
`reports/20261219-75-66/`, `7bf24092…`. The diff has exactly four hunks:
1. the title;
2. the binding sentence (PLAN and 8h r3);
3. two new paragraphs: the option-(b) proposer condition, and the denominators (*"Divide length stops and all
   invalid proposals … separately by all attempted calls"*);
4. the analysis binding line (`526d2aec…` at `bf8522c1a`; main's `206a6081…` excluded).

r4 states no denominator, so the attempted-call rule **adds to r4 and contradicts nothing published**. Answered-call
rates stay diagnostics (`call_summary` reports both).

**Rebind required.** This addendum changes `b4f_analysis.py` from `526d2aec…` to
**`6b78ec234a28b1a46bfa84e484b954d64e1fda151235c015610cc930f0193ec7`**.
- r5 §3 must be rebound.
- The verbatim code quotes in r4/r5 (`b4f_analysis.py:226–380` and `419–435`, at `526d2aec`) no longer match the
  file. The same code now sits at lines 231–462 and 500–520, with the D14 gate added.
- The Coordinator publishes the rebind. Compute did not edit the prediction file.

**Deployed prompt admission, truncation and failure treatment.**
- Client side (re-verified): there is no prompt-length admission.
  - `y ≤ 1,024` and `x + y ≤ 32,768` are checked on every answer; a violation is an arm STOP.
  - A length stop is one invalid call (add. 79, Local ACCEPTED).
  - No X cap is added (none has a binding reason).
- **Server side, for build `7a946565`: still unverified** (an overlong prompt may be refused or truncated). This
  needs one authorised read-only loopback probe on Ada, or Local's reading of that build's source. No contact was
  made.

### 6 · Item 7

- **Transport accounting linked to decisions.** `c128_transport_to_decision_linkage` covers every arm ending the
  executor can produce:
  - refused retry;
  - exhausted retries;
  - reservation BudgetStop;
  - sidecar fallback or loss;
  - run limit;
  - pin drift.

  For each it maps the terminal, cause and scope to the arm outcome, the pairs blocked and primary suppression. A
  test checks it against `_arm_cause` and `scope_of`.
- **Matched fields.** Each `c128_*` scenario carries a uniform set:
  - unit events;
  - seals and their eligibility;
  - stops and incidents;
  - the cut or finalization;
  - the analysis effect.

  The scripted four-arm path still has no transport (sends = calls). Tokens and sends stay on the production-manager
  trajectories (add. 127 §2).
- **Stopped audits cannot score** (item 2). **The campaign STOP is in the fixtures** (unit and controller tests).

## New deltas

- **D18.** The default settle path persists a budget STOP for any `interrupted` unit, including isolated arm
  failures, so the stage stops at the first isolated failure. The controller path corrects this; activation
  decides.
- **D19.** Proposer `service_lost` is classified arm scope, because the manifest gives fresh per-arm service state.
  If the proposer server can outlive an arm in a damaged state, it is shared impact, i.e. span scope. **Science to
  confirm.**
- **D20.** Activation wiring is open (§1): U_max → ladder ceiling, admission reserve, billing. A, S and δ are to be
  measured on Ada.

## Files

| File | What |
|---|---|
| `fixture_results_c128.json` | every `c128_*` scenario output (ladder table, controller proofs, runner-link runs, analysis gate, order balance, linkage, δ and S measurements) |
| `roster_balance.json` | position and precedence exposure, both rules, N = 14…364 |
| `t-new.log`, `t-aff.log`, `b4f-suite-final.log` | the new module, the affected modules, the full b4f suite on the final tree |
| `SHA256SUMS` | digests of the files above |

Code digests at `2b14dd15f`:
- `b4f_ladder.py` `c032cda6…`;
- `b4f_durable.py` `50fc0e9d…`;
- `b4f_controller.py` `2b7cfbec…`;
- `b4f_analysis.py` `6b78ec23…`;
- `b4f_runner.py` `835f9c47…`;
- `b4f_guards.py` `d0793d4b…`;
- `b4f_roster.py` `8a3345b8…`.

## Next

- **Local:** review the hooks and the inactive modules, including:
  - deployed exclusion, occupancy, attribution, containment, cleanup and release through hand-back (ruling item 7);
  - D18–D20.
- **Science:** recheck items 1, 4–6:
  - the bounds A/S/δ and the scope table;
  - the paired rule;
  - D19.
- **Coordinator:**
  - billing reconciliation (item 2);
  - the r5 rebind to the new analysis digest;
  - reconciliation of pins, attempts and receipts on the card (item 7).
- **Compute next:** the Ada measurements of A, S and δ, and the server prompt-overflow probe, once a contact is
  authorised.
