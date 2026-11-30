# Compute round 20261130-02 — Paper C measurement (a) runtime/cache attestation: `runtime_sha256 fdf2fbf3…`, `workers 16`

**Task:** `compute/20261130-03` (operator runtime/cache attestation and worker count for the author's
signature; no audit run). **Standing:** `compute/20261129-22` D.3a monitoring, G.5 `mlgym_cifar10`
`audits-wave1`, and the queued D.3 HTCondor preflight `760180` from `compute/20261130-02`.
**Base:** `origin/main` `7bfa1c902d9a6054e45117faa1e98e24a88551ed` (the card's base).
**Queue:** `origin/coord/coordinator` `be147623e` at task start; re-fetched `5169a732` at 01:30Z (new card `compute/20261130-04`).
**Report branch:** `coord-compute-report-20261130-02`.
**Result: no STOP.**

## `compute/20261130-03` — runtime and cache attestation

**Deliverable branch:** `compute-20261130-03-paperc-a-runtime` @
`ac5f022fc6122e8f6a1220c145144b2647582f61` (pushed; three commits: attestation, review, minors).
**Independent review:** **ACCEPTED WITH MINORS** by a fresh read-only reviewer at
`1fd81c5062860a25fb2d6a7d2b24071efecb6220`; no material defect. All five minors are applied in
`ac5f022fc` (M1 force-adds the gitignored `.out` capture and re-verifies the seal; M2 corrects the
file size; M3 seals the duplicate builder diagnostic; M4 separates the B.2 `worker_runtime` hash
`a089bbf1…` from the e1 canonical hash `c09242ac…`; M5 adds the command/exit capture). `REVIEW.md` is
committed.

| Field | Value |
|---|---|
| **`runtime_sha256`** | **`fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`** |
| **`workers`** | **16** |
| Runtime file | `docs/r1/reports/paperc_measure_a_runtime_20261130/RUNTIME.json` (34 lines, 1,900 bytes) |
| Runtime schema | exactly `caches`, `expected_worker`, `free_cpu_floor: 10`; the two cache entries each carry `path` + a complete 4-file relative-path→sha256 map |
| Builder | `build_runtime.py`, sha256 `b7232abde4c8a8b8c2424a4dad1e1f235a6901c912ea602944119004a68ee5be` |
| Seal | `SHA256SUMS.txt` (8 entries) verifies with `shasum -a 256 -c` |
| Host / time | deepthought, 2026-11-30T01:13–01:18Z |

**Worker fingerprint** (probed through the same `python3` the worker command resolves; identical to
the published B.2 `worker_runtime` basis):

| Item | Value |
|---|---|
| `python3` | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` |
| Real path | `…/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13` |
| Prefix | `/ceph/dwong/r1_prepare_20261025/venv` |
| Versions | `scikit-learn 1.8.0`, `numpy 2.4.4`, `scipy 1.17.1`, `pandas 3.0.3` |
| `package_list_sha256` | `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` |

**Cache attestation** — the untracked OpenML caches of the untouched B.2 audit harness at harness
commit `6adf3859de66c4814fcf376eed59880fbd8eeaf7` (tracked-clean). Their canonical tree digests equal
the e1/B.2 post-run record:

| Node | Files | tree_sha256 | e1/B.2 |
|---|---|---|---|
| `openml_credit_approval` | 4 | `05cf63a22a3c4e3a391fac7eb78fe6a36ba6c5b9e9071bee1e05760aef97dcb3` | **matches** |
| `openml_ionosphere` | 4 | `1079cb09c620388b48062855a8849337cd132fcd8cf1c31c4cece6a578cb0c4e` | **matches** |

**Worker count / co-tenancy:** 16 is the runbook maximum; 40 logical CPUs and 503 GiB RAM at
01:15Z, load `2.53 / 1.76 / 1.04`, so `16 + 10 = 26 ≤ 40` with the observed foreign load. The
runtime's `run` guard independently requires affinity width ≥ `workers + 10` and host `deepthought`.
No D.3 audit runs on deepthought now (D.3a is on Ada card 7); an authorized deepthought audit retains
priority if it starts first. No GPU or scheduler job is involved.

**Tests / checks:** `shasum -a 256 -c SHA256SUMS.txt` → 8/8 OK; the runtime was fed back to the
pinned `r1.c3.audit.worker_runtime` and accepted (exit 0, all four expected fields reproduced); the
builder refuses a non-venv interpreter, a symlink, an empty cache or a tree-digest mismatch. No
`r1/tests` run was needed: no repository code and no task logic changed.

**What happens next:** local fills `runtime_sha256` and `workers` into
`docs/r1/authorizations/PAPERC_MEASURE_A_AUTHORIZATION_DRAFT_20261130.md`; the coordinator publishes
the note and binds `R1-PAPERC-MEASURE-A-LAUNCH`; only then may the audit run start from
`paper_commit 37d938a5996a00e803f13d49adb52b89d4992eda` with a fresh scratch/output tree. No audit
was run this round.

## Standing work (snapshot 01:26Z)

| Item | State |
|---|---|
| D.3a a02 | **10 / 49** chunks, 180 / 882 campaigns, 3,564 charged runs, 284 charged failures (**7.97 %** vs 18.53 %), 6.0571 GPU-h; chunk 11 `A2__openml_breast_w__r0` running since 00:33:31Z; no STOP |
| G.5 `mlgym_cifar10` `audits-wave1` | running in the sealed attempt; **397 audit rows** at 01:26Z; no `out.tar`, no STOP |
| HTCondor `760180` | still **Idle** at 01:26Z (0 willing / 1 drained A100 candidate); not edited or resubmitted |

Next round: re-check `760180` before any resubmission; poll `audits-wave1` to `NODE_EXIT=0` before
the wave-1 checks; continue the D.3a a02 row.

## Queue, blocked and idle

- **Queue:** `compute/20261130-03` was the ready card after the previous report and is delivered
  here. The re-fetch at 01:30Z (`coord/coordinator` `5169a732`) adds `compute/20261130-04` (A3
  environment check). It is **blocked pending** `local/20261130-11` (A3 environment binding): the
  card says to wait for local's binding, and `coord/local` `55374632a` has no `20261130-11` report
  yet. No runnable compute card remains this round.
- **Blocked/pending:** `compute/20261130-04` (waits for `local/20261130-11`); the D.3 preflight
  container verification (waiting for a free A100 slot); the E-INT census decision (the coordinator's
  02:35 disposition records this configuration as stopping under R1-PAPERC-EINT-CAP-CHECK); the
  Paper C measurement (a) launch (waits for the published note and PLAN row).
- **Note:** `main` advanced to `8af98215e` during this round (38 commits, after the 7bfa1c90 card
  base). The deliverable branch is based on the card's stated base; it adds only new report files and
  does not modify any `main` file.

**Decided alone:** the 16-worker count within the runbook maximum and the observed co-tenancy; the
approved B.2 venv and its `python3`; the B.2 harness's e1-authenticated cache trees as staging paths.
No signed condition, evidence request, cap or input was changed. No sealed/test value was read.

**Journal:** `compute/20261130-03` is CPU preparation only; no scheduler or tmux submission was made,
so no new intent/`submitted` record exists. The standing jobs are the recorded
`d3a-prod-ada-20261129-a02` (Ada) and `g5-a1-mlgym-cifar10-audits1-20261129` (TASL-2); `760180` is the
existing HTCondor ID.
