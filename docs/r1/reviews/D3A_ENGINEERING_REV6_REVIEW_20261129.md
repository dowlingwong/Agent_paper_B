# Independent review — D.3a revision 6 pre-P9 engineering records (`compute/20261129-05`)

**Verdict: BLOCK — one capture is sealed and cited but absent from the tree, so both seal files fail
verification.**

- Task: `compute/20261129-05`. The 49 launch records, the exemplar, `chunk_matrix.json` and
  `run_id_ledger.json` must carry the engineering run id `d3a-eng-rev6-20261129-a`; the reserved
  production run id must not be recorded anywhere in the record directory (R1-D3A-RUNID-HOLD); the
  production run id must be an unset/placeholder field until the P9 binding. The accepted
  environment/affinity proof, the rev6 manifest, the driver, `environment_pin.py` and
  `scope_affinity_check.sh` must be unchanged from `compute/20261129-01`.
- Deliverable: `origin/compute-d3a-prod-rev6-20261129` @
  `5aaabc58f7e5d367bf67551f145495f961eb48ef`.
- Previous accepted tip: `722b2e3114f95112e50c133dd00cdf6242b62d59`.
- Diff reviewed: `722b2e31..5aaabc58` — 61 files, +541/−278, all under
  `docs/r1/reports/d3a_production_rev6_20261129/`.
- Review branch: `compute-d3a-prod-rev6-20261129-eng-review`, based on the deliverable tip.
- Independent reviewer; no remote job run, no GPU/CPU lease taken, no other user's process touched.

## Blocking defect B1 — `captures/driver_env_recheck.status.log` is sealed and cited but absent

The file is referenced three times, but it is not in the commit and not in the working tree:

| File:line | Content |
|---|---|
| `docs/r1/reports/d3a_production_rev6_20261129/SHA256SUMS:6` | `0f13e22ea0dca37ea66e372c88d36681a1b75f934708ba990225d26aa1553d4a  ./captures/driver_env_recheck.status.log` |
| `docs/r1/reports/d3a_production_rev6_20261129/captures/SHA256SUMS:6` | `0f13e22ea0dca37ea66e372c88d36681a1b75f934708ba990225d26aa1553d4a  ./driver_env_recheck.status.log` |
| `docs/r1/reports/d3a_production_rev6_20261129/D3A_ENGINEERING_REV6_20261129.md:111` | cites `captures/driver_env_recheck.status.log` as the fresh PASS re-check's status capture |

Evidence that it is absent (not merely unreadable):

```
$ git cat-file -e 5aaabc58:docs/r1/reports/d3a_production_rev6_20261129/captures/driver_env_recheck.status.log
fatal: path '.../captures/driver_env_recheck.status.log' does not exist in '5aaabc58'

$ git rev-list --all --objects | grep driver_env_recheck
(no output)

$ git ls-tree -r HEAD --name-only -- docs/r1/reports/d3a_production_rev6_20261129/captures
... no driver_env_recheck.status.log
```

`.gitignore:3` is `*.log`, so the capture was ignored and was never force-added. This is the same
failure class that `722b2e31` fixed for `driver_env_pass.status.log` and
`driver_env_refusal.status.log` (“force-add the ignored driver status captures …, review B1”); the
new re-check capture repeated it.

Consequences, from the record directory:

```
$ cd docs/r1/reports/d3a_production_rev6_20261129
$ shasum -a 256 -c SHA256SUMS
./captures/driver_env_recheck.status.log: FAILED open or read
shasum: WARNING: 1 listed file could not be read
(exit 1)

$ (cd captures && shasum -a 256 -c SHA256SUMS)
./driver_env_recheck.status.log: FAILED open or read
shasum: WARNING: 1 listed file could not be read
(exit 1)
```

Every other line of both seals verifies. At the previous accepted tip `722b2e31`, extracted with
`git archive` into a scratch directory, the root seal exits 0 and the captures seal (run from inside
`captures/`) exits 0. The new missing file is therefore a regression, not a pre-existing condition.
The root seal cannot be verified, and the record cites evidence that is not in the deliverable.

**Fix required:** force-add the ignored capture (its committed digest `0f13e22e…` is already
recorded in both seals), or, if it cannot be produced, delete it from the record document and both
`SHA256SUMS` files and re-seal. Then re-run both seal checks.

## Checklist

### 1. Engineering ID in every record; reserved production run id absent — PASS

Independent audit over the record directory (78 files, all read as text):

```
$ grep -rn "$(printf '%s-%s-%s-%s' d3a prod 20261128 a)" docs/r1/reports/d3a_production_rev6_20261129/
(no output; exit 1)
```

- `launch_records/*.json`: 49 files; every `retry_ledger.run_id == d3a-eng-rev6-20261129-a`;
  `record_bad = []` for run id, production field and binding string.
- `launch_A0_digits_mlp_r0.json`: byte-identical to `launch_records/A0__digits_mlp__r0.json`.
- `chunk_matrix.json`: 49 rows; every `run_id == d3a-eng-rev6-20261129-a`; top-level
  `engineering_run_id` matches.
- `run_id_ledger.json`: `engineering_run_id == d3a-eng-rev6-20261129-a`.
- No file in the directory contains the reserved production run id.

### 2. `production_run_id` unset with an explicit P9 binding — PASS

- All 49 records: `production_run_id: null` and
  `production_run_id_binding == "unset; filled only at the P9 binding (R1-D3A-RUNID-HOLD)"`.
- Matrix: top-level `production_run_id: null` and the same binding string.
- Ledger: `production_run_id: null` and the same binding string.
- `check_records.py` asserts these values on every record, every matrix row and the ledger.

### 3. Ledger schema coherent — PASS

`run_id_ledger.json` is `r1_d3_production_run_id_ledger/v2`, with
`engineering_run_id: d3a-eng-rev6-20261129-a`, `production_run_id: null`,
`state: engineering_unused`, `used_by: []`, and `manifest_sha256` equal to the actual manifest
digest. The checker validates all of these fields.

### 4. Manifest byte-identical and accepted files unchanged — PASS

```
$ shasum -a 256 docs/r1/reports/d3a_production_rev6_20261129/manifest.json
8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257
$ git hash-object manifest.json  ==  git rev-parse 722b2e31:.../manifest.json   # identical blob
```

Using `git hash-object` against the blob at `722b2e31`, these are byte-identical:
`manifest.json`, `production_driver.sh`, `environment_pin.py`, `scope_affinity_check.sh`,
`captures/active_jobs.txt`, `captures/orphan_cleanup.txt`, `captures/pins.txt`,
`captures/pytest_endpoint_guard.txt`, `captures/pytest_focused_d3.txt`,
`captures/scope_affinity_check.txt`, `captures/shell_syntax.txt`,
`captures/environment_check_pass.json`, `captures/environment_check_refusal.json`,
`captures/driver_env_pass.environment_check.json`, `captures/driver_env_pass.status.log`,
`captures/driver_env_refusal.environment_check.json`, `captures/driver_env_refusal.status.log`.

Allowed changes present: `captures/check_records.txt`, `captures/render_records.txt`, new
`captures/active_jobs_recheck.txt`, new `captures/environment_check_recheck.json`. The permitted new
`captures/driver_env_recheck.status.log` is missing (see B1).

### 5. No `r1/` code changes; docs/record-only — PASS

```
$ git diff --name-only 722b2e31..5aaabc58 -- r1/ | wc -l
0
$ git diff --name-only 722b2e31..5aaabc58 | grep -v '^docs/r1/reports/d3a_production_rev6_20261129/'
(no output)
```

### 6. Checker and renderer — PASS

```
$ AR_HARNESS_ROOT=/private/var/folders/y6/2zvmjscx2s18w96j7qx32nnr0000gn/T/opencode/harness9bb \
  python3.11 docs/r1/reports/d3a_production_rev6_20261129/check_records.py --repo-root .
PASS: manifest 8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257; engineering run id d3a-eng-rev6-20261129-a; 49 records; production run id unset; exemplar d9515c8144b71f1050168cb7bcfd7bcffdd9951879c9542f4bffd3f74fd3b58f
(exit 0)
```

`render_records.py --repo-commit fd7e98f37cf05a89baae20d1d84756753d24cf7e` was run twice from the
record directory. SHA-256 lists over `manifest.json`, `chunk_matrix.json`,
`launch_A0_digits_mlp_r0.json` and all 49 `launch_records/*.json` (52 files) were identical:
before == run 1 == run 2. `git status --short` was empty after the renders, so the committed bytes
are exactly reproduced.

### 7. Seal files — FAIL (BLOCK; see B1)

- `shasum -a 256 -c SHA256SUMS` from the record directory: exit 1, only
  `./captures/driver_env_recheck.status.log: FAILED open or read`.
- `shasum -a 256 -c captures/SHA256SUMS` from the record directory: exit 1 because the entries are
  `./<name>` and resolve against the record directory, not `captures/`; 18 entries cannot be read.
  This path convention is unchanged from `722b2e31` and is not a new defect.
- `(cd captures && shasum -a 256 -c SHA256SUMS)`: exit 1, only
  `./driver_env_recheck.status.log: FAILED open or read`.
- The root seal does not list itself (confirmed: no `./SHA256SUMS` line); it does list
  `./captures/SHA256SUMS`, whose current digest matches.
- At `722b2e31`, the same two checks pass (root seal exit 0; captures seal from inside `captures/`
  exit 0).

### 8. Fresh recheck PASS and refusal captures unchanged — PASS

`captures/environment_check_recheck.json` has `ok: true`, all five checks true, `utc:
2026-11-29T00:31:00Z`, packages `numpy 2.4.4`, `pandas 3.0.3`, `scikit-learn 1.8.0`,
`scipy 1.17.1`, interpreter
`/home/dowling/.local/share/uv/python/cpython-3.11.17-linux-x86_64-gnu/bin/python3.11` with sha256
`ff9b2ac4362b81c68622ffb1730f7138eb269177d9846399c521a44c5daffb0e`. The accepted refusal captures
(`environment_check_refusal.json`, `driver_env_refusal.environment_check.json`,
`driver_env_refusal.status.log`) are byte-identical to `722b2e31`. The re-check JSON is not a
substitute for the missing sealed status log, but its own PASS content is correct.

### 9. Record document consistency — PASS, with one stale hash (minor M1)

The document is renamed to `D3A_ENGINEERING_REV6_20261129.md`; it states that the production run id
is unset until P9 and contains no literal reserved production run id. Every full 64-hex digest in
§6 matches the actual record file (manifest, exemplar, matrix, ledger, driver, `environment_pin.py`,
`scope_affinity_check.sh`, checker, renderer); the external pins (`a3026628…` pre-declaration,
`a1ef4184…` endpoint guard, `0d696535…` design source) also match. No stale wording presents the old
production-ID records as current.

The exception is `D3A_ENGINEERING_REV6_20261129.md:92`, which gives `run_id_ledger.json` as
`72a1e6e5…`; the actual digest is `b5b601edbd05f64cf8afe6536b9571bd980ddbf10fb3d0dd40a065f3bc221875`
(correctly stated in §6 line 169). See minor M1.

## Minors (not the reason for the block)

**M1 — stale `run_id_ledger.json` digest in the document and render capture.**
`D3A_ENGINEERING_REV6_20261129.md:92` says `72a1e6e5…`; the actual digest is `b5b601ed…`.
`captures/render_records.txt` likewise lists `72a1e6e5…` in both its before and after blocks. The
renderer does not write the ledger, so this capture predates a later ledger edit; the capture's own
seal is valid, but its content is stale. Correct both to `b5b601ed…` (or regenerate the capture
before sealing).

**M2 — the checker's production-id scan skips extensionless files.**
`check_records.py:35` limits `check_no_production_id()` to `TEXT_SUFFIXES`; `SHA256SUMS` has no
suffix. I copied the record directory and appended the reserved production run id to the copy's
`SHA256SUMS`; `check_records.py` still printed PASS (exit 0). With the same id appended to
`run_id_ledger.json`, it correctly failed (`AssertionError: ... ['run_id_ledger.json']`). The
independent all-files grep on the deliverable is clean, so this is a hardening gap rather than an
actual violation. Recommend scanning every regular file (or at least the seal files) instead of
filtering by suffix.

**M3 — captures-seal invocation path (pre-existing).**
`captures/SHA256SUMS` uses `./<name>` entries, so `shasum -a 256 -c captures/SHA256SUMS` from the
record directory fails even at the accepted `722b2e31` tip. The intended invocation is
`(cd captures && shasum -a 256 -c SHA256SUMS)`. This should be stated in the record, or the entries
should be `captures/<name>`.

**N1 — `remote_dir` still names a production root.**
Every record and matrix row points at
`/home/dowling/r1_tracks/work/d3a_prod_20261128/runs/...`. This is not the reserved production run
id and is unchanged from the accepted record, so it does not violate R1-D3A-RUNID-HOLD, but it is
confusing for engineering records; consider an engineering-named root at the P9 binding.

## Conditions for acceptance

1. Restore `captures/driver_env_recheck.status.log` (force-add the ignored file whose digest is
   already `0f13e22e…`), or remove it from `SHA256SUMS`, `captures/SHA256SUMS` and
   `D3A_ENGINEERING_REV6_20261129.md:111` and re-seal. Then both
   `shasum -a 256 -c SHA256SUMS` (record dir) and
   `(cd captures && shasum -a 256 -c SHA256SUMS)` must exit 0.
2. Fix M1 (`72a1e6e5…` → `b5b601ed…`) in the document and render capture, or regenerate the
   capture.
3. Re-run the checker and confirm the 49 records still render byte-identically after the fix.
4. M2/M3 are recommended before the next record package; M2 matters because the checker currently
   claims to reject the id in any file in the directory.

The engineering-ID substitution, the unset production field, the ledger v2 schema, the unchanged
manifest/driver/environment/affinity proofs, the checker PASS and the render determinism are all
sound. The block is the unsealed/missing re-check capture, a recurrence of the `722b2e31` B1 class.
