# Independent review: A3 fit and A1/A2 rule-arm constants on the released T0 + T1 train/dev

Tier E review (independent Claude reviewer session, AI-assisted) of `compute/20261206-09`.

| Item | Value |
|---|---|
| Candidate | branch `compute-20261206-09-arms-t1-fits`, tip `1395ae6a753b84204706b7303ff2d164dd9834ca` (fit/record commit `bd8ad6b5fb13a3013a2058ca0878ef1962805fa0`, parent `origin/main` `5f69f8fc2a9bff5be72bddfc3577c44440f563b5`) |
| Record | `docs/r1/reports/arms_t1_20261206/` (REPORT.md, fit-summary.json, MANIFEST.sha256, COMMANDS.txt, entries.json, a1_a2_constants.json) |
| Card | `origin/coord/coordinator:tasks/compute/20261206-09-a3-a1-a2-fits.md` |
| Fit checkout | `282b85745cf33c79e43d7fd505de0ec7ae799535` (on `main`; `git diff 282b8574 5f69f8fc -- r1` is empty) |
| Method | Fresh clone, committed bytes only. No host access, no sealed payload, no credential, no label value opened or printed. |

## Verdict summary

The fits follow the preregistered procedure. They bind exactly the signed inputs, and the committed outputs
are internally consistent down to the byte. The reviewer rebuilt every `arm_entry.json` and `entries.json`
from the committed `entries.json` with the module's own `_dump`, and each matched its manifest hash. The seven
D.3 nodes' A1/A2 vectors are bitwise identical to the accepted D.3 G2 constants file
(`docs/r1/reports/d3_g2_20261127/d3_constants.json`). The arms code does not read Δ̂. A synthetic probe shows
that the `neg_inf` rows leave the training rows, A3 predictions and constants bitwise unchanged. None of the
findings is blocking or major. The four minors are about documentation and provenance. They can be closed in a
short addendum or carried into the arms-frozen record.

## What was checked

### (1) Inputs, checkout, train/dev only

| Check | Result |
|---|---|
| Fit commit and cleanliness | `entries.json` `code_commit` and the constants `fitter.code_commit` are both `282b8574`. `_code_commit()` in both CLIs refuses a dirty tracked tree, and the fitter is read as the committed blob. `282b8574` is an ancestor of `origin/main`. |
| Code pins | At `282b8574` the reviewer recomputed all eight pins in the signed tails amendment's final block. These are `gate.py` `a3f7d002`, `gate_input_builder.py` `0feed789`, `labels.py` `8f2d5569`, `arms_freeze.py` `2676cff8`, `arms_constants.py` `ec0c8aa5`, `sft_data.py` `148d4ab3`, `fold_analysis.py` `95479910` and `release.py` `5b5f6d4f`. All eight match, and implementation commit `8af98215` is an ancestor. `arms.py` `4af42c43` and `test_c3_arms_freeze.py` `46d935f3` match the A3 environment binding. |
| T0 receipts and tables | `sweep1` receipt `f06e37a9…`, v3 arms table `d0048567…`, partition `6a6327a3…`. `sweep2` receipt `de95b218…`, table `379b17ca…`, partition `7487b627…`. Each is identical to the accepted Run I entries (`docs/r1/reports/arms_a3_20261123/A3_entries.json`). |
| FEAT-ONE identity | `039b8360…` = the committed `docs/r1/reports/arms_a3_20261123/feat_one_identity.json`. `require_feat_one` is enforced for `sweep1` in `_train_cmd`. |
| G.5 T1 receipt, table, label block | Receipt `aa65bceb…`, table `e00dcaaa…`, train/dev partition `08db6e05…`, full-block input `1e7b7b71…` and `build.json` `9ca92436…` each equal the published T1 receipt summary (`docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json`, `private-sha256.txt`). The T1 summary binds split v2 `4dd46796…`, the prereg `aa1a961b…` and the tails amendment `edcd696a…`. |
| Roster and T1 setting | The `--t1` JSON in COMMANDS.txt plus a trailing newline gives `4c897c5c…`, the recorded file hash. Its suites equal `p3_split.T1_SUITES` for the seven main nodes and `mlgym_titanic`. `modes = [history]` follows G5-MEM A / R1-G5-MEM-E4, and `d3_k6 = false` follows the signed K = 10 (S11). `g5_consumer_rows` removes the 1GC extra tasks. |
| Split v2 | The committed `c3_p3_split_v2.json` hashes to `4dd46796…`. For all 16 constant nodes, `dev_instances` equals the v2 dev assignment: 3 per T0 node and 2 per T1 node. |
| Train/dev only | Labels are read only through `release.traindev_labels` → `open_partition` with the receipt pinned. `check_label_rows` refuses evaluation fields, evaluation seeds and P3 test instances. `check_table_rows` refuses label or evaluation values in table rows. `refuse_input_path` refuses raw, test and evaluation names. A test row that carries a label raises. Predictions over test proposals use features only, as in Run I and the module docstring. The G.5 `table/` directory holds only `proposals.jsonl` and `build.json` (`sweep2/t1_tasl/g5_assemble.py:956-958`). The full label block lives in `evidence/`, which is not a fit input. |

### (2) Procedure exactly as preregistered

| Rule | Code path and evidence | Result |
|---|---|---|
| PRE-POOL | `VARIANTS = {sweep2_only: (sweep2, g5), pooled: (sweep1, sweep2, g5)}` uses `LGBMPrior` with fixed defaults (ARMS-HP A). ARMS-TWIN B `mode_group` and ARMS-CAL A `temperature` both follow selection. Every entry records `twin_weight = mode_group` and `calibration_mode = temperature`. | Conforms |
| PRE-SELECT A | `preselect_score` takes the equal-weight node mean of dev RPS skill against each node's own P3-train base rate from the gate source (`base_rates` filters `GATE_SOURCES`). It scores the PRE-DUP primary dev population (`B.primary_dev_population` over all three sources) on uncalibrated predictions. Ties within 1e-9 go to `sweep2_only`, and ARMS-LEFTOUT applies. Each recorded choice is the arg-max of its recorded `dev_values`. The primary and eight folds chose `sweep2_only`. `A3@loso:MLAgentBench` chose `pooled` by a margin of about 2.8e-3, far above the tie tolerance. | Conforms |
| Folds | With `--folds --primary-t0 seven`, the run produces 7 LONO folds over `SEVEN_T0` and 2 LOSO folds over the suites of the frozen T1 set. With the primary, that makes 10 entries, the declared roster (A3 T1 environment binding; R1-FOLD-DECISIONS). Fold arms are selected and calibrated on the fold's remaining dev rows. | Conforms |
| ARMS-WDBC A | The primary fit trains and selects on all eight T0 nodes plus T1. The seven-node flag only sets the LONO roster. | Conforms |
| PRE-A2 C, PRE-WDBC | `arms_constants fit` refuses `sweep1` and fits on P3 dev rows of the gate sources only (sweep 2 for T0, G.5 for T1). It covers exactly `ALL_T0` plus the T1 nodes, which is 16 nodes, `openml_wdbc` included. It refuses undeclared T1 modes. The builder pin is checked against the prereg/tails resolver (`0feed789`). `parse()` accepts the committed file. | Conforms |
| Tail laws | `mlgym_titanic` is in neither `G5_STUDENT_T_NU` nor `G5_GAUSSIAN_NODES`, so `needs_tail_binding` holds. Both CLIs then call `bind_g5_tail_laws`. That call reads `build.json` only after checking its sha256 against the receipt's `integrity.completion.build_sha256` and checking that its `proposals_sha256` is the receipted table. `label_tail_options` checks every T1 audit label against the bound law. | Conforms (by code; see m1) |

The reviewer found no deviation in population, features, fit, selection or calibration.

### (3) `neg_inf` rows

- Decode: `dataset.load_table` → `decode_g5_proposal` maps `"-Infinity"` to `-inf` only for `source == "g5"` with
  `decision == "discarded_divergent"`, and raises otherwise. It maps `null` features to NaN. This consumer appears in
  the accepted readings-amendment consumer audit (`T1_G5_READINGS_AMENDMENT_INDEPENDENT_REVIEW_20261206.md` §3).
- Use: `arms_freeze.training_rows`, `freeze_a3`, `LGBMPrior` and `arms_constants` never read `delta_hat` or
  `decision`. The divergent proposal enters as an ordinary non-inert, non-duplicate proposal with its retained label
  row. An `audit` row gets a soft label from Δ_label, and a `divergent` label kind gets no bin. The complete-population
  check (`non-inert proposal without its label row`, `label rows for proposals outside the table`) means no such row
  can be silently dropped. The A3 predictions cover every tabled G.5 proposal. "Executed, never kept" is a utility-layer
  fact (`rules.keep(-inf) = False` in the gate input). It plays no part in the prior fit, as the signed reading intends.
- Synthetic probe (reviewer): in the arms test world, 288 non-inert rows (96 train, 48 dev, 144 test) were set to
  `delta_hat = -inf` with `decision = discarded_divergent`. Training rows, `freeze_a3` predictions and choice, and the
  A1/A2 vectors (`same_bits`) were all identical to the unmodified world. A decode round-trip and the refusal of a
  non-divergent `-Infinity` also passed.

### (4) Counts

- `n_predictions = 6658` = 5,012 sweep-2 proposals (identical to Run I's primary) + 1,646 tabled G.5 proposals.
  The two LOSO folds give 541 + 1,105 = 1,646. The seven LONO counts (684, 596, 600, 585, 610, 637, 684) are
  identical to Run I.
- Constants: T1 dev table rows total 277, and labelled dev rows total 207, which is at most the 216 released dev label
  rows. The remainder is consistent with `divergent`-kind label rows, which are matched but carry no soft label. Every
  released row must match a table row, or the fit refuses. For all 16 nodes A1 rows = A2 rows, so no dev population
  contains a labelled no-op. The seven D.3 nodes' counts, σ_node and dev instances equal the D.3 G2 file.
- What committed bytes cannot settle: reconciling 1,646 tabled G.5 proposals against 1,920 ledger proposals
  (1,680 main + 240 Titanic), and where the 61 `neg_inf` rows fall by split (m3).

### (5) Hashes and manifests

- The committed `a1_a2_constants.json` (`6cb2199b…`), `entries.json` (`8c2ca995…`), `MANIFEST.sha256` (`5380e5f1…`)
  and `fit-summary.json` (`8e1b9ac2…`) match the hashes in REPORT.md, fit-summary.json and the manifest.
- All 40 model, calibration, selection and prediction hashes in `entries.json` equal both `fit-summary.json` and the
  55-member manifest. The reviewer rebuilt all 10 `arm_entry.json` files and `entries.json` from the committed JSON
  with `arms_freeze._dump`, and every one reproduced its manifest hash. The constants file re-serialises to
  `6cb2199b…`.
- All six record files are tracked, and `git check-ignore` reports none ignored. The host-only members (models,
  predictions, selections, calibrations, `fits.log`, `fits.status`) cannot be checked here. The host freeze checker
  re-hashes them. The committed `COMMANDS.txt` is not the manifested file (m2).

### (6) Tests

The reviewer ran `r1/tests/test_c3_arms_freeze.py` and `r1/tests/test_c3_arms_constants.py` at the candidate:
**74 passed** in 26.6 s. Environment: local CPython 3.11, LightGBM 4.7.0 in a scratch `--target` directory,
`AR_HARNESS_ROOT` = harness9b (read-only). The NumPy and SciPy versions are not the bound ones, so this confirms the
test count and logic, not the bit-level toolchain. The same environment also passed
`test_c3_dataset.py`, `test_s9_split_v2_supply.py` and `test_gate_input_builder.py` (62 passed). Neither arms test
file contains a G.5 `-Infinity` row. The probe in (3) covers that path.

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

- **m1. The record does not document the card's pre-fit verifications.** The card's first action asks Compute to
  verify the signed split, tail laws, `neg_inf` handling, toolchain and folds on the fit checkout. The A3 environment
  binding's "fit binding after the release" also asks for a re-check of the environment receipt (pip-freeze `cmp`
  against `ENVIRONMENT_pip_freeze.txt`, resolved interpreter). REPORT.md records versions only. It does not mention
  the Titanic tail-law binding through `build.json`, the `neg_inf` decode path, or an environment re-check. This review
  establishes the split, tail-law and `neg_inf` points from code. The environment re-check cannot be seen from
  committed bytes. *Fix:* a short addendum, or a section in the freeze record, listing these checks with the pip-freeze
  `cmp` result and the resolved-binary hash.
- **m2. Committed provenance files differ from the manifest.** The committed `COMMANDS.txt` hashes to `9d5b1262…`,
  but the manifest lists `arms_t1_20261206/COMMANDS.txt` at `c8bdf6fa…`. The committed copy carries post-run
  annotations (exit times, test and manifest sections). `fits.log` (`ddf52a9c…`) and `fits.status` (`081ddeef…`) are
  manifest members but are not committed. REPORT.md quotes only the status line. *Fix:* commit the manifested bytes
  (with `fits.log` after a sanitization check), or state that the committed `COMMANDS.txt` is an annotated copy and
  give its own hash.
- **m3. No count reconciliation.** The record gives `n_predictions` but no label-free per-source counts. Missing are
  table rows per source, train/dev labelled rows per variant, `dev_rows_scored`, calibration rows, left-out nodes,
  `divergent`-kind label rows, and the split location of the 61 `neg_inf` proposals. It also does not reconcile the
  1,646 tabled G.5 proposals with the ledger's 1,920. These counts are in the host `selection.json` files or are
  derivable without label values. *Fix:* publish a sanitized counts table in the addendum or the freeze record.
- **m4. The scope of the G.5 copy is not stated.** REPORT.md says the release root was copied from TASL-2 and
  re-hashed. It does not say that only `work/release/` and `work/table/` (`proposals.jsonl`, `build.json`) were copied,
  and not `work/evidence/`. That directory holds the protected label intermediate with test labels, which
  R1-G5-T1-TRAINDEV-SEALED-READER keeps private. *Fix:* list the copied files with hashes and confirm that no evidence
  file left TASL-2.

### NIT

- **n1.** `fit-summary.json` `toolchain` omits LightGBM 4.7.0, which every A3 entry records. It also omits the
  scikit-learn pin.
- **n2.** REPORT.md cites only three code hashes. Citing the full tails-amendment pin set (verified above) and
  `dataset.py` `60e8ac92…` (the decode) would make the record self-contained.
- **n3.** The tails amendment and R1-BX-D8-CONFIRM-V31 say the declared leave-one-suite-out analysis STOPs because no
  node is labelled in the autoresearch suite. The two LOSO fold arms are trained as declared. The freeze record should
  say they support no gate-time fold statistic unless a later row changes this.
- **n4.** With no labelled dev no-op on any node, A1 and A2 differ by at most about 3e-17 per bin on every node. This
  matches the accepted D.3 G2 file. The paper may want to note that offline A1 and A2 coincide on this population.

## (7) Readiness for the arms-frozen record

The A3 primary and fold entries (`entries.json` `8c2ca995…`, with the 55-member host manifest `5380e5f1…`) and the
A1/A2 constants file (`6cb2199b…`, fitter `ec0c8aa5…` at `282b8574`) are ready to be bound. The minors should be closed
by addendum or carried into the record. The freeze still needs the following, all outside this card:

- the A5 primary and fold artifacts (`compute/20261206-10`);
- the secondary arms under ARMS-SECONDARY A (other Kev base, both Qwen controls, A4; TabPFN only if its adapter lands);
- the post-freeze reads amendment's `constants_fitter_sha256` entered as `ec0c8aa5…` and its block frozen;
- the `g5_tail_amendment` entry (`edcd696a…`);
- the host-side `arms_freeze check` re-hash of the manifest members and release roots.

FINAL VERDICT: ACCEPTED WITH MINORS @ 1395ae6a753b84204706b7303ff2d164dd9834ca
