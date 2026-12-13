# Compute 20261213-12 — §4A information-ablation metadata inventory: **DELIVERED** (train/dev only; CPU 0.39 s)

**for: coordinator / writer** · **Task.** `compute/20261213-12` — R1-B-ABLATION-INVENTORY item 1, metadata
inventory only. Design v1.1 `750bb50a` (branch `writer-20261213-11-ablation-design-v1-1`; review `19ffb744`).

## Stated before the work

- **Task ID.** `compute/20261213-12`.
- **Base SHAs at the start.** `origin/main` `9ba9d52deac8ae33849ecb316875fbcff9be4f1e`;
  `origin/coord/coordinator` `8cc44a1281f8306579cc4db7b58653ce56f49e23`; `origin/coord/compute`
  `9e6511ab670c2cd4abd0ee7e216a0deb7fc728f3`.
- **Planning revision.** `codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, published into
  `main` `66cd5088c`; the published PLAN and signed rows govern.
- **Existing work resumed.** None. No earlier §1 inventory was on any coord branch.
- **Next action stated before the work.** Confirm the frozen matching rule and CPU context-only model in the
  committed design, then inventory the Sweep 1/2 train/dev rows/fields/model hashes with counts and digests only.
  No scoring, no forecast evaluation, no test/gate/C1 material.

## Result (five lines)

- **Design freeze confirmed before counting.** `docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md` at
  `750bb50a` has sha256 `f538598bbedeb11298995e23944f7e90b27eafd7adfb8e5ccdc81712fed94617`; the matching rule
  (§2 Population/Primary rule) and the CPU context-only model X (§2 "Context model X, frozen before inventory")
  are both frozen there.
- **Rows.** Sweep 1: 2,526 train/dev proposal rows (1,685 train + 841 dev) and 869 labeled rows (593 + 276).
  Sweep 2: 2,529 proposal rows (1,700 + 829) and 1,272 labeled rows (850 + 422). These reproduce the design's
  2,526 / 2,529 and the published 869 / 1,272 joins.
- **Fields.** All 25 table fields are present and non-null on every train/dev row; all 7 label-block fields
  (`delta_label`, `label_kind`, `node`, `proposal_id`, `se_label`, `seeds`, `soft_parameters`) are present and
  non-null on every labeled row. The five-seed target and search observation are therefore present.
- **Model hashes.** A5 pooled predictions `662991fa…` (6,658 vectors, 5,012 T0-only), complete `70ca2389…`,
  temperature `51dc1879…`, dev replay 371 rows / max error 0.0; roster manifest `dd10715a…` (757 train, 181 dev;
  42/21 starts); A3 model `0f54e1ae…`, calibration `dcc60720…`; G2 `4f5f686b…`; A2 `6cb2199b…`.
- **CPU.** Remote collector **0.388 s** process CPU against the 1 CPU-hour cap; total wall under two minutes.
  No scoring, RPS, fit, tokenization or imputation was performed. No test label, evaluation, gate or C1 file was
  opened.

## Branch and files

- **Branch.** `compute-20261213-12-ablation-inventory` at `a555e39c2158826a7bd1deecf7e770d98fa737dc`
  (inventory commit; the report is a later commit on the same branch). No `main` push.
- **File set.** `reports/20261213-12-ablation-inventory/`: `inventory.json`, `inventory_raw.json`,
  `ablation_inventory_collect.py`, `README.md`, `SHA256SUMS`.

| File | sha256 |
|---|---|
| `inventory.json` | `0bfe59403171703ecd381edfdca5e463f17845873b9691ceb95679f6169dc61d` |
| `inventory_raw.json` | `38e1d5abbdd5e3952778dcaea57d638fe5316dbbf7b6c39599e9018e288f8514` |
| `ablation_inventory_collect.py` | `2bae3ce5bb646c3a7711695ccf6dd8145929be113dfa19f1cdb40dd8f0356747` |
| `README.md` | `7f19040b5751abdfcdc0730a6a04b881fb0021ef5c7935a035a1951d7ebbc561` |

## Inventory

| Source / split | Table rows | Label rows | Table fields | Label fields |
|---|---:|---:|---|---|
| Sweep 1 train | 1,685 | 593 | 25/25 present and non-null | 7/7 present and non-null |
| Sweep 1 dev | 841 | 276 | 25/25 | 7/7 |
| Sweep 2 train | 1,700 | 850 | 25/25 | 7/7 |
| Sweep 2 dev | 829 | 422 | 25/25 | 7/7 |

Table rows were filtered to the pinned split `b5967dd7…` before counting (2,526 and 2,529 train/dev rows).
Unjoined table rows are 1,657 (Sweep 1) and 1,257 (Sweep 2), matching the published diagnostics.

| Pin | Sweep 1 | Sweep 2 |
|---|---|---|
| Train/dev receipt | `f06e37a9…` | `de95b218…` |
| Label block `label_block.traindev.jsonl` | `6a6327a3…` | `7487b627…` |
| Proposal table `proposals.jsonl` | `b713c423…` | `379b17ca…` |
| Table `build.json` | `c14a68ae…` | `bbb2a95c…` |

## Model evidence

| Model | Hash | Coverage |
|---|---|---|
| A5 pooled predictions | `662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701` | 6,658 vectors; T0 5,012; T1 excluded |
| A5 complete | `70ca23895782f5a21e91f96fd032e3e3ad77f277b2a3745f4544d993875fae1f` | 6,658 predictions |
| A5 temperature | `51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551` | — |
| A5 dev replay | predictions `114ed39e…`, prompt `50961a5d…` | 371 compared, max abs error 0.0 |
| Roster manifest | `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b` | 757 train / 181 dev; 42 / 21 starts |
| A3 model / calibration | `0f54e1ae…` / `dcc60720…` | present on the frozen root |
| Earlier Kev | tree `f3eef8f8…`; train/dev forecast `c8840cc4…` / `429bdea0…` | published design hashes, not rehashed |
| G2 / A2 constants | `4f5f686b…` / `6cb2199b…` | published |

## Gaps (recorded, not imputed)

- Prompt history total/dropped/kept lines and masked dropped-line counts are not columns of this projection;
  they require the separately authorized replay.
- Prefix-valid records, executed/rule-skip counts, donor-matched rows and empty roots are §2 analysis
  quantities, not computed here.
- A5 proposal-to-prompt-to-vector mapping for the 181-row dev roster is pending, as the design states; only the
  371-row published dev replay and per-node prediction counts are recorded.
- Edit-masked counterfactual counts require the separate replay.

## Tests and review

| Check | Result |
|---|---|
| Design freeze (matching rule + X model) | confirmed, file sha `f538598b…` |
| Split filter | pinned `b5967dd7…`; 2,526 / 2,529 train/dev table rows |
| Label joins | 869 / 1,272; unjoined 1,657 / 1,257 (published diagnostics) |
| Field presence | 25/25 table and 7/7 label, all non-null |
| CPU | 0.388 s (cap 1 CPU-hour) |
| Test/evaluation read | none |

No independent review was requested by the card; the inventory is reproducible with the committed collector and
`SHA256SUMS`. The writer's §4A item 2 can use it; the §2 fit and any donor matching remain a separate authorized
replay.

## What happens next

1. **Writer** takes `compute/20261213-11` (Q2 export) for the desk freeze and uses this inventory for the §4A
   post-hoc records; no new evidence collection.
2. **Coordinator** reviews and merges the two Compute branches to `coord/compute`; nothing here requests a `main`
   publication.
3. No test, gate, C1 or T1 material was read; no retry is needed.
