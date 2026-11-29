# P.4 phase-1 label-free preflight — second data-authority guard (`compute/20261129-15`)

- **Task:** `compute/20261129-15` item 1; authorisation row **R1-P4-GUARD-FIX-2 (3)**.
- **Base:** `main` `421559da246170f3dcc53a815f5151b58821d6fb` (the second guard fix; the reviewed
  `p4_lib.py`/`dataset.py`/`trackp.py` hashes below are from this commit).
- **Signed pin cloned by the driver:** `67292ac46a7d21a0bcd5a9434b344c5d27ea2531` (the
  `paper.commit` of the Ada phase-1 spec at `421559da`).
- **Deliverable branch:** `compute/20261129-15-p4-fix2-preflight`.
- **Label:** `ENGINEERING_ONLY`. **Result: PASS.** No label, test, evaluation or SFT artefact was
  read; no training or SFT step ran. Wall clock 240.2 s.

## What was demonstrated

The production `trackp.py sft-data` entry point was run on Ada from the fixed code, with
`r1.c3.train.sft_data.load_table` replaced in-process by a sentinel, so every call stops at the
published-authority guard and *before* the table or label file is opened. Both production argument
forms were exercised (the real sweep-1 train/dev route and the synthetic route).

The clone keeps its clone-time tracking ref (`origin/main` = `3c77d2d2…`). The driver then builds a
**local synthetic publisher** from that clone, moves its `main`, and points the clone's `origin` at
it. This reproduces "published `main` moved after the clone" without writing the real remote.

| Case | Route | Publisher `main` | Guard outcome |
|---|---|---|---|
| `published_main_at_call` | synthetic | `3c77d2d2…` (unchanged) | **PASS** to the label boundary |
| `published_main_at_call_real_route` | real | `3c77d2d2…` | **PASS** |
| `main_moved_additions_only` | synthetic | `bb1981d8…` (PLAN line appended) | **PASS** |
| `main_moved_additions_only_real_route` | real | `bb1981d8…` | **PASS** |
| `changed_classification` | synthetic | `45005a8b…` (one byte flipped) | **REFUSED** |
| `deleted_plan_line` | synthetic | `36635cf5…` (a pinned PLAN line deleted) | **REFUSED** |
| `changed_freeze_record` | synthetic | `089b45eb…` (signed freeze byte flipped) | **REFUSED** |
| `unreachable_origin` | synthetic | fetch fails | **REFUSED** |

The stale-clone property held: the clone's tracking ref stayed `3c77d2d2…` in all eight calls while
the publisher's `main` advanced to `bb1981d8…`. The additions-only PLAN growth was accepted from
that stale tracking ref (the R1-P4-GUARD-FIX-2 property), and every changed authority file was
refused at the guard.

## Identity and bindings

| Item | Value |
|---|---|
| Host / account | `ucrtasl` (Ada), uid 1008, `zli538` |
| GPU | card 4, `GPU-379470db-a02e-893a-57a0-71b119173890`; empty at start and end; per-card lease `gpu4.lock` acquired 13:40:04Z |
| Fixed code | `421559da` |
| Spec | `r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json`, sha256 `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa` |
| Ada host config | `r1/scripts/configs/trackp_ada_v1.json`, sha256 `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` |
| Table `proposals.jsonl` | sha256 `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` |
| Table `configs.json` | sha256 `b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df` |
| Table `build.json` | sha256 `7f56619c2cc5ef2145ace44350baac3bc7906433e279a284e9627a2452e1b643` |
| Label partition | sha256 `6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a` (hash-only) |
| Label receipt | sha256 `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` |
| Signed label freeze | `docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md`, sha256 `d0c8d10aa2f6728dd135481b9dde1a4345410272ee67bada0ce93a5be01f7914`, `approved: true` |
| Source block | sha256 `cdae9c3f16d08d7db6309590384db9c390598947a58fea80f5c5c2e250cf9aca` |
| Guard code `r1/c3/dataset.py` | sha256 `733f9cc93d6d3428a88ec0f77e013bc51e1a9b81313d92e682e0b52177bb4969` |
| Guard code `r1/scripts/trackp.py` | sha256 `a906ae45541c878c2962a264e3de988095fb2c1a5e5e17e702d5b1126ddb4d67` |
| Guard code `r1/scripts/htcondor/trackp_p4/p4_lib.py` | sha256 `a72edf30ad0716beab42a9f24a93593a43c3c272fce5802712faf1722719ab46` |

The record asserts `label_read: false`, `sft_step: false`, `gpu_training: false`,
`table_loaded: false`, `source_block_content_read: false`. The label partition is opened only for
its SHA-256; `R1.c3.dataset._verify_published` is the code under test.

## Attempt history (same task, engineering preflight only)

Each failed attempt is an engineering iteration, not an outcome; none read a label or trained.

| Attempt | tmux / job dir suffix | Outcome | Cause |
|---|---|---|---|
| `-a` | `p4-fix2-labelfree-20261129-a` | rc=1 before any preflight step | `ModuleNotFoundError: import trackp` in the driver copy |
| `-b` | `-b` | `PREFLIGHT_EXIT=2` | driver imported `trackp` from the wrong path |
| `-c` | `-c` | `PREFLIGHT_EXIT=1` | `AR_HARNESS_ROOT` not set for the guard calls |
| `-d` | `-d` | `PREFLIGHT_EXIT=1` | synthetic publisher worktree had no `docs/r1/PLAN.md`; branch checkout fixed |
| `-e` | `-e` | `PREFLIGHT_EXIT=1` | fixture push was non-fast-forward after rewinding to the additions-only base |
| `-f` | `-f` | **PASS**, 13:40:04Z–13:44:04Z | final driver (fixture reset before each refusal case) |

Driver fixes are commits `ed7b0100`, `d74fcb76`, `609b1951`, `20c632fa`, `e422cc08` and
`62dc77fa` on the deliverable branch. The attempt `-f` driver sha256 is
`5ee37e2ce89af191f5f07cbb1717a5a295d5e92110db32fc6093c139cb1b1ae5`.

## Captures

`captures/` holds `preflight_record.json` (sha256 `2415e44e…`), `preflight.log`
(`dc1e1168…`), `job_SHA256SUMS.txt` (`376df9f3…`), `host.txt` and `receipt_metadata.txt`; the
inner `captures/SHA256SUMS` lists all five.

## What happens next

1. Independent tier-E review of this record and the driver on a fresh branch. The preflight is not
   evidence for any Paper B result; it is the R1-P4-GUARD-FIX-2 (3) engineering check.
2. On an accepted review, local re-pins the Ada spec and note to the launch commit carrying the fix
   (`421559da` or its published descendant) and Compute signs the one re-sign round, as with
   `compute/20261129-08`.
3. Phase 2 / A5 SFT stays gated until the re-signed note is published. The three earlier P.4
   guard STOPS and the five failed preflight attempts remain records; none is an evidence run.
