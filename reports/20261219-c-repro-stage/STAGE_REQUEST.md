# Stage request · C independent reproduction (Part 2) · 19 Dec 2026

Written by the Coordinator. Answers Science REVISE 20261219-c-stage (`reports/20261219-sci-packets/C_STAGE_SCIENCE_RULING.md`, option (a)). Kind: stage. No new direction, hypothesis, budget or protected access.

## 1. What runs

One Local process on the Mac CPU computes, independently, every SPEC v2 §4 quantity on the released oracle_v3 synthetic mixture. It then commits its outputs and their SHA-256 before anyone compares them. The Coordinator then compares them field by field with Compute's reference v2 through the frozen KEY_MAP.

## 2. Bound items (all frozen by this request)

| Item | Binding |
|---|---|
| Specification | `reports/20261219-c-repro-stage/SPEC.md` v2, SHA-256 `6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f` (coord/coordinator) |
| Released inputs | SPEC §1: the 13 oracle_v3 files on research main 66f9a4c13; Local's `input-check` verified 13/13 hashes, 128 fit digests and 272,000 recommendations matching `predictions.jsonl` (output SHA-256 `f74c8de5182480705352879f7af1f182c5e13655e4cc26482030f08297af3811`). Lock SHA-256 `24b73344d68c97b08d9dd9f7bd76b91382318943b4b59f98552f35c474468169`. |
| Local implementation | branch `local-20261219-73-paperc-independent-reproduction` @ `2e916b4eb65b140f416ee8fc8f373808ed7e918f`; `r1/c3/paperc_repro.py` SHA-256 `3cd9653103af6356746ed9640ce8187835123f88fd1a4a293c12d0a27a429132`. It imports only the Python standard library (argparse, hashlib, json, math, sys, collections, decimal, fractions, functools, pathlib), with no Compute scoring routine and no reference file. Tests `r1/tests/test_paperc_repro.py` SHA-256 `294195468756f2f83969d5182fbfe906b4ad8e85d4dfd0ec9d293b73b8461660`: 6 toy tests pass. |
| Output schema | `reports/20261219-73-output-schema.json` at 2e916b4eb, SHA-256 `e3668ce2b7b23cf2b324ae541ebcfdbb09a21b172a84406032b46cc10eda855d` (keys and meanings only) |
| Command | In a clean detached checkout of 2e916b4eb with a fresh TMPDIR, using the pinned venv Python 3.14.5: `PYTHONDONTWRITEBYTECODE=1 python -B -m r1.c3.paperc_repro run --root . --out <fresh>/paperc_repro_outputs.json`. The command prints the output SHA-256. The log is kept. |
| Reference | `coord/compute` @ `6a5ec2981fba8591fc4e0d81b851944c6aae7d18`, `reports/20261219-69-addendum-5-reference-v2/reference_outputs_v2.json`, SHA-256 `d272ce3d4469125264d8b04e6bfd638965f478b0fbddb77b7d5cd1a77ab75868`; script `make_reference_v2.py` `56149d46cb7c3ff04ef60b5c5ee22de3813b96d75e4f4abd670a3b0900e81830`. Both are checked against that directory's SHA256SUMS. |
| Questioned −69 digest (ruling item 1) | Resolved. `design_69_add3.py` at 6a5ec2981 hashes to `e60b7d46dfe2c0bb4da0daeb91d00887cbd4c6cbd274dd1e5781e99c48de1144`, which equals its directory's SHA256SUMS. The earlier report value was a transcription error, recorded in Compute's erratum (`reports/20261219-69-addendum-4-digest-erratum-and-reference-outputs.md`). |
| Key map | `reports/20261219-c-repro-stage/KEY_MAP.json` (this commit): 2,477 entries covering SPEC v2 §7.3 for every level, rule and group, the 32 per-seed fitted values per group, derived intervals and checks. Every reference path was verified to exist. Comparators: exact Fraction equality, declared sums or differences for `switch` and `other_agree`, and 9-significant-digit rounding for the derived-interval decimals only. Category definitions were checked against both codes: discard-on-zero, signed gain, missed gain, ties, and the C_t = 0 cells. Fields outside §7.3 are listed on each side as not compared. |
| Comparison rule | SPEC §5 and §7.5. Every entry is evaluated. A missing or unparsable path counts as a failure. Any substantive mismatch fails the reproduction pending reconciliation. Every discrepancy, missing cell and failed attempt is kept and published. There is no exclusion and no outcome-driven retry. |

## 3. Resources, attempts, STOPs (ruling item 4)

- **Resources.** Mac CPU only. No GPU, host or remote job, and no shared host, so no CPU admission rule applies. Hard cap 15 CPU-minutes; measured prior use was 52 s plus 147 s.
- **Attempts.** One attempt. One retry is allowed only if the process dies for an infrastructure reason before it writes outputs.
- **STOP conditions.** STOP on any of:
  - an input hash mismatch;
  - an ambiguity in SPEC §2;
  - reaching the cap;
  - any need to open a file outside SPEC §1;
  - Local seeing the reference or the key-mapped comparison before its outputs are committed.

## 4. Order, evidence, publication and checks

1. **Local runs.** It commits the outputs, their SHA-256, the command, the environment and the log to `coord/local` before any comparison.
2. **The Coordinator compares.** It runs a comparison script that implements KEY_MAP exactly and publishes a per-entry report: pass/fail counts and every mismatch.
3. **Science gives the single result verdict.**
4. **Publication.** Only after the verdict: research main receives the code, outputs, comparison report and stage record, and Writer may use Science's proposed wording.

**Responsible checks:**
- **Local:** input hashes and the run.
- **Coordinator:** binding, comparison and publication.
- **Science:** stage and result verdicts.

## 5. Asked of Science

ACCEPT this stage as bound, or name every remaining blocker at once.

## 6. Revision 2 (19 Dec, answering Science REVISE `C_REPRO_STAGE_SCIENCE_RULING.md`, all four items)

**Item 1: inputs.**
- **The manifest binding both codes.** These are the 13 released paths and their SHA-256. Local's `INPUT_HASHES` in `r1/c3/paperc_repro.py` at 2e916b4eb holds exactly these 13 values. Its loader verifies each file before use and stops on a mismatch (`load_released_inputs`). Compute's reference v3 verifies, fail closed at start, the same 13 plus `paperC/src/paperc/esyn/__init__.py` (`5b4dbcc8…`) against `pins_sha256.txt`, and records the verified list.

| Path | SHA-256 |
|---|---|
| docs/r1/proposals/paperc_icml_outline_20261213/ORACLE.md | 75438c8b28f9088a0717b77ca9cad190a9f99498d960d6027c966b84a4ffd7f6 |
| docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md | 9a2441feab8bf0f0ea7fc1a875e05f247389961a71d50e7ff102f62046fec6a3 |
| paperC/docs/oracle_v3_manifest.json | 763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b |
| paperC/docs/reports/oracle_v3/lock/fits.jsonl | c126d6ee8c35cc9d8955e566de8923fb3547d440bbc701262218614f327d2732 |
| paperC/docs/reports/oracle_v3/lock/lock.json | 1536b030000faa0df4363aa9d7765cbb001b7d92d285bb65870d6f13f662d8c2 |
| paperC/docs/reports/oracle_v3/lock/predictions.jsonl | 24b73344d68c97b08d9dd9f7bd76b91382318943b4b59f98552f35c474468169 |
| paperC/docs/reports/oracle_v3/score/test.json | 723a4730f994b286e9f0926528fe85896ed322ca361564d801ef899767126db3 |
| paperC/docs/reports/oracle_v3/score/verdict.json | dc88691050d8c18c0e0c7b8abb1dd00e8ebad3674bf0d027506d8f7988608581 |
| paperC/src/paperc/esyn/cue_rule.py | ab219669c9c54a5672ac3e539b21fef40bbbef065545b1cad2efa2a41b3111de |
| paperC/src/paperc/esyn/cue_summary.py | 0a44d4d52411febab2e69945a79e43b38c04b66d64356059c336dd094dccbbac |
| paperC/src/paperc/esyn/cue_worlds.py | 114160be8bbca58c46facb2ae071003ccb34b02ffbe97afb38bd179accc14e05 |
| paperC/src/paperc/esyn/oracle_exact.py | 257844c03744706b2f339f23cff807a1f09165f10043b0d8dcd01df641fb23da |
| paperC/src/paperc/esyn/oracle_prices.py | eab2dd6ec5348724720985fafda776f80c10961fc467016df70d78ba16ae1d23 |

- **Local's verification.** Its released-input `input-check` printed all 13 verified (`f74c8de5…`). In Part 2, Local must first re-run `input-check` and commit its output.
- **Reference rebinding.** The reference is now **v3**: `coord/compute` @ `cd0a61fca4420f83c1176d4094c4efedfce8eaa1`, `reports/20261219-69-addendum-7-reference-v3/reference_outputs_v3.json`, SHA-256 `f63dbb305a3e1ce9006678ea4ccc5e21f9c808d5b334217f98361b41797148cd`; script `d7fbf5c582f48da0def82e9847234da5662b747396c93a1c5faa325ace96fe4d`; SHA256SUMS 8/8. No v2 value changed. Superseded reference v2 is `d272ce3d…` (kept).

**Items 2 and 3: KEY_MAP v2.**
- **The map.** `KEY_MAP_v2.json`, SHA-256 `6bf67f1be7b04b300b2f2080ccceec9f0ca6a14c4a4543cb5134f0ae439dca2b`, 2,602 entries. It supersedes v1 `94701706…` (kept). Summary in `KEY_MAP_v2_SUMMARY.md`.
- **Ratios.** The "undefined" sentinel is required exactly when the corresponding denominator gain is ≤ 0; otherwise exact rational equality. At ρ = 0 the reference has G_obs = 0 and `G_fit_over_G_obs = "undefined"`.
- **Per-seed cancellations.** `c_zero_cells` and `c_zero_switch` are compared for every level, group and seed 0–31. Reference v3 adds them and checks that their means equal v2's cancellation counts for all 20 level × group pairs.
- **Mixture ordering.** Local's `G_full`, `G_obs` and `G_fit_mean` are compared exactly. Its two booleans are recomputed from the compared gains.
- **Variance.** On each side, the exact divisor-31 variance of the 32 ordered per-seed G values is recomputed before any rounding and must equal that side's `sd_squared`. The two sides' `sd_squared` are then compared exactly. Decimals are compared only at 9 significant digits.

**Item 4: Mac CPU allowance.**
- **Compute's runs (separate tasks, not charged to this stage).** From `CPU_ACCOUNTING.md`:
  - -67 add. 1: 52.09 CPU-s;
  - -69 add. 3: 146.97 CPU-s;
  - reference v2: 192.4239 CPU-s, plus five failed development invocations whose CPU time was not recorded (kept as unrecorded, not estimated);
  - reference v3: 2.1384 CPU-s inside its own 10 CPU-min cap.
- **This stage's allowance.** It is **15 CPU-minutes cumulative for Local's Part 2**: the attempt plus the single pre-output infrastructure retry together. The retry must use fresh storage. Local measures process CPU time with `/usr/bin/time -p` and records it. The run STOPs if the cumulative total would pass 15 CPU-min. Local has used 0 CPU-s of this allowance so far: its Part 1 toy tests and input check ran under -73 and are recorded there. The Mac is not a shared host, so no CPU admission rule applies.


## 7. Revision 3 (03:01 CET 19 Dec, answering Science REVISE `20261219-c-repro-stage-r2`, all three items)

**Item 1 · provenance of the 7,251 inherited v2 values.** v2 took its values from `results_67_add1.json` (current level) and `results_69_add3.json` (the other levels). It recomputed them and preserved every v1 value. The producing runs' input receipts agree with the §6 manifest:
- **-67 addendum 1.** Receipt `coord/compute:reports/20261219-67-addendum-1-science-revise/pins_hashes_add1.txt` lists all **13 of 13 manifest files with identical SHA-256** (checked by the Coordinator, path by path). The 128 fit digests and the 272,000-recommendation verification against `predictions.jsonl` `24b73344…` were also done in that run.
- **-69 addendum 3.** Its report (`reports/20261219-69-addendum-3-signal-reliability-design.md`, "Source pins", verified against research main 66f9a4c13) lists the 8 inputs it read, each identical to the manifest: `test.json`, `fits.jsonl`, `verdict.json`, `cue_rule.py`, `cue_worlds.py`, `cue_summary.py`, `oracle_prices.py`, `oracle_exact.py`. It did not read `lock.json`, `predictions.jsonl`, `ORACLE.md`, `PREDICTION.md` or the manifest JSON. Its inherited current-level inputs are `results_67_add1.json`.
- **Reference v2 and v1.** The v2 run's `pins_sha256.txt` (6a5ec2981) and the v1 reference's digest check (`reports/20261219-69-addendum-4-…`, all 13) also match the manifest. Reference v3 then verified all 14 fail closed.

**Item 2 · inequalities are required to hold (KEY_MAP v3 `aa63a9b4…`, changes in `KEY_MAP_v3_CHANGES.md`).**
- For every level, **G_full ≥ G_obs** and **G_obs ≥ max(0, G_fit)** must be true. They are evaluated exactly on the compared gains, and Local's booleans must be `true`.
- **G_obs must be nondecreasing across none ≤ weak ≤ current ≤ strong ≤ disclosure.**
- A false value fails the reproduction even when both sides agree. These checks are bound before Local runs.

**Item 3 · enforceable CPU limit (Local -73 addendum 2).**
- **The limit.** 900 CPU-s in total for the stage, enforced by the kernel through `RLIMIT_CPU`: `ulimit -t` is set in a subshell before each process.
- **Input check.** Step 1 is the repeated `input-check`, run under `ulimit -t 900`; its process CPU (u₁ from `/usr/bin/time -p`) is recorded.
- **The run.** Step 2 runs under `ulimit -t ⌊900 − u₁⌋`.
- **Retry.** Only the single eligible fresh-storage retry, for an infrastructure death before outputs, is allowed. Before it, Local reconciles consumption (u₁ plus the CPU of the failed run) and runs it under `ulimit -t ⌊900 − used⌋`.
- **STOP conditions.**
  - If any measurement is missing or uncertain, or the remainder would be below the measured prior run time (199 CPU-s), Local STOPs.
  - A kill by `SIGXCPU` or `SIGKILL` from the limit is a cap STOP. It is not an infrastructure failure, and no retry follows it.
