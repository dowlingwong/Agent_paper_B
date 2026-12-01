# Compute report 20261201-10 — Paper C (b) sealed development readout transferred; 12/12 roots, 690/690 valid coverage; review ACCEPTED

**Task.** `compute/20261201-05` — the direct `for: compute` handoff in
`local/20261201-01-paperc-core-input-blocked` (no coordinator card was published for it; the
handoff is treated as a task under `canon/README.md`, "How work moves").
**Base.** `origin/main` `12e35a7406abdb66b64b51531bf89d40f6751339`.
**Queue read.** `origin/coord/coordinator` `7dd86d4e9` (round 07:20 CET), re-fetched after the
task at `630cc02b6` (round 07:55 CET); no new compute card after `compute/20261201-04`.
`origin/main` `12e35a74` at the base, `181590385` after the coordinator merged this unit.
**Report branch.** `coord-compute-report-20261201-10`, based on `origin/coord/compute` `bfc77da1b`.

**Result: coverage PASS —** the twelve exact sealed `result.json` members and the per-root fresh-audit
coverage were staged for Local's R1-PAPERC-CORE input: **12/12 roots, 690 expected / 690 present /
690 valid / 0 invalid / 0 missing** fresh audit rows. This is a transfer of sealed **development**
artifacts only. No measurement was aggregated, interpreted or re-run; no Paper B label, test or
evaluation partition was read.

## Unit and review

| Field | Value |
|---|---|
| Unit branch | `compute-20261201-05-paperc-cb-readout` @ **`a377f7113c05193d571330c233bd415fc061242f`** |
| Review r1 | `compute-20261201-05-paperc-cb-readout-review` @ `79c9cd14ab39b310d3c017e1c75b01e00dc314a0` — **ACCEPTED WITH MINORS** @ `819f7cc5f` (F1 pin-location wording; F2 receipt/capture time) |
| Review r2 | `compute-20261201-05-paperc-cb-readout-review-r2` @ `7dc2f2e8b2558229455d4a9d3f1277a74af40fe4` — **FINAL VERDICT: ACCEPTED @ a377f7113**; F1/F2 resolved, no new finding |
| Diff vs base | 19 files, all under `docs/r1/reports/paperc_b_readout_20261201/` (18 in `SHA256SUMS` plus the checksum file) |
| Reviewed scope | exact members, archive/manifest hashes, independent coverage recomputation, scope, receipt/capture consistency |

## Bindings

| Item | Value |
|---|---|
| Signed C(b) note | `docs/r1/authorizations/paperc_measure_b_20261127.md`, sha256 `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` |
| Bound spec | `docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_REISSUE_20261130.json`, sha256 `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f` |
| Attempt | `20261130T1235Z-a02` |
| Seal manifest | `SEALROOT_SHA256SUMS.txt`, sha256 **`a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0`**; byte-identical to the reviewed copy on `compute-20261201-02-paperc-b-roster` and to the live `SHA256SUMS.txt` |
| Seal path | `/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/` |
| Paper / harness pins | `9f8edcc1…` (in every `result.json`) / `a3fedbbd…` (in each archive's `spec.json`, bound by `spec_sha256`) |

## Artifacts and hashes

| Path | sha256 |
|---|---|
| `COVERAGE.json` | **`90aed667554200a65f24b449f3af8a75019948ba5a08493968ab7013d1f606df`** |
| `COVERAGE.tsv` | **`2f53858514db2fcb991aac9705d872806b2a6d2ed274eddc0d32fb0ea1571494`** |
| `derive_readout.py` | **`aca1e5c1e6deaa4ed00da1d105cb4a3acad89c65a4b6511a0fe23405e9ee595c`** |
| `RECEIPT.md` | `4e8f62b4cfd2859d7a40af023f55ed4785f917de32950febd34092ddceab173f` |
| `CAPTURE.txt` | `18223845a4d565b67e442fe0f390d6d8d212725c904defc70cc11f4c92db2c74` |
| `SHA256SUMS` | `5d3cfe48fd98a1e1e86c8b216b9bd0afb2084cd89109e19f6eb0d2fa0c1b78d6`; **18/18 OK** from a clean `git archive` |
| `roots/*/result.json` (12) | `c4577527…` 62000, `635a8663…` 62001, `f8f0040e…` 62002, `8b93783d…` 62003, `a1423210…` 62004, `2aa19857…` 62005, `54092f1d…` 62006, `29fc1ce7…` 62007, `fe015027…` 62008, `b49b3565…` 62009, `cdd78998…` 62010, `101dde07…` 62011 (full values in `SHA256SUMS`) |

Root `62000` uses the preserved `digits_mlp__s62000.reattempt-20261201T0423Z.tar`
(sha256 `533f2811…`); the failed `digits_mlp__s62000.tar` and its `STOP.json` are excluded, as the
signed readout requires. Every used source-archive sha256 matches the reviewed manifest; the live
seal re-verified **14/14 OK** (including the preserved failed entries).

## Coverage

Expected rows are ten per distinct configuration in the union of the start configuration and the
retained (`kept`) configurations; the campaign-seed baseline (`start.jsonl`) is outside the count.
Valid means `success is true` and `failure is null`; each journal must carry exactly the ten
`audit_seeds` of `result.json`.

| root | distinct configs | expected | valid | invalid | missing |
|---|---|---|---|---|---|
| `digits_mlp__s62000` | 2 | 20 | 20 | 0 | 0 |
| `digits_mlp__s62001` | 6 | 60 | 60 | 0 | 0 |
| `digits_mlp__s62002` | 4 | 40 | 40 | 0 | 0 |
| `digits_mlp__s62003` | 4 | 40 | 40 | 0 | 0 |
| `digits_mlp__s62004` | 5 | 50 | 50 | 0 | 0 |
| `digits_mlp__s62005` | 2 | 20 | 20 | 0 | 0 |
| `tabular_mlp__s62006` | 7 | 70 | 70 | 0 | 0 |
| `tabular_mlp__s62007` | 9 | 90 | 90 | 0 | 0 |
| `tabular_mlp__s62008` | 8 | 80 | 80 | 0 | 0 |
| `tabular_mlp__s62009` | 5 | 50 | 50 | 0 | 0 |
| `tabular_mlp__s62010` | 12 | 120 | 120 | 0 | 0 |
| `tabular_mlp__s62011` | 5 | 50 | 50 | 0 | 0 |
| **total** | **69** | **690** | **690** | **0** | **0** |

## Checks

- **Clean-archive seal:** `git archive a377f7113 | tar -x`, then `sha256sum -c SHA256SUMS` — **18/18 OK**.
- **Live seal:** `sha256sum -c` of the manifest against `/ceph/…/20261130T1235Z-a02/` — **14/14 OK**.
- **Exact members:** all 12 committed `result.json` files are byte-identical to the archive members;
  all 12 source-archive hashes match the manifest.
- **Independent recomputation:** the r1/r2 reviewer wrote its own script (not the author's) and
  reproduced 12 roots / 69 distinct configs / 690 expected / 690 valid / 0 invalid / 0 missing,
  69/69 journal seed sets exact, `terminal.config ∈ kept` on 12/12, `start.jsonl` excluded on all
  roots, 0 mismatches against `COVERAGE.json` and `COVERAGE.tsv`.
- **Determinism:** two author runs and the reviewer's independent recomputation agree; `CAPTURE.txt`
  shows `COVERAGE_IDENTICAL` and `ROOTS_IDENTICAL`.
- **No `r1/tests` suite applies:** the unit adds a report directory and a read-only derivation
  script; it changes no `r1/` code, so the manifest/seal/recomputation checks are the acceptance
  checks.

## Decided alone

- Created working id `compute/20261201-05` for the direct handoff, since the coordinator had not
  carded it; the report names the provenance so the coordinator can renumber if it prefers.
- Ran the ~1 s read-only derivation on deepthought in the foreground (no scheduler or tmux job) and
  transferred only the minimal `result.json` members, counts and hashes.
- Excluded the failed `62000` archive/STOP and used the preserved re-attempt archive.
- After the first review round, made `COVERAGE.*` metadata-only (dropped the copied `sigma_d` /
  `trial_one` fields) and fixed the receipt's pin-location wording at the reviewed tip; no
  artifact, hash or count changed.

## Next

The coordinator merged the unit + r2 review at `181590385` (published `main`, 07:50 CET) and
records R1-PAPERC-CORE as unblocked. Local reads `docs/r1/reports/paperc_b_readout_20261201/`,
validates the root/seed/pin/C1 identities, aggregates the signed trial-one, terminal, retained and
coverage readouts, and writes the R1-PAPERC-CORE memo for the author. **No re-run of C(b) is
authorised by this record.**
