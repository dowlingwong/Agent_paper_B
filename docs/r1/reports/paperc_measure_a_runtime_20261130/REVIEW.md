# Independent review — `compute/20261130-03` (Paper C measurement (a) runtime/cache attestation)

**Reviewer:** `paperc-runtime-reviewer` (fresh independent reviewer; did not author this deliverable).
**Reviewed:** branch `compute-20261130-03-paperc-a-runtime`, commit
`fa2420c0c90c1cb554f3e8b030eeae39a916b5f0`, parent `origin/main`
`7bfa1c902d9a6054e45117faa1e98e24a88551ed`.
**Verdict: ACCEPTED WITH MINORS.**

## Result

The two operator values are sound: `runtime_sha256 =
fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` is the SHA-256 of the exact
committed `RUNTIME.json` bytes, and `workers = 16` fits the reviewed co-tenancy rule
(`16 + 10 = 26 <= 40` on deepthought). Both cache maps and tree digests reproduce the e1/B.2
record, and the worker fingerprint reproduces `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3`
with the four expected library versions at the approved venv prefix. No audit, evaluation, GPU or
HTCondor submission was found in the deliverable.

## What I independently checked

### 1. Basis and commit contents

- `git rev-parse HEAD` = `fa2420c0c90c1cb554f3e8b030eeae39a916b5f0`; parent is `7bfa1c902`, the
  stated `origin/main` base. Working tree was clean.
- The commit contains `RECORD.md`, `RUNTIME.json`, `build_runtime.py`, `build.stderr`,
  `build.stderr.txt`, `SHA256SUMS.txt`, `worker_runtime_check.err` (7 files). It does **not**
  contain `worker_runtime_check.out`; that file exists in the worktree but is ignored by
  `.gitignore:4:*.out` (see minor M1).

### 2. `runtime_sha256` and the `RUNTIME.json` schema

- `git show HEAD:docs/r1/reports/paperc_measure_a_runtime_20261130/RUNTIME.json | shasum -a 256`
  = `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`, exactly the value in
  `RECORD.md`, `SHA256SUMS.txt` and the builder's stderr. The committed object is 1,900 bytes and
  34 lines (the RECORD's byte count is stale; see M2).
- Re-serialising the loaded object with `json.dumps(..., indent=2, sort_keys=True) + "\n"` equals
  the committed bytes exactly. Reconstructing the object from the attested worker fields, the
  two per-file cache maps and `free_cpu_floor = 10` also produces those exact bytes and the same
  SHA-256.
- Schema required by `paperc.incumbent_audits.run` and `_audit_config`: top-level keys are exactly
  `caches`, `expected_worker`, `free_cpu_floor`; `expected_worker` has exactly `worker_python`,
  `worker_prefix`, `worker_versions`, `package_list_sha256`; `free_cpu_floor` is the integer `10`;
  `caches` has exactly `openml_credit_approval` and `openml_ionosphere`; each entry has a `path`
  and a `sha256` map with all four relative file paths. The `run` code reads
  `runtime["expected_worker"]`, `runtime["free_cpu_floor"]` and `runtime["caches"][node]["path"]` /
  `["sha256"]`; all are present and of the expected type.
- The builder's `PROBE` string is byte-identical to the probe in `r1/c3/audit.py:194-204`; the
  builder's `tree_digest` is the same code as `r1/scripts/c3_env_replay.tree_digest`.

### 3. Worker fingerprint

- `docs/r1/reports/b2_audit_20261119/environment.json` records
  `package_list_sha256 = a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3`,
  prefix `/ceph/dwong/r1_prepare_20261025/venv`, and versions scikit-learn `1.8.0`, numpy `2.4.4`,
  scipy `1.17.1`, pandas `3.0.3`.
- One bounded, read-only SSH check on deepthought (2026-11-30T01:21:31Z; no writes, no job
  submission) confirmed `PATH=/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH command -v python3`
  resolves to `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, realpath
  `/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13`, prefix
  `/ceph/dwong/r1_prepare_20261025/venv`. The probe returned exactly the four versions and
  `package_list_sha256 = a089bbf1...`; this matches `RUNTIME.json` and the worktree
  `worker_runtime_check.out` (sha256 `7d9fa1f3...`, which in turn matches `SHA256SUMS.txt`).
- The RECORD correctly discloses that B.2 used `bin/python` for the audit process while this
  runtime invokes `bin/python3`; the package list, prefix and four versions are the same, and the
  probe records the exact interpreter the worker command resolves. The runtime's choice of
  `bin/python3` is the one `shutil.which("python3")`/`sys.executable` will produce for the worker
  command `python3 ...`, so the `worker_runtime` equality check will pass.

### 4. Cache attestation

- The same one-shot SSH check walked both `data_cache` trees read-only: four regular files each
  (the complete per-file map), no symlinks. Every per-file SHA-256 equalled the `RUNTIME.json` map
  exactly. The
  tree digests recomputed with the repository's `tree_digest` algorithm are
  `05cf63a22a3c4e3a391fac7eb78fe6a36ba6c5b9e9071bee1e05760aef97dcb3` (credit approval) and
  `1079cb09c620388b48062855a8849337cd132fcd8cf1c31c4cece6a578cb0c4e` (ionosphere), exactly the
  e1/B.2 post-run values in `docs/r1/reports/b2_audit_20261119/environment.json`.
- Independently of the live check, the e1 replay plan
  (`docs/r1/reports/e1_replay_20261117/replay_plan.json`) records the same two cache paths, the same
  complete four-file maps and the same tree digests; the RUNTIME maps equal those recorded maps
  exactly. The harness at `/ceph/.../autoresearch_harness` was at HEAD
  `6adf3859de66c4814fcf376eed59880fbd8eeaf7` with no tracked modifications during the check.
- The two download `.arff.gz` content hashes (`b21f0187...`, `40b4580d...`) also match the
  published screen-measure manifest (which lists the same bytes under its flattened
  `download/29.gz` / `download/59.gz` paths), as the RECORD says.

### 5. Worker count and co-tenancy

- The SSH check reports 40 logical CPUs (`nproc` 40, `_NPROCESSORS_ONLN` 40) and 503 GiB total RAM,
  matching the RECORD's host description. The RECORD's 01:15:20Z observation (load `2.53 / 1.76 /
  1.04`, 354 GiB free) is plausible; the live 01:21:31Z sample was load `0.26 / 0.88 / 0.90`, and
  I did not require the historical load to persist.
- `workers = 16` is the runbook maximum and `16 + 10 = 26 <= 40`; the code's guard
  (`len(os.sched_getaffinity(0)) < workers + 10`, host `deepthought`) also passes at 40 CPUs. The
  RECORD's statement that D.3a is on Ada card 7 is supported by the D.3a records in the repository.

### 6. Scope

- Apart from this `REVIEW.md`, the report directory contains only the runtime/attestation files;
  there is no `runs.jsonl`, `plan.json`, `summary.json`, `STOP.json`, worker journal or evaluation
  output. The builder only hashes the two authorized caches and probes the interpreter. I found no
  GPU or HTCondor submission evidence, and the deliverable is limited to the operator fields.
- The scope sentence "no ... label read" is best read as no label/evaluation consumption for a
  measurement: hashing the authorized ARFF cache bytes necessarily reads those files, including
  their label columns. No sealed/test partition was touched.

### 7. Seal

- In the worktree, `shasum -a 256 -c SHA256SUMS.txt` passes all six entries, including
  `worker_runtime_check.out`.
- In a fresh `git archive HEAD` extraction, the same command fails on
  `worker_runtime_check.out: No such file or directory`, because the file is not in commit
  `fa2420c0` (M1).

## Material defects

None affecting the two operator values, the worker fingerprint, or the two cache tree digests.
The values are independently reproduced and the evidence is sound. M1 is a must-fix packaging
defect before the deliverable is used/published, but the missing file is present in the worktree,
its contents are valid, and its recorded SHA-256 matches.

## Minors and dispositions

- **M1 (must fix before publication):** `worker_runtime_check.out` is untracked at
  `fa2420c0` because `.gitignore` has `*.out`; consequently `SHA256SUMS.txt` does not verify from a
  fresh checkout. The file is present in the worktree with SHA-256 `7d9fa1f3...`, matching the
  seal and the RECORD. Disposition: `git add -f` the capture in the follow-up commit, then re-run
  `shasum -a 256 -c SHA256SUMS.txt`; no evidence content should change.
- **M2:** `RECORD.md` describes `RUNTIME.json` as "34 lines, 2,664 bytes"; the committed object is
  34 lines and **1,900 bytes** (verified from `git show`/`git cat-file`). The hash is correct;
  only the byte count is stale. Disposition: correct the size in a documentation follow-up.
- **M3:** `RECORD.md` says "`SHA256SUMS.txt` seals the three files in this directory", but the file
  lists six entries (the runtime, builder, diagnostics, two worker-runtime captures and the
  RECORD). `build.stderr` is a byte-identical duplicate of `build.stderr.txt` and is tracked but
  not in the seal. Disposition: correct the wording and either remove the duplicate or seal it;
  no effect on the attested values.
- **M4:** The "Basis match" sentence calls the runtime fingerprint equal to the "B.2/e1-replay
  environment ... same ... `package_list_sha256`". `a089bbf1...` is the B.2/`worker_runtime`
  package-list hash and is the correct basis for this runtime; the same B.2 `environment.json`
  also carries `environment_basis.interpreter.package_list_sha256 =
  c09242ac13970394a660452fb1b92dde39edcf390022c40a19327e67e725315f` (the e1 replay's canonical
  `name==version` package-list hash, a different serialisation from the JSON map the worker probe
  hashes). Disposition: cite `a089bbf1...` explicitly as the
  `worker_runtime` fingerprint rather than implying both hashes are identical. No data change.
- **M5 (optional):** The `worker_runtime_check.out` capture contains the probe JSON but not the
  command, environment or exit status; the "returned exit 0" statement is inferred from the valid
  JSON and banner-only stderr rather than directly captured. Disposition: optional; a stronger
  capture would write the command/exit code. Not required for acceptance.

## Reviewer independence

I did not write any part of this deliverable. I read the task card, the runbook, the authorization
draft, the audit code and the B.2/e1 records, ran the single bounded read-only SSH check described
above, and created only this `REVIEW.md`. I did not modify the evidence files, did not push, and
did not run any audit or evaluation.
