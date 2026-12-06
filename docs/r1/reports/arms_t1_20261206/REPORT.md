# Compute 20261206-09 — A3 fit and A1/A2 rule-arm constants on the released T0+T1 train/dev

**for: coordinator**

**Task ID.** `compute/20261206-09` — A3 fit and A1/A2 fits on the released T1 train/dev
(card `origin/coord/coordinator:tasks/compute/20261206-09-a3-a1-a2-fits.md`).

**Base SHA.** `origin/main` `282b85745cf33c79e43d7fd505de0ec7ae799535` (the clean checkout that
ran the fits); this report branch is based on `origin/main` `5f69f8fc` (docs only above the fit
commit). Queue read at `origin/coord/coordinator` `321393d8`.

**Branch.** `compute-20261206-09-arms-t1-fits`; artifact+record commit
`bd8ad6b5fb13a3013a2058ca0878ef1962805fa0` (this file's commit is its child).

## Result (five lines)

- **PASS.** A3 (`arms_freeze train-a3`) and the A1/A2 constants fitter (`arms_constants fit`) both
  completed on `deepthought` from the clean `282b8574` checkout, train/dev only, with the released
  T0 sweep-1/sweep-2 and G.5 T1 partitions bound by their receipt, partition, label-block and table
  SHA-256s.
- A3 produced the primary arm and all declared folds: **10 entries**, `A3` and seven LONO folds plus
  the two LOSO suites. Primary PRE-SELECT chose `sweep2_only`; `A3@loso:MLAgentBench` chose
  `pooled`; the other eight chose `sweep2_only`. Primary `n_predictions = 6658`.
- The A1/A2 constants file covers **16 nodes** — the eight T0 nodes (including the two PRE-WDBC
  sensitivity nodes) and the eight admitted T1 nodes — with split v2 and the T1 setting
  `suites = 8 nodes`, `modes = [history]`, `d3_k6 = false`. Constants SHA-256
  `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`.
- The focused `r1/tests/test_c3_arms_freeze.py` + `r1/tests/test_c3_arms_constants.py` suite with the
  bound A3 venv and pytest-9.2.0 support path: **74 passed** in 34.05 s. No test or evaluation row
  was read; the G.5 release is the train/dev receipt only.
- **Independent review pending.** This branch carries the sanitized record, the constants file, the
  A3 `entries.json` and the artifact manifest; the large A3 model/prediction files stay on
  `/ceph/srv/dwong/paperb/arms_t1_20261206/` and are bound by the manifest.

## Inputs and bindings

The fit ran in `/ceph/dwong/paperb_r1_20261206/checkout2` at
`282b85745cf33c79e43d7fd505de0ec7ae799535`, clean, with the accepted A3 venv
`/work/dwong/arms_t0_20261123/venv/bin/python` (CPython 3.13.15, NumPy 2.4.4, SciPy 1.17.1), one
thread per numerical library, no `PYTHONPATH`, `CUDA_VISIBLE_DEVICES` empty. The code hashes match
`docs/r1/proposals/A3_T1_ENVIRONMENT_BINDING_20261130.md`:
`r1/c3/arms_freeze.py` `2676cff8…`, `r1/c3/arms.py` `4af42c43…`,
`r1/tests/test_c3_arms_freeze.py` `46d935f3…`.

| Source | Release root | Receipt SHA-256 | Table proposals SHA-256 | Label block / partition SHA-256 |
|---|---|---|---|---|
| `sweep1` | `/work/dwong/s2_release_20261123/release_sweep1_traindev` | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` | `6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a` |
| `sweep2` | `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2` | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` | `7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82` |
| `g5` | `/ceph/dwong/paperb_t1_release_20261206/release` | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` | `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` | `08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2` |

Additional bindings:

| Item | Value |
|---|---|
| FEAT-ONE identity JSON | `/work/dwong/arms_t0_20261123/feat_one_identity.json`, SHA-256 `039b8360e293f44632e6a55bff79d32f2b4769045c112cfa4d54a596564853df` |
| G.5 `build.json` | `9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4` |
| P3 split v2 | `r1/c3/splits/c3_p3_split_v2.json`, SHA-256 `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` |
| T1 setting JSON | `{"suites": {8 admitted nodes}, "modes": ["history"], "d3_k6": false}`, file SHA-256 `4c897c5c9752abce7693c3cd71b22afe38950c34e3c4ec105fb6e031f9cad609` |
| T1 suites | `MLAgentBench`: `mlab_cifar10`, `mlab_imdb`, `mlab_ogbn_arxiv`; `MLGym`: `mlgym_breakout_minatar`, `mlgym_cifar10`, `mlgym_fmnist`, `mlgym_houseprice`, `mlgym_titanic` |

The G.5 train/dev release root was copied byte-for-byte from TASL-2 and re-hashed on
`deepthought` before the fit (receipt `aa65bceb…`, label block `08db6e05…`, table `e00dcaaa…`,
`build.json` `9ca92436…`). No test partition, evaluation block or evaluation value was opened.

## A3 fit

Command (exact; also in `COMMANDS.txt`):

```bash
/work/dwong/arms_t0_20261123/venv/bin/python -B -m r1.c3.arms_freeze train-a3 \
  --release-root sweep1=/work/dwong/s2_release_20261123/release_sweep1_traindev \
  --receipt sweep1=f06e37a9... --table sweep1=/work/dwong/htcondor_prep_20261114/w2_3_rebuild_20261115/tables/c3_features_v3_20261115T232007Z \
  --release-root sweep2=/work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --receipt sweep2=de95b218... --table sweep2=/work/dwong/s2_audit_20261122/table \
  --release-root g5=/ceph/dwong/paperb_t1_release_20261206/release \
  --receipt g5=aa65bceb... --table g5=/ceph/dwong/paperb_t1_release_20261206/table \
  --identity /work/dwong/arms_t0_20261123/feat_one_identity.json \
  --t1 /ceph/dwong/paperb_r1_20261206/t1.json \
  --calibration temperature --twin-weight mode_group --folds --primary-t0 seven \
  --artefact-root /ceph/srv/dwong/paperb \
  --out /ceph/srv/dwong/paperb/arms_t1_20261206/a3
```

| Entry | Role | PRE-SELECT | `n_predictions` |
|---|---|---|---|
| `A3` | primary | `sweep2_only` | 6658 |
| `A3@lono:digits_mlp` | fold | `sweep2_only` | 684 |
| `A3@lono:openml_breast_w` | fold | `sweep2_only` | 596 |
| `A3@lono:openml_climate` | fold | `sweep2_only` | 600 |
| `A3@lono:openml_credit_approval` | fold | `sweep2_only` | 585 |
| `A3@lono:openml_ionosphere` | fold | `sweep2_only` | 610 |
| `A3@lono:openml_sonar` | fold | `sweep2_only` | 637 |
| `A3@lono:tabular_mlp` | fold | `sweep2_only` | 684 |
| `A3@loso:MLAgentBench` | fold | `pooled` | 541 |
| `A3@loso:MLGym` | fold | `sweep2_only` | 1105 |

Artifact hashes (full list in `MANIFEST.sha256`, 55 members; paths relative to
`/ceph/srv/dwong/paperb`):

| Artifact | SHA-256 |
|---|---|
| `arms_t1_20261206/a3/entries.json` | `8c2ca995395c97935669f1faff896ceff9f6447c906551c5b54a885ff55e9eed` |
| `a3/A3/model.txt` | `0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3` |
| `a3/A3/predictions.json` | `ba72b524af72835f7c1014b35c8ab0101959717ae59d24c2a1857b000258e14b` |
| `a3/A3/selection.json` | `9e98825eb0cb96497e0b5111ad18f348e4a926a0184e32217dbea0185d9655bc` |
| `a3/A3/calibration.json` | `dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8` |
| `a3/A3/arm_entry.json` | `cdf89047e56379ff864fc98819e2e3c9f9277451c93c73749e4181a7a9a37907` |
| `MANIFEST.sha256` | `5380e5f1c642cbeeaed9b2def2751edea595710f610f5647240b816126425afc` |
| `fit-summary.json` | `8e1b9ac26f6cce0ce2d5d9e0fc8f7c80da3a653dd240a2ec2a0ecd964c72c49b` |

## A1/A2 rule-arm constants

Command (exact; also in `COMMANDS.txt`):

```bash
/work/dwong/arms_t0_20261123/venv/bin/python -B -m r1.c3.arms_constants fit \
  --release-root sweep2=/work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --receipt sweep2=de95b218... --table sweep2=/work/dwong/s2_audit_20261122/table \
  --release-root g5=/ceph/dwong/paperb_t1_release_20261206/release \
  --receipt g5=aa65bceb... --table g5=/ceph/dwong/paperb_t1_release_20261206/table \
  --t1 /ceph/dwong/paperb_r1_20261206/t1.json \
  --out /ceph/srv/dwong/paperb/arms_t1_20261206/a1_a2_constants.json
```

- Schema `r1_c3_rule_arm_constants/v1`; fitter `r1/c3/arms_constants.py` SHA-256
  `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef`; gate builder
  `r1/c3/gate_input_builder.py` SHA-256 `0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e`.
- 16 nodes: eight T0 (including `openml_wdbc`), eight T1. Split file v2
  `4dd46796…`; T1 modes `history`, `d3_k6 = false`.
- File SHA-256 `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`.
- The constants file is committed with this record so the arms-frozen assembly can bind it; the
  A3 `entries.json` and constants file are the two fit outputs the readiness sheet names.

## Tests and checks

- `pytest -q r1/tests/test_c3_arms_freeze.py r1/tests/test_c3_arms_constants.py` with the bound
  venv and `PYTHONPATH=/work/dwong/a3_env_check_20261130/support`, one thread per library:
  **74 passed in 34.05 s** (no skips reported).
- Both fits exited 0; `fits.status` =
  `FITS_DONE rc_constants=0 rc_a3=0 2026-12-06T17:55:33Z` (start 17:54:54Z).
- The A3 entry `code_commit` is `282b8574…`; the fitter and builder hashes above match the published
  binding.
- No test or evaluation partition was opened; `evaluation_rows_read = 0`. The G.5 receipt is the
  train/dev receipt; its label block has train and dev kinds only.

## Independent review

Not yet accepted. The reviewer is asked to check: the input bindings above; that the T1 setting
maps the eight admitted nodes to the signed suites and `history`; that the A3 selection choices and
fold roster are the declared ones; that the A1/A2 constants cover exactly the required 16 nodes and
bind split v2; that no test/evaluation path was opened; and that the tests pass. A clean re-fit to a
fresh `--out` on `deepthought` is the strongest check and is authorised for the reviewer as a
read-only reproduction (same inputs, new output directory under `/ceph`). **No review verdict yet.**

## Decided alone

- `/work` refused a new directory (`Disk quota exceeded`), so the G.5 release copy and fit outputs
  were placed under `/ceph`; the T0 inputs stayed at their recorded `/work` paths. The copy was
  byte-verified by SHA-256 on `deepthought`.
- Ran the two fits sequentially in one detached tmux session, constants first, with one thread per
  numerical library and no `PYTHONPATH`, to respect the shared-host rule.
- Did not change population, features, fit, selection, calibration or fold flags; did not read a
  test or evaluation partition; did not publish to `main`.

## What happens next

1. Independent review of this branch; on acceptance the coordinator merges the record, and the
   arms-frozen assembly binds `a1_a2_constants.json` and the A3 entries.
2. The A5 fit/P.4 phase-2 lane is separate (`compute/20261206-10`); the freeze waits for both A3 and
   A5 artifacts.
3. Pending at this report's time: Exp 3 rerun on Ada is running under
   `qwen4-exp3-r2-pilot-20261206` (tmux, systemd scope), with its first arm/start progressing; its
   result is reported separately under `compute/20261206-05`.
