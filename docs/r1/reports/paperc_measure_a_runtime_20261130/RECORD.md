# Paper C measurement (a) — runtime and cache attestation — `compute/20261130-03`

**Task:** `compute/20261130-03` (operator runtime/cache attestation and worker count for the author's
signature; no audit run). **Base:** `origin/main` `7bfa1c902d9a6054e45117faa1e98e24a88551ed`.
**Deliverable branch:** `compute-20261130-03-paperc-a-runtime`.

**Result: `runtime_sha256 = fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`;
`workers = 16`.** No STOP. The runtime is built from the approved B.2/e1 audit venv, and both OpenML
cache trees reproduce the e1/B.2 post-run tree digests exactly. No audit, worker evaluation, label
read or test read was performed.

## Values for the note

| Field | Value |
|---|---|
| `runtime_sha256` | `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` |
| `workers` | **16** |
| Runtime file | `docs/r1/reports/paperc_measure_a_runtime_20261130/RUNTIME.json` (34 lines, 1,900 bytes) |
| Runtime file sha256 | same as `runtime_sha256` (the value is the sha256 of the exact committed bytes) |
| Builder | `build_runtime.py` sha256 `b7232abde4c8a8b8c2424a4dad1e1f235a6901c912ea602944119004a68ee5be` |
| Builder diagnostics | `build.stderr.txt` sha256 `62a397445e815328461f65b245c53e2e0c8f7eadb33c2fe71463dd178e19c2ad` |
| Host / time | deepthought, `2026-11-30T01:13:31Z` (probe at 01:13–01:15Z) |

The runtime is the exact JSON `paperc.incumbent_audits.run` reads from `--runtime`; it contains
`expected_worker`, `free_cpu_floor: 10` and the two cache entries (staging `path` plus the complete
relative-path-to-sha256 map). The note's `runtime_sha256` must be the sha256 of these committed bytes,
not of a re-serialisation.

## Worker runtime

| Item | Value |
|---|---|
| Worker command interpreter | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (first `python3` on `PATH`) |
| Real path | `/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13` |
| Prefix | `/ceph/dwong/r1_prepare_20261025/venv` (not the base prefix; a venv) |
| Versions | `scikit-learn 1.8.0`, `numpy 2.4.4`, `scipy 1.17.1`, `pandas 3.0.3` |
| `package_list_sha256` | `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` |
| Basis match | equals the published B.2 `worker_runtime` basis (`docs/r1/reports/b2_audit_20261119/environment.json`: same versions and `package_list_sha256 a089bbf1…`). That same B.2 file also carries the e1 canonical package-list hash `c09242ac…`, a different serialisation, not this `worker_runtime` field. |

The probe block is copied verbatim from `r1/c3/audit.worker_runtime` (`r1/c3/audit.py:194-204`); it
runs through the same `PATH`/`python3` the audit worker will execute. The builder refuses a
non-venv interpreter or an unexpected interpreter path.

## Cache attestation

Both caches are the untracked OpenML caches of the untouched B.2 audit harness at harness commit
`6adf3859de66c4814fcf376eed59880fbd8eeaf7` (`git status --porcelain --untracked-files=no` empty at
read time). Their tree digests are computed with `r1.scripts.c3_env_replay.tree_digest` (sorted path +
NUL + bytes + NUL) and are **equal to the e1/B.2 post-run record**.

| Node | Staging path | Files | tree_sha256 | e1/B.2 |
|---|---|---|---|---|
| `openml_credit_approval` | `…/autoresearch_harness/nodes/openml_credit_approval/data_cache` | 4 | `05cf63a22a3c4e3a391fac7eb78fe6a36ba6c5b9e9071bee1e05760aef97dcb3` | **matches** |
| `openml_ionosphere` | `…/autoresearch_harness/nodes/openml_ionosphere/data_cache` | 4 | `1079cb09c620388b48062855a8849337cd132fcd8cf1c31c4cece6a578cb0c4e` | **matches** |

Per-file sha256 (the `sha256` map in `RUNTIME.json`):

| Node | Relative path | sha256 |
|---|---|---|
| credit_approval | `openml/openml.org/api/v1/json/data/29.gz` | `0f0589d9d3bb9a837140009672845ee535598dcba9fd726b7fe17c041e6b513f` |
| credit_approval | `openml/openml.org/api/v1/json/data/features/29.gz` | `7b1b10b60ad5f3bcc65fcaf808d35ff7f6e1e7bdee387c382b3b0f694469d971` |
| credit_approval | `openml/openml.org/api/v1/json/data/qualities/29.gz` | `9a8734d17f1665d5e3447c346125cfa811dc1e851224e9354a9c01b1cc294d5b` |
| credit_approval | `openml/openml.org/data/v1/download/29/credit-approval.arff.gz` | `b21f01872e3db3d90f775be77e431ccd3bfd96555ad09bcea49fcd558bb4fc4a` |
| ionosphere | `openml/openml.org/api/v1/json/data/59.gz` | `5e35dd2b36eee55341777555bddfbe39d69f9585188df16a9a79cff68f1d336b` |
| ionosphere | `openml/openml.org/api/v1/json/data/features/59.gz` | `23926cc034b7089f992603c5da7759b94e15efdc706080a8f1a310a0b0e10674` |
| ionosphere | `openml/openml.org/api/v1/json/data/qualities/59.gz` | `dd2e87fcea020afd7a533e5dbbe3346f4bcffb4e9cb769a0f50595fe69fcce46` |
| ionosphere | `openml/openml.org/data/v1/download/59/ionosphere.arff.gz` | `40b4580d51a1815c9d1bea32cc579d523ea98af8c80a06a345e192729359644e` |

The two download `.arff.gz` hashes also equal the published screen-measure manifest
(`docs/r1/reports/screen_smoke_repeat_20261127/captures/data_cache_MANIFEST.json`), independent of the
harness tree. The builder refuses a symlink, an empty cache, or a tree-digest mismatch.

## Acceptance check of the runtime against the audit code

The runtime was fed back to the pinned audit code's own `r1.c3.audit.worker_runtime`, not just to the
standalone probe: with `PATH` = the venv `bin`, `AR_HARNESS_ROOT` = the harness and
`PYTHONPATH` = a B.2-era checkout, the call
`worker_runtime(runtime["expected_worker"], "python3 -m paperc.incumbent_audits", os.environ)`
returned exit 0 and reproduced the expected fields exactly (`worker_python
/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, realpath `…/cpython-3.13.15…/bin/python3.13`,
prefix, the four versions, `package_list_sha256 a089bbf1…`). Capture:
`worker_runtime_check.out` sha256 `7d9fa1f38cf06aca2af8ed96c2bc02561de049279198108d8e35655af08e2b02`; stderr `worker_runtime_check.err` sha256 `048e2ba89ae430962e02f5341cf60c694fb7e131cb417790075a56b32ca09992` (only the SSH
banner); the exact command and its `exit_status=0` are in `worker_runtime_check.cmd.txt`. This is the same function the audit calls for every worker record; it does not run an audit.

## Worker count and co-tenancy

`workers = 16`, the runbook maximum, with `free_cpu_floor = 10` in the runtime. Observation at
`2026-11-30T01:15:20Z`: 40 logical CPUs, load average `2.53 / 1.76 / 1.04`, 503 GiB RAM with 354 GiB
free. 16 workers + the required 10 free CPUs = 26 ≤ 40, so the count fits the deepthought rule even
after the observed small foreign load. The runtime's `run` guard independently requires
`sched_getaffinity` width ≥ `workers + 10` and host `deepthought`. No D.3 audit is running on
deepthought at this read (D.3a runs on Ada card 7), so the count does not compete with D.3 audits now;
if another authorized deepthought audit starts first, it retains priority.

No GPU, no HTCondor job and no evidence run was submitted. Paper C measurement (a) is CPU-only.

## How to reproduce

```sh
H=/ceph/dwong/r1_prepare_20261025/r1_c3_sweep_ENGINEERING_ONLY_20261027_2YSBbw/autoresearch_harness
V=/ceph/dwong/r1_prepare_20261025/venv
PATH="$V/bin:$PATH" python3 -B build_runtime.py > RUNTIME.json
sha256sum RUNTIME.json
```

The recorded `build.stderr.txt` carries the resolved `python3`, the realpath and the printed
`runtime_sha256`; `SHA256SUMS.txt` seals the captures and the builder in this directory.

## Scope, disclosures and what waits

- **No audit run.** The 4,960 seed executions, plan reconstruction and the signed-note `paper_commit`
  (`37d938a5996a00e803f13d49adb52b89d4992eda`) are not exercised here; this unit only prepares the
  operator fields.
- The B.2 record used the same venv through `bin/python`; this runtime invokes `bin/python3`. The
  package list, prefix and four library versions are identical (`a089bbf1…`), and the probe records
  the exact interpreter the worker command resolves.
- The caches are the B.2 harness's untracked e1 caches, not a fresh download. Their tree digests match
  the e1/B.2 record; this is the evidence that they are the Sweep 1 compatibility caches.
- **Waiting:** local fills `runtime_sha256` and `workers` into the authorization draft; the coordinator
  publishes the note and binds `R1-PAPERC-MEASURE-A-LAUNCH`; only then may an audit run start, from
  the exact `paper_commit` and a fresh scratch/output tree.
