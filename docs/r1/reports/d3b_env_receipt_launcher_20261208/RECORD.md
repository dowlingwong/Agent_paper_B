# Compute 20261208-01 — D.3b campaign-environment receipt, launcher schema + A3 train/dev determinism

**Task ID.** `compute/20261208-01` (D.3b first priority), card section
**"D.3b environment receipt: launcher schema (8 Dec 13:05) — Local binding STOP"** on
`origin/coord/coordinator` `e0f79d1827467d9ee6b8bf5a15f000c4e94d51d5`.
Follows the Local STOP `reports/20261208-02-d3b-installed-receipt-stop.md` on
`origin/coord/local` `58aef561b`.

**Base.** `origin/main` `483a6f42594af3d638118c2db1be226c933b2cd0` (signed main; includes
`R1-D3B-ENV`, lock `d0c16787…`), on top of the reviewed environment record branch
`compute-20261208-d3b-env` `6e0c14ecebe1db93a9b1c85d6319460893a64ba7`.

**Delivery branch.** `compute-20261208-d3b-env-receipt` (parent `6e0c14ece`).
**Host.** `ucrtasl` / `zli538` (Ada), CPU only.

## Result (five lines)

- **PASS.** The reviewed m6 label-free A3 train/dev reproduction was run **twice** in the
  **installed** D.3b overlay (`/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208`,
  tree `daece9a8…`) after the audit shim. Both runs are **byte-identical**
  (`9321457e…`), both reproduce the reviewed m6 receipt `7a97751e…` on every numeric/result
  field, and both give **3,355 targets / 1,839 exact rows / max abs diff
  `1.1102230246251565e-16` / 0 rows > `1e-12`**. A supporting pair with **default thread
  counts** produced the same bytes, so the match is not an artifact of thread pinning.
- **The launcher-compatible successor receipt is built** at
  `docs/r1/reports/d3b_env_receipt_launcher_20261208/campaign-environment-receipt.json`
  (sha256 `7aa7918a…`). It keeps the original nested receipt intact, adds the **nine new
  top-level fields** the launcher needs (`lock_sha256`, `overlay_path`,
  `overlay_tree_sha256`, `a3_booster_sha256`, `a3_calibration_sha256`,
  `a3_train_dev_only`, `a3_deterministic`, `a3_max_abs_diff`,
  `a3_reproduction_receipt_sha256`; `schema` was already top-level), and binds the
  existing **install evidence `8a668ad0…`** explicitly (`derived_from` and
  `install_evidence`).
- **Validated with the reviewed `verify_receipts`** (`r1/c3/d3/d3b_launch.py` at main
  `483a6f42`, sha256 `0b864cf0…`; the harness records the imported path and hash): the
  environment clause **PASS**, and all **eight** negative controls (schema, lock, A3
  receipt, booster, calibration, train/dev-only, deterministic, max-diff) **STOP**.
  `verify_receipts` does **not** read `overlay_path`/`overlay_tree_sha256`; the harness
  checks those separately by recomputing the installed tree (`daece9a8…`) and comparing the
  path to the install evidence, both **PASS**. The real nine-case same-job smoke has **not**
  run and is not claimed.
- **Nothing was installed, changed or started beyond the CPU reproductions.** The campaign
  venv freeze is still `4dea727f…` (50 lines) and the audit shim tree still `b69a44d0…`; no
  GPU, lease, campaign, note or signed file was touched. 0.0 GPU-hours; the two pinned runs
  took 3 s wall.

## Why this fixes the Local binding STOP

`verify_receipts` requires nine environment values at the **top level** of the receipt; the
reviewed install receipt carried the same values nested under `overlay`, `a3` and
`binding.json`. This successor promotes those exact reviewed values, adds the missing
`a3_deterministic` evidence, and binds the install evidence by digest:

| Field | Value | Source |
|---|---|---|
| `lock_sha256` | `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06` | PLAN `R1-D3B-ENV` / lock |
| `overlay_path` | `/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208` | install evidence / receipt |
| `overlay_tree_sha256` | `daece9a84e2eda0d96596e69bb9005c6824ba446861a8f9b45d7a94c69eb1528` | recomputed at run time |
| `a3_booster_sha256` | `0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3` | A3 `model.txt` |
| `a3_calibration_sha256` | `dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8` | A3 `calibration.json` |
| `a3_train_dev_only` | `true` | m6 scope |
| `a3_deterministic` | `true` | two identical installed-overlay runs |
| `a3_max_abs_diff` | `1.1102230246251565e-16` | m6 / all runs |
| `a3_reproduction_receipt_sha256` | `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc` | reviewed m6 receipt |
| install evidence | `8a668ad016246923cde59d5a409ea3c96d725dda464b71c3ec6e5e12bc45abf6` | `derived_from.install_evidence_sha256` |

The install-evidence object also carries `requirements_lock_sha256` `d0c16787…`,
`campaign_venv_freeze_sha256` `4dea727f…`, `audit_shim_tree_sha256` `b69a44d0…`,
`overlay_path` and `a3_reproduction_receipt_sha256` `7a97751e…`, each checked against the
reviewed binding before being written.

The original `docs/r1/reports/d3b_campaign_environment_20261208/captures/env-receipt.json`
(sha256 `0c3a63e1…`) is kept byte-identical; the successor references it in
`derived_from`. The successor does not replace or relabel any reviewed install byte.

## What was run (exact)

The m6 script is the committed main version
`docs/r1/reports/d3b_env_lock_20261208/a3_reproduce_traindev.py`
(sha256 `8811c08f37e1f6a87bbc385687bcc17c3e4ec18e51a0ffe77d8c16988d7e2b9a`). It reads
the released gate-source proposal tables **in full** (the same load as the A3 fit) and the
frozen A3 booster/calibration/committed predictions, then restricts **scoring** to P3
**train + dev** rows: **scored train/dev only; the feature tables were loaded in full, as
in the A3 fit; no labels read.** No label, evaluation value or sealed payload is read. The
`r1` code is the same checkout the m6 receipt used
(`/data1/zli538/paperb_d3b_dev_replay_20261208/code-64e45a3e`, commit `64e45a3e…`).

```bash
export PYTHONPATH=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada:/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208
export AR_HARNESS_ROOT=/data1/zli538/paperb_p4_20261127/harness
export HF_HOME=/data1/zli538/paperb_p4_phase2_20261206/assets/hf
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
/data1/zli538/paperb_d3a_20261129/venv/bin/python -B \
  docs/r1/reports/d3b_env_lock_20261208/a3_reproduce_traindev.py > run-N.json
```

The driver `scripts/run_a3_twice.sh` performs the pin checks first (interpreter, m6
receipt, A3 artifacts, overlay tree), runs the script twice, requires identical output
digests, runs the supporting default-thread pair and requires it to equal the pinned pair,
checks the shared engineering record is unchanged, and builds the successor. The record
`scripts/build_receipt.py` refuses to set `a3_deterministic` unless both runs are identical
and every compared **numeric/result** field equals the reviewed m6 receipt; `sys_path` is
excluded because the installed overlay path differs from the rehearsal overlay path, and is
recorded separately.

**Run root.** `/data1/zli538/paperb_d3b_env_receipt_20261208/run-20261208a`.
**Remote session.** `tmux:d3b-env-receipt-launcher-20261208a` pane `%24` pid `2032756`
(started 2026-12-08T12:14:09Z, exited 12:14:12Z; the default-thread pair is a later
CPU-only supporting run). Intent and submitted events are in the round journal.

## Evidence and hashes

| Item | Value |
|---|---|
| `campaign-environment-receipt.json` | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| A3 run 1 / run 2 JSON (pinned) | `9321457ef64632e7d0eb02befdd60bab846bf14d020fedcd88f74b9d7a63624a` (identical) |
| A3 default-thread run 1 / 2 | `9321457e…` (identical to each other and to the pinned pair) |
| runs stderr | empty (all four) |
| `verify-launcher-receipt.out` | `7b316626c34d8c3ec23fa574a2c2f98d4b17ffacb8dc156842c8b3da0d81a2da` |
| `launcher-check.json` / `build-receipt.out` | `ac7ce7ad27a16805eb4e13193c26bd813e194fb2d37591beaeefffbe32b51c3c` |
| reviewed m6 receipt | `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc` |
| reviewed install receipt | `0c3a63e1d2a0c2e6a22195fa2c8c23e6bba5f959428988a31625168676b370a4` |
| reviewed install evidence | `8a668ad016246923cde59d5a409ea3c96d725dda464b71c3ec6e5e12bc45abf6` |
| install binding | `bb3fb31e076c6aad38347586ef2f477da85b5e5d322d40bc1afad205cea2de68` |
| campaign venv freeze | `4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6` |
| audit shim tree | `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804` |
| launcher `d3b_launch.py` at main | `0b864cf0332aad4a88b2b4e683c42e58874bc45c21fdca2c421681208ac04bd4` |
| `run_a3_twice.sh` | `435affb9ff6ce107f406d88383a1dbfb78300dc0da9e03c09f4546989dde045b` |
| `build_receipt.py` | `ad587b24a95476b0f90b248abbf72f4f0e260b75baf392ca7c234a7e4f3b6e2c` |
| `verify_launcher_receipt.py` | `4c63c2b5fe7404e2cd25e9d583f7274701ca9a29b9070d46a06d3926c9c580a6` |

## Tests and validation

- **Success criterion.** Both installed-overlay runs finish `rc=0`, have empty stderr,
  and have the same sha256. Result: **PASS**. The default-thread pair also passes and
  equals the pinned pair.
- **Reviewed-function check.** `verify_launcher_receipt.py` imports the **main**
  `verify_receipts` (`483a6f42`, module sha256 `0b864cf0…`, recorded in its output) and
  calls it on the successor receipt. Result: `environment_clause: PASS`, all **eight**
  negative controls `STOP`.
- **Fields not read by `verify_receipts`.** `overlay_path` and `overlay_tree_sha256` are
  checked separately: the harness recomputes the installed tree with the launcher's
  `environment_tree_sha256` (`daece9a8…`) and compares the path to the install evidence.
  Both **PASS**; `verify_campaign_environment` checks them again at campaign start.
- **Synthetic-smoke disclosure.** The smoke clause is satisfied by a synthetic object
  only to reach the environment clause. It is **not** same-job smoke evidence; the real
  nine-case smoke remains a later signed step.
- **Fresh-tree check.** `SHA256SUMS.txt` in this record covers every committed file and is
  verified from a `git archive` export of the pushed tip (see the report).

## What this does not establish

- It does **not** run the same-job smoke, start a campaign, or **score** any test
  proposal. The feature tables are loaded in full as in the A3 fit, but scoring is
  restricted to train/dev and **no labels** are read.
- It does **not** change the A5 predict-only STOP, its re-sign, or the frozen tolerance.
  A5 run B still waits on the coordinator's Tier-E review of Local's fix, the author's
  signature and the published B note.
- It does **not** make the final D.3b note. Local/coordinator bind the successor receipt's
  path and sha256 into the note; the receipt is not self-authorizing.

## What happens next

1. **Coordinator:** route an independent review of this record; merge the environment
   record and this successor (or this branch after the parent). The parent env record is
   still `compute-20261208-d3b-env` `6e0c14ece`.
2. **Local:** bind `campaign-environment-receipt.json` (sha256 `7aa7918a…`) as the
   D.3b campaign-environment receipt; it has the top-level schema and
   `a3_deterministic: true`, so `verify_receipts` should no longer STOP on the receipt
   shape.
3. **Then:** the nine-case same-job smoke after the arms-frozen record; A5 run B only after
   its re-sign. No same-job smoke before the freeze.

## Decided alone

Used the existing reviewed m6 script and the same `r1` checkout (`64e45a3e`) it used, so the
only changed variable is the **installed** overlay; added a default-thread supporting pair
to rule out thread pinning; promoted the reviewed nested values instead of recomputing
them, and bound the install evidence by digest rather than citing only the branch tip;
kept the original receipt byte-identical and added the successor beside it; supplied a
clearly-labelled synthetic smoke only to exercise the reviewed environment clause, and
reported that the real smoke has not run.
