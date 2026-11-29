# Independent tier-E re-check — P.4 phase-1 label-free second-guard preflight (`compute/20261129-15`)

- Re-checked base: `main` `421559da246170f3dcc53a815f5151b58821d6fb`.
- Deliverable: `origin/compute/20261129-15-p4-fix2-preflight` @
  `b0754c4bbf57e6af0953ee764092d6129cb31fa2` (record at
  `docs/r1/reports/p4_fix2_labelfree_20261129/`).
- Prior reviewed tip: `7d30f0f6757edc4c0ec1b1a488e367f807849022`; its `-f` PASS is
  **superseded** by the `-g` PASS reviewed here.
- Prior review: `compute/20261129-15-p4-fix2-review` (NOT ACCEPTED).
- Review branch: `compute/20261129-15-p4-fix2-review-2` (this document is its only change).
- Reviewer: fresh, independent, read-only over the deliverable; read-only `ssh ada_server`
  metadata/hash inspection. No label content was opened, no job or GPU was started, and the
  deliverable branch was not modified.

**Verdict: ACCEPTED WITH MINORS.** The blocking finding B1 and the five minors M1–M5 from the
prior review are resolved. The new `-g` run isolates the freeze case, asserts the reason for every
outcome, fails closed on a card-census query failure, and recaptures all five files. No blocking
finding remains. Two non-blocking documentation/evidence notes are listed below; neither requires
a rerun.

| # | Re-check | Result |
|---|---|---|
| 1 | B1: `changed_freeze_record` is isolated from the PLAN deletion | **PASS** — `m5` is a child of `m2`, `m5` vs `m2` changes only the freeze |
| 2 | M1: every case asserts its expected reason, not just the boundary | **PASS** — `expected` field for all eight; all eight stderr strings match |
| 3 | M2/M3: `-b` and `-a` attempt rows match the retained logs | **PASS** — argparse exit 2 and job-dir-exists, respectively |
| 4 | M4: card-census query fails closed | **PASS** — non-zero `nvidia-smi` now raises, not `[]` |
| 5 | M5: stale-clone wording is accurate | **PASS** — “publisher main varied by case” |
| 6 | New `-g` captures and seals | **PASS** — all five match the committed `SHA256SUMS`; record, log and job seal also match Ada |
| 7 | Driver remains label-free; fixed-code provenance | **PASS** — no `p4_lib.inputs`/data-build/sft-dev/training; guard hashes at `421559da` |
| 8 | Signed spec/host/table/label/receipt/freeze/source bindings | **PASS** — same bindings, re-verified on Ada |
| 9 | `-g` timing, card 2, lease, no training/data output | **PASS** — 13:53:58Z–13:57:47Z, 228.7 s, card 2, no `out/`/`data/` |
| 10 | Branch is docs-only relative to `421559da` | **PASS** — eight files under the record directory |

## 1. B1 is resolved: the freeze case is isolated

The corrected driver builds both refusal fixtures from the additions-only `m2`:

```python
m4 = publisher_commit(pub_work, "preflight: delete a pinned PLAN line", delete_plan_line,
                      from_commit=m2)
...
m5 = publisher_commit(pub_work, "preflight: change the signed freeze record",
                      lambda w: flip_authority_byte(w, freeze["path"]), from_commit=m2)
```

(`preflight.py:392-398`). Ada confirms the corrected graph:

```
m2 8b16ca08 -> parent 3c77d2d2 (m1)
m3 c519c732 -> parent 8b16ca08 (m2); changes only the classification sidecar
m4 d4c94a2a -> parent 8b16ca08 (m2); changes only docs/r1/PLAN.md
m5 aada0007 -> parent 8b16ca08 (m2); changes only the signed freeze
m5 vs m2: M docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md
```

The `changed_freeze_record` capture now records the freeze refusal, not the PLAN error:

```
expected: differs from evidence authority: docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md
stderr:   STOP: ValueError: published origin/main differs from evidence authority:
          docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md
```

(`captures/preflight_record.json:258-266`). The earlier `-f` case's PLAN error is gone; the
`deleted_plan_line` case still has its own PLAN error. B1 is resolved.

## 2. M1 is resolved: each case asserts its reason

`authority_case(..., expect)` now records `expected` and checks it before accepting the case
(`preflight.py:336-357`): PASS cases require `label_boundary`; refusal cases require the expected
substring in `stderr` and no label boundary. The record contains an `expected` value and a matching
stderr for all eight cases:

| Case | Expected | Captured stderr | Result |
|---|---|---|---|
| `published_main_at_call` | `LABEL_BOUNDARY` | `STOP: STOP: LABEL_BOUNDARY…` | PASS to boundary |
| `published_main_at_call_real_route` | `LABEL_BOUNDARY` | `STOP: STOP: LABEL_BOUNDARY…` | PASS |
| `main_moved_additions_only` | `LABEL_BOUNDARY` | `STOP: STOP: LABEL_BOUNDARY…` | PASS |
| `main_moved_additions_only_real_route` | `LABEL_BOUNDARY` | `STOP: STOP: LABEL_BOUNDARY…` | PASS |
| `changed_classification` | `differs from evidence authority: results/r1/evidence/C3_sweep_classification_20261028.json` | same | REFUSED |
| `deleted_plan_line` | `removed or changed a pinned P.4 PLAN line` | same | REFUSED |
| `changed_freeze_record` | `differs from evidence authority: docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md` | same | REFUSED |
| `unreachable_origin` | `could not fetch published origin/main` | same | REFUSED |

The driver still keeps the `expected_pass`/`expected_refused` set checks
(`preflight.py:416-427`), so both the set of outcomes and each reason are now constrained. M1 is
resolved.

## 3. M2 and M3 are resolved: the attempt table matches the logs

The record now reports:

- `-a`: `rc=1 before any step | job directory already existed; driver refused
  STOP: job dir already exists` (`P4_FIX2_LABELFREE_PREFLIGHT_20261129.md:70`). The retained
  no-suffix log at `/data1/zli538/paperb_p4_20261129/logs/preflight_fix2_20261129.log` is exactly
  `STOP: job dir already exists: .../p4-fix2-labelfree-20261129-a` with `PREFLIGHT_EXIT=1`.
- `-b`: `PREFLIGHT_EXIT=2 | argparse exit on the sft-data argv order` (line 71). The `-b` log is
  empty except `PREFLIGHT_EXIT=2`, and `609b1951` is the argv-order/`SystemExit` fix.
- `-f`: PASS at 13:44:04Z, **superseded**, with the prior review's finding stated (line 75).
- `-g`: PASS, 13:53:58Z–13:57:47Z, 228.7 s (line 76).

The new record does not use the `-f` captures as evidence for the freeze case. M2/M3 are
resolved.

## 4. M4 is resolved: the card census fails closed

`nvidia_compute_apps()` now raises on a non-zero `nvidia-smi` exit instead of returning `[]`
(`preflight.py:60-66`):

```python
if res.returncode != 0:
    # Fail closed: an unreadable card census must not be read as "card empty".
    raise SystemExit(f"STOP: nvidia-smi compute-apps query failed rc={res.returncode}: ...")
```

This is the requested behavior. The `-g` record has `card_processes_start/end: []` for card 2, and
`gpu_identity`/`check_venv_gpu` both succeeded with the recorded card-2 UUID; the empty card is
corroborated, not merely assumed. M4 is resolved.

## 5. M5 is resolved: the stale-clone wording

The record now says the clone's tracking ref stayed `3c77d2d2…` “while the publisher's `main`
varied by case” (`P4_FIX2_LABELFREE_PREFLIGHT_20261129.md:35-38`), and the JSON's `stale_clone`
records `tracking_main` `3c77d2d2…` and `published_main_after_move` `8b16ca08…`
(`captures/preflight_record.json:627-633`). The per-case publisher mains in the record are
`3c77d2d2` (baseline), `8b16ca08` (additions-only), `c519c732` (classification), `d4c94a2a`
(PLAN), `aada0007` (freeze) and empty (unreachable), matching the Ada graph. M5 is resolved.

## 6. New `-g` captures and hashes

`shasum -a 256 -c captures/SHA256SUMS` passes in the committed captures:

| File | Recorded / `SHA256SUMS` | Actual (Ada where present) |
|---|---|---|
| `preflight_record.json` | `d4d7e6fc57a9f751e4edc4ca3c25b0d4474a3d87335c2c274a68257ac593bf90` | same |
| `job_SHA256SUMS.txt` | `178699ab18f466f9c4327da24bb3bf04a17e9b3ab4eb84e8a55bff4b0241ad88` | same |
| `preflight.log` | `0fe0223fe9aba3798798537740d8a8e31ad3929d064dd4d179814136240a6956` | same |
| `host.txt` | `e05f2eb06e29ba42b02e7d72f4b7bffbe10b113175838be9c2b960d740d0f32f` | same |
| `receipt_metadata.txt` | `757311051d91fce88363a60fb37b93944b477a20c6cd39e96facb180b6057445` | same |

The Ada `-g` job's `preflight_record.json` hashes `d4d7e6fc…`, its `SHA256SUMS` contains that
line and hashes `178699ab…`, and the Ada PASS log hashes `0fe0223f…`, matching the committed
captures. The log is:

```
PASS: label-free P.4 second-guard preflight; fixed code 421559da...; clone 67292ac4...;
tracking main 3c77d2d2...; moved main 8b16ca08...; table d0048567...; staging 24 weight files;
authority 4 PASS + 4 REFUSED
PREFLIGHT_EXIT=0
```

The `-g` record's `started_utc` is `2026-11-29T13:53:58Z`, `finished_utc`
`2026-11-29T13:57:47Z`, `wall_clock_s` `228.7`, matching the record's 13:53:58Z–13:57:47Z and
228.7 s. `host.txt` is the `-g`, card-2 capture; `receipt_metadata.txt` is the unchanged
six-hash metadata file.

## 7. Driver remains label-free and bound to the fixed code

The only driver changes from the prior reviewed version are the three intended ones
(`nvidia_compute_apps` fail-closed, `authority_case(..., expect)`, and `m5` on `from_commit=m2`);
the rest of the driver is unchanged. An AST walk still returns exactly:

```
_job_host, check_venv_gpu, clone_full, configs, env3_freeze, gpu_identity,
host_class_of, host_identity, lease_binding, load_spec, offline_env, stage,
stage_harness, table_inputs, validate_spec, verify_ada_venv
```

There is no call to `p4_lib.inputs` (only the comment at `preflight.py:238`), `data_build`,
`sft-dev`, `test_path`, or a training/evaluation entry point. The label partition is still only
hashed (`:248-253`) and moved; `SD.load_table` is still replaced by the sentinel
(`:300-304`), and `trackp.cmd_sft_data` still resolves `SD.load_table` at call time. The Ada `-g`
job directory has no `out/` or `data/` directory.

The `-g` driver is `e6cfcfc599afd93e9d5111b881c41b64cfc2d491466f4c117d3298f1e13dd0c1`, matching
both the tip and the Ada `/data1/zli538/paperb_p4_20261129/preflight_fix2.py`. The Ada fixed
checkout is clean at `421559da`, and the guard hashes are unchanged:

| File | sha256 at `421559da` / Ada |
|---|---|
| `r1/c3/dataset.py` | `733f9cc93d6d3428a88ec0f77e013bc51e1a9b81313d92e682e0b52177bb4969` |
| `r1/scripts/trackp.py` | `a906ae45541c878c2962a264e3de988095fb2c1a5e5e17e702d5b1126ddb4d67` |
| `r1/scripts/htcondor/trackp_p4/p4_lib.py` | `a72edf30ad0716beab42a9f24a93593a43c3c272fce5802712faf1722719ab46` |

## 8. Signed bindings remain valid

The `-g` record's bindings are the same as the reviewed `-f` record, and all were re-verified:

| Binding | Value |
|---|---|
| spec | `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa` |
| Ada host config | `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` |
| `proposals.jsonl` | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` |
| `configs.json` | `b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df` |
| `build.json` | `7f56619c2cc5ef2145ace44350baac3bc7906433e279a284e9627a2452e1b643` |
| label partition | `6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a` |
| label receipt | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` |
| signed freeze | `d0c8d10aa2f6728dd135481b9dde1a4345410272ee67bada0ce93a5be01f7914`, `approved: true` |
| source block | `cdae9c3f16d08d7db6309590384db9c390598947a58fea80f5c5c2e250cf9aca` |
| env3 freeze | `50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08`, `status: identical` |
| harness | `897d83c8efa364ec2fdd37288241cc42e01d7274` |

The Ada `-g` table, label partition, receipt and fixed-checkout spec/host config return exactly
these hashes. The label partition and receipt were hashed only; no content was read.

## 9. `-g` timing, card and absence of training

`preflight_record.json` records card 2, UUID
`GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, lease `/data1/zli538/r1_locks/gpu2.lock` acquired
`13:53:58Z`, `card_processes_start: []`, `card_processes_end: []`, `gpu_training: false`,
`sft_step: false`, `label_read: false`, `table_loaded: false`,
`source_block_content_read: false`. Ada `nvidia-smi -L` confirms the card-2 UUID; the `gpu2.lock`
file exists; the `-g` job has no `out/` or `data/` directory. The `-g` span is 228.7 s, within the
lease. No label read or training is evidenced.

## 10. Branch scope

`git diff --name-only 421559da...b0754c4b` lists only the eight files under
`docs/r1/reports/p4_fix2_labelfree_20261129/`; `git diff --check` is clean. No `r1/` code, spec,
config, authority or other path changed. The two new commits are `5b528429` (driver) and
`b0754c4b` (record/captures).

## Remaining minors

**R1 — the record still calls `ed7b0100` a “Driver fix.”**
`P4_FIX2_LABELFREE_PREFLIGHT_20261129.md:80-82` says “Driver fixes on the deliverable branch:
`ed7b0100`, …”. `ed7b0100` is the initial driver commit, not a fix; the five later fixes are
`d74fcb76`, `609b1951`, `20c632fa`, `e422cc08`, `62dc77fa`, plus the `-g` fix `5b528429`. This is
cosmetic; say “driver commits” or mark `ed7b0100` as the initial version. It does not affect any
claim or the `-g` evidence.

**R2 — the card-4 contention explanation is not captured.**
The record says card 4 was busy with another user's process, `jzhan744`
(`P4_FIX2_LABELFREE_PREFLIGHT_20261129.md:45`), but `preflight_record.json`/`host.txt` only record
the requested card 2; the driver's card census filters to `args.gpu_uuid` and does not retain
other cards. The card-2 identity, empty census and `gpu2.lock` are captured and corroborated, so
this is an uncorroborated explanatory detail, not a defect in the preflight. Either capture the
card-4 census or drop the parenthetical.

## Checks I did not complete

- I did not rerun the preflight or start any job/GPU; the evidence is the committed `-g` capture
  plus read-only Ada inspection.
- I did not open label content; the label partition and receipt were verified by sha256 only.
- `captures/host.txt` and `captures/receipt_metadata.txt` are not in the Ada job directory; their
  committed bytes match the seal and their contents agree with the record, but their generation
  path was not independently inspected.
- The card-4 `jzhan744` contention claim is not independently evidenced (see R2).

## Verdict

**ACCEPTED WITH MINORS.** B1 is resolved: the corrected `m5` branches from the additions-only
`m2`, Ada shows `m5` changes only the signed freeze relative to `m2`, and the captured refusal is
the freeze-authority error. M1–M5 are resolved: every case asserts its reason, the attempt table
matches the retained logs, the card census fails closed, and the stale-clone wording is accurate.
The new `-g` record/log/host/receipt captures seal correctly, the fixed-code and signed bindings
are unchanged and match, card 2 was leased and empty, no label or training step ran, and the
branch remains docs-only. R1 and R2 are documentation/evidence minors; no rerun is required for
them.
