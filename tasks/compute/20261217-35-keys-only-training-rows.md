# compute/20261217-35 — keys-only training rows for the exposure map (tier 2, one CPU, after -30 is delivered)

Local -29 needs the proposals that released A5 saw in training, without labels. Source: `/work/dwong/paperb/kev_fold_rows_v1/attempt-04/rows.jsonl`, sha256 df74c4d3180fddfedbe4b5b34bb253728e9a7cacc6410129013c8f3881875f5f (5,055 Sweep 1 and Sweep 2 rows of the T0 tasks, train and dev only).

1. Check the digest. Copy with a small program only `proposal_id, instance, node, prompt` and the split name (train or dev) to a new file. Print no row and no other field. Check each instance against the P3 split v2 (4dd46796…): any test row: stop, no output.
2. State from the released A5 data specification (a978eb5e…), counts only, whether these 5,055 rows are all T0 rows that A5 was fitted, stopped, calibrated or selected on. If some are missing, name the source and the number and stop there; do not open the mixed proposal tables.
3. Send the file to the Mac for Local as with the earlier copies; digest on both sides. T1 rows are not needed, their tasks do not occur in §4A.

Not on `coord/*`, not on GitHub: path and digest only. The closed A5 forecast file stays closed.
