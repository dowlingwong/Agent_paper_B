# local/20261210-04 — P1 theory diagnostics: run the two prioritized analyses (after the P0 units are in review)

Inventory `writer-20261210-02-theory-diagnostics-inventory` @ 09634f73 (docs/r1/proposals/PAPER_B_THEORY_DIAGNOSTICS_INVENTORY_20261210.md),
review `review-20261210-diagnostics-inventory-claude` @ 62740942: ACCEPTED WITH CONDITIONS. Run analyses P1 (executed-result history adds
out-of-sample predictive value given proposal history) and P2 (residual correlation within incumbent spells) **with these coordinator
conditions (review conditions 1–7; small-cluster choice (a) taken by the coordinator; descriptive diagnostics, not confirmatory):**
1. Resampling unit = the P3 instance `<node>__s<seed>`, carrying both memory modes and all its rows, pairs and spells. No interval pooled
   across sweeps.
2. P1 primary: instance-grouped cross-fit over the 9 train+dev instances per node (train→dev only as a sensitivity); P2 on train+dev.
3. One primary estimand per analysis: the equal-node pooled summary over the seven primary nodes, reported per sweep, no combined verdict.
   P1 "adds value beyond estimation error" = lower 95 % bound > 0. P2: within-spell correlation and within-minus-boundary difference with
   intervals. Everything else descriptive, unadjusted, labelled so.
4. Pin inputs: proposal tables by the receipts' `proposals_sha256` (sweep 1 `b713c423…`, sweep 2 `379b17ca…`); ledger indexes `812468e2…`
   (sweep 1) and `b4697c49…` (sweep 2) with their authority rows. **First step: a label-free preflight** of whether the raw ledgers can be
   read outside sealed paths; the table-only fallback (explicit gap markers) is fixed before any label is read. Require `sigma_node`
   equality at the join. Labels only via the receipted `traindev_labels` reader (R1-S2-LABELS-TRAINDEV-RELEASE, R1-SWEEP1-RELEASE-COMPAT,
   R1-SWEEP2-LABELS-FREEZE). No test/evaluation data.
5. Position = ordinal of the proposal attempt in the ledger; list the hashed token templates and which inputs are standardized.
6. Do **not** run `r1/c3/ni_masking.py` (it reads evaluation-half values). `r1/c3/duplicate_report.py` may be reused for counts.
7. **Firewall:** these outputs do not inform A4 arm design or selection until the A4 freeze or signed omission is recorded; keep them on
   a branch, not in A4 materials.
Checks 1, 2 and 5 stay pending until they carry an authority citation and a test-instance scope (review F6). Report coverage, intervals,
cluster counts; hand to Writer after review.

## Coordinator classification of the 10 Dec preflight scope incident (reports/20261210-04-theory-diagnostics-preflight.md)
The first label-free inventory globbed all 288 committed sweep-1 root ledgers, including 144 test-instance raw search ledgers, before the
P3 train/dev filter. No audit/test label, evaluation value or sealed path was opened; only aggregate counts and file hashes were computed,
none retained in any output; the read was stopped and discarded. **Classification: procedural scope deviation, disclosed, no information
exposure into any frozen arm, gate, A4 or C1 artefact (the inputs are committed, unsealed search ledgers; no value retained).** It must be
listed in the diagnostics report's disclosures. **The train/dev-only implementation may proceed to review and a Compute handoff**, opening
only the 144 receipted train/dev roots; add a guard that refuses any root outside the P3 train/dev list before any file is opened, with a
test. Order unchanged: P0 cards (A4, C1 chain-check checkout) come first.

## Coordinator decisions (10 Dec 23:15) — F4 and the A4 firewall; diagnostics may run
- **F4 (mixed-table byte read) — authorized:** reading the full bytes of the receipted proposal tables (b713c423…, 379b17ca…) only to verify
  their SHA pins is allowed; only P3 train/dev rows are parsed and retained; no label/evaluation value of a test instance is read (labels
  only through the receipted `traindev_labels` reader). Keep the disclosure in the methods.
- **A4 firewall — confirmed, not a blocker for running:** the A4 design is fixed by the signed amendment (R1-A4-SUPPLEMENTARY-FREEZE) and
  R1-A4-DECISIONS; the diagnostics outputs stay on their branch/evidence store, are not read by anyone working on A4, and are not cited in
  any A4 material until the A4 supplementary record or signed omission is published.
Uncomment the Compute handoff block (label-free preflight first, then the real run) on the accepted tip b570fc3c; card Compute to run it
from a detached checkout; report coverage, intervals and cluster counts; no test data.
