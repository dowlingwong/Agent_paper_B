# Independent review R2 — D.3a revision 6 pre-P9 engineering records (`compute/20261129-05`)

**Verdict: ACCEPTED WITH MINORS.**

The B1 block from the first review is fixed: `captures/driver_env_recheck.status.log` is now tracked,
both seals verify, the hardened checker rejects an extensionless injection, the renderer is
deterministic, and the manifest and accepted environment/affinity captures are still byte-identical
to `722b2e31`. One stale hash remains in the document and in `captures/render_records.txt`; it does
not affect the records or seals (minor M1).

- Task: `compute/20261129-05` — engineering run id `d3a-eng-rev6-20261129-a` in all 49 records, the
  exemplar, matrix and ledger; reserved production run id absent; production run id unset until P9;
  accepted environment/affinity proof, manifest, driver, `environment_pin.py` and
  `scope_affinity_check.sh` unchanged from `compute/20261129-01`.
- Deliverable: `origin/compute-d3a-prod-rev6-20261129` @
  `2b074c766eea10f30b1b9f8a605c3dbbe06d0651`.
- Previous accepted base: `722b2e3114f95112e50c133dd00cdf6242b62d59`.
- Delta reviewed: `5aaabc58..2b074c76` (6 files, +16/−13, record directory only):
  `D3A_ENGINEERING_REV6_20261129.md`, `SHA256SUMS`, `captures/SHA256SUMS`,
  `captures/check_records.txt`, `captures/driver_env_recheck.status.log` (new),
  `check_records.py`.
- Prior review: `c5f684d1681055657ea4abf13ae7754eb02a9b06` on branch
  `compute-d3a-prod-rev6-20261129-eng-review` (BLOCK, B1).
- This review branch: `compute-d3a-prod-rev6-20261129-eng-review-r2`, created at `2b074c76`.

## B1 re-check — FIXED

`captures/driver_env_recheck.status.log` is in the commit and tracked despite `.gitignore`'s `*.log`:

```
$ git ls-files --error-unmatch docs/r1/reports/d3a_production_rev6_20261129/captures/driver_env_recheck.status.log
docs/r1/reports/d3a_production_rev6_20261129/captures/driver_env_recheck.status.log
$ git cat-file -e 2b074c76:docs/.../captures/driver_env_recheck.status.log
(exit 0)
$ shasum -a 256 docs/.../captures/driver_env_recheck.status.log
0f13e22ea0dca37ea66e372c88d36681a1b75f934708ba990225d26aa1553d4a
```

That is the digest at `SHA256SUMS:6` and `captures/SHA256SUMS:6`. The log itself records the
`environment_pin.py` re-check at `2026-11-29T00:31:00Z`, `PASS`, `rc=0`, matching
`captures/environment_check_recheck.json`.

Both seals now pass from the correct directories:

```
$ cd docs/r1/reports/d3a_production_rev6_20261129
$ shasum -a 256 -c SHA256SUMS
(all lines OK; exit 0)
$ (cd captures && shasum -a 256 -c SHA256SUMS)
(all lines OK; exit 0)
```

The root seal does not list itself; it lists `./captures/SHA256SUMS` (line 18), whose current
digest `1a2e1f8b…` matches. The captures seal has 18 entries and does not list itself.

Note: `shasum -a 256 -c captures/SHA256SUMS` from the record directory still fails because the seal
uses `./<name>` entries. That path convention is unchanged from the accepted `722b2e31` record; the
correct invocation is from inside `captures/` (above). This is pre-existing, not a regression of this
delta (minor M2).

## Checklist

### 1. Delta scope and no `r1/` changes — PASS

```
$ git diff --name-only 5aaabc58..2b074c76 -- r1/ | wc -l
0
$ git diff --name-only 5aaabc58..2b074c76 | grep -v '^docs/r1/reports/d3a_production_rev6_20261129/'
(no output)
```

All six changed paths are in the record directory.

### 2. Reserved production run id absent — PASS

```
$ grep -rn "$(printf '%s-%s-%s-%s' d3a prod 20261128 a)" docs/r1/reports/d3a_production_rev6_20261129/
(no output; exit 1)
```

Independent byte scan of all 79 files in the directory (including the new log and both extensionless
`SHA256SUMS` files): `reserved_hits []`.

### 3. Engineering ID, production field and ledger — PASS

Independent audit at `2b074c76`:

```
files_total 79 reserved_hits []
launch_records 49 record_bad []
matrix_chunks 49 rows 49 eng d3a-eng-rev6-20261129-a prod None bind_ok True
matrix_row_bad []
ledger {'schema': 'r1_d3_production_run_id_ledger/v2', 'engineering_run_id': 'd3a-eng-rev6-20261129-a',
        'production_run_id': None,
        'production_run_id_binding': 'unset; filled only at the P9 binding (R1-D3A-RUNID-HOLD)',
        'state': 'engineering_unused', 'used_by': []}
manifest_sha 8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257
exemplar_equal True
matrix_hash_mismatch []
```

Every record, matrix row and the ledger carries the engineering id and an unset production field
with the explicit P9 binding string.

### 4. Checker passes and the hardened scan works — PASS

```
$ AR_HARNESS_ROOT=/private/var/folders/y6/2zvmjscx2s18w96j7qx32nnr0000gn/T/opencode/harness9bb \
  python3.11 docs/r1/reports/d3a_production_rev6_20261129/check_records.py --repo-root .
PASS: manifest 8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257; engineering run id d3a-eng-rev6-20261129-a; 49 records; production run id unset; exemplar d9515c8144b71f1050168cb7bcfd7bcffdd9951879c9542f4bffd3f74fd3b58f
(exit 0)
```

Hardened-scan negative test (copy of the record directory; the reserved id appended to the copy's
extensionless `SHA256SUMS`, which the old suffix-filtered scan skipped):

```
$ cp -R docs/r1/reports/d3a_production_rev6_20261129 /tmp/d3a_r2_inject
$ printf '\n# token %s\n' "$(printf '%s-%s-%s-%s' d3a prod 20261128 a)" >> /tmp/d3a_r2_inject/SHA256SUMS
$ AR_HARNESS_ROOT=... python3.11 /tmp/d3a_r2_inject/check_records.py --repo-root .
AssertionError: production run id recorded in engineering records: ['SHA256SUMS']
(exit 1)
```

The temporary copy was removed; no deliverable file was modified.

### 5. Renderer determinism — PASS

`render_records.py --repo-commit fd7e98f37cf05a89baae20d1d84756753d24cf7e` was run twice from the
record directory. SHA-256 lists over `manifest.json`, `chunk_matrix.json`,
`launch_A0_digits_mlp_r0.json` and all 49 `launch_records/*.json` (52 files) were identical:
before == run 1 == run 2. `git status --short` was empty after the renders, so the committed bytes
are exactly reproduced.

### 6. Manifest and accepted captures unchanged from `722b2e31` — PASS

`manifest.json` is byte-identical to `722b2e31` and its sha256 is
`8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257`. Using `git hash-object`
against the `722b2e31` blobs, these are byte-identical at `2b074c76`:

`production_driver.sh`, `environment_pin.py`, `scope_affinity_check.sh`,
`captures/active_jobs.txt`, `captures/orphan_cleanup.txt`, `captures/pins.txt`,
`captures/pytest_endpoint_guard.txt`, `captures/pytest_focused_d3.txt`,
`captures/scope_affinity_check.txt`, `captures/shell_syntax.txt`,
`captures/environment_check_pass.json`, `captures/environment_check_refusal.json`,
`captures/driver_env_pass.environment_check.json`, `captures/driver_env_pass.status.log`,
`captures/driver_env_refusal.environment_check.json`, `captures/driver_env_refusal.status.log`.

`captures/check_records.txt` and `captures/render_records.txt` are the permitted changed captures;
`captures/render_records.txt` is unchanged since `5aaabc58`.

### 7. Fresh recheck and refusal captures — PASS

`captures/environment_check_recheck.json`: `ok: true`, all five checks true, `utc:
2026-11-29T00:31:00Z`, packages `numpy 2.4.4`, `pandas 3.0.3`, `scikit-learn 1.8.0`,
`scipy 1.17.1`, interpreter
`/home/dowling/.local/share/uv/python/cpython-3.11.17-linux-x86_64-gnu/bin/python3.11`, sha256
`ff9b2ac4362b81c68622ffb1730f7138eb269177d9846399c521a44c5daffb0e`. The accepted refusal captures
(`environment_check_refusal.json`, `driver_env_refusal.environment_check.json`,
`driver_env_refusal.status.log`) are byte-identical to `722b2e31`. The now-tracked status log's
content matches the same PASS and `rc=0`.

### 8. Record document consistency — PASS, one stale hash (minor M1)

Every full 64-hex digest in `D3A_ENGINEERING_REV6_20261129.md` §6 matches its actual record file,
including the updated checker digest `1782fcccee37b1a2bded71a02e140ab28ef3ffd275cb2cfc8f6ff7aacb1902f1`.
The document states the production id is unset until P9, and the record directory contains no
literal reserved production id. The new §2 sentence correctly describes `remote_dir` as the accepted
driver's unchanged work root (`d3a_prod_20261128`), not the reserved run id.

The one remaining inconsistency is `D3A_ENGINEERING_REV6_20261129.md:93` (reported as line 92 before
the new `remote_dir` sentence shifted the file):
`run_id_ledger.json` (sha256 `72a1e6e5…`), while the actual ledger is
`b5b601edbd05f64cf8afe6536b9571bd980ddbf10fb3d0dd40a065f3bc221875` (correctly stated in §6, line
170). See M1.

## Remaining minors

**M1 — stale `run_id_ledger.json` digest (not fixed by `2b074c76`).**
`D3A_ENGINEERING_REV6_20261129.md:93` still says `72a1e6e5…`; the actual digest is `b5b601ed…`.
`captures/render_records.txt:7` and `:17` likewise list `72a1e6e5…` in the before/after blocks.
The checker and the seals all use/verify `b5b601ed…`. This is a hash-table slip in prose and in an
informational capture, not a record or seal defect; it can be corrected in the next docs touch
(change both to `b5b601ed…` or regenerate the capture before re-sealing).

**M2 — captures-seal invocation path (pre-existing, unchanged).**
`captures/SHA256SUMS` uses `./<name>` entries, so the prescribed
`shasum -a 256 -c captures/SHA256SUMS` from the record directory fails even at accepted `722b2e31`.
The correct invocation is `(cd captures && shasum -a 256 -c SHA256SUMS)`, which now exits 0. State
the directory in the record, or prefix the entries with `captures/`, at the next re-seal.

## Disposition

**ACCEPTED WITH MINORS.** The B1 defect is fixed: the missing capture is tracked and matches the
seal, both seals verify, the checker passes and now rejects an extensionless-file injection, the
renderer is deterministic, the manifest/accepted proofs are unchanged, and no `r1/` code changed.
M1 and M2 are non-blocking hash-table/invocation nits and should be corrected on the next touch; no
record rebuild is required for them.
