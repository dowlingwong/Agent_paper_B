# Compute — `compute/20261129-05` D.3a rev 6 pre-P9 records under an engineering identifier: ACCEPTED WITH MINORS

**Result: the rev 6 pre-P9 records now use `d3a-eng-rev6-20261129-a` in all 49 launch records, the
exemplar, matrix and ledger; the reserved production run ID is absent from the record and is a
`null` field filled only at the P9 binding. Fresh independent review: ACCEPTED WITH MINORS; the
one blocking defect (an ignored recheck log) is fixed, and the two minor header/seal conventions are
handled. No campaign, chunk, production run ID or GPU training was used.**

- Task: `compute/20261129-05` (R1-D3A-RUNID-HOLD), replacing the accepted `compute/20261129-01`
  records at `722b2e31`.
- Base: `origin/main` `2afd8b21621ab2f4537526fc8529b732bbea574e`; record base `fd7e98f37cf05a89baae20d1d84756753d24cf7e`.
- Deliverable branch: `compute-d3a-prod-rev6-20261129` @
  `fc5804052bc8aa6965bbee2036575f5c81710236` (reviewed tip `2b074c76`, minor-fix tip `fc580405`).
- Final review branch: `compute-d3a-prod-rev6-20261129-eng-review-r2` @
  `ec840e76da3c67a2237435b47c7f4cd547e469be`.
- First review branch (BLOCK, superseded): `compute-d3a-prod-rev6-20261129-eng-review` @
  `c5f684d1681055657ea4abf13ae7754eb02a9b06`.
- Review verdict: **ACCEPTED WITH MINORS** —

## What is delivered

| Object | Value |
|---|---|
| Engineering run ID | `d3a-eng-rev6-20261129-a` in 49 records, exemplar, matrix and ledger |
| Production run ID | `null` in every record, the matrix and the ledger; `production_run_id_binding` = filled only at P9 |
| Manifest | `8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257` (byte-identical to `722b2e31`) |
| Exemplar (`A0/digits_mlp`) | `d9515c8144b71f1050168cb7bcfd7bcffdd9951879c9542f4bffd3f74fd3b58f` |
| 49-record matrix | `31320baf157f41fcc1e82512659059b74528697d2d9ae232c07904ddc6fe1603` |
| Run-ID ledger (v2) | `b5b601edbd05f64cf8afe6536b9571bd980ddbf10fb3d0dd40a065f3bc221875` |
| `check_records.py` | `1782fcccee37b1a2bded71a02e140ab28ef3ffd275cb2cfc8f6ff7aacb1902f1` |
| `render_records.py` | `e3ddd7b5a5bc36d04ae108b4c85030075e4b8d52c0068c3698eea3e643213c97` |
| Record document | `D3A_ENGINEERING_REV6_20261129.md`, `6f6baed9116498f2d4e83041d8a08a38e2c0c5208a07bc03435078cf3f37c70b` |
| `captures/SHA256SUMS` | `ce1f57d449b472c1bb97d3c245074d2d7a97f97d049ec0ea4b41b2844b08fd55` |
| Root `SHA256SUMS` | `cbc7512a5dedb8b163c76e92896e83298e28a33d20ce102c58e0bcec37226220` |

The checked-out record is under `docs/r1/reports/d3a_production_rev6_20261129/`. The earlier
`compute/20261129-01` tip stays in the branch history; its review remains valid for the unchanged
manifest, environment, affinity and endpoint-guard evidence.

## Checks

| Check | Result |
|---|---|
| `check_records.py` against a clean `fd7e98f3` checkout with the signed Ada venv/shim/harness | PASS: 49 records, engineering ID, production field unset |
| Hardened production-ID scan | scans every regular file, including extensionless `SHA256SUMS`; injected reserved ID on a `/tmp` copy → assertion, exit 1 |
| `render_records.py` twice | byte-identical 52 files (manifest, matrix, exemplar, 49 records) |
| `shasum -a 256 -c SHA256SUMS` (root) and `(cd captures && shasum -a 256 -c SHA256SUMS)` | all OK |
| Environment re-check on TASL-2 | PASS: interpreter `ff9b2ac4…`, shim `1737028c…`, packages 2.4.4 / 3.0.3 / 1.8.0 / 1.17.1 |
| Accepted refusal captures / environment / affinity / endpoint tests | byte-identical to `722b2e31` |
| `r1/` code changes in the delta | 0 |

## Review history

1. `c5f684d1` **BLOCK**: `captures/driver_env_recheck.status.log` was referenced by both seals and
   the document but was ignored by `.gitignore` (`*.log`) and never committed. Correct catch.
2. `2b074c76` fix: force-added the log, corrected the ledger hash, hardened the production-ID scan
   to all regular files, and documented that `remote_dir` is the unchanged work root.
3. `ec840e76` **ACCEPTED WITH MINORS**: B1 fixed, seals pass, hardened scan proven; remaining
   minors were a stale ledger hash in one document line/capture and the pre-existing `./`-prefixed
   captures-seal convention.
4. `fc580405` applies M1 (document line and render capture refreshed); M2 stays the pre-existing
   convention — run `shasum -c` from inside `captures/`.

## What happens next

1. Local binds `paper_commit` to the published launch commit and fills `run_id` /
   `production_run_id` with the production run ID, re-renders the 49 records and re-runs P10/P11.
2. The author signs P9; the coordinator publishes the D.3a note byte-identically on `main`.
3. Only then may a chunk start, after the strict note check, `validate --launch`, the canonical
   leases, the empty/foreign-card check and the endpoint guard. No chunk or production run ID was
   consumed here.

**Decided alone:** to regenerate the accepted record in place with the engineering ID; to keep the
accepted environment/affinity/manifest bytes; to make the production ID an unset field with a binding
string; and to have the checker reject any appearance of the reserved ID in the record. The BLOCK
was fixed rather than argued.

**Rows (g) acknowledged:** placement is free within the rows; no request was edited for a slot; no
wall-clock limit decided anything; no sealed, test or label value was read; no other user's process
was touched. The G.5 `audits-wave2` chunk continues on TASL-2 CPUs 0–7 and the GPU; this task used
no GPU.
