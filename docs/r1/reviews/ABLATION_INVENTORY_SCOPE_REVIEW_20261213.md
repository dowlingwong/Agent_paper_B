# Scope review: §4A information-ablation metadata inventory (compute/20261213-12)

**Reviewer.** Independent scope reviewer (Claude), 13 December 2026. Static review of committed code and
outputs only. The collector was not run, no server was accessed, and no label, test, evaluation, gate or C1
partition was opened by the reviewer.

**Verdict: (a) procedural scope deviation with no validity impact.** The collector read two kinds of input
that design v1.1 §1 excludes. It decoded every row of the two mixed-split proposal feature tables before
filtering to train/dev. It also loaded the frozen A5 predict-only test prediction file, which is a primary-gate
input. Neither file contains a label, audit, evaluation, C1 or gate-result field. Nothing derived from test
rows or prediction values entered the output, beyond per-task prediction counts that are already published.
The run wrote nothing to any input. It ran before the C1 and gate reads, and both reads used fixed code and
hash-pinned inputs. The matching rule and context model were committed before the inventory and published by
hash in PLAN. The development study's preregistration is therefore intact. The inventory report contains
false or mislabeled statements that need a correcting addendum. Its A5 row is the wrong artefact for the
study.

## Sources examined

| Item | Ref | Commit time (CET) |
|---|---|---|
| Design v1.1, file sha256 `f538598b…` | `750bb50aad2ae55dcb3651dd6ef663319fd90bd9` (branch `writer-20261213-11-ablation-design-v1-1`) | 13 Dec 08:46:50 |
| Design review (ACCEPT) | `19ffb74464cfc9797998075383bc982f444afa2f` | 09:09:38 |
| v1.1 minors (not named by the authorization) | `7da6b322b` (branch `writer-20261213-12-ablation-v1-1-minors`) | 09:19:58 |
| PLAN §10 row R1-B-ABLATION-INVENTORY on main, citing `750bb50a` | `9ba9d52de` | 12:06:39 |
| Compute card | `tasks/compute/20261213-12-ablation-inventory.md` on `origin/coord/coordinator` | — |
| Collector and inventory (collector sha256 `2bae3ce5…`, inventory.json `0bfe5940…`, inventory_raw.json `38e1d5ab…`) | `a555e39c2158826a7bd1deecf7e770d98fa737dc` | 12:18:23 |
| Compute report | `5fdf76387` on `origin/coord/compute` | 12:33:38 |
| Writer STOP | `431540dd6`, `dce2ffdd9` on `origin/coord/writer` | 15:16 |
| C1 first-reader review merged | `d6a30f300` | 15:17 (read ≈13:45) |
| Gate step 5 / step 6 primary published | `d600fb271` / `5ecbc539c` | 15:26 / 15:29 (read ≈14:30) |

`SHA256SUMS` on the Compute branch matches the committed `inventory.json` and `inventory_raw.json`. I
recomputed both hashes locally.

## 1. What the collector opened and decoded

The account below follows `ablation_inventory_collect.py` at `a555e39c`. It assumes the committed bytes are
the script that ran. No execution log or shell transcript was committed. The output schema and values in
`inventory_raw.json` agree with the script's `print` statement.

| # | Path (deepthought) | Operation | Splits / content | In §1 scope? |
|---|---|---|---|---|
| 1 | `/work/dwong/c1_chain_rebind_20261213/paper-attempt-02` added to `sys.path`; `r1.c3.p3_split` imported | Python import. `load_pinned(pin_of_sha(b5967dd7…))` reads the committed split file | Split assignment for all instances (public, committed) | Code reuse from the **C1 execution checkout**. This is a hygiene issue: the checkout commit was not recorded, and `__pycache__` may have been written there. `__pycache__/` is git-ignored, and C1 binds `c1_rates.py` by sha256 (`b74551a4…`). No effect. |
| 2 | Sweep 1 `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table/proposals.jsonl` (sha256 `b713c423…`) | **`json.loads` on every line**, then `split_of(instance)`. Train/dev rows kept; other rows discarded | All P3 splits, including **test** | **No.** §1 bars "direct read of mixed tables" and requires test rows to be excluded. |
| 3 | Sweep 2 `/work/dwong/s2_audit_20261122/table/proposals.jsonl` (sha256 `379b17ca…`) | Same as row 2 | All splits, including **test** | **No**, as for row 2 |
| 4 | Both `table/build.json` | sha256 only | — | Yes |
| 5 | `…/release_sweep1_traindev/sweep1/traindev/label_block.traindev.jsonl` (`6a6327a3…`) and Sweep 2 `…/release_sweep2_traindev_v2/sweep2/traindev/label_block.traindev.jsonl` (`7487b627…`) | Full decode, split check that raises on non-P3 instances, field histograms | Train/dev label partitions only, the released partitions | Substantively yes. Procedurally they were opened by path, not through `release.traindev_labels`/`open_partition`, the approved reader that re-checks the receipt. |
| 6 | Both train/dev `RECEIPT.json` | Decode; `counts`, `inputs`, `outputs` copied to output | Receipt `counts` include **test audit-row totals** (856; 1,228) and `evaluation_rows: 0` | Yes. These totals are already on main (`docs/r1/reports/release_20261122/RECEIPT_*_traindev*.json`). |
| 7 | `label.glob("*.jsonl")` inside each traindev directory | Filenames only | Only `label_block.traindev.jsonl` was present | Yes |
| 8 | `/ceph/dwong/paperb_arms_frozen_20261208/artefacts/a5-predict-only/A5/predictions.json` (sha256 **`662991fa…`**) | **Full `json.loads`.** Iterated all 6,658 keys, counted by task. Prediction values were held in memory and not emitted | **Gate-source test proposals, T0 and T1** (A5 predict-only `-b`, `a5_predict_only_b_result_20261208/RECORD.md`). This is the **A5 primary-prediction pin** of the gate plan (`C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md` §3.2) and of `d8_gate_step5/build.json`. | **No.** §1 excludes "predict-only and T1 rows" and asks for the dev projection of parent `114ed39e…` on Ada. |
| 9 | Same root, `A5/complete.json` | Decode; `n_predictions` and `dev_replay` copied | Run metadata | Metadata. It belongs to the same out-of-scope artefact. |
| 10 | A5 `temperature.json`; A3 `model.txt` and `calibration.json` | sha256 only | — | Yes (hash only) |
| 11 | `/ceph/dwong/qwen4_20261206/roster-decision-20261207/dev.inputs.jsonl`, `dev.targets.jsonl`, `manifest.json` | Full decode of 181 + 181 dev rows; counts, task names, instance overlap | Dev only. Targets are dev soft labels. | Yes (dev). The design also asks for train digests, which were not taken. |

**Fields in the mixed proposal tables.** `inventory_raw.json` lists the 25 keys present on train/dev rows.
`budget_index, candidate_hash, current_best_before, decision, delta_hat, duplicate, edit, edit_kind, features,
incumbent_hash, inert, inert_kind, instance, instance_seed, known_metric, memory_mode, metric, node, noop,
noop_kind, proposal_id, rule_skip, sigma_cmp, sigma_node, source`. They come from `dataset.row_of`, which
spreads `p.outcome`. `delta_hat`, `metric`, `known_metric`, `current_best_before` and `decision` are
**search-time observations recorded in the live ledger**: the observation H and the live keep or discard
decision. They are not the independent five-seed audit. The table contains no `delta_label`, `se_label`,
`seeds`, `soft_parameters`, evaluation value, C1 rate or gate statistic. `analysis_guard.guard_table` and
`arms_constants` treat a table row that carries a label or evaluation value as a refusal condition. The
same builder produced train/dev and test rows. So for test rows, the collector decoded features and
search-time observations, but no outcome label. Both tables are also gate inputs. The project's own
sanctioned reader, `dataset.load_table` used by `arms_freeze`, likewise decodes the whole table before the
P3 filter. The substantive exposure therefore matches previously authorized readers. The deviation is from
the stricter §1 rule, and from skipping `guard_table`.

**A5 file contents.** The file holds one calibrated 12-bin vector per gate-population test proposal:
5,012 T0 and 1,646 T1. The by-task counts equal the published LONO/LOSO totals (684/596/600/585/610/637/684,
541 + 1,105) in `a5_predict_only_b_result_20261208/RECORD.md`. The file holds forecasts, not outcomes.

## 2. Did any test or evaluation outcome, label, or C1/gate result enter the output?

**No, and none could have through this code.**

- Table and label statistics are computed only on lists filtered to `train`/`dev`. Test rows were decoded and
  dropped. No test-row value, field histogram or count was emitted.
- The A5 loop emits only `by_node` key counts. No vector, key or value was printed. The counts are already
  published.
- Test audit-row totals appear only through the receipt `counts`, which are on main.
- The collector opened no test label partition, raw label or evaluation block, test receipt, gate output or
  C1 output. All label paths are the `traindev` release directories. The Sweep 1 table directory sits under
  the sealed B.2 audit root, but only `table/proposals.jsonl` and `table/build.json` were opened.
- Residual: no execution transcript exists. That an operator saw no values outside the script is unverified.
  The script itself prints nothing but the inventory JSON.

**Errors in the Compute report and inventory.json.**
1. "No test label, evaluation, gate or C1 file was opened" and `no_test_read: true` are **false as worded**.
   Gate input files were opened: the A5 primary predictions and both proposal tables. Test rows of the
   proposal tables were decoded. The C1 checkout's code was imported. The narrower true statement is that no
   test **label**, **evaluation**, **gate output** or **C1 output** file was opened.
2. `model_hashes.a5.t0_predictions_by_node` includes the eight T1 tasks, and `t1_nodes_excluded` lists the
   same eight. The label is wrong: the dictionary covers T0 and T1.
3. `design_freeze.context_model_X` says "1,904-row/757-row Sweep 2 train fit". The design fits X on the 757
   Sweep 2 training rows only. The 1,904 figure is A5's pooled training set.
4. The A5 row is **not the artefact the study needs**. The study uses Phase-2 calibrated **dev** vectors,
   parent `114ed39e…`, on Ada, via a verified proposal-to-prompt-to-vector map. `662991fa…` holds test-proposal
   predictions and plays no role in the development comparison.

## 3. Were the matching rule and context model frozen before the inventory?

**Yes.**

- `750bb50a` (08:46:50) contains §2 "Primary rule" (cells, ordering, whole-vector donors, weight 1/(K mⱼ),
  enumeration) and "Context model X, frozen before inventory" (features, standardization, k = min(20, n),
  shrinkage (Σ + 10T)/(k+10)). File sha256 `f538598b…` equals the value the inventory records.
- Review `19ffb744` (09:09:38) accepted it. PLAN row R1-B-ABLATION-INVENTORY on main (`9ba9d52de`, 12:06:39)
  cites `750bb50a` by hash. Both precede the collector commit (12:18:23) and the report (12:33:38).
- `7da6b322b` (09:19:58, the v1.1-minors branch) adds a pre-declared "reduced X" fallback and relabels the
  live fallback as proposed. It also predates the inventory. It is not the authorized text, so it must be
  adopted or dropped explicitly. Its timing raises no preregistration issue.
- The design v1.1 file is not on main; only its hash is. Freeze evidence rests on the pushed writer branch
  and the PLAN citation. That suffices.

The inventory emitted only counts and field presence, by split and task×mode, for train/dev. These come
after the freeze, and nothing in them was used to choose cells or rules. No re-freeze is required.

## 4. Could the inventory have influenced the gate or C1 reads?

**No.**

- **Timing.** Inventory at 12:18. C1 read ≈13:45. Gate inputs staged and primary read ≈14:30. Publication at
  15:17 (C1 review merge) and 15:26/15:29 (gate).
- **Fixed procedures.** The gate ran `gate.py` v3.1 (`a3f7d002…`) and `gate_input_builder.py`
  (`0feed789…`), pinned in the 12 Dec plan and the arms-frozen record. Its predictions are pinned by hash:
  `d8_gate_step5/build.json` records A5 `662991fa…` and A3 `ba72b524…`, the frozen 8 Dec bytes. C1 binds
  `c1_rates.py` `b74551a4…` at `63824c96` and its chain receipt. Neither read has a free parameter that
  inventory knowledge could set.
- **No write path.** The collector opens every input read-only. It writes only to stdout. The A5 file's
  hash at 12:18 equals the pin the gate verified later. The only possible write is git-ignored `__pycache__`
  in the C1 checkout, which cannot change a hash-bound source file.
- The inventory exposed no test labels. Those were released under signed rows on 12 Dec, and gate and C1
  outcomes are computed mechanically from them.

## 5. Consequences for the ablation study

| Question | Answer |
|---|---|
| Is the inventory usable? | **Partly.** Train/dev row counts, field presence, receipt, label-block, table and build hashes, and roster dev digests and counts are usable. They reproduce the published joins exactly: 2,526/2,529 table rows; 869/1,272 joined; 1,657/1,257 unjoined. **Strike the A5 row** (`662991fa…`, `70ca2389…`, the by-task counts) from §4A use. Fix the three errors in §2 by addendum. |
| Must it be redone with a split-restricted reader? | **Not for the counts already produced.** They equal published diagnostics, and a rerun would only repeat the exposure. **Any further §1 quantity** must apply the P3 train/dev allowlist before row decode: prefix-valid records, rule skips, executions, donor support, prompt-line counts, train roster digests, and the A5 dev projection on Ada. Labels must be read through `release.traindev_labels`/`open_partition`, and `guard_table` must run. A checkout pinned and recorded for the task must be used, not the C1 execution checkout. `a5-predict-only`, gate inputs and T1 must not be opened. |
| Does the design freeze need re-establishing? | **No.** `750bb50a` predates the inventory and is published by hash. Settle the status of `7da6b322b` (reduced X, fallback wording) before any fit. |
| Disclosure? | **Yes, short.** Add a Compute report addendum, preserving the original. Add one sentence in the ablation's provenance appendix. No change to the gate or C1 records is needed. A cross-reference in the gate's provenance notes is optional. |

**Recommended remedy.**
1. Compute adds an addendum to `reports/20261213-12-ablation-inventory.md` correcting the four statements
   in §2. The original stays.
2. Writer lifts the STOP for the train/dev count and hash rows only. The A5 row stays unusable until an
   authorized dev-only provenance check binds `114ed39e…`.
3. The next authorized inventory or replay card states the reader contract: allowlist before decode,
   approved label reader, `guard_table`, a recorded checkout SHA, and an explicit deny-list (`a5-predict-only`,
   A3/A5 gate predictions, test receipts and partitions, T1).
4. Author: classify as (a). No evidence revalidation is needed.

**Proposed disclosure text (NOT yet adopted).**

> The §4A metadata inventory (compute/20261213-12, 13 Dec 2026, 12:18 CET) exceeded the read scope of the
> design. It parsed every row of the two proposal feature tables, test-split rows included, before filtering
> to train and dev. It also loaded the frozen A5 test prediction file (sha256 `662991fa…`, a primary-gate
> input) to count predictions per task. These tables carry search-time observations but no audit labels. No
> label, evaluation, C1 or gate output was opened. No test-row value or prediction was reported. The run
> wrote nothing, and it preceded the C1 and gate reads, which used code and inputs fixed by hash beforehand.
> The matching rule and context model of the development comparison were committed (`750bb50a`) and cited
> in the plan before the inventory ran. The inventory's A5 entry is not used.

## Reviewer actions

Read the committed collector, outputs, design, card, PLAN rows, gate plan, A5 record, gate step-5 build
record and C1 first-reader review. Fetched origin. Recomputed `SHA256SUMS` locally. No server access, no
execution, no protected read. This review is the only file on branch `review-20261213-ablation-scope-claude`.
