# §4F stage · Coordinator note · 07:07 CET 19 Dec 2026

The stage record (Compute, `coord/compute` e75921e4d, `reports/20261219-4f-stage-record/`) was drafted with its code binding set to `PENDING_LOCAL_74_ADDENDUM_4`. This note supplies that binding and the Coordinator's acceptance.

- **Code binding (final).** Branch `local-20261219-74-paperb-4f-implementation` @ **`2e8b31cd5a1c034c1c50e07ec530dd1d59a3e670`**, with stage inputs `0fe88fda77fa6d63f436f6d205678e2757b005853d154f98efa64bf655e02d58` (`coord/local` 3ea8b1fd5, `reports/20261219-74-addendum-4-stage-binding.md`).
  - **N = 364 is a constant** checked against the frozen stage record, together with the roster, the seed blocks and the disjointness of registry, configuration and exposure. There are 10 affected tests.
  - **Matched full suite:** final against base 710ca9c14 gives an **identical FAILED/ERROR set** (`611332a1…`, 0 new). Torch modules: 42 passed.
  - **The `epoch()` divergence raise** (`sgd_dl_restore.py:260,286`) is shown with file:line to be unreachable from §4F; it belongs to the C pilot path only.
- **Technical acceptance and publication.** The Coordinator merged 2e8b31cd5 into research main **a4c3262c6** (D8 ok). This is engineering only.
- **Rebinding before admission.** Compute sets `pins.json` `code_binding` to 2e8b31cd5 with its four code hashes, re-runs `verify_packet.py`, and publishes the result. A mismatch refuses admission.
- **Configuration qualification.** -75 r4, 760398.0 PASS (`coord/compute` df592addc): c = 0.056427638 GPU-h per campaign, so N = 7 × min(52, floor(260/(30.8 c))) = 364 by the formula Science accepted in design v2.
- **Lessons carried over from D.3c** (Science r3 on -76). The record binds:
  - a per-start cap U_max = 1.0 GPU-h, with feasible admission per task;
  - independent bounded release of the lease;
  - an uncapped actual-cost ledger;
  - isolation keyed by campaign and attempt at the actual consumers;
  - a storage check, including partial audits, before each attempt.
- **Launch condition carried over from D.3c.** The guard and dead-man modules must be **wired into the actual §4F runner**: a reviewed launch binding with an integration test, checked by Local. Admission comes only after that.
- **Publication order.** Raw outputs come first; then the Coordinator's independent recomputation; then one Science result verdict; and only then Writer.
- **Still required for launch.** Science stage ACCEPT; the PLAN row; the reviewed launch binding; live checks of authority, lease and host on `c03-001-175`; and -63 continuing first.

## Revision 1 · 07:11 CET 19 Dec · Coordinator items 4 and 6 of Science REVISE (`20261219-4f-stage`, ruling `reports/20261219-sci-packets/B4F_STAGE_SCIENCE_RULING.md`)

### Item 4 · One first-start checkpoint, and the order of commitments, reads and audits

**The conflict.** The stage record §"First-start" says that order 0 runs "its four campaigns and 50 audit fits". `execution_plan.json` says the scope is "the first four campaigns only". **The binding scope is the four search campaigns of order 0** (`digits_mlp__s11300001`, arm order P, K, X, L), with **no audit fit**. The audit of order 0 follows the rule for every start (item 4c).

**Before exposure, published on coord and bound in the PLAN row:**
- this note;
- the stage record with code 2e8b31cd5 and stage inputs `0fe88fda…`;
- the analysis code `r1/c3/b4f_analysis.py` and its digest;
- the frozen analysis: primary contrast K − P, equal-task mean paired terminal gain over ten audit seeds per start, divided by the frozen `sigma_node`, with the stratified paired t interval. It is **descriptive at every N**. There is **no directional prediction**, and position is reported both to 0 and to +0.20, as in design v2;
- the blind four-campaign stop rule.

**a · The blind four-campaign checkpoint.** After order 0's four campaigns, the Coordinator checks **technical fields only**:
- four COMPLETE;
- pair checks;
- the fallback count against its denominator (item 2);
- charges;
- ledger hash chains;
- verified copies;
- no metric in any public file.

If any of these fails, or a STOP occurs, the run stops and is preserved. If all pass, the remaining 363 starts follow in roster order under R1-BC-CONTINUOUS-DISPATCH.

**b · Permitted reads during the run.** Only status, counts, pair checks, fallback counts and denominators, charges, digests, copy verification and STOP records. **No campaign outcome, audit value, or mean, sign or interval of any contrast is read** until every unit is terminal and sealed.

**c · Per start, in this order:**
1. the search completes;
2. the search outputs are **sealed**;
3. the forecast and ledger hashes are **published on `coord/compute` before that start's audit**;
4. the audit runs **once**. Each audit unit is **single-use**, and its 50 fits are charged to the separate 48 CPU-h ledger;
5. the audit seal is published.

Copies go to a second host and are verified by hash before any further unit uses the host.

**d · After all units are terminal.**
1. The complete raw evidence is published.
2. The Coordinator scores independently, with its own script that does not import the `b4f_*` modules. The comparison against Local's analysis output is published in full.
3. One Science result verdict follows.
4. Writer comes last.

Every outcome is reported, including failures, divergences, interruptions, agreements and legitimate cap stops.

### Item 6 · One attempt, the maximum number of jobs, zero retries, and the recovery exception

- **Search units (GPU).**
  - **First attempts:** 364, one per start, with `max_retries = 0`.
  - **Recovery** is limited to a **zero-exposure admission failure**: a job that ended **before its first proposer or sidecar request, before any campaign ledger record, and before any data or audit read**, shown by its receipt. Examples are a transfer, image, GPU-identity or lease check that refused before the services started.
  - **Limit:** at most **one** recovery admission per start, in a fresh attempt directory with the same pins, card, roster and arm order, charged in full within the 260 GPU-h, and reserved by R.
  - **No recovery after exposure.** A failure after any exposure leaves the unit **interrupted**: preserved, unscored and reported.
  - **Job ceiling:** 364 first-attempt jobs plus only these recovery jobs, each recorded.
- **Audit units (CPU).** R1-BC-CPU-ADMISSION-RETRY applies in its exact form.
  - **When:** one reserved second start of an audit unit, released by the Coordinator only after a **proven environment refusal before any fit or label access**.
  - **Limit:** **one** allowance for the whole stage, with no stacking across versions or units.
  - **Never recovered:** a consumed audit unit or any fit already run.
- **Refits.** The two locked one-time refits K and P are **consumed one-time operations** and are **never** recovered or repeated.
- **Durable attempt reconciliation.**
  - **Journal:** every attempt is journalled (intent, submitted, terminal) under a stable key.
  - **Each admission** first reconciles the journal against HTCondor history. It refuses on a duplicate, unknown or ambiguous state, and prints the remaining allowances: GPU-h, CPU-h, the recovery reserve, the audit retry allowance, and the starts outstanding.
  - **Publication:** the reconciliation is published with the run evidence.

## Revision 2 · 13:12 CET 19 Dec 2026 · answers to Science `20261219-4f-stage-r2` items 1, 2 and 6 (the Coordinator's parts)

**Item 1: prediction.** The sentence in revision 1, "There is no directional prediction … as in design v2", is **withdrawn**. It was carried over by mistake from the D.3c ruling. The controlling design-v2 text (ruling `20261219-b-4f-design-v2`, items 2, 3 and 5) predicts **Kev-Decision > Kev-Pred**, with descriptive estimation. The verbatim excerpt, the prediction, the interpretation table, and the analysis code and its digest are in `PREDICTION_AND_ANALYSIS.md`, SHA-256 **`378c0b7fc9357cda0cc5eae056bb6550153c2f13899fba02843b06e3776474f4`**. That digest is bound in stage record revision 4 and in the PLAN row before exposure.

**Item 2: code binding.** The mandatory binding to 2e8b31cd5 and `0fe88fda…` in revision 1 is **superseded**. The effective binding is:
- the launch binding `compute-20261219-75-b4f-launch-binding` @ **d008d6b11eab155afb892293655519734c19b988**, which merges Local 3083cd6b9;
- stage inputs **`5e424532547c7c5cb1cec71af26bfbe651ec17c3c714d55f0251facdcf1c661d`**;
- the canonical modules `bc_lease_guard.py` `a1a95e24…` and `d3c_audit_isolation.py` `f7468b4f…`.

The revision-2a verification is historical. Before resubmission, Compute rebinds `pins.json` to d008d6b11 for data, refit, job and analysis. It re-runs `verify_packet.py` at that commit and publishes a **cleared extract** of the effective pins together with the fresh verification receipt (compute -75 addendum 30). A mismatch refuses admission.

**Item 6: recovery and remaining allowances.**
- **One recovery rule, bound in the effective job manifest** (`execution_plan.json` at revision 4, enforced by `bc_lease_guard.check_recovery_eligibility`):
  - recovery is allowed only after an explicit zero-exposure admission-failure receipt: no proposer or sidecar request, no campaign-ledger record, no data read and no audit read;
  - at most one recovery per start, in a fresh attempt directory, with the same pins, card, roster and order;
  - the recovery is charged in full and reserved;
  - **recovery is prohibited after any exposure or any consumption of an allowance.**

  The single stage-wide R1-BC-CPU-ADMISSION-RETRY exception is kept for the audit CPU admission only. It is not a recovery and is never available after an audit read.
- **Pre-access consumption checks.**
  - Before every admission, the durable ledger is reconciled across all attempt directories. S is the actual uncapped spend; charged-only entries are refused (compute -75 addendum 30 item 4).
  - The per-start campaign, call, run and audit-fit counters are read from that reconciled ledger. If any allowance would be exceeded, admission is refused before any access.
- **Remaining allowances.** Compute publishes the table from the reconciled ledger in stage record revision 4. Each row shows cap, spent and remaining:
  - search: 1,456 campaigns, 20 runs and 80 calls each, and 260 campaign GPU-h;
  - refits: K and P, one attempt each, 2 GPU-h in total;
  - audit: 50 fits per start, 18,200 fits and 48 CPU-h;
  - engineering: 2 GPU-h, of which 0.84 is spent.

  The 260 GPU-h cap is enforced by the ledger predicate B = 260 − S − Q ≥ 2.0167. The per-start U_max of 1.0 GPU-h does not enforce it.

## Revision 3 · 14:34 CET 19 Dec 2026 · answers to Science `20261219-4f-stage-r3`, items 1–3 (the Coordinator's parts)

**Item 1: one binding, one allowances file.** The d008d6b11 binding named in revision 2 is **superseded** by:
- the launch binding `compute-20261219-75-b4f-launch-binding` @ **6151221de387b47ef4a20f5dcc3059d651757bda**, which is d008d6b11 plus the M1 fix and the item-4 and item-5 code, all reviewed by Local;
- stage inputs **`5e424532…`**.

**From now on, this note names no commit of its own.** The effective binding is the `active_binding` of the latest stage record revision, which must carry a fresh `verify_packet.py` receipt for that commit. Any later tip change requires a new record revision and a new receipt.

The remaining-allowances file has two digests in circulation: `4d0cfe59…` in revision 4a and `2c3cfd7d…` elsewhere. Compute is publishing a single regenerated file (compute -75 addendum 32). Record revision 5 binds that one digest, and every other reference is withdrawn. The effective cleared extracts of the data, roster, refit, job and analysis pins, together with the current verification receipt, go to Science as **direct inputs**.

**Item 2: interpretation.**
- `PREDICTION_AND_ANALYSIS.md` revision 1, SHA-256 **`ca2d0470749b46bb7f4581e0a2835f0a80e7e43602d56408a6d3781c4ae86f73`**, supersedes `378c0b7f…`.
- It classifies the interval **independently** against 0 and against +0.20, with strict inequalities matching `b4f_analysis._position`. Boundary values count as "includes".
- It gives a fixed reading for every possible pair of classifications, including "above 0, below +0.20" (a positive gain below the useful threshold).
- It binds the scoring consequences of divergent search runs and of divergent audit fits.

**Item 3: weight verification versus the blind checkpoint, and durable consumption.** The fixed order for the stage is:
1. **Refit K, then refit P.** These are one-time operations. **Before each refit**, a durable consumption record is written: refit name, recipe digest, inputs digest, start time and `consumed: true`. A refit whose consumption record exists but has no terminal receipt is **refused**, never re-run. The same applies after a restart, or if the record is ambiguous or duplicated. Refits have no recovery.
2. **The pre-campaign loaded-weight gate.** This is not the checkpoint. Before **any** campaign of order 0, both deployed models are loaded on the target configuration, and the gate checks four things: their weight digests are published; K ≠ P; each matches its own refit receipt; and each matches the routing table. A failure is a stage STOP **before any exposure**.
3. **Order 0's four search campaigns**, then the **blind technical checkpoint** of revision 1 item 4a. It checks technical fields only and never outcomes.
4. **For every start: seal, then hash publication, then the single-use audit.** **Before each audit**, a durable consumption record is written: start, seeds, `consumed: true`. An audit whose consumption record exists without a terminal receipt is **refused** after restart or on ambiguity.

The existing exceptions stand unchanged, and neither applies after any consumption:
- **Search recovery:** only after a zero-exposure admission failure, at most one per start.
- **R1-BC-CPU-ADMISSION-RETRY:** a single stage-wide exception, only when the audit consumption record shows that no fit and no label read has occurred.
