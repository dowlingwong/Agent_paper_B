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
