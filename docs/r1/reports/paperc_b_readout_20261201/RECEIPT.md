# Paper C (b) sealed development readout — transfer receipt

**Task.** `compute/20261201-05` — the direct `for: compute` handoff in
`local/20261201-01-paperc-core-input-blocked` (no coordinator card was published for it; the
handoff is treated as a task under `canon/README.md`, "How work moves").
**Base.** `origin/main` `12e35a7406abdb66b64b51531bf89d40f6751339`.
**Attempt.** `20261130T1235Z-a02` (Paper C measurement (b) reissue).
**Host / time.** deepthought (`deepthought.etp.kit.edu`), derivation `2026-12-01T06:42Z` (capture `06:44Z`); Python 3.12.2.
**Result: coverage PASS — 12/12 roots, 690 expected / 690 valid / 0 invalid / 0 missing fresh audit rows.**

This is a transfer of sealed **development** artifacts and their derivation only. No measurement
was interpreted, aggregated into an outcome, re-run or changed. No Paper B label, test or
evaluation partition was read.

## Bindings

| Item | Value |
|---|---|
| Signed C(b) note | `docs/r1/authorizations/paperc_measure_b_20261127.md`, sha256 `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` |
| Bound spec | `docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_REISSUE_20261130.json`, sha256 `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f` |
| Seal manifest | `SEALROOT_SHA256SUMS.txt` in this directory, sha256 `a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0`; byte-identical to the remote `SHA256SUMS.txt` and to the reviewed copy on `compute-20261201-02-paperc-b-roster` |
| Seal path | `/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/` |
| Paper / harness pins | `9f8edcc12a313fba89b58c31ead4b6b34982ff72` (echoed in every `result.json`) / `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` (in each archive's `spec.json`, bound transitively by the `spec_sha256` field of `result.json`) |
| Excluded | `digits_mlp__s62000.tar` (failed lost-forward attempt) and `digits_mlp__s62000.STOP.json`; the root uses the re-attempt archive instead |

## Transfer artifacts

| Path | sha256 |
|---|---|
| `COVERAGE.json` | `90aed667554200a65f24b449f3af8a75019948ba5a08493968ab7013d1f606df` |
| `COVERAGE.tsv` | `2f53858514db2fcb991aac9705d872806b2a6d2ed274eddc0d32fb0ea1571494` |
| `derive_readout.py` | `aca1e5c1e6deaa4ed00da1d105cb4a3acad89c65a4b6511a0fe23405e9ee595c` |
| `SEALROOT_SHA256SUMS.txt` | `a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0` |
| `roots/<node>__s<seed>/result.json` (12 exact members) | each hash below and in `SHA256SUMS` |

### Per-root verification and coverage

Expected rows are ten per distinct configuration in the union of the start configuration and the
retained (`kept`) configurations. The campaign-seed baseline (`start.jsonl`) is outside that count.
Valid means `success is true` and `failure is null` in the matching `<config>.jsonl` journal; the
journal seed set must equal the ten `audit_seeds` of `result.json`.

| root | source archive | archive sha256 | result.json sha256 | configs | expected | valid | invalid | missing | coverage |
|---|---|---|---|---|---|---|---|---|---|
| `digits_mlp__s62000` | `digits_mlp__s62000.reattempt-20261201T0423Z.tar` | `533f2811c642c5cb68f72fb46fdaad82f7c9dc7498140ebc69c7627090063138` | `c4577527b747fdb1f6bc7c98598f0cfe592c00b4a26db420e8477e170c30842c` | 2 | 20 | 20 | 0 | 0 | PASS |
| `digits_mlp__s62001` | `digits_mlp__s62001.tar` | `60ba07fcb7319e06b45bbf38b78f7e08968d92f144610d096b14188c5f568062` | `635a86636f41a2e9aac96287689cefd4789b83c8a9b34a12a48275b624b1357a` | 6 | 60 | 60 | 0 | 0 | PASS |
| `digits_mlp__s62002` | `digits_mlp__s62002.tar` | `a1b83df24429386f96980f1139f468738d50a57ce81fc4cf0680f186bc156645` | `f8f0040e2d091e7f997bfb6874fb565a0c063ef00ee759581017650cb8e6c4cb` | 4 | 40 | 40 | 0 | 0 | PASS |
| `digits_mlp__s62003` | `digits_mlp__s62003.tar` | `639f21a220588e07a22403b72bfcf28e52f937ea8ca88b22b3b72571bd5c5e34` | `8b93783d3daf938acebd7abbd4fff9e19c91ba1fa6b082baf4996e7db5a1eda2` | 4 | 40 | 40 | 0 | 0 | PASS |
| `digits_mlp__s62004` | `digits_mlp__s62004.tar` | `cbbc2059d971304f32565a42b41c0d5af7d364b5fa7ea63e5ae94de11bc31c75` | `a14232107e8b5ee98d4cb4be1e91e206981c9921db11dfe5a918338f16876e5d` | 5 | 50 | 50 | 0 | 0 | PASS |
| `digits_mlp__s62005` | `digits_mlp__s62005.tar` | `3b0a34c0e642d5f87bf23f2ddbfbdbb6b6a53391aa415706f370087b0ec029ad` | `2aa19857d46fb33e0ab16e60be8787c6efd0eb07b080627164dc6077d5e520bc` | 2 | 20 | 20 | 0 | 0 | PASS |
| `tabular_mlp__s62006` | `tabular_mlp__s62006.tar` | `90a97b6e76bc0731860c67e1479e5c8bf5881ffff0457509979adcb0eca67667` | `54092f1ddae372c9f56dfdea938d4a4be1a0dedb7d19544df971947840518761` | 7 | 70 | 70 | 0 | 0 | PASS |
| `tabular_mlp__s62007` | `tabular_mlp__s62007.tar` | `306c9cc787f033f8cb8b05d0f0a79047c98dcc6b3a02861c903e874874f860b3` | `29fc1ce771a06d34d15dd5883dda2eaa4619d1a79c57574d90744172aef1254a` | 9 | 90 | 90 | 0 | 0 | PASS |
| `tabular_mlp__s62008` | `tabular_mlp__s62008.tar` | `b3511f311ad0e58a08cea677fad5bbe0ad84c43e8616e7a0648ac836721d4f44` | `fe01502748da1cd44e311a88abff94ae6dbb0b99801be9c1c33253c951786f3f` | 8 | 80 | 80 | 0 | 0 | PASS |
| `tabular_mlp__s62009` | `tabular_mlp__s62009.tar` | `fdfc364740ab46bc3719755fb3f9a30d4fcc9c7ae7dfb0792426233aaa48b014` | `b49b35659ba239f6684fd9102052f3aba8452e653e76f72f4f1076f499531056` | 5 | 50 | 50 | 0 | 0 | PASS |
| `tabular_mlp__s62010` | `tabular_mlp__s62010.tar` | `74c3ac5b28efb7136999fe7480c57730e690f39a2271f68c03885c8e82317af7` | `cdd78998904c556232921917171ca20cbbeefa9412c8f9fdab03ce2528e0e50c` | 12 | 120 | 120 | 0 | 0 | PASS |
| `tabular_mlp__s62011` | `tabular_mlp__s62011.tar` | `e8ae926697648a59647ce700baec4cbca9dc94f4b6f620bfca6d83cceb713bf4` | `101dde075cd19844d679be346cf680a259c275fa76f53254f04191d9aae0b1b9` | 5 | 50 | 50 | 0 | 0 | PASS |

**Totals.** roots 12; expected 690; present 690; valid 690; invalid 0; missing 0; all 12 roots `coverage_ok`.

## Method (exact)

The derivation ran read-only against the seal path; it wrote only under `/tmp/paperc_b_readout_20261201`:

```bash
python3 derive_readout.py \
  --seal-dir /ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02 \
  --manifest SEALROOT_SHA256SUMS.txt \
  --out /tmp/paperc_b_readout_20261201
```

For each root the script verifies the source archive SHA-256 against the reviewed manifest, opens
the archive, extracts the exact `<node>__s<seed>/result.json` bytes, reads the journals for the
union of the start and kept configurations, checks the seed sets, and writes `COVERAGE.json` /
`COVERAGE.tsv`. It never writes to the seal path and never reads `start.jsonl` for coverage.

## Reproducibility

Two independent runs into fresh output directories produced byte-identical `COVERAGE.json`,
`COVERAGE.tsv` and all twelve `result.json` files (`cmp` and `diff -r` clean). The first output's
`COVERAGE.json` is `90aed667554200a65f24b449f3af8a75019948ba5a08493968ab7013d1f606df`; the re-run has the same hash. `CAPTURE.txt` in this
directory records the run transcript.

## What was not done

- No result value was aggregated, interpreted or compared; `COVERAGE.*` carries counts, config
  hashes and file hashes only.
- No root was re-run; no attempt id, spec, note, pin, manifest or sealed file was changed.
- No journal was edited or copied into this record; only the per-config counts are derived.
- The failed `62000` archive and its STOP are preserved and excluded from the readout.

## Next

The coordinator publishes this unit to `main` (or relays the receipt), then Local validates the
root/seed/pin/C1 identities, aggregates the signed readouts and writes the R1-PAPERC-CORE memo.
No re-run of C(b) is authorised by this document.

**Decided alone:** ran the derivation on deepthought and transferred only the minimal result.json
members plus the counts and hashes; excluded the failed root's archive and STOP; did not interpret
any value.
