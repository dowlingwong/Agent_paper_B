# Independent review — D.3a Ada production records under an engineering run id

**Verdict: ACCEPTED WITH MINORS.**

Final verdict at `fd42e42c`. The computational content is correct and reproduces at both tips: the
manifest digest, all 49 launch-record digests, the matrix, the exemplar, every pinned file at
`3eae683e`, every route value, and the deterministic renderer all check out. The first pass at
`b8a8eca4` was **NOT ACCEPTED** because both hash seals failed on four gitignored `.log` files, the
record carried four stale non-Ada revision-6 captures, and the root seal did not bind
`captures/SHA256SUMS`. All three material defects are fixed at `fd42e42c` (recheck below); two
minor residuals remain (M4 and M5).

| Item | Value |
|---|---|
| Task | `compute/20261129-06` item 3, under PLAN **R1-D3A-ADA** |
| First-pass tip | `origin/compute-d3a-ada-prod-20261129` @ `b8a8eca4` |
| Recheck tip | `origin/compute-d3a-ada-prod-20261129` @ `fd42e42c8360d5b68167354f790ef98c537179d2` |
| Base | `origin/main` `3eae683e8f27132ad965dc2c21ef04dd729a4392` |
| Record | `docs/r1/reports/d3a_production_ada_20261129/` (83 tracked files) |
| Review branch | `compute-d3a-ada-prod-review-20261129`, created at `b8a8eca4` |
| Method | fresh worktree from `origin/main`, checkout of `b8a8eca4`; record read-only; no host access |

The reviewed commit is a single docs-only child of `3eae683e`: `git diff --name-only
3eae683e..b8a8eca4 | grep -v '^docs/r1/reports/d3a_production_ada_20261129/'` is empty and
`git diff --name-only 3eae683e..b8a8eca4 -- r1/` returns 0 files. `r1/c3/d3/endpoint_guard.py` at
`3eae683e` hashes to `a1ef4184ad680bf37d5d2b1632b18b50e7706811da18266930b933423129ed92`, as the
document states, and the branch changes no code.

## Recheck at `fd42e42c` — B1–B3 fixed; final verdict ACCEPTED WITH MINORS

`origin/compute-d3a-ada-prod-20261129` was re-fetched at
`fd42e42c8360d5b68167354f790ef98c537179d2` (parent `b8a8eca4`, docs-only: 15 files, all inside the
record directory). This section supersedes the first-pass verdict; the first-pass text below is
retained for history. The data sections below were computed at `b8a8eca4` and re-checked at
`fd42e42c` with identical hashes.

| First-pass finding | Status at `fd42e42c` | Evidence |
|---|---|---|
| B1 — seals fail / four logs absent | **Fixed** | both seals exit 0; four logs tracked; logs show rc 0 / rc 89 before lease |
| B2 — stale non-Ada rev6 captures | **Fixed** | the four files are absent from the `fd42e42c` tree |
| B3 — root seal unbound / unsealed files | **Fixed** | root line 21 binds `./captures/SHA256SUMS`; 82 root entries, 22 capture entries |
| M1 — failing `packages.txt` | **Fixed** | now a passing shimmed query with a command header |
| M2 — recheck timestamp | **Fixed** | document now says `2026-11-29T03:20:21Z`, matching the JSON and the log |
| M3 — pytest provenance | **Fixed** | both captures carry `utc`, `host`, `repo`, `head`, `cmd` |
| M4 — run-dir capture | **Partially fixed** | self-match is gone, but the capture is header-only (see remaining minors) |
| M5 — driver-only bypass claim | **Partially fixed** | the document sentence is replaced; the driver header comment still has it |
| M6 — `python_version` | Info, unchanged | path+sha still pin the interpreter |

### Seals and tracked evidence

```
$ cd docs/r1/reports/d3a_production_ada_20261129
$ sha256sum -c SHA256SUMS
(all 82 lines OK; exit 0)
$ (cd captures && sha256sum -c SHA256SUMS)
(all 22 lines OK; exit 0)

$ grep -n './captures/SHA256SUMS' SHA256SUMS
21:e2b3307d5047acba165f49ea0bad5abba28e41226c3caf3e5969e735dc964362  ./captures/SHA256SUMS

$ git ls-files docs/r1/reports/d3a_production_ada_20261129/captures | grep -E 'driver_env_.*status\.log'
captures/driver_env_pass.status.log
captures/driver_env_recheck.status.log
captures/driver_env_refusal_python.status.log
captures/driver_env_refusal_shim.status.log

$ git ls-tree -r --name-only fd42e42c -- docs/r1/reports/d3a_production_ada_20261129 \
  | grep -E 'driver_env_pass\.environment_check|driver_env_refusal\.environment_check|environment_check_refusal\.json|orphan_cleanup'
(no output)
```

The four logs are force-added despite `.gitignore:3 *.log`; `git cat-file -e fd42e42c:...` confirms
they are in the commit, not just the working tree.

### Log content and consistency

- `driver_env_pass.status.log`: `2026-11-29T03:14:48Z environment_check_start …` /
  `2026-11-29T03:14:52Z environment_check_pass` / `2026-11-29T03:14:52Z environment_only_run
  stop=before-lease`. Matches `environment_check_pass.json` (`utc: 2026-11-29T03:14:48Z`, all five
  checks true) and the driver's env-only path (exit 0 before any lease).
- `driver_env_recheck.status.log`: start `03:20:21Z`, pass `03:20:23Z`, stop before lease. Matches
  `environment_check_recheck.json` (`utc: 03:20:21Z`) and the corrected document timestamp.
- `driver_env_refusal_python.status.log`: start `03:15:00Z`, `STOP environment_pin rc=89`.
- `driver_env_refusal_shim.status.log`: start `03:15:00Z`, `STOP environment_pin rc=89`.
  Both refusals stop before the lease; the corresponding JSONs are `ok: false` with
  `python_path`/`interpreter_*` false and `shim_tree_sha256` false respectively.

### Data and hygiene unchanged

Re-run at `fd42e42c`:

```
manifest 3278871ba30666eea4b5bb2de068f19df4f1bc1c86b349dcd6be29e7335cc051
matrix   17a3fabe688fe932fd426e385afd2f24042be39ab5e01320a565508e0db9a9dc (49 rows, 49 unique)
ledger   d9cb573baef194a92af97419f26d273c14c70d2783c8268cd0be995d5e57321f
exemplar e6831bbdc249ec62ae3c11e7642664e3c71359ca35f860f079dca9c4e916e103
record issues: [] ; exemplar == A0 record: True
reserved production id: absent ; AppleDouble/pycache/pyc: none
```

The four tracked logs add four files and the four stale captures remove four, so the record remains
83 files; the root seal grows from 81 to 82 entries because `./captures/SHA256SUMS` is now bound.

### New capture consistency

- `packages.txt` now has `utc`, `host=ucrtasl`, and a `cmd:` header with
  `PYTHONPATH=…/pydeps_audit_ada …/venv/bin/python`, then `langchain-openai 1.7.3`, numpy 2.4.4,
  pandas 3.0.3, scikit-learn 1.8.0, scipy 1.17.1. This agrees with §1 of the document (four audit
  pins plus the separately listed proposer client).
- `pytest_endpoint_guard.txt` and `pytest_focused_d3.txt` now record `utc`, `host=ucrtasl`,
  `repo=…/d3a_prod_ada_20261129/repo`, `head=3eae683e8f27132ad965dc2c21ef04dd729a4392`, and the
  exact pytest command; the counts remain `23 passed in 0.60s` and `97 passed in 3.75s`. The
  commands name exactly the five test files the document lists.
- `active_jobs_recheck.txt` no longer self-matches. It is, however, header-only: it shows
  `run-dir pattern search:` and `campaign_chunk python processes (comm filter, self-match avoided):`
  with no `find`/`pgrep` command line and no output. See M4 below.

### Document changes

The only prose changes are the M5 replacement, the corrected recheck timestamp, the seal-binding
sentence, and the pytest-table parentheticals. The seal-binding sentence ("The root `SHA256SUMS`
binds `captures/SHA256SUMS` …") is true at this tip (line 21). The manifest-pin sentence ("changing
the driver's manifest path would not change the bytes those records bind, and the chunk checks the
manifest digest again") is also true: `campaign_chunk.main` re-checks the manifest against the
launch record's `manifest.sha256`. I found no new unsupported claim. The driver header comment
still overstates the bypass property (M5 residual).

## Scope confirmation — PASS

The record is engineering-only and has not started a chunk or campaign. Confirmed independently:

- `grep -rn -a "d3a-prod-20261128-a" docs/r1/reports/d3a_production_ada_20261129/` returns nothing
  (exit 1). No literal reserved production id is anywhere in the record.
- Every one of the 49 launch records has `"production_run_id": null` and the binding string
  `unset; filled only at the P9 binding (R1-D3A-RUNID-HOLD)`; the matrix has
  `"production_run_id": null` at top level; the ledger has `"production_run_id": null`,
  `"state": "engineering_unused"`, `"used_by": []`.
- Every record carries `schema: r1_d3_launch/v1`, `status: prepared-engineering-only`, the
  engineering run id `d3a-eng-rev7-ada-20261129-a`, stage `a`, seeds `6201–6218`, repetition 0,
  `W: 20`, `llm_cap: 80`, and `observed: {"path": "observed.json", "probe": true}`.
- No `observed.json`, `STOP.json`, run log or campaign directory is present in the record
  (`find` for those names returns nothing).
- The task card (`origin/coord/coordinator:tasks/compute/20261129-06-d3a-ada-setup-p7.md`) item 3
  asks for exactly these records under an engineering run id, never the production id; the PLAN
  `R1-D3A-ADA` row asks for the Ada route and environment evidence before the revision-7 draft is
  signed. The record matches that scope.

## What I independently recomputed

### 1. Manifest, 49 records, matrix, exemplar — PASS

```
$ shasum -a 256 manifest.json
3278871ba30666eea4b5bb2de068f19df4f1bc1c86b349dcd6be29e7335cc051  manifest.json

$ shasum -a 256 chunk_matrix.json run_id_ledger.json launch_A0_digits_mlp_r0.json
17a3fabe688fe932fd426e385afd2f24042be39ab5e01320a565508e0db9a9dc  chunk_matrix.json
d9cb573baef194a92af97419f26d273c14c70d2783c8268cd0be995d5e57321f  run_id_ledger.json
e6831bbdc249ec62ae3c11e7642664e3c71359ca35f860f079dca9c4e916e103  launch_A0_digits_mlp_r0.json
```

Independent audit over `launch_records/*.json`:

```
files 49; unique (node, arm) rows 49; all seven nodes x all seven arms present
launch_record_sha256 mismatches vs chunk_matrix.json: []
manifest_sha256 mismatches: []
seeds == [6201..6218] on every record and row
repetition == 0 on every record and row
production_run_id null on every record; binding string exact
exemplar == launch_records/A0__digits_mlp__r0.json: True
```

`chunk_matrix.json` has 49 rows, one seed list, one engineering run id, one manifest digest, one
`launch_record` path and digest per row, and the `A0/digits_mlp` row's `launch_record_sha256` equals
the exemplar digest above. The matrix's own digest is `17a3fabe…`, the ledger's `d9cb573b…`, and the
exemplar's `e6831bbd…`; all three match the document.

One precision point, not a defect: the matrix **rows** do not carry a `production_run_id` key; only
the matrix top level does. `check_records.py` uses `row.get("production_run_id") is None`, so an
absent key passes. The document's phrase "the `production_run_id` field is `null` in … the matrix"
is true of the matrix object, but not of every row.

### 2. Pinned files against main `3eae683e` — PASS

Hashed from the commit, not the working tree:

```
$ for f in docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md \
           docs/r1/reports/d3_g2_20261127/d3_constants.json \
           results/r1/noise/D28_REPAIR_20261027/summary.json \
           r1/c3/splits/c3_p3_split_v1.json \
           docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_REV6_LAUNCHERS_20261126.md \
           docs/r1/PLAN.md; do git show 3eae683e:"$f" | shasum -a 256; done
a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227
4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93
3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310
b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569
0d696535d94395c85592c7ac9483790483966bbe0bf48961d132c50aa49b922d
1ee1f92e2e0fa2f1a9c1bcfb8a5c1ec444dd06e75e8bd3e50defeb4a21a26f01
```

All six match the manifest and the document.

### 3. Route values against the Ada environment record — PASS

The route in `manifest.json` is byte-for-byte consistent with the P7 result manifest at
`origin/compute-d3a-ada-20261129:docs/r1/reports/d3a_ada_20261129/p7/result/manifest.json` for all
of `route.environment`, `route.host`, `route.gpu_uuid`, `route.gpu_lease_path`,
`route.cpu_affinity`, `route.cpu_lease_path`, `route.driver`, and `route.server_argv`. Cross-checked
against `ENVIRONMENT.md` and `captures/pins.txt`:

| Field | Value (record = environment record) |
|---|---|
| Host | `ucrtasl` |
| Model | `NVIDIA RTX 6000 Ada Generation`, driver `545.23.08` |
| Card | 7, `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, `gpu7.lock` |
| CPUs | `64-79`, `/data1/zli538/r1_locks/cpus-64-79.lock` |
| Interpreter | `/data1/zli538/paperb_d3a_20261129/venv/bin/python` → `…/cpython-3.11.12…/python3.11`, sha256 `89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a` |
| Audit shim | `…/pydeps_audit_ada`, tree sha256 `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804` |
| Packages | numpy 2.4.4, pandas 3.0.3, scikit-learn 1.8.0, scipy 1.17.1 |
| Harness | `9bb416805175149eb87b71f28d77530572aa4bce` |
| Model binary | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| `llama-server` | installation `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`, upstream `646caa007c99a5c9e644dac1c1a6a75f84ed78c5ca08da39a2fb690073d61e5b`, build `0.7.0-dev (build 11669, commit 620d2225c)` |
| Server argv hash | recomputed `723133a3d88401c3f7eabe1d7a477be3c2712c0525729cd2e1620e9285cef49e` from `json.dumps(server_argv, sort_keys=True, separators=(",", ":"))`; matches |

All 49 records' `hardware.environment_freeze` carry the same interpreter, shim, harness, model,
`llama-server`, and server-argv hashes; no mismatch in 49/49. The environment record reports the P7
worker gate PASS at 16.6667 % ≤ 18.53 %, consistent with the document's "16.67 % against 18.53 %".

### 4. Renderer determinism — PASS

Copied the record to a throwaway directory, rendered twice, and compared byte-for-byte:

```
$ python3 render_records.py --repo-commit 3eae683e8f27132ad965dc2c21ef04dd729a4392
manifest_sha256=3278871ba30666eea4b5bb2de068f19df4f1bc1c86b349dcd6be29e7335cc051
records=49 exemplar=e6831bbdc249ec62ae3c11e7642664e3c71359ca35f860f079dca9c4e916e103

before == after: all 49 launch_records/*.json + chunk_matrix.json + exemplar byte-identical
diff -r <committed>/launch_records <rendered>/launch_records: no differences
cmp chunk_matrix.json: identical; cmp launch_A0_digits_mlp_r0.json: identical
```

No heavy dependency was needed. This reproduces `captures/render_records.txt` (which records
`IDENTICAL` before/after).

### 5. Record hygiene — PASS at both tips

```
$ git ls-tree -r --name-only fd42e42c -- docs/r1/reports/d3a_production_ada_20261129 \
  | grep -E '(^|/)\._|__pycache__|\.pyc$'
(none)
$ grep -rn -a "d3a-prod-20261128-a" .
(no output; exit 1)
```

The committed record has no AppleDouble `._*`, no `__pycache__`, no `.pyc`, and no reserved
production id. (I created a transient `__pycache__` while running `py_compile`; it was removed and
is not part of the review branch.)

### 6. `check_records.py` / `validate_deployment_launch` — NOT RE-EXECUTED locally

I could not run the checker on this reviewer machine. `r1.c3.d3.adapter` imports
`r1.c3.arms_constants → gate_input_builder → arms → labels → scipy.stats`; the review Python has no
`scipy`:

```
$ python3 docs/r1/reports/d3a_production_ada_20261129/check_records.py --repo-root .
ModuleNotFoundError: No module named 'scipy'
```

`validate_deployment_launch` is blocked at the same import (`campaign_chunk` is imported inside
`validate_launch`), so I could not execute it on all 49 records. The committed Ada capture
`captures/check_records.txt` reports the full PASS:

```
PASS: manifest 3278871b…; engineering run id d3a-eng-rev7-ada-20261129-a;
49 records; production run id unset; exemplar e6831bbd…
rc=0
```

I statically checked the required-field sets instead: `_REQUIRED` (schema, stage, arm, node,
repetition, instance_seeds, W, llm_cap, launcher, host, campaign_model_source, manifest, observed)
is present in every record; `REQUIRED_LAUNCH` in `ChunkSpec.from_launch` is present; the retry
ledger has exactly `{schema, run_id, chunk, attempts}` with `chunk` = `{stage, node, arm,
repetition, instance_seeds, manifest_sha256, gpu_model}`, one `{"attempt_id": "a01", "state":
"current"}` attempt, a run id matching `[A-Za-z0-9][A-Za-z0-9_.-]*`, 18 distinct seeds in
6201–6218, and `W=20`, `llm_cap=80`. The records satisfy those checks.

## First-pass defects at `b8a8eca4` (history; B1–B3 fixed at `fd42e42c`)

The headings below record the first pass. At `fd42e42c`, B1–B3 are fixed and M1–M3 are fixed; M4
and M5 are partially fixed (see the recheck and remaining-minors sections).

### B1 — BLOCKER: both `SHA256SUMS` seals fail; four cited driver status logs are absent

`SHA256SUMS` lists four files that are not in the commit, and `captures/SHA256SUMS` lists the same
four. The failure is exactly the `sha256sum -c` an auditor runs:

```
$ cd docs/r1/reports/d3a_production_ada_20261129 && sha256sum -c SHA256SUMS
./captures/driver_env_pass.status.log: No such file or directory
./captures/driver_env_recheck.status.log: No such file or directory
./captures/driver_env_refusal_python.status.log: No such file or directory
./captures/driver_env_refusal_shim.status.log: No such file or directory
77 lines OK; 4 failed; exit 1

$ cd captures && sha256sum -c SHA256SUMS
(the same four missing files)
18 lines OK; 4 failed; exit 1
```

```
$ git cat-file -e b8a8eca4:docs/r1/reports/d3a_production_ada_20261129/captures/driver_env_pass.status.log
fatal: path ... does not exist in 'b8a8eca4'
(repeated for the other three: all ABSENT)
```

The document cites all four as the evidence for its exit-code claims (§3, lines 110–112):
`driver_env_pass.status.log` for "PASS, exit 0", `driver_env_refusal_shim.status.log` and
`driver_env_refusal_python.status.log` for "exit 89", and `driver_env_recheck.status.log` for the
fresh re-check. Without them, the record has JSON records with `ok: true/false` but no committed
evidence of the exit codes (the "exit 89 before any lease" claim). The cause is visible in
`.gitignore:3` (`*.log`): the logs were never force-added. This is the same B1 defect that blocked
the revision-6 record and was fixed there by force-adding the status logs; it has regressed here.

**Must change:** either force-add the four logs (`git add -f`) so both seals verify, or remove them
from both seals and from the §3 table and commit a text record of the exit codes (e.g. a
non-`.log` capture of `rc=0` / `rc=89`). Regenerate both `SHA256SUMS` from the actual file set
afterward.

### B2 — MAJOR: four stale, non-Ada captures from the revision-6 TASL record are in the Ada record

Four committed captures are byte-identical to the revision-6 record
(`origin/compute-d3a-prod-rev6-20261129:docs/r1/reports/d3a_production_rev6_20261129/captures/`):

| File | Ada-record sha256 | rev6 sha256 | Content |
|---|---|---|---|
| `driver_env_pass.environment_check.json` | `a75fc56a…` | `a75fc56a…` | `/home/dowling/…`, Python 3.11.17, shim `1737028c…`, manifest `8ddc723d…`, utc `2026-11-28T23:39:38Z` |
| `driver_env_refusal.environment_check.json` | `24392157…` | `24392157…` | same non-Ada environment, refusal |
| `environment_check_refusal.json` | `3e306a96…` | `3e306a96…` | same non-Ada environment, shim refusal |
| `orphan_cleanup.txt` | `ceca7155…` | `ceca7155…` | TASL orphan test servers on CPUs 16–31, `2026-11-28T23:53:00Z` |

These are not the Ada route (`/data1/zli538/…`, interpreter `89b2f516…`, shim `b69a44d0…`, manifest
`3278871b…`). The `driver_env_pass.environment_check.json` name is particularly misleading: the
document's PASS row cites `captures/driver_env_pass.status.log`, and an auditor looking for a
`driver_env_pass.*` file will find this rev6 TASL PASS instead. None of the four is cited in the
document, and none is in either seal, which is how they slipped in.

**Must change:** delete the four files from the Ada record, or move them under an explicitly
labelled `rev6_reference/` with a note that they are TASL-2 revision-6 evidence. Do not leave a
`driver_env_pass.*` PASS from a different host in this record. Re-seal afterward.

### B3 — MAJOR: the root seal does not bind `captures/SHA256SUMS`, and four present captures are unsealed

`grep 'SHA256SUMS' SHA256SUMS` returns nothing: the root seal does not include
`./captures/SHA256SUMS`. The inner seal is therefore not bound by the outer seal and can change
without the root seal detecting it. The root also omits four present captures
(`driver_env_pass.environment_check.json`, `driver_env_refusal.environment_check.json`,
`environment_check_refusal.json`, `orphan_cleanup.txt`), and the inner seal omits the same four.
(These omissions are separate from the four phantom log entries in B1.) The accepted revision-6
record bound `./captures/SHA256SUMS` at root; this record regresses that property.

**Must change:** add `./captures/SHA256SUMS` to the root `SHA256SUMS`, and either include every
present capture in the inner seal or remove the unsealed files (see B2). Regenerate the root seal
after the inner seal is final.

### M1 — MINOR: `captures/packages.txt` is an unexplained failing probe

The committed capture is:

```
python=/data1/zli538/paperb_d3a_20261129/venv/bin/python
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'numpy'
```

The four-package PASS is supported by `captures/environment_check_pass.json` (packages imported via
the shim), not by this file. As committed, `packages.txt` looks like a failed packages check with no
explanation, and it is not in either seal. Annotate it as the "venv without `PYTHONPATH=shim`"
negative probe, or replace it with the shimmed command and expected versions.

### M2 — MINOR: re-check timestamp in the document is 2 s off

`D3A_ENGINEERING_ADA_20261129.md:114` says the PASS re-check was at `2026-11-29T03:20:23Z`;
`captures/environment_check_recheck.json` has `"utc": "2026-11-29T03:20:21Z"`. Correct the prose
(or the capture header if the capture is wrong).

### M3 — MINOR: the pytest captures do not record provenance

`captures/pytest_endpoint_guard.txt` and `captures/pytest_focused_d3.txt` are bare pytest outputs
(`23 passed`, `97 passed`); they do not record the command, host, checkout SHA, test paths or venv.
The counts are supported, but the document's claim that these were run "on Ada" on the "clean
`3eae683e` checkout with the Ada route venv" is not directly evidenced by these two files. Other
captures (`host_facts.txt`, `sparse_checkout.txt`, `check_records.txt`) establish Ada/`3eae683e`
generally, so this is a provenance gap, not a count discrepancy. Add a command/host header to each
pytest capture.

### M4 — MINOR: `active_jobs_recheck.txt` does not prove the `remote_dir` absence

The capture's `find /data1/zli538 -maxdepth 3 -name "*d3a-eng-rev7-ada*"` can only prove that no path
containing the engineering run id exists. The records' `remote_dir` is
`/data1/zli538/paperb_d3a_20261129/runs/<ARM>__<node>__r0`, which does not contain the run id, so the
capture cannot support the document's "no such run directory exists yet". The `pgrep` also matches
the checking shell's own command line (the `bash -c … d3a-eng-rev7-ada …` line in the capture), so
"no D.3a process" is weaker than it looks. Add a `find /data1/zli538/paperb_d3a_20261129/runs
-maxdepth 1 -type d` check (and exclude the checking shell from `pgrep`).

### M5 — MINOR: "no assertion can be relaxed by editing only the driver" is overstated

The driver exposes `D3A_ENV_PIN`, `MANIFEST` (`$R/manifest.json`), `D3A_PYTHON`, `D3A_AUDIT_SHIM`
and `D3A_*` lease overrides. Setting `D3A_ENV_PIN=/bin/true` or pointing `MANIFEST` at a different
manifest whose `route.environment` matches the host would be a driver-only change, and the driver
does not check the manifest digest against the launch record before taking the lease; the manifest
pin is checked later inside `campaign_chunk`, after the lease and server are up. The intended
operator will not do this, and the chunk eventually refuses a manifest that does not match the
launch record, but the §3 sentence and the driver comment should be narrowed (or the driver should
verify the manifest digest against `CHUNK_LAUNCH` before the lease). This is a claim/design nit, not
a fail-open in the normal path.

### M6 — INFO: `environment_pin.py` does not compare `python_version`

The manifest's `route.environment.python_version` is copied into the record's `expected` block but
never checked against the actual interpreter. The binary path and sha256 pin the interpreter
effectively, so this is not a fail-open; it is a completeness point if the schema is meant to have a
version check. The five recorded checks (`python_path`, `interpreter_path`, `interpreter_sha256`,
`shim_tree_sha256`, `packages`) are all implemented and fail closed.

## Item 8 — driver and environment-pin code review

- `environment_pin.py` fails closed on every pin path I could exercise. I ran the refusal path
  locally with a non-Ada interpreter/shim:

  ```
  $ python3 environment_pin.py --manifest manifest.json --python /usr/bin/python3 \
      --shim /tmp/nonexistent_shim --out "$TMP/out.json"
  STOP: cannot read a signed environment pin: ...
  rc=89
  $ ls "$TMP/out.json"   # record kept, ok:false
  ```

  The code sets `STOP_RC = 89`, wraps unreadable pins in the `except` and returns 89, and writes the
  JSON before returning. A package mismatch sets `checks["packages"] = False` and returns 89. No
  lease, server or network call exists in the script.
- `production_driver.sh` calls `verify_environment` (line 125) before the cache check (line 133),
  before `exec 8/9` canonical leases (lines 139–142), before the probe (line 158) and before the
  server (line 171). `verify_environment` maps any non-zero pin result to `exit 89` (lines 93–96).
  That ordering satisfies "before any lease or server".
- The Ada defaults are correct: card 7 `gpu7.lock`, CPUs `64-79` and `cpus-64-79.lock`, the route
  venv and shim, 20 GiB `MemoryMax=20G`, port 8095, and the route `server_argv` from the manifest.
- The manifest-affinity equality check (lines 118–123) reads `route.cpu_affinity` and refuses with
  exit 80 if it differs from `D3A_CPU_AFFINITY` (default `64-79`). No bug found in that check.
- `bash -n` passes on both shell scripts and `py_compile` passes on the three Python assets, matching
  `captures/shell_syntax.txt`.
- No fail-open logic in the driver's lease/server path was found. The only substantive issue is the
  M5 claim overstatement (the driver's `D3A_ENV_PIN`/`MANIFEST` variables are editable), not the
  normal-path pin ordering.

## Document claims against the captures

| Claim | Capture | Supported? |
|---|---|---|
| Ada environment PASS (`ok: true`) | `environment_check_pass.json`, `environment_check_recheck.json` | Yes (both JSON `ok: true`, Ada pins) |
| Shim refusal, `shim_tree_sha256: false` | `environment_check_refusal_shim.json` | Yes |
| Python refusal, path and sha false | `environment_check_refusal_python.json` | Yes |
| Driver PASS, `exit 0` | `driver_env_pass.status.log` (tracked) | **Yes at `fd42e42c`** (log shows pass and env-only stop before lease) |
| Driver refusal, `exit 89` before lease | `driver_env_refusal_*.status.log` (tracked) | **Yes at `fd42e42c`** (both logs show `rc=89`) |
| Fresh re-check at `03:20:21Z` | `environment_check_recheck.json` | Yes at `fd42e42c` (JSON `utc: 03:20:21Z`, log start `03:20:21Z`) |
| 23 endpoint-guard tests | `pytest_endpoint_guard.txt` | Count yes; provenance now recorded at `fd42e42c` |
| 97 focused D.3 tests | `pytest_focused_d3.txt` | Count yes; provenance now recorded at `fd42e42c` |
| Parent/child CPUs 64–79, 20 GiB cgroup | `scope_affinity_check.txt` | Yes (`parent_memory_max=21474836480`, both `64-79`) |
| `check_records.py` PASS, 49 records | `check_records.txt` | Yes (captured PASS; not re-executed here) |
| No D.3a engineering path/process | `active_jobs_recheck.txt` | Self-match gone at `fd42e42c`; capture is header-only (M4 residual) |
| No `observed.json`, no chunk/campaign | record file inventory | Yes |
| Endpoint guard code unchanged `a1ef4184…` | `git show 3eae683e:r1/c3/d3/endpoint_guard.py` | Yes |
| Pinned files `a3026628…` etc. | `git show 3eae683e:…` | Yes, all six |
| `packages.txt` four packages | `packages.txt` | **Yes at `fd42e42c`** — passing shimmed query with header |

## What must change (first-pass list; status at `fd42e42c`)

1. **B1 — done at `fd42e42c`.** The four logs are force-added and both seals verify (82 root / 22
   capture lines, exit 0).
2. **B2 — done at `fd42e42c`.** The four stale revision-6 TASL captures are absent from the commit
   tree.
3. **B3 — done at `fd42e42c`.** The root seal binds `./captures/SHA256SUMS` (line 21); every
   present capture is in the inner seal.
4. **Minors — M1–M3 fixed; M4/M5 partial.** `packages.txt`, the recheck timestamp, and the pytest
   provenance are fixed. M4 (header-only run-dir capture) and M5 (driver header comment) remain,
   plus the optional `packages.txt` `<versions>` nit; see below.

The computational deliverable itself does not need rebuilding: the manifest, 49 records, matrix,
ledger, exemplar, pinned files and renderer are correct and unchanged at `fd42e42c`.

## Remaining minors at `fd42e42c` (non-blocking)

**M4 residual — `active_jobs_recheck.txt` is header-only.** The capture no longer self-matches and
its headings name the route run-dir and `campaign_chunk` process checks, but it does not show the
`find`/`pgrep` command, the searched path, or an explicit empty result. The document's "no such run
directory exists yet" therefore still rests on an unshown command. Add the exact commands and their
(empty) output, or record them in the document.

**M5 residual — the driver header comment still has the overstatement.**
`production_driver.sh:12` still says "No assertion can be bypassed by editing the driver alone: the
expected values come from the manifest, whose sha256 every launch record pins." The document
sentence was correctly replaced, but `D3A_ENV_PIN` and `MANIFEST` remain driver variables and the
manifest digest is checked inside `campaign_chunk`, after the lease. Change the comment to the
document's manifest-pin wording, or move the manifest-pin check before the lease.

**N1 (optional) — `packages.txt` command elides the code.** The header says `-c <versions>` rather
than the exact one-liner; recording the exact `-c` text would make the capture reproducible. This
is cosmetic; the listed versions and the shimmed command are consistent with the PASS JSON.

## What I could not verify

- I had no Ada host access, so I did not re-measure the live route, environment, affinity or
  process table; those are verified against the committed `ENVIRONMENT.md`, the P7 result manifest,
  and the captures, not a live host.
- I did not execute `check_records.py` or `validate_deployment_launch` (missing `scipy` in the review
  Python; `validate_launch` imports `campaign_chunk` → `scipy`). The captured Ada PASS is the
  evidence; my schema check is static.
- I did not re-run the 23 endpoint-guard or 97 focused tests (no route venv/pytest here); I read the
  captures and counted the static test functions.
- I did not execute `production_driver.sh` or `environment_pin.py` against the Ada environment; I
  reviewed the code and exercised the local refusal path (rc 89, record kept).
- I did not re-run the P7 worker-gate smoke; I cross-checked its manifest and the 16.6667 % result
  from the environment record.

## Disposition

**ACCEPTED WITH MINORS.** At `fd42e42c` the material defects are gone: both seals verify
(82 root / 22 capture lines, exit 0), the four cited status logs are tracked and show rc 0 / rc 89
before the lease, the four stale rev6 captures are removed, and the root seal binds
`captures/SHA256SUMS`. The manifest, 49 records, matrix, ledger, exemplar, pinned files, route
values and renderer are unchanged and correct. M4 (header-only run-dir capture) and M5 (driver
header comment) are non-blocking residuals; M6 is informational. No record rebuild is required for
the minors.
