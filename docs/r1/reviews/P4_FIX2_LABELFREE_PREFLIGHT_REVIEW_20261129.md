# Independent tier-E review — P.4 phase-1 label-free second-guard preflight (`compute/20261129-15`)

- Reviewed base: `main` `421559da246170f3dcc53a815f5151b58821d6fb`.
- Deliverable: `origin/compute/20261129-15-p4-fix2-preflight` @
  `7d30f0f6757edc4c0ec1b1a488e367f807849022` (record at
  `docs/r1/reports/p4_fix2_labelfree_20261129/`).
- Review branch: `compute/20261129-15-p4-fix2-review` (this document is its only change).
- Reviewer: fresh, independent, read-only over the deliverable; read-only `ssh ada_server`
  metadata/hash inspection. No label content was opened, no job or GPU was started, and the
  deliverable branch was not modified.

**Verdict: NOT ACCEPTED.** One blocking defect: the `changed_freeze_record` case is not
isolated, so it does not demonstrate a refusal of the changed signed freeze record. The case's
publisher commit inherits the deleted PLAN line from the preceding `deleted_plan_line` commit, and
the capture shows the guard refusing on the PLAN line, not on the freeze. The record's table and
prose claim a fourth distinct refusal that the run did not exercise. The other seven cases, the
label-free driver, the fixed-code hashes, the signed-spec/table/label bindings, the capture seals,
the stale-clone property and the docs-only branch all check out. This is an evidence/driver defect,
not a demonstrated defect in the fixed guard: `dataset.py` does contain a freeze comparison, but
this run did not reach it. A one-line driver fix plus a fresh attempt/capture is required; the
existing `-f` record cannot be edited into a PASS for this property.

| # | Check | Result |
|---|---|---|
| 1 | Driver is genuinely label-free; no `p4_lib.inputs` / data-build / sft-dev / training path | **PASS** |
| 2 | Eight authority cases internally consistent; stale-clone property | **FAIL (blocking)** — `changed_freeze_record` is a duplicate PLAN refusal |
| 3 | Guard code hashes equal the files at base `421559da` | **PASS** |
| 4 | Capture hashes and signed-spec / host-config / table / label / receipt / freeze / source-block bindings | **PASS** |
| 5 | Attempt history matches the driver commits; PASS is `-f` 13:40:04Z–13:44:04Z | **PASS with minors** (`-a`, `-b` rows) |
| 6 | Deliverable branch is docs-only relative to `421559da` | **PASS** |
| 7 | Read-only Ada inspection of the fixed checkout, clone, publisher and job dir | **PASS** |
| 8 | No label read, no SFT/training, no table load | **PASS** |

## 1. The driver is label-free

I read `preflight.py` end to end (432 lines at the tip, sha256
`5ee37e2ce89af191f5f07cbb1717a5a295d5e92110db32fc6093c139cb1b1ae5`) and enumerated its calls
with an AST walk. The `p4_lib` entry points are:

```
_job_host, check_venv_gpu, clone_full, configs, env3_freeze, gpu_identity,
host_class_of, host_identity, lease_binding, load_spec, offline_env, stage,
stage_harness, table_inputs, validate_spec, verify_ada_venv
```

There is no call to `p4_lib.inputs` (`inputs` appears only in the comment at
`preflight.py:236` that says it is deliberately not called), no `data_build`, no `sft-dev`, no
`test_path`, and no training/evaluation entry point. `table_inputs` is the table half of staging:
it moves `proposals.jsonl`, `configs.json`, `build.json` and hashes them against the SFT-config
pins. `configs()` runs `trackp.py --check-config` (placeholder scan only); `stage()` downloads
registry weights and pool tokenizers. None opens a label file.

The only label-file operations are `sha(job / "label_block.traindev.jsonl")`
(`preflight.py:246`) and its comparison with `spec["labels"]["partition_sha256"]`
(`:248-249`); the file is then moved (`:262`), never opened for text/JSON parsing. The
`RECEIPT.json` is JSON-parsed for metadata (`:259`), not label content. The real route passes the
label path in argv (`:288-296`), but `SD.load_table` is replaced in-process with the sentinel
before the call (`:298-302`), and `trackp.cmd_sft_data` looks the function up on the module at call
time (`r1/scripts/trackp.py:340`), so the guard is reached and the table/label step is not.
The Ada job directory also contains no `out/` or `data/` directory, only `paper`, `table`,
`release`, `models`, `hf`, `autoresearch_harness`, `publisher.git`/`publisher_work` and the record
seal. The record flags `label_read: false`, `sft_step: false`, `gpu_training: false`,
`table_loaded: false`, `source_block_content_read: false` are consistent with that.

The fixed-code provenance is also sound. `from r1.scripts import trackp` and
`from r1.c3 import dataset as fixed_dataset` are imported at `preflight.py:157-158`, before any
`env3_freeze`/`_phase1(clone)` call (`:226`); `r1.c3.dataset` is already in `sys.modules`, so the
later `from r1.c3 import dataset as D` inside `trackp.cmd_sft_data` resolves to the fixed module.
The Ada fixed checkout was clean at `421559da` and its three guard-file hashes match the record
(below).

## 2. The eight cases: the fourth refusal is not the freeze refusal (blocking)

The record table (`P4_FIX2_LABELFREE_PREFLIGHT_20261129.md:23-32`) and
`captures/preflight_record.json` agree on the case names, publisher mains and the 4 PASS / 4
REFUSED split:

| Case | Publisher main | Outcome | Captured stderr (`preflight_record.json`) |
|---|---|---|---|
| `published_main_at_call` | `3c77d2d2…` | PASS to boundary | `LABEL_BOUNDARY` (line 37) |
| `published_main_at_call_real_route` | `3c77d2d2…` | PASS | `LABEL_BOUNDARY` |
| `main_moved_additions_only` | `bb1981d8…` | PASS | `LABEL_BOUNDARY` |
| `main_moved_additions_only_real_route` | `bb1981d8…` | PASS | `LABEL_BOUNDARY` |
| `changed_classification` | `45005a8b…` | REFUSED | `published origin/main differs from evidence authority: results/r1/evidence/C3_sweep_classification_20261028.json` (line 185) |
| `deleted_plan_line` | `36635cf5…` | REFUSED | `published origin/main removed or changed a pinned P.4 PLAN line: docs/r1/PLAN.md` (line 222) |
| `changed_freeze_record` | `089b45eb…` | REFUSED | **`published origin/main removed or changed a pinned P.4 PLAN line: docs/r1/PLAN.md`** (line 259) |
| `unreachable_origin` | fetch fails | REFUSED | `P.4 could not fetch published origin/main` |

The other three refusals are correctly isolated:

- `changed_classification` (`m3`) is a child of `m2`; the only file it changes relative to `m2`
  is `results/r1/evidence/C3_sweep_classification_20261028.json`. The additions-only PLAN growth
  from `m2` is accepted first, then the classification comparison refuses.
- `deleted_plan_line` (`m4`) is a child of `m2`; the only file it changes relative to `m2` is
  `docs/r1/PLAN.md`. The PLAN-line containment check refuses.
- `unreachable_origin` is an independent fetch failure.

`changed_freeze_record` is not isolated. `m4` is built with
`publisher_commit(..., delete_plan_line, from_commit=m2)` (`preflight.py:375-376`), which rewinds
the fixture to `m2`. The next call, `m5`, has no `from_commit` (`preflight.py:379-381`), so it is
committed on top of the current publisher HEAD, which is `m4`:

```
$ ssh ada_server 'git -C .../publisher.git rev-list --parents -n 1 089b45eb...'
089b45ebb64ac765a852f3713be444ae476df2ef 36635cf592a8fe4379015577229666336bfbf678
$ ssh ada_server 'git -C .../publisher.git diff --name-status bb1981d8... 089b45eb...'
M  docs/r1/PLAN.md
M  docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md
```

`m5`'s own diff against its parent shows only the freeze file, but it inherits `m4`'s PLAN
deletion. The guard's authority list is ordered `PLAN.md`, the authorization note, the sweep index,
the classification sidecar, then the freeze (`r1/c3/dataset.py:333-343`), and the PLAN containment
check raises before the freeze comparison (`:266-272`). That is exactly the captured stderr at
`preflight_record.json:259`: the `changed_freeze_record` case was refused by the deleted PLAN line,
not by the changed freeze. It is a duplicate of `deleted_plan_line`, not a fourth distinct
authority refusal.

The driver's own acceptance test cannot catch this. `expected_refused` is compared only by
`passed_to_label_boundary` (`preflight.py:393-404`); it does not assert the refusal message or the
authority file. The case was "REFUSED" and the driver therefore passed, even though the reason was
the wrong authority. The record's prose "every changed authority file was refused at the guard"
(`P4_FIX2_LABELFREE_PREFLIGHT_20261129.md:34-37`) and the table's line 31 overstate what the run
demonstrates.

This is blocking for R1-P4-GUARD-FIX-2 (3): the row requires changed authority to be refused on the
production path, and the changed-freeze property is one of the four distinct refusals the record
claims. The fixed guard's freeze comparison is present and would refuse an isolated freeze change,
but this preflight never reached it. The fix is small — pass `from_commit=m2` to the `m5` call (or
reset the fixture to `m2` before it), add an assertion on the expected stderr prefix per case, and
rerun on Ada as a new attempt (`-g`), then commit the new record/captures. The existing `-f`
captures must not be presented as if they demonstrated the freeze refusal.

The stale-clone part of the run is nevertheless real. Every case's `clone_tracking_main` is
`3c77d2d2e9f33f4c1a9272af40e69fcc8cb313e1` (`preflight_record.json:2-300`), while the publisher
main varies from `3c77d2d2` to `bb1981d8` to `45005a8b`/`36635cf5`/`089b45eb`; the Ada clone's
`refs/remotes/origin/main` is still `3c77d2d2`, and the real remote main is also `3c77d2d2` at
review time. The additions-only move `m2` is a strict addition to `m1` and both real and synthetic
routes reached the label boundary. That part of the R1-P4-GUARD-FIX-2 property is demonstrated.

## 3. Guard-code hashes

Computed from base `421559da` with `git show 421559da:<path> | sha256sum`; all three equal the
record's `guard_code` block and the Ada fixed checkout:

| File | sha256 at `421559da` | Record / Ada |
|---|---|---|
| `r1/c3/dataset.py` | `733f9cc93d6d3428a88ec0f77e013bc51e1a9b81313d92e682e0b52177bb4969` | same |
| `r1/scripts/trackp.py` | `a906ae45541c878c2962a264e3de988095fb2c1a5e5e17e702d5b1126ddb4d67` | same |
| `r1/scripts/htcondor/trackp_p4/p4_lib.py` | `a72edf30ad0716beab42a9f24a93593a43c3c272fce5802712faf1722719ab46` | same |

On Ada the fixed checkout is clean at
`421559da246170f3dcc53a815f5151b58821d6fb` and the same three `sha256sum` values are returned, so
the code under test is the fixed code, not the clone's older `dataset.py`.

## 4. Captures and signed-spec bindings

`shasum -a 256 -c captures/SHA256SUMS` in the committed captures passes for all five files:

| File | Recorded / `SHA256SUMS` | Actual |
|---|---|---|
| `preflight_record.json` | `2415e44ea3edf03345f69093ad6ef4f4b2518a9f260bc0c0b5340cd6b0a8dc28` | same |
| `job_SHA256SUMS.txt` | `376df9f3144cbeec1f5df437a9e7a874a3c7dd1d3664607e473bab34fdf2eef7` | same |
| `preflight.log` | `dc1e11688cb017ed5d16a985783e6c84194025a0678eca305479ffe63c4307cd` | same |
| `host.txt` | `bba85762423d8f9362dbd34a72b63448c53b4fc96f94e28d65bb6acf0007d017` | same |
| `receipt_metadata.txt` | `757311051d91fce88363a60fb37b93944b477a20c6cd39e96facb180b6057445` | same |

The Ada job's `preflight_record.json` hashes `2415e44e…`, its `SHA256SUMS` contains that line,
and the Ada PASS log hashes `dc1e1168…`, matching the committed `captures/preflight.log`. The
`job_SHA256SUMS.txt` line is exactly the record hash.

The signed spec at `421559da` is
`r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json` with sha256
`459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`, matching the record. Its
fields match the record and the Ada artifacts:

| Binding | Spec | Record / Ada |
|---|---|---|
| `paper.commit` | `67292ac46a7d21a0bcd5a9434b344c5d27ea2531` | clone HEAD `67292ac4…` |
| host config | `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` | same |
| SFT config | `093fffd71c9fa8b99a47a9a7bef908f6c66ff2c1e77663213ea15d0ef0f9f118` | same |
| `proposals.jsonl` | SFT pin `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` | Ada file same |
| `configs.json` | SFT pin `b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df` | Ada file same |
| `build.json` | SFT record `7f56619c2cc5ef2145ace44350baac3bc7906433e279a284e9627a2452e1b643` | Ada file same |
| label partition | `6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a` | Ada file same |
| label receipt | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` | Ada file same |
| signed freeze | `d0c8d10aa2f6728dd135481b9dde1a4345410272ee67bada0ce93a5be01f7914` | base file same, `approved: true`, source block present |
| source block | `cdae9c3f16d08d7db6309590384db9c390598947a58fea80f5c5c2e250cf9aca` | `p4_lib.SOURCE_BLOCK_SHA256` and freeze agree |
| env3 freeze | `50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08` | `status: identical` |
| harness | `897d83c8efa364ec2fdd37288241cc42e01d7274` | record same |

The table, label, receipt, freeze and source-block hashes are therefore present and plausible
against the signed spec; the label/receipt hashes were verified on Ada by hashing the files only
(no content read). `host.txt` and `receipt_metadata.txt` are not in the Ada job directory, so their
generation path cannot be inspected there; their committed bytes match the seal and their contents
agree with the record. That is a provenance caveat, not a hash failure.

## 5. Attempt history

The PASS attempt `-f` is consistent: lease acquired `2026-11-29T13:40:04Z`, finished
`2026-11-29T13:44:04Z`, wall clock `240.2 s`, and the Ada log
`/data1/zli538/paperb_p4_20261129/logs/preflight_fix2_20261129_f.log` is exactly the committed
`captures/preflight.log` (halting at `PREFLIGHT_EXIT=0`). The Ada driver
`/data1/zli538/paperb_p4_20261129/preflight_fix2.py` hashes
`5ee37e2ce89af191f5f07cbb1717a5a295d5e92110db32fc6093c139cb1b1ae5`, matching the record and the
tip's `preflight.py`. The fix commit `62dc77fa` was made at 13:39:09Z, before the lease, so the
PASS did use the final driver.

The retained logs match the `-c`, `-d` and `-e` rows: `-c` is the `AR_HARNESS_ROOT` traceback,
`-d` is the missing `publisher_work/docs/r1/PLAN.md`, and `-e` is the non-fast-forward push. Two
rows are not fully consistent with the retained evidence:

- `-a` (`P4_FIX2_LABELFREE_PREFLIGHT_20261129.md:69`) is reported as
  `ModuleNotFoundError: import trackp`. The only retained no-suffix log for the first attempt
  (`preflight_fix2_20261129.log`) says instead `STOP: job dir already exists:
  .../p4-fix2-labelfree-20261129-a` with `PREFLIGHT_EXIT=1`. That may be a second invocation of
  `-a` after an unlogged import failure, but the record does not say so.
- `-b` (line 70) is reported as "driver imported `trackp` from the wrong path". The corresponding
  fix `609b1951` changes the argv order (`--config` before the `sft-data` subcommand) and adds the
  `SystemExit` capture; the `-b` log is empty except `PREFLIGHT_EXIT=2`, which is the argparse
  exit, and a wrong-import failure would have exited 1 before the job directory was created. The
  `-b` row's cause is therefore misattributed.

These are audit-trail minors, not evidence runs; they do not affect the PASS count, but the table
should be corrected (or the missing `-a` log included). The record's sentence "Driver fixes are
commits `ed7b0100`, ..." also calls the initial driver commit `ed7b0100` a fix; it is the initial
version.

## 6. Branch scope

`git diff --stat 421559da...7d30f0f6` shows only:

```
docs/r1/reports/p4_fix2_labelfree_20261129/P4_FIX2_LABELFREE_PREFLIGHT_20261129.md
docs/r1/reports/p4_fix2_labelfree_20261129/captures/SHA256SUMS
docs/r1/reports/p4_fix2_labelfree_20261129/captures/host.txt
docs/r1/reports/p4_fix2_labelfree_20261129/captures/job_SHA256SUMS.txt
docs/r1/reports/p4_fix2_labelfree_20261129/captures/preflight.log
docs/r1/reports/p4_fix2_labelfree_20261129/captures/preflight_record.json
docs/r1/reports/p4_fix2_labelfree_20261129/captures/receipt_metadata.txt
docs/r1/reports/p4_fix2_labelfree_20261129/preflight.py
```

All are under the record directory; no `r1/` code, spec, config, authority or other path changed.
`git diff --check` is clean. The branch is seven commits on the base (six driver commits plus the
record commit).

## 7. Ada inspection (read-only)

```
fixed repo HEAD        421559da246170f3dcc53a815f5151b58821d6fb  (clean)
clone HEAD             67292ac46a7d21a0bcd5a9434b344c5d27ea2531
clone origin/main      3c77d2d2e9f33f4c1a9272af40e69fcc8cb313e1
clone origin URL       https://github.com/dowlingwong/Agent_paper_B.git
publisher main        089b45eb (m5) -> 36635cf5 (m4) -> bb1981d8 (m2) -> 3c77d2d2 (m1)
m5 parent             36635cf5 (m4)
m5 vs m2              M docs/r1/PLAN.md; M .../C3_SWEEP1_LABEL_FREEZE_20261124.md
job dir               paper/ table/ release/ models/ hf/ autoresearch_harness/
                      publisher.git/ publisher_work/ preflight_record.json SHA256SUMS
job record sha256     2415e44ea3edf03345f69093ad6ef4f4b2518a9f260bc0c0b5340cd6b0a8dc28
job SHA256SUMS sha256 376df9f3144cbeec1f5df437a9e7a874a3c7dd1d3664607e473bab34fdf2eef7
ada PASS log sha256   dc1e11688cb017ed5d16a985783e6c84194025a0678eca305479ffe63c4307cd
```

The Ada tree confirms the clone/fixed pins, the restored real remote, the absence of an SFT/data
output and the publisher graph used by the cases. It also confirms the m5 parent defect above.
No job was started and no GPU was touched.

## 8. Label, SFT and training

The record flags are all false (`preflight_record.json`: `label_read`, `sft_step`,
`gpu_training`, `table_loaded`, `source_block_content_read`). `stage()` downloads registry weights
and pool tokenizers, but there is no `sft-dev`/training invocation and no `out/`/`data/` output in
the job directory. The label partition is opened only for its sha256, as the driver and the job
directory corroborate. This check passes.

## Findings

**Blocking B1 — `changed_freeze_record` is not an independent freeze refusal.** `m5` is committed
on top of `m4` (`preflight.py:379-381` has no `from_commit=m2`; `m4` at `:375-376` does), so it
carries the deleted PLAN line. The captured stderr at `preflight_record.json:259` is the PLAN-line
error, identical to the `deleted_plan_line` case at line 222. The record's table line 31 and prose
lines 34-37 claim a distinct changed-freeze refusal that the run did not produce. The driver's
`expected_refused` test (`:393-404`) checks only the label boundary, not the refusal reason, so it
cannot detect this. Fix the `m5` call, assert the expected stderr prefix per case, rerun on Ada as
a new attempt (`-g`), and commit a new record/capture; do not edit the `-f` evidence.

**Minor M1 — the driver should assert the refusal authority/message, not just "not
LABEL_BOUNDARY".** This is the root cause of B1 and would also catch an unrelated network or
argument failure being counted as a refusal.

**Minor M2 — the `-b` row is misattributed.** The row says the driver imported `trackp` from the
wrong path; the fix `609b1951` changes the argv order and the empty `PREFLIGHT_EXIT=2` log is the
argparse exit. A wrong-import failure would have exited 1 before the job dir was created.

**Minor M3 — the `-a` row does not match the retained log.** The only first-attempt log says
`STOP: job dir already exists`, not `ModuleNotFoundError`. The record may be summarising an
unlogged earlier invocation; if so, say so, or include the missing log.

**Minor M4 — the empty-card gate is not fail-closed.** `nvidia_compute_apps()` returns `[]` on a
non-zero `nvidia-smi` exit (`preflight.py:60-69`), so a failed query is indistinguishable from an
empty card. This run's `gpu_identity` and `check_venv_gpu` both succeeded with the recorded UUID,
and `card_processes_start/end` are empty, so the card really was empty; record the query status or
make a failed query a STOP as hardening.

**Minor M5 — the stale-clone sentence is imprecise.** `P4_FIX2_LABELFREE_PREFLIGHT_20261129.md:34-35`
says the publisher main advanced to `bb1981d8…` "in all eight calls"; the publisher main was
`3c77d2d2` for the two baseline calls, `bb1981d8` for the two additions-only calls, and
`45005a8b`/`36635cf5`/`089b45eb` for the refusal calls. The tracking ref did stay `3c77d2d2` in
all eight calls, which is the property that matters; the sentence should say that.

## Checks I could not complete

- I did not rerun the preflight or start any job/GPU; the evidence is the committed capture plus
  read-only Ada inspection.
- I did not open any label content; I verified the label partition and receipt by sha256 only.
- I could not reconstruct the reported `-a` `ModuleNotFoundError`; the retained `-a` log records a
  different failure (see M3).
- I could not verify the generation path of `captures/host.txt` and `captures/receipt_metadata.txt`
  because they are not in the Ada job directory; their bytes match the seal and their contents
  agree with the record.

## Verdict

**NOT ACCEPTED.** The label-free driver, the fixed-code hashes, the additions-only stale-clone
PASS, the classification/PLAN/unreachable refusals, the capture seals, the signed-spec/table/
label/receipt/freeze bindings and the docs-only branch are all confirmed. The blocking defect is
the non-isolated `changed_freeze_record` case: the fourth distinct refusal the record claims is a
duplicate PLAN refusal, and the driver's boundary-only assertion let it pass. Fix the fixture
(one line), add reason assertions, rerun on Ada as a new attempt, and recapture. No label read,
SFT run, GPU training or deliverable-branch edit was performed in this review.
