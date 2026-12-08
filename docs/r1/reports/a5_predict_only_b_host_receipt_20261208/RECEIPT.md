# A5 predict-only reissue `-b`: protected-host receipt for the 13 sealed arms

**Task.** `compute/20261208-01` (D.3b first priority), card section
"AUTHORIZED (8 Dec 14:25): A5 predict-only reissue -b — launch now" and the
freeze assembly step that requires a protected-host receipt before the A5-family
bindings are used (`docs/r1/proposals/arms_frozen_assembly_20261208/README.md`
step 3).
**Base.** `origin/main` `b322b6f9a0ca0c0202450c617aa7b162d13fddb2` (the merge of
the accepted A5 `-b` result and the staged freeze draft; the run itself was
authorised on `04de87637c377080a5b77553ebc835851aae2a04`).
**Queue tip read.** `origin/coord/coordinator` `463d75b2ee3ba6c432d3e1b50fd432d9378c1205`.
**Host.** Ada `ucrtasl`, user `zli538`, RTX 6000 Ada (8 cards); the check read
only; no GPU process was started.
**Authority.** `docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md`,
sha256 `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659`;
code `eba246c2a8788a862f0577f4c9b5ad0622fac1a3`; inputs
`1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f`; run id
`trackp-p4-p2-a5-predict-20261208-b`.

## Result (five lines)

- **PASS: 13/13 sealed arms reconcile on the protected host.** For every arm
  there is exactly one `attempt-01`, the `complete.json` and `predictions.json`
  hashes equal the accepted result manifest, and the two Qwen `qwen-bin-logits.json`
  files hash to their receipts.
- **Every receipt's authority is the signed one:** note `2a7de336…`, code
  `eba246c2…`, inputs `1447c879…`, run id `trackp-p4-p2-a5-predict-20261208-b`,
  tolerance `0.0001`, published main `04de8763…`.
- **Counts and gates are exact:** 32,674 predictions in total (4 × 6,658; LONO
  684/596/600/585/610/637/684; LOSO 541/1,105), `missing_for_gate == []` and
  `autotune_lines == 0` for all 13 arms.
- **Pins and calibration reconcile to the staged freeze draft:** the P.4 arm
  pin, checkpoint tree, calibration temperature and PRE-SELECT hashes equal the
  `d11dbd7d` draft entries for all 13 arms; the four full arms replay 371 dev
  rows at `max |Δp| = 0.0` with matching dev prompt digests.
- **No prediction vector, label, test/evaluation value, G.5 seal or signed-file
  body was read.** The check hashed `predictions.json` and
  `qwen-bin-logits.json` as byte streams and parsed `complete.json` only for
  scalar authority/count/pin/dev fields. Predictions stay private on Ada.

## Arms

Full hashes and all per-arm checks are in
`captures/a5b_host_receipt.json` (verdict `PASS`, `n_pass` 13, `n_fail` 0).
Prefixes:

| Arm | n | complete.json sha256 | predictions sha256 | checkpoint tree | temperature | dev rows / max |
|---|---:|---|---|---|---|---|
| `A5` | 6658 | `70ca23895782f5a2` | `662991fa1ee027a2` | `868413fab4b89da4` | `51dc1879d0458af7` | 371 / 0.0 |
| `A5-kev-0.8b` | 6658 | `00b7ce0061b35c80` | `8e3b4987a07b5a5a` | `c5d50921907f4c1b` | `783b4ccd26d286c5` | 371 / 0.0 |
| `A5-qwen3.5-0.8b-base` | 6658 | `7329a039af6f5287` | `e4e745ae0c41cfd0` | `2cbe6c0079e85dc7` | `947d8b4d6dd8a6da` | 371 / 0.0 |
| `A5-qwen3.5-4b-base` | 6658 | `9759a26f04f2e540` | `0e3dc66c5a626647` | `12342953e48ced11` | `00288f86d6a29f99` | 371 / 0.0 |
| `A5@lono:digits_mlp` | 684 | `75354f86c812aeac` | `a33e0c5cb5a6e0a9` | `a12a823f03076932` | `ba3f9a25d44fcde5` | — |
| `A5@lono:openml_breast_w` | 596 | `f91cc31ff8e169c4` | `316eca9a7ba98bd2` | `ef2b677caa390586` | `43892b5022bac262` | — |
| `A5@lono:openml_climate` | 600 | `bf3b45f6b505f8cf` | `f4279061a3d9f378` | `7033fe6e3425ff48` | `2311caf7b648fc65` | — |
| `A5@lono:openml_credit_approval` | 585 | `b7ff385cbff8f735` | `78430bd4b74c395e` | `38eb5576e0d4bf62` | `a09a04909cb597d8` | — |
| `A5@lono:openml_ionosphere` | 610 | `9f9a6f8abdfd39c4` | `cba93aa4068246f6` | `aae2c4ccc3d41ef4` | `58c706bafcd46206` | — |
| `A5@lono:openml_sonar` | 637 | `a1791f7981c55279` | `59f22f839e3ce770` | `535baa8f07402291` | `44fd978091b7316c` | — |
| `A5@lono:tabular_mlp` | 684 | `c3c83c8aa01e497c` | `38951474e063727e` | `ec591231bd93d874` | `40d4d53db43ebef9` | — |
| `A5@loso:MLAgentBench` | 541 | `017e1d1d5ce94999` | `de1041acd865d6b2` | `8675c68f8f5e6b57` | `8e85d0e102494059` | — |
| `A5@loso:MLGym` | 1105 | `2b7cec0c47a8ea8e` | `8a86ef90558ef0ce` | `10ddeefcfc0ad6c1` | `5958bba52d0b7a39` | — |

`checkpoint tree` is `complete.json` `run_pin.best_tree_sha256`, `temperature`
is `run_pin.temperature_sha256`; both equal the staged draft's `checkpoint` and
`calibration` hashes. `dev rows / max` is `dev_replay.n_compared` /
`max_abs_error`; each dev prompt digest equals the draft's
`dev_prompt_equality.production_dev_prompt_sha256`.

## Checks performed (all read-only)

For each of the 13 arms, the verifier asserted:

1. exactly one attempt directory, named `attempt-01` (no `attempt-02`, no run-`a`
   directory);
2. `complete.json` sha256 equals the value in the accepted result manifest
   (`01943d4a…`, merged on main `b322b6f9a`);
3. `predictions.json` sha256 equals both the receipt's `predictions_sha256` and
   the accepted result manifest;
4. for the two Qwen controls, `qwen-bin-logits.json` sha256 equals the receipt
   and the staged draft;
5. receipt `authority` note/code/inputs/run id/tolerance/published-main are the
   signed values;
6. `n_predictions` equals the bound arm total, `missing_for_gate` is empty and
   `autotune_lines` is zero;
7. `pin.sha256`, `run_pin.best_tree_sha256`, `run_pin.temperature_sha256` and
   `preselect.sha256` equal the staged freeze draft `d11dbd7d` entries;
8. for the four full arms, `dev_replay.n_compared = 371`,
   `max_abs_error = 0.0`, `absolute_tolerance = 0.0001`, and
   `dev_prompt_sha256 = 50961a5d…`.

The run root is
`/data1/zli538/paperb_p4_phase2_20261206/trackp-p4-p2-a5-predict-20261208-b`;
the driver scratch root is
`/data1/zli538/paperb_d3b_dev_replay_20261208/predict-20261208b` and its
`status` file still reads `RUNNING 2026-12-08T13:19:28Z` (the disclosed
post-processing deadlock evidence). At check time all eight Ada cards were
5 MiB / 0 % with no compute apps; no lease was taken.

## Scope and what it does not cover

This is the **A5-family protected-host receipt** required by the freeze
assembly step 3. It does not render or check the arms-frozen record, does not
stage files into the artifact root, and does not replace the `arms_freeze
check` (which waits for the A§13 `frozen: true` publication and the rendered
record). The A3 model/calibration staging on deepthought and the train/dev
release rehashes are part of that later check and are not claimed here.

## Reproduce

From a clean checkout of this branch on a host with the Ada run root mounted:

```bash
python3 - "$(base64 < captures/expect.json | tr -d '\n')" \
  < captures/verify_host.py > /tmp/a5b_host_receipt.json
```

`captures/expect.json` embeds the expected values from the accepted result
manifest and the `d11dbd7d` freeze draft; `captures/a5b_host_receipt.json` is
the output of this command on `ucrtasl` at `2026-12-08T14:35:57Z`.

## Tests and review

- **No repository code, signed file, pin, tolerance, budget or environment
  changed.** The verifier is read-only; no GPU job, lease, campaign, smoke or
  install was started, and no submission was made.
- No `r1/tests` suite applies: this branch adds one report, one receipt JSON,
  the read-only verifier and its expected-value table.
- **Independent review: pending.** The accepted review `201d6ab5` covers the
  A5 `-b` result and the staged freeze draft, not this live host receipt.
  Request a fresh reviewer for this branch before the receipt is cited at
  freeze.

## Decided alone

Decided that the live protected-host reconciliation was independent of the
unpublished freeze record and safe to run read-only while the freeze waits;
hashed prediction files without parsing them; did not stage, copy or delete any
private artifact; did not run the `arms_freeze check`, the official same-job
smoke or any A5 arm again.
