# Compute -75 add. 142 — progress: steps 1–2 committed (guard and runner Q4/Q5/Q7, INACTIVE); step 3 next

- **Card:** -75 add. 142 (Science checkpoint ruling Q3–Q7 in Compute's modules, inactive). Order kept: 140 → 144/145 → 141 → 142. The add. 141 review was finished first and published at `fb3558f5e`; the add. 143–145 records at `c9583df72`.
- **Code branch** `compute-20261219-75-b4f-launch-binding`, all fast-forward:
  - `7854f96b2` (add. 140)
  - → **`4d09ff18fb0c34e98706082b67f9ed15049e22a6`** (step 1, guard)
  - → **`81cb94493acf36b17e3dd343ce6d63f9183e80df`** (step 2, runner)
- **Not a finished task.** The full suite runs once, on the final code, after step 3 (Tier 2 rule).

## Done

| Step | Ruling item | Change (b4f_guards / b4f_runner) |
|---|---|---|
| 1 | **Q4** carried allowance | `B4FBudgetGuard.admit_segment`: admits the next segment against 3,600 − carried and the tighter original-span ladder remainder. Carried is summed from the guard's **own durable paused segment records**; the open-start summary and the checkpoint value are cross-checked, and a mismatch refuses. **One liability allowance per start:** charge bound 3,660 − carried, no renewed 60 s. Refuses: a non-next generation, another card, a changed F, a missing checkpoint digest, too little time for completion + hand-back, and any STOP. A plain `admit` of a paused or closed segmented start is refused |
| 1 | **Q5** settlement | `settle(status="paused")` is nonterminal. It needs no STOP, no outcome, a clean confirmed release and an in-balance charge; anything else is refused and must settle `stopped`. Immutable segment records (`segment_sha256`). The next other-status settlement is the start's **one** terminal record, with every segment digest and the start total |
| 1 | **Q7** | `recover_dead_unit` records `evidence.unit_stop` = the first stop cause |
| 2 | **Q5** runner | `settle("paused")` only under v2-t1 (through release) and unstopped. No `terminal.json`; durable `segments/paused-NNN.json`, never overwritten |
| 2 | **Q7** runner | `settle("interrupted")` with `checkpoint_refusal` / `recovery_cause` evidence is refused (Local R-M1) |

**Local -83 B1 now closes in the guard.** A pause at 3,000 card-s plus a resume STOPs at 600 more, i.e. **3,600 in total**; it used to reach 6,590 without a trigger. The B5 aggregation gives 1,200 + 300 + 500 = 2,000 card-s, charged once, with one terminal record (tests).

**Tests:**
- `test_b4f_segments_142.py`: 21 passed.
- Affected set (segments_142, accounting_version_140, clock_map_138/133, ladder_r4, controller, joint_attack): **129 passed, 0 failed**.
- Unsegmented units are unchanged: no new key, same deadline (test).

## Next (step 3, then the single full suite)

- **Q3 re-entry:**
  - `B4FUnitRunner.admit_segment`: same `attempt_id`, a `segments/<generation>/` root with `exist_ok=False`, the registry lease (fenced), a reconciled claim and the same card and runtime pins;
  - the ladder ceiling re-based from the original span;
  - the controller journals `segment_paused` / `segment_resumed` by generation, and a second resume of the same generation is a duplicate.
- **Q6:** admission through one cross-route registry and ledger. This waits for Local's fixes to `b4f_ownership` (add. 141 M3–M5: reconciliation after a fence, fenced cancel, one authority host).
- **Analysis reader (Q7, proposal only, needs a reviewed analysis pin):** `unit_stop_through_settlement` should read the evidence keys before the status. A start with segments and no terminal should be `unfinished_start`.
- **Known gap to close in step 3:** the ledger reconciliation (`reconcile_attempt_directories`) refuses an attempt directory without `terminal.json`. A paused start's directory must be recognised as an open segment, not as ambiguous.
- Then the full b4f suite once on the final code, detached, with zero new failing IDs.

**Unchanged:** nothing submitted, no remote job, no contact. A100-Q is held. The STOPs are kept.
