# Compute 20261213-09 phase A — full C1 read preparation: **PASS** (binding + staging + values-free dry run)

**for: coordinator** · **Task.** `compute/20261213-09` — the one-time full C1 rate read, **phase A only** (values-free).
Phase B has not run; `attempt-01` does not exist.

## Stated before the work

- **Task ID.** `compute/20261213-09`, phase A.
- **Base SHAs at the start.** `origin/main` `9ba9d52deac8ae33849ecb316875fbcff9be4f1e`;
  `origin/coord/coordinator` `8cc44a1281f8306579cc4db7b58653ce56f49e23`; `origin/coord/compute`
  `9e6511ab670c2cd4abd0ee7e216a0deb7fc728f3`.
- **Planning revision.** `codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, published into
  `main` `66cd5088c`.
- **Authority.** PLAN §10 13 Dec (c) `R1-C1-CHAIN-REBIND` (row line sha256 `820cf9fd…`), with
  `R1-POSTFREEZE-C1-UNIT5-CONFIRM`, `R1-POSTFREEZE-READS-CHOICES`, `R1-S2-LABELS-TEST-RELEASE`,
  `R1-TEST-RELEASE-ATTEMPT-2(-DEVIATIONS)`.
- **Existing work resumed.** None. The attempt-02 chain receipt (`c980cde0`) was verified, not rerun.
- **Next action stated before the work.** New clean checkout at `63824c96`; verify the signed code/pins and the
  signed row on published main; build `binding.json` with the two test receipts and the attempt-02 chain receipt;
  stage the release roots; run only reading-mode `release_row` + `check_prerequisite_proof` and `_partition_dir`.
  No partition row, no `analyze`, no `attempt-01`.

## Result (five lines)

- **PASS.** The clean checkout is at `63824c96380b4771e7bde3bff45a56aa063539bb` (tree clean); the signed code map
  and all **11** supersession pins equal `70ba7fce`'s; only `dataset.py` differs among the ten C1 dependencies, as
  the signed row states.
- **The signed row is on published main** (`9ba9d52de`), line sha256
  `820cf9fda7b347e88ca3b1f55aa3481ac96bd6001798bc181402fe55cb91e79e`, containing the pin and the attempt-02
  receipt `0915d386…`.
- **`binding.json` sha256 `dc8d4bd925dd1975e458d673d180656fb08cf4c46c50079557086d3d45c50efd`** extends
  `binding-r9` with the sweep-1 test receipt `5cdc1989…`, sweep-2 test receipt `ac08fce0…`, the attempt-02
  `chain_check.json` `0915d386…`, and `release_root = /work/dwong/c1_full_20261213/release-root`.
- **The staging root and dry run PASS.** Four receipted stage directories are exposed through symlinks;
  `_partition_dir` accepts all four and reports no evidence root. The reading-mode `release_row` and
  `check_prerequisite_proof` PASS for both T0 test receipts, both directly at the checkout and in a private
  read-only namespace where the checkout is mounted at the binding's `paper_root`.
- **No partition row was opened and `attempt-01` is absent.** No `analyze` command was invoked; no label or
  evaluation value was read or printed.

## Operator error (preserved, not hidden)

The first phase-A session stopped before creating `binding.json`, the release root, or any dry-run output: the
driver hashed the signed PLAN row through `grep`, which included the trailing newline (`a338dab7…`) instead of the
row bytes (`820cf9fd…`). The signed row was always correct. The first log is preserved as
`evidence/phase-a/operator-error-attempt01.log` sha256 `dc8d2bc8…` (identical to `phase-a.log`); the continuation
(`c1-full-phase-a-20261213a-cont`) corrects the newline handling and completed phase A. No value, partition or
signed condition was involved in the stop.

## Checkout and pins

| Item | Value |
|---|---|
| Checkout | `/work/dwong/c1_full_20261213/paper`, detached at `63824c96…`, tracked-clean |
| `c1_rates.py` | `b74551a4…` |
| `dataset.py` | `30a195e2…` |
| `release.py` | `df803881…` |
| `audit.py` | `efab80b2…` |
| Ten C1 dependencies vs `70ba7fce` | only `dataset.py` differs |
| Eleven supersession pins vs `70ba7fce` | all 11 equal (`evidence/phase-a/pins.json`) |
| Origin main at the run | `9ba9d52deac8ae33849ecb316875fbcff9be4f1e` |
| Signed-row line | `820cf9fd…` (`evidence/phase-a/signed-row-nonl.txt`) |

## Chain receipt and binding

| Item | Value |
|---|---|
| Receipt branch / commit | `compute-20261213-07-c1-chain-check` / `c980cde0656e9fe099ec0542c5c07ab314167a4a` |
| `chain_check.json` | `0915d3867a663251e4425a56719f228465707b3ba76f876085a8e8b3bed7aa5e` |
| `run_record.json` | `df607e01db6ea6aaacf489af0db1701ed703c482ed31edb634d991d919a03120` |
| `SHA256SUMS` | `38d08f6ab055656a8d024b56e67ba80e691f15999c522e43df7f491daae6ac23` |
| Receipt pass / mode / campaigns | `true` / `exact` / 576 |
| Test receipts in binding | `5cdc1989…` (sweep1), `ac08fce0…` (sweep2) |
| Train/dev receipts in binding | `f06e37a9…` (sweep1), `de95b218…` (sweep2) |

## Staging root

| Link | Resolved receipted root |
|---|---|
| `release-root/sweep1` | `/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1` |
| `release-root/sweep2` | `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2` |

`_partition_dir` accepted `sweep1/{traindev,test}` and `sweep2/{traindev,test}`; each resolves to a directory
with a matching `RECEIPT.json` (`f06e37a9…`, `5cdc1989…`, `de95b218…`, `ac08fce0…`). `evidence_root` returned
`None` for all four; no raw block or evidence directory is exposed. The 576 label-free ledgers and named metadata
were staged into the clean checkout; the tracked tree is unchanged.

## Dry run (values-free; no partition row)

| Field | Sweep 1 | Sweep 2 |
|---|---|---|
| Row | `R1-S2-LABELS-TEST-RELEASE` | `R1-S2-LABELS-TEST-RELEASE` |
| Decision sha256 | `fe032aa1…` | `fe032aa1…` |
| Receipt head | `70ba7fce…` | `70ba7fce…` |
| Release commit | `7afb2cfc…` | `7afb2cfc…` |
| Unit-5 chain proof | `committed` | `committed` |

Both runs PASS directly at `/work/dwong/c1_full_20261213/paper` and in the read-only namespace where that
checkout is mounted at `/work/dwong/s2_audit_20261122/paper`. The `check_prerequisite_proof` chain path is the
**historical attempt-06** proof carried by the test receipts; the separate C1 analysis chain receipt is the
attempt-02 one bound in `binding.json` (as the card requires).

## Phase B precondition: **PLAN drift — coordinator decision required**

`analyze --mode full` calls `dataset.evidence_classification`, which requires the checkout's `docs/r1/PLAN.md`
to equal **current published main**. At the signed pin the PLAN is `99341e1b…`; published main is `9ba9d52de`,
whose PLAN changed when the signed C1 row (and later rows) were added. The diagnostic at the pin fails closed:

```text
EVIDENCE_CLASSIFICATION_FAIL ValueError published origin/main differs from evidence authority: docs/r1/PLAN.md
```

This is not a signed-row refusal and no C1 statistic was computed. `_source_bindings_match` in `c1_rates.py`
explicitly tolerates a later HEAD advance while the committed ledger blobs stay identical (review `20694d3e` §2),
so the recommended fix is a **docs-only commit on top of `63824c96` that sets `docs/r1/PLAN.md` to the current
`origin/main` bytes** (code unchanged), followed immediately by the one `analyze` run. The run record must state the
docs-only HEAD, the code pin and the PLAN main commit. This needs the coordinator's explicit authorization in the
**"C1 phase B go"** line (or a main freeze at the PLAN bytes the pin carries, which is no longer possible because
main already carries the signed C1 row). Without that line, phase B stays blocked; do not run `analyze` from the
stale-PLAN pin.

## Branch, evidence and next

- **Branch.** `compute-20261213-09-c1-phase-a`; the evidence and report are committed from `origin/coord/compute`
  `9e6511ab6`. The report commit tip is on the branch; no `main` push.
- **Evidence.** `reports/20261213-09-c1-full-read-phase-a/evidence/`: `binding.json`, `phase-a/run_record.json`,
  `dry-run-direct.json`, `dry-run-namespace.json`, `pins.json`, the preserved operator-error log, the
  continuation log, `signed-row-nonl.txt`, `phase-b-precondition.txt`, and `SHA256SUMS`.
- **What happens next.** The coordinator reads phase A, decides the PLAN-sync/go line, and only then issues
  "C1 phase B go". The coordinator's independent reviewer opens `c1_rates.json` first; publication to `main`
  remains the coordinator's.
- **No retry.** No `analyze`, alternate checkout, alternate denominator or C1 value was produced.
