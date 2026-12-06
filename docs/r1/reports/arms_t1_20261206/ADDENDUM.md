# Addendum — `compute/20261206-09`: privacy check, host evidence and count reconciliation

**Task ID.** `compute/20261206-09` (card addendum at `origin/coord/coordinator`
`61d64f3d9`). **Base.** Fit checkout `282b85745cf33c79e43d7fd505de0ec7ae799535`;
record branch `compute-20261206-09-arms-t1-fits` at `1395ae6a`, this addendum on top.
**Scope.** Read-only checks and evidence attachment after the reviewed fit record
(merged `9e2e3295`). No fit was rerun, no model or prediction changed, no label value is
printed here, and no test or evaluation partition was opened.

## m4 — which T1 directories were copied to `deepthought` (PASS)

Only the released train/dev consumer material sits under
`/ceph/dwong/paperb_t1_release_20261206/`. There is **no `evidence/` copy of T1 material and no
other private label intermediate** under that root; the two `evidence` directories that exist
under `/ceph/dwong/paperb_r1_20261206/` are tracked repository content (next paragraph).

| Copied from TASL-2 | Path on `deepthought` | Size | SHA-256 |
|---|---|---:|---|
| released train/dev label block | `/ceph/dwong/paperb_t1_release_20261206/release/g5/traindev/label_block.traindev.jsonl` | 300,646 B | `08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2` |
| released train/dev receipt | `/ceph/dwong/paperb_t1_release_20261206/release/g5/traindev/RECEIPT.json` | 6,532 B | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| table `build.json` | `/ceph/dwong/paperb_t1_release_20261206/table/build.json` | 23,194 B | `9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4` |
| table `proposals.jsonl` | `/ceph/dwong/paperb_t1_release_20261206/table/proposals.jsonl` | 3,292,343 B | `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` |

The fit command binds exactly `--release-root g5=.../release` and `--table g5=.../table`
(`COMMANDS.txt`); the two `release/` and `table/` directories total 301 K and 3.2 M.

Two directories under the **repository checkout** are named `evidence` and are not T1
copies: `sweep2/evidence` (8 files, 35 K) and `results/r1/evidence` (873 files, 54 M).
Both are tracked repository content at `282b8574` (`git ls-tree -r 282b8574 --name-only`
returns 8 and 873 paths); neither was copied from TASL-2 and neither holds a G.5 label
partition. `/ceph/srv/dwong/paperb/arms_t1_20261206/` has no `evidence/`, `sealed/` or
similar directory. **Decided alone:** reported the two repository `evidence` directories
with their sizes and tracked-file counts so the coordinator can dispose of them; read
none of their contents and moved or deleted nothing.

## m1 — pre-fit bindings and environment re-check

The fit log and status are now committed in `host/` (m2). They record the run ID, the
`--t1` spec hash and the toolchain; the independent re-check below was run read-only on
the same host after the fit (it changes no input).

- **Titanic tail-law binding.** `RECEIPT.json` carries
  `g5_tail_amendment_sha256 = edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d`,
  the signed `C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md`; the receipt's `split_sha256`
  `4dd46796…` is split v2 and its `release_commit` is `8af98215…`.
- **`neg_inf` handling.** `table/build.json` `readings.campaign_divergent_delta_hat` is
  `neg_inf` under the signed amendment `6c7c2156…`. The table holds 61 logged
  `delta_hat = "-Infinity"` rows, exactly the 61 `decision = discarded_divergent`
  proposals; the label block holds 35 `label_kind = divergent` rows (26 train, 9 dev).
  No evaluation row is present and `fit-summary.json` has `evaluation_rows_read = 0`.
- **Environment.** `/work/dwong/arms_t0_20261123/venv/bin/python` resolves to
  `/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13`
  (byte SHA-256 `ce20f82411f2b0ccdf3e2212ca62303519521d73d25178588f1a9c8d4935c866`),
  CPython 3.13.15. `pip freeze` is **byte-identical** to
  `docs/r1/reports/arms_a3_20261123/ENVIRONMENT_pip_freeze.txt`:
  SHA-256 `e536366970176cddbc297b23bcf13601f39a55bac4695b1f9fabe23f66d685a5`.
- Package versions are in `n1` below; the fit used one thread per numerical library,
  `PYTHONPATH` unset and `CUDA_VISIBLE_DEVICES` empty (from `COMMANDS.txt`).
- The fit itself exited 0 twice: `FITS_DONE rc_constants=0 rc_a3=0 2026-12-06T17:55:33Z`
  (`host/fits.status`). The 55-member artifact manifest re-verifies **55/55 OK**.

## m2 — the bound job's own evidence (committed separately from the annotated command)

`host/` holds the host files byte-for-byte; the top-level `COMMANDS.txt` remains the
annotated, human-readable expansion and is intentionally a different file.

| Host path under `/ceph/srv/dwong/paperb/arms_t1_20261206/` | Committed as | Size | SHA-256 |
|---|---|---:|---|
| `COMMANDS.txt` | `host/COMMANDS.txt` | 87 B | `c8bdf6fadfc5a2d13d90f15d1347c7c70a29ffb353bc699580a8db2b11bf1c4e` |
| `fits.log` | `host/fits.log` | 1,878 B | `ddf52a9ca7c6d2ddaf2b987b7baa27d9586ca635638069d33de8fb5fc765c8c7` |
| `fits.status` | `host/fits.status` | 54 B | `081ddeef9a3260235c613ac0db347f1f3dfcd1382c6ac63f5f573664af2a8428` |
| annotated `COMMANDS.txt` (record, not the host file) | `COMMANDS.txt` | 3,419 B | `9d5b1262040fc99ec9211f1fd6fcfb967e45262d19f52dcda32fa345f612106e` |

## m3 — count reconciliation

Per-source label rows (train/dev only, all bound by the release receipts):

| Source | Label rows | Kinds | Scored/calibrated rows in the primary A3 |
|---|---:|---|---:|
| `sweep1` | 869 | 869 audit | 0 (primary PRE-SELECT chose `sweep2_only`; no sweep-1 prediction run) |
| `sweep2` | 1,272 | 1,272 audit | 5,012 (`append_only_summary` 2,327 + `none` 2,685) |
| `g5` | 703 | 666 audit, 35 divergent, 2 `rule_noop` | 1,646 |
| **total** | **2,844** | | **6,658** |

- **Divergent-kind label rows:** 35 in the released train/dev block (26 train, 9 dev);
  the held test block has 26 more and is not read. All 61 are tabled with
  `delta_hat = "-Infinity"` after the amendment.
- **`neg_inf` rows by split:** 26 train, 9 dev, 26 held test (61 total). The train/dev
  counts equal the 35 divergent label rows; the split roles come from split v2
  `4dd46796…` joined on `instance`.
- **1,646 tabled vs 1,920 ledger proposals:** 1,646 + **274**
  `excluded.not_run_refused` = **1,920**. Inside the 1,646 tabled rows: 314 duplicates,
  3 inert, 3 no-op, 317 `rule_skip`; decisions are 441 kept, 827 discarded,
  61 `discarded_divergent`, 314 `not_run_duplicate`, 3 `not_run_inert`.
- **A3 prediction reconciliation:** primary `n_predictions = 6,658` = 5,012 sweep 2 +
  1,646 G5; all ten fold prediction files total 12,700 rows and contain only the
  `c3_20261121…` (sweep 2) and `g5.history` prefixes.

## n1 — package versions

NumPy 2.4.4, SciPy 1.17.1, scikit-learn 1.8.0, LightGBM 4.7.0 (the Run I freeze also
pins cloudpickle 3.1.3, joblib 1.6.0, narwhals 2.29.0, threadpoolctl 3.8.0).

## n3 — the two LOSO arms

Under the signed tails amendment no `autoresearch_fixedtokens` node is labelled (it is
excluded by `R1-G5-NODE8-EXCLUDED`; the label block has no such node). The two LOSO
arms (`A3@loso:MLAgentBench` 541 rows, `A3@loso:MLGym` 1,105 rows) are therefore
reported fold diagnostics only and **feed no gate statistic**. No gate number in the
record depends on them.

## Checks

- `sha256sum -c arms_t1_20261206/MANIFEST.sha256` on `deepthought`: **55/55 OK**.
- `git diff --check` clean; this addendum changes no code, model, prediction, constant,
  seed or measurement, so no `r1/tests` suite applies to it.
- The focused 74-test result in the main record stands; it was not re-run for a
  documentation-only addendum.

## Decided alone

Re-ran the environment, tail-law and `neg_inf` checks read-only after the fit rather than
asserting them; committed the host evidence under `host/` to keep the annotated
`COMMANDS.txt` intact; reported the two repository `evidence` directories without
reading them; used counts and hashes only.

## What happens next

The coordinator re-checks this addendum at the new tip. The record, constants and A3
entries remain ready for the arms-frozen assembly; the A5/P.4 phase-2 lane is separate
(`compute/20261206-10`).
