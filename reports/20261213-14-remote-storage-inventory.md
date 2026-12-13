# compute/20261213-14 — remote storage inventory: full classification, one-host evidence and a SCRATCH clearance list

**for: coordinator** · **Task.** `compute/20261213-14` (READ-ONLY inventory for `R1-REMOTE-STORAGE-PROTOCOL`,
PLAN §10 13 Dec (i)). This supersedes the interim report `reports/20261213-14-storage-inventory-interim.md`;
the original capture is unchanged. Nothing was deleted, moved, compressed or rewritten.

## Stated before the work

- **Task ID.** `compute/20261213-14`.
- **Base SHAs.** `origin/main` `76e9d6844`; `origin/coord/coordinator` `925f1e9da`;
  `origin/coord/compute` `f97bf9544` (including this round's `-18` and `-10` reports).
- **Capture.** Raw inventory collected `2026-12-13T12:13–12:22Z`; the filesystem figures are that snapshot.
  Classification was done read-only from the capture this round; no new remote read was needed.
- **Existing work resumed.** The interim report's already-classified Ada rows are preserved; only its 216
  UNKNOWN rows were re-examined. `_to_delete` was moved back to UNKNOWN because the author empties it, not
  Compute.

## Result (five lines)

- **All 296 inventory rows now have a class or an explicit UNKNOWN reason**: 150 EVIDENCE, 5 ACTIVE,
  62 SCRATCH, 79 UNKNOWN (treated as EVIDENCE under the protocol).
- **Total SCRATCH is 221.5 GB**, concentrated on Ada (108.4 GB) and deepthought (107.0 GB); TASL-2/TASL-7
  contribute 6.1 GB. The largest single item is Ada `paperb_qwen4_20261206/models3` (65.78 GB).
- **The largest EVIDENCE rollups are Ada P.4 phase-1 jobs (173.7 GB) and phase-2 outputs (168.8 GB)**,
  then the TASL `exam-x` model root (452.1 GB TASL-2 / 347.6 GB TASL-7, which contains the pinned D.3c
  proposer GGUF). These are one-host-only or top-level rollups and must be pulled, not reclaimed.
- **Ada's root filesystem is the pressure point: 34 GB free (98% used)**; TASL-2 `/` 274 GB free (85%),
  TASL-7 `/` 393 GB free (78%), deepthought `/work` 672 GB free, `/ceph` 333 TB free. No host reports a
  user quota.
- **Nothing has been cleared or removed.** The SCRATCH table below is a screening list for the coordinator's
  per-item clearance; removal is a separate, logged step.

## Class totals (rows / decimal GB)

| Host | EVIDENCE | ACTIVE | SCRATCH | UNKNOWN |
|---|---:|---:|---:|---:|
| Ada | 69 / 428.7 | 1 / 0.0 | 32 / 108.4 | 5 / 0.3 |
| TASL-2 | 4 / 656.1 | 2 / 0.0 | 6 / 3.9 | 0 / 0.0 |
| TASL-7 | 5 / 426.2 | 1 / 0.0 | 5 / 2.2 | 0 / 0.0 |
| deepthought (+`/work`, `/ceph`, `/ceph/srv/dwong/paperb`) | 72 / 132.8 | 1 / 0.2 | 19 / 107.0 | 74 / 693.4 |
| **Total** | **150 / 1,643.8** | **5 / 0.2** | **62 / 221.5** | **79 / 693.7** |

The deepthought UNKNOWN total is dominated by other-paper and historical roots that Paper B/C must not
touch: `paper1_dataset` 185.8 GB, `jepa` 125.5 GB, `meg_z` 84.8 GB, `hcp_meg` 66.0 GB,
`lucid_training_data` 42.8 GB, `enl_runs` 36.4 GB, `b1` 35.4 GB, `tr09_runs` 28.8 GB, plus `_to_delete`
12.3 GB. They are not SCRATCH.

## One-host-only EVIDENCE (no second copy on another host)

| Evidence | Host | Path | Size | Second copy |
|---|---|---|---:|---|
| P.4 phase-1 jobs (R1-P4-*) | Ada | `/data1/zli538/paperb_p4_20261127/jobs` | 173.7 GB | **none** |
| P.4 phase-2 outputs (R1-P4-PHASE2-*) | Ada | `/data1/zli538/paperb_p4_phase2_20261206/out` | 168.8 GB | **none** |
| D.3a campaigns (R1-D3-*) | Ada | `/data1/zli538/paperb_d3a_20261129` | 21.8 GB | none (the published record is on main, the scene is Ada-only) |
| Paper C E-INT census (R1-PAPERC-CORE) | Ada | `/data1/zli538/paperc_eint_20261129` | 7.6 GB | none |
| D.3b dev replay + smoke (R1-D3B-*) | Ada | `/data1/zli538/paperb_d3b_dev_replay_20261208`, `…/paperb_d3b_smoke_20261208` | 2.2 + 2.0 GB | none |
| A4 predict-only + supplementary scene (R1-A4-PREDICT-ONLY, R1-A4-SUPPLEMENTARY-RECORD) | Ada | `/data1/zli538/a4-predict-20261211a`, `a4_valuesfree_*`, `a4_record_*` | ~2.1 GB | none (the record is on main; the scene is Ada-only) |
| Step-5 development scoring | Ada | `/data1/zli538/paperb_step5_20261209` | 3.6 GB | none |
| Gemma context pilot (runbook §8) | Ada | `/data1/zli538/paperb_gemma_context_20261207` | 4.3 GB | none |
| Gate scene (R1-GATE-PRIMARY-READ-COMPLETE) | deepthought | `/work/dwong/c3_gate_read_20261212` | 0.95 GB | **none** |
| C1 phase-B scene (R1-C1-PHASE-B-ATTEMPT-2) | deepthought | `/work/dwong/c1_full_20261213`, `…/c1_chain_rebind_20261213` | 0.99 GB | none |
| D.3b audits (R1-D3B-*) | deepthought | `/work/dwong/d3b_audit_20261209b`, `…-a01-quota-failed`, `…/d3b_audit_20261210`; `/ceph/dwong/d3b_audit_20261208` | 1.0 GB | none |
| HPO-REF (R1-D3-HPO-REF) | deepthought | `/work/dwong/hpo_ref_smac_20261210`, `…/hpo_final_verify_20261211a` | 0.32 GB | none |
| T1 test-release root (R1-S2/T1-LABELS-TEST-RELEASE) | deepthought | `/ceph/dwong/paperb_t1_release_20261206` | 0.004 GB | TASL-2 has a working checkout, not a sealed duplicate |
| T0 arms (R1-SWEEP2-B2-GO / R1-MAIN-PROPOSER) | deepthought | `/work/dwong/arms_t0_20261123` + `/ceph/srv/dwong/paperb/arms_t0_20261123` | 0.58 GB | two paths, **same host**; not an independent copy |
| Paper C A02/A03/AA/digits/fork | deepthought | `/ceph/dwong/paperc_*` + `/ceph/srv/dwong/paperb/paperc_*` | ~21 GB | two paths, **same host**; not independent |

Copies that **do** exist on two hosts, so these are not one-host-only: A3/A5 frozen artefacts (Ada source
`/data1/zli538/paperb_arms_frozen_20261208` and the TASL-2 D.3c staging `d3c_smoke_20261213a/artefacts`);
Qwen4 development (Ada `paperb_qwen4_20261206` and deepthought `/ceph/dwong/qwen4_20261206`); the pinned
proposer GGUF (`/home/dowling/exam-x` on TASL-2 and TASL-7); G.5/T1 runs (`r1_tracks/t1_tasl` on TASL-2 and
TASL-7); D.3c staging (`d3c_smoke_20261213a` on TASL-2 and TASL-7). The Mac drive is **not** a verified
second copy of any of these until the coordinator's pull completes.

## Top 20 SCRATCH candidates (screening only — not cleared)

| # | GB | Host | Path | Why |
|---:|---:|---|---|---|
| 1 | 65.78 | Ada | `/data1/zli538/paperb_qwen4_20261206/models3` | quantized model weights (Qwen4 dev; rebuildable) |
| 2 | 42.77 | deepthought | `/ceph/dwong/offload-20261204` | one-off offload of old working data |
| 3 | 19.13 | deepthought | `/ceph/dwong/hf_cache` | Hugging Face cache, rebuildable |
| 4 | 12.73 | deepthought | `/ceph/dwong/cache` | package/model cache, rebuildable |
| 5 | 11.43 | Ada | `/data1/zli538/paperb_p4_phase2_20261206/assets` | P.4 model assets, reproducible from pins |
| 6 | 7.43 | Ada | `/data1/zli538/paperb_p4_20261127/uvcache` | uv cache, rebuildable |
| 7 | 7.38 | deepthought | `/ceph/dwong/work` | old checkout/preparation scratch |
| 8 | 6.76 | deepthought | `/work/dwong/htcondor_prep_20261114` | old HTCondor preparation |
| 9 | 6.47 | deepthought | `/ceph/dwong/envs` | old envs, rebuildable from locks |
| 10 | 6.16 | Ada | `/data1/zli538/paperb_p4_20261127/venv` | P.4 venv, rebuildable |
| 11 | 4.55 | Ada | `/data1/zli538/paperb_qwen4_20261206/models` | Qwen4 base weights, rebuildable |
| 12 | 2.80 | TASL-2 | `/home/dowling/r1_engineering` | old checkout/tooling, no note binds it |
| 13 | 2.63 | deepthought | `/ceph/dwong/deepthought_tasks_20261025` | old task staging |
| 14 | 2.62 | deepthought | `/work/dwong/arXiv-v1-polished-extended-preprint` | manuscript source copy |
| 15 | 2.26 | deepthought | `/work/dwong/home-offload-20261204` | old home offload |
| 16 | 1.99 | Ada | `/data1/zli538/paperb_qwen4_20261206/models2` | Qwen4 weights, rebuildable |
| 17 | 1.77 | deepthought | `/work/dwong/dev_software` | dev tooling/cache |
| 18 | 1.26 | TASL-7 | `/home/dowling/r1_engineering` | old checkout/tooling, no note binds it |
| 19 | 1.23 | deepthought | `/ceph/dwong/r1_prepare_20261025` | old preparation scratch |
| 20 | 1.11 | Ada | `/data1/zli538/a4_predict_dryrun_20261211c` | superseded A4 dry-run staging (see caveat) |

**Caveats before any clearance.**
- The three `a4_predict_dryrun_*`/`a4_build_inputs_*` roots are staging for a signed A4 operation. Keep them
  if the coordinator binds any of them to the preserved A4 attempt-1 scene; otherwise they are rebuildable.
- The Qwen4 model directories are development-only but are the inputs of the runbook §8 experiments; the
  pinned D.3c proposer GGUF is **not** among them and lives under `exam-x` (EVIDENCE).
- The P.4 `assets`/`venv` are rebuildable from the reviewed pins, but a rebuild costs GPU/CPU time; clear
  only if the space is needed.

## Remaining UNKNOWN (79 rows, 693.7 GB)

These are deliberately not classified as SCRATCH: other-paper roots (`paper1_*`, `jepa*`, `meg_*`,
`hcp_*`, `DELight*`, `enl_*`, `lucid_*`, `transformer`, `tr07*`, `tr09*`, `y19*`, `zc_*`, `cresst*`,
`mlst*`, `nimh*`, `noise-weighted*`, `ORACLE`), historical Paper B batch roots (`b1`, `b2`, `b3`,
`r1_batch1*`, `r1_e1*`, `p2*`, `expb*`, `kdd*`), `_to_delete`, and a few unlabelled small dirs. They stay
in place under the protocol. The coordinator can classify any of them later with a binding citation.

## What the coordinator should do next

1. Check the 62 SCRATCH rows against PLAN rows/notes and mark each **cleared** or **keep**. The
   per-host lists are `evidence/inventory-classified.tsv` (filter `class == SCRATCH`).
2. For the one-host-only EVIDENCE rows above, schedule the pull to
   `/Volumes/mac_mini_backup/paperb_evidence/remote/<host>/<path>` with a host-side per-file manifest. The
   sealed partitions under `/ceph/srv/dwong/paperb/` are copied as unextracted archives only.
3. Only then does Compute remove cleared items one at a time, logging path, size and time; registered
   worktrees use `git worktree remove`; caches use the tool's own purge. No EVIDENCE, ACTIVE or UNKNOWN is
   removed.
4. Ada's root filesystem (34 GB free) is the first pressure point; the TASL and deepthought volumes are not
   urgent this round.

## Evidence and hashes

`reports/20261213-14-remote-storage-inventory/evidence/` (raw capture + classified table):

| File | sha256 |
|---|---|
| `inventory.tsv` (raw, 296 rows) | `0511761e6d9b25e5dd717cbf81f4d45bc94c48988950b889ce2ac08cb2285055` (unchanged from interim) |
| `inventory-classified.tsv` (this report) | `483c24db4e7fdb72f7467b73b438b652c51dbfaca9f135f665c7a12ade9088e5` |
| `classify.py` (rules) | `b3316aa5f2f412e729b2ca6ef84ae34b74baee0df81cc00c2b7423f6d2a974b8` |
| `ada.tsv`, `ada-sub.tsv`, `tasl2.tsv`, `tasl2-sub.tsv`, `tasl7.tsv`, `tasl7-sub.tsv`, `dt-work.tsv`, `dt-ceph.tsv`, `dt-paperb.tsv`, `deepthought.tsv`, `deepthought2.tsv` | in `evidence/SHA256SUMS` |

The classifier rules are recorded in `evidence/classify.py`; the raw files are never edited.

## Decided alone

Re-examined only the interim's UNKNOWN rows and preserved every class the interim had already assigned
(except `_to_delete`, which is author-managed and returned to UNKNOWN). Left all other-paper and
historical roots UNKNOWN rather than guessing a Paper B binding. Did not remove, move, compress or rewrite
any path, and did not take a new host snapshot beyond the D.3c read-only checks.
