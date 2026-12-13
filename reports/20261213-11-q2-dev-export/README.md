# Q2 development per-root export (compute/20261213-11)

Read-only export of the 24 released digits E2 development roots `s54072`–`s54095`
for the Paper C Q2 desk freeze. Source: `origin/main` at
`9ba9d52deac8ae33849ecb316875fbcff9be4f1e`, tree
`docs/r1/reports/paperc_digits_e2_fork_20261206/captures/`. The committed capture
manifest `captures/CAPTURES_SHA256SUMS` was verified before any row was written
(`sha256sum -c`, 110/110 OK; manifest sha256
`569adf8efa73cda307af2ec3dd840c233049a8738abfd7e9125b41c9a2f9552a`).

No new run, fresh root, test data, label or evaluation value was read. The export
reproduces the published tie counts exactly: 15/24 campaign measurement ties,
12/48 immediate audit pairs and 10/48 terminal pairs tied on all ten audit seeds.

## Files

| File | Rows | Content |
|---|---:|---|
| `roots.jsonl` | 24 | identity, selection, pre-action features/flags, forecast, hashes |
| `actions.jsonl` | 24 | natural action, legal actions, `a0` action, propensity |
| `targets.jsonl` | 48 | one row per root × repetition: `q`, `immediate`, `d`, means, tie flags, A/A |
| `branches.jsonl` | 96 | one row per root × repetition × action: terminal, runs, calls, diagnostics |
| `summary.json` | 1 | counts, per-root counts, source hashes, identity checks |

Tables are joined by `root_id` and `repetition`; actions and targets are separate
files. `roots.jsonl` carries the source hashes of each root's `point.json`,
`audit_join.json` and two pair files.

## Field definitions

- `campaign_increment_H`: `pre_action.delta_hat` (candidate − incumbent).
- `campaign_measurement_tie`: `candidate == incumbent` exactly.
- `valid_measurement`: finite candidate/incumbent/`H`, `exit_stage == E2`, and a
  kept/discarded decision.
- `novelty`: not an `incumbent_repeat` (config equals the incumbent).
- `effective_change`: no `incumbent_repeat` and no `effective_noop`.
- `legal_action`: both `keep` and `discard` were legal.
- Five Q2 features: `m_over_sigma`, `worker_fraction` (remaining/20),
  `manager_fraction` (remaining/80), `charged_trial_index`, `exact_measurement_tie`.
- `late`: `candidate_runs_remaining <= 10` after charging; 15 roots.
- `q`: terminal keep−discard mean over the 10 joint audit seeds.
- `immediate`: pre-decision candidate−incumbent mean over the same seeds.
- `d = q − immediate`. Each replicate identity was checked to 1e-12 and is exact
  in the export.
- `*_tie_all_seeds`: every one of the 10 paired seed differences is exactly zero.
- `aa_pair_shared_snapshot` / `aa_pair_shared_prefix_budget`: the keep and discard
  branches share the pre-decision state; 48/48 pairs pass.
- `candidate_reused` / `incumbent_reused`: audit rows reused the same config hash
  within the repetition (informational; not the A/A pair check).

## Counts

| Quantity | Value |
|---|---:|
| roots | 24 |
| late / early | 15 / 9 |
| natural keeps | 1 (`digits_mlp__s54090`) |
| repetitions | 48 |
| branches | 96 |
| valid measurements | 24 |
| campaign / immediate / terminal ties | 15 / 12 / 10 |
| A/A shared-state pairs | 48 / 48 |
| max replicate identity error | 0.0 |

## Reproduction

```
python3 q2_dev_export.py --repo <clean checkout with origin/main> \
  --out <fresh output directory>
```

The script refuses a failed capture manifest and an existing output directory.
