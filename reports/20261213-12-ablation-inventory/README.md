# §4A information-ablation metadata inventory (compute/20261213-12)

Read-only metadata inventory of the Sweep 1/2 **train/dev** records for the R1-B-ABLATION-INVENTORY
item 1. No scoring, RPS, forecast evaluation, model fit, tokenization or imputation was performed.

## Design freeze (confirmed before any count)

| Item | Value |
|---|---|
| Design v1.1 | `docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md` at `750bb50a` |
| SHA-256 | `f538598bbedeb11298995e23944f7e90b27eafd7adfb8e5ccdc81712fed94617` |
| D.3 file | `docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_D3_20261213.md` |
| SHA-256 | `20dcceb1f99314acdf1cfdbc78bd049dea62b560526e2cf15b9c5d64a16ae58e` |
| Review | `19ffb744` |
| Matching rule | Frozen in §2 "Population" / "Primary rule": exact task, proposer revision and decoding, memory mode, edit class, remaining-workers half; whole-vector donor matching excluding the recipient start; weight `1/(K m_j)`; enumerate all donors; no forecast averaging before the action. |
| Context model X | Frozen in §2 "Context model X, frozen before inventory": CPU nearest-neighbour on the pre-action state only, fit on Sweep 2 train, task-standardized features, `k=min(20, task train count)`, `(sum k neighbour soft targets + 10 T)/(k+10)`, `[MASK]` proposal block, no tuning or LLM inference. |

## Row and field inventory

| Source / split | Table rows | Label rows | Table fields | Label fields |
|---|---:|---:|---|---|
| Sweep 1 train | 1,685 | 593 | 25/25 present, 25/25 non-null | 7/7 present, 7/7 non-null |
| Sweep 1 dev | 841 | 276 | 25/25 present, 25/25 non-null | 7/7 present, 7/7 non-null |
| Sweep 2 train | 1,700 | 850 | 25/25 present, 25/25 non-null | 7/7 present, 7/7 non-null |
| Sweep 2 dev | 829 | 422 | 25/25 present, 25/25 non-null | 7/7 present, 7/7 non-null |

Table rows are filtered to the pinned split (`b5967dd7…`) before counting: 2,526 Sweep 1 and 2,529
Sweep 2 train/dev rows, matching the design. The joined audit rows are 869 Sweep 1 (593 train +
276 dev) and 1,272 Sweep 2 (850 + 422); unjoined table rows are 1,657 and 1,257.

Table fields: `budget_index, candidate_hash, current_best_before, decision, delta_hat, duplicate, edit,
edit_kind, features, incumbent_hash, inert, inert_kind, instance, instance_seed, known_metric,
memory_mode, metric, node, noop, noop_kind, proposal_id, rule_skip, sigma_cmp, sigma_node, source`.
Label-block fields: `delta_label, label_kind, node, proposal_id, se_label, seeds, soft_parameters`
(the five-seed target is present and non-null on every label row).

## Source pins

| Source | Receipt | Label block | Proposal table | Build |
|---|---|---|---|---|
| Sweep 1 | `f06e37a9…` | `6a6327a3…` | `b713c423…` | `c14a68ae…` |
| Sweep 2 | `de95b218…` | `7487b627…` | `379b17ca…` | `bbb2a95c…` |

The label-block hashes are the partition prefixes named in the design (`6a6327a3`, `7487b627`); the
receipts' `inputs.label_block_sha256` are the full-block hashes `cdae9c3f…` and `9ab3cb26…`.

## Model hashes and coverage

| Model | Hash | Coverage in this inventory |
|---|---|---|
| A5 pooled predictions | `662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701` | 6,658 vectors; T0 nodes 5,012; T1 nodes excluded |
| A5 complete record | `70ca23895782f5a21e91f96fd032e3e3ad77f277b2a3745f4544d993875fae1f` | `n_predictions` 6,658 |
| A5 temperature | `51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551` | — |
| A5 dev replay | predictions `114ed39e…`; `dev_prompt_sha256` `50961a5d…` | 371 compared, max abs error 0.0 |
| Roster manifest | `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b` | 757 train / 181 dev rows; 42 / 21 starts |
| A3 model / calibration | `0f54e1ae…` / `dcc60720…` | present on the frozen artefact root |
| Earlier Kev checkpoint | tree `f3eef8f8…`; train/dev forecast `c8840cc4…` / `429bdea0…` | published design hashes, not rehashed here |
| G2 constants | `4f5f686b…` | published |
| A2 constants | `6cb2199b…` | published |

## Gaps (recorded, not imputed)

- Prompt history total/dropped/kept lines and the masked dropped-line count are not columns of this
  projection; they require the separately authorized replay.
- Prefix-valid records, executed/rule-skip counts, donor-matched rows and empty roots are §2 analysis
  quantities; not computed in this metadata inventory.
- A5 proposal-to-prompt-to-vector mapping for the 181-row dev roster is pending, as the design states;
  only the 371-row published dev replay and per-node prediction counts are recorded.
- Edit-masked counterfactual counts require the separate replay.
- No scoring, RPS, forecast evaluation, fit, tokenization or imputation was performed.

## CPU

The remote collector used **0.388 s** of process CPU (cap: 1 CPU-hour). The full pass, including the
SSH transfer and the local JSON assembly, is under two minutes wall time.

## Files

| File | Content |
|---|---|
| `inventory.json` | assembled inventory (design freeze, per-split counts/fields, model hashes, gaps) |
| `inventory_raw.json` | raw collector output (hashes, row counts, field histograms) |
| `ablation_inventory_collect.py` | the read-only collector |
