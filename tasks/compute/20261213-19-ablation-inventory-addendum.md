# compute/20261213-19 — §4A inventory: correction addendum (scope deviation, classification (a))

Scope review `review-20261213-ablation-scope-claude` @ 957457f1c: (a) procedural scope deviation, no validity impact. Your collector a555e39c
decoded all rows of proposal tables b713c423 / 379b17ca (test rows included; 25 fields incl. delta_hat, metric, decision; no delta_label,
evaluation or gate field) before filtering to train/dev, loaded the A5 predict-only file 662991fa (gate input, 6,658 test-proposal predictions;
only per-task key counts output), opened train/dev label blocks by path instead of the approved reader, and imported p3_split from the C1 checkout.
Write an ADDENDUM to report 20261213-12 (keep the original unchanged): correct "no gate/C1 file opened" and `no_test_read: true`; note that
`t0_predictions_by_node` includes T1 tasks; correct the context-model description ("1,904/757"); strike the A5 row (the study needs the dev parent
114ed39e). For any later §1 counting: apply the train/dev allowlist BEFORE decoding rows, use the approved label reader and guard_table, record
the checkout, never open predict-only, gate or T1 files. No rerun now. Report.
