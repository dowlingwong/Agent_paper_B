# Compute 20261213-19 — §4A inventory correction addendum (scope deviation classification (a))

**for: coordinator / writer** · **Task.** `compute/20261213-19` — correction addendum to report
`compute/20261213-12` (the original report and its files stay unchanged). Authority: coordinator card
`tasks/compute/20261213-19-ablation-inventory-addendum.md`; scope review
`review-20261213-ablation-scope-claude` @ `957457f1c` (`docs/r1/reviews/ABLATION_INVENTORY_SCOPE_REVIEW_20261213.md`).
**No rerun.** This addendum corrects text and records the reader contract for any later §1 counting.

## Stated before the work

- **Task ID.** `compute/20261213-19`.
- **Base SHAs.** `origin/main` `5ecbc539ce70ccc266087d45416ae5343d909dd8`;
  `origin/coord/coordinator` `eda5213cc6701c87305bd83c9b018e1c5909e9f2`; `origin/coord/compute`
  `b8c1f229d35dbf4911d94e85e748aede4d64681c`.
- **Existing work resumed.** Report `20261213-12-ablation-inventory.md` at `5fdf76387`, collector
  `a555e39c`, inventory `0bfe5940…`, raw `38e1d5ab…`. These files are preserved byte for byte.
- **Next action.** Add a correcting addendum only: state what was opened, correct the four wrong or
  mislabelled statements, strike the A5 row, and record the reader contract for later §1 work.

## Result (five lines)

- **Classification (a): procedural scope deviation, no validity impact**, as the independent scope
  review found: the collector decoded both mixed proposal tables in full (test rows included) before
  filtering to train/dev, loaded the A5 predict-only test-prediction file (a primary-gate input), and
  read the train/dev label blocks by path instead of the approved reader. It wrote no input and no
  value entered the output.
- **The four statements below are corrected**; the narrow true statement is that **no test label block,
  evaluation block, gate output or C1 output file was opened**, and no test-row value or prediction
  value was reported. Gate *input* files were opened (see §1).
- **`t0_predictions_by_node` was mislabelled:** it covers **16 nodes = 8 T0 + 8 T1**, 6,658 vectors
  (5,012 T0 + 1,646 T1); the `t1_nodes_excluded` list repeats the same eight T1 task names and is wrong.
- **The context-model description was wrong:** model X fits on the **757 Sweep 2 training rows only**;
  the 1,904 figure is A5's pooled training set. The **A5 row is struck**: the development study needs
  the Phase-2 calibrated **dev** vectors, parent `114ed39e…`, through a verified
  proposal-to-prompt-to-vector map on Ada, not the test-prediction file `662991fa…`.
- **Reader contract recorded for any later §1 count** (allowlist before decode, approved label reader,
  `guard_table`, recorded checkout, explicit deny-list); no data were re-read and the usable train/dev
  counts and hashes of `compute/20261213-12` remain valid.

## 1. What the collector actually opened

The account follows the committed collector `ablation_inventory_collect.py` (`2bae3ce5…`) and the scope
review. No execution transcript was committed; the review states this residual explicitly.

| Item | Opened / decoded | Split or content | In §1 scope? |
|---|---|---|---|
| `r1.c3.p3_split` from `/work/dwong/c1_chain_rebind_20261213/paper-attempt-02` | Import; `load_pinned(pin_of_sha(b5967dd7…))` | Committed P3 split | Hygiene issue: the **C1 execution checkout** was used and its commit was not recorded. No effect on C1 (`c1_rates.py` `b74551a4…`). |
| Sweep 1 table `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table/proposals.jsonl` (`b713c423…`) | `json.loads` on **every line**, then filtered | All P3 splits, **test included**; 25 fields incl. `delta_hat`, `metric`, `known_metric`, `current_best_before`, `decision` | **No.** §1 bars mixed-table reads and requires test-row exclusion. |
| Sweep 2 table `/work/dwong/s2_audit_20261122/table/proposals.jsonl` (`379b17ca…`) | Same | Same | **No.** |
| Both `table/build.json` | sha256 only | — | Yes. |
| `label_block.traindev.jsonl` Sweep 1 `6a6327a3…`, Sweep 2 `7487b627…` | Full decode, split check, field histograms | Train/dev released partitions only | Substantively yes; **procedurally by path, not via `release.traindev_labels`/`open_partition`**, so the receipt is not re-checked and `guard_table` does not run. |
| Both train/dev `RECEIPT.json` | Decode; `counts`, `inputs`, `outputs` copied | Receipt counts include test audit-row totals and `evaluation_rows: 0` | Yes; those totals are already published on main. |
| `label.glob("*.jsonl")` | Filenames only | Only `label_block.traindev.jsonl` present | Yes. |
| A5 `/ceph/dwong/paperb_arms_frozen_20261208/artefacts/a5-predict-only/A5/predictions.json` (`662991fa…`) | **Full `json.loads`**, all 6,658 keys iterated, counts by task | **Gate-source test proposals, T0 and T1**; forecasts, not outcomes | **No.** §1 excludes predict-only and T1 rows; the study needs the dev projection of parent `114ed39e…`. |
| A5 `complete.json` (`70ca2389…`) / `temperature.json` (`51dc1879…`) | Decode / sha256 | Run metadata / calibration | Metadata; same out-of-scope artefact for `complete.json`. |
| A3 `model.txt` (`0f54e1ae…`), `calibration.json` (`dcc60720…`), G2 (`4f5f686b…`), A2 (`6cb2199b…`) | sha256 only | — | Yes. |
| Roster `dev.inputs.jsonl`, `dev.targets.jsonl`, `manifest.json` | Full decode; counts, task names, overlap | Dev only (181 + 181 rows) | Yes (dev). Train roster digests were not taken. |

**What did not enter the output.** Table and label statistics are computed only on lists filtered to
`train`/`dev`. Test rows were decoded and dropped; no test-row value, field histogram or count was
emitted. The A5 loop emitted only per-task key counts; no vector, key or value was printed. No test
label partition, raw label, evaluation block, test receipt, gate output or C1 output was opened. The
collector writes only to stdout. The only possible write was git-ignored `__pycache__` in the C1
checkout, which cannot change a hash-bound source file.

## 2. Exact corrections to `compute/20261213-12`

The original report and `reports/20261213-12-ablation-inventory/` are unchanged. These are the
corrected statements.

1. **Original:** "No test label, evaluation, gate or C1 file was opened" and
   `inventory.json: no_test_read: true` / `test_material_note` saying no gate or C1 file was opened.
   **Corrected:** no **test label block**, **evaluation block**, **gate output** or **C1 output** file
   was opened, and no test-row value or prediction value was reported. But **gate input files were
   opened**: the two mixed proposal tables (`b713c423…`, `379b17ca…`, test rows decoded) and the A5
   predict-only predictions (`662991fa…`, iterated for counts), and the **C1 execution checkout's**
   `p3_split` code was imported. Replace `no_test_read` with the three explicit fields:
   `test_outcome_values_read: false`, `test_split_metadata_decoded: true`,
   `gate_input_files_opened: ["sweep1 proposals.jsonl", "sweep2 proposals.jsonl", "A5 predictions.json"]`.
2. **Original:** `model_hashes.a5.t0_predictions_by_node` (and `t1_nodes_excluded`).
   **Corrected:** the dictionary covers **16 nodes, 8 T0 + 8 T1**: `digits_mlp`, `openml_breast_w`,
   `openml_climate`, `openml_credit_approval`, `openml_ionosphere`, `openml_sonar`, `openml_wdbc`,
   `tabular_mlp` (T0) plus `mlab_cifar10`, `mlab_imdb`, `mlab_ogbn_arxiv`, `mlgym_breakout_minatar`,
   `mlgym_cifar10`, `mlgym_fmnist`, `mlgym_houseprice`, `mlgym_titanic` (T1). Rename to
   `predictions_by_node_all_gate_tasks`; the counts are 5,012 T0 + 1,646 T1 = 6,658; delete
   `t1_nodes_excluded` (it repeats the T1 names and is not an exclusion).
3. **Original:** `design_freeze.context_model_X` = "1,904-row/757-row Sweep 2 train fit".
   **Corrected:** model X fits on the **757 Sweep 2 training rows only**; 1,904 is A5's pooled training
   set and is not the X fit. Keep the rest of the description (task-standardized features,
   `k=min(20, n)`, shrinkage `(Σ + 10T)/(k+10)`, proposal block `[MASK]`, no tuning, no LLM inference).
4. **Original:** "Model hashes … A5 pooled predictions `662991fa…` (6,658 vectors, 5,012 T0-only) …
   A5 dev replay 371 rows / max error 0.0". **Corrected:** **strike the A5 row** from §4A use — the
   prediction file `662991fa…`, `complete.json` `70ca2389…` and the by-task counts are not the
   artefact the development study needs. The study uses the Phase-2 calibrated **dev** vectors, parent
   `114ed39e…` (`dev_replay.phase2_predictions_sha256`), through a verified
   proposal-to-prompt-to-vector map on Ada. The 371-row / max-error-0.0 replay is metadata only and
   supports no §4A comparison. Also replace "5,012 T0-only" by "5,012 T0 + 1,646 T1 = 6,658".

## 3. What remains usable, and the reader contract for later work

- **Usable unchanged:** the train/dev table rows (2,526 Sweep 1, 2,529 Sweep 2), label rows
  (869 / 1,272), unjoined rows (1,657 / 1,257), field-presence histograms, table/build/label/receipt/
  roster-dev digests and the published-join reproduction. They equal the published diagnostics.
- **Not usable:** the A5 predict-only row and any T1 or test-row quantity.
- **Reader contract for any later §1 count:** (i) apply the P3 train/dev **allowlist before decoding
  rows**; (ii) read labels through `release.traindev_labels` / `open_partition`, not by path, and run
  `guard_table`; (iii) record the task checkout SHA and do not borrow the C1 execution checkout;
  (iv) never open `a5-predict-only`, A3/A5 gate predictions, test receipts/partitions or T1 material;
  (v) report counts and hashes only.
- **Bookkeeping:** the pre-declared reduced-X fallback `7da6b322b` is the adopted fallback
  (coordinator, 13 Dec); the design freeze `750bb50a` predates the inventory and does not need
  re-establishing. The adopted disclosure sentence for the ablation provenance appendix is in
  `review-20261213-ablation-scope-claude` §5.

## Branch, tests and review

- **Deliverable branch.** `compute-20261213-19-ablation-addendum` (this addendum only; the original
  report, collector and inventory are untouched).
- **Report branch.** `coord/compute`, this file under `reports/`.
- **Tests.** None: this is a report-only correction; no code or data was re-read. JSON hash references
  were taken from the committed inventory and scope review.
- **Review verdict.** Classification (a), **no validity impact**, per independent scope review
  `957457f1c`. The original inventory is not used beyond the train/dev counts and hashes the review
  accepted. No worker review is required for a text addendum; the coordinator merges it.
- **What happens next.** Writer may use the train/dev count/hash rows for §4A item 2; the A5 row stays
  unusable until an authorized dev-only provenance check binds `114ed39e…`. No new collection, no
  rerun, no gate or C1 action follows from this addendum.

## Decided alone

Kept the original report and inventory files byte-identical, wrote the correction as a separate
addendum, and made no data or code change. No server was accessed for this task and no partition,
predict-only file or gate output was opened.
