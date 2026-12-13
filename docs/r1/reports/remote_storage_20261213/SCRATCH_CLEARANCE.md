# Remote SCRATCH clearance: coordinator check of the 62 SCRATCH rows (13 Dec 2026)

**Protocol.** `docs/r1/runbooks/REMOTE_STORAGE_PROTOCOL_20261213.md` (PLAN §10 13 Dec, row R1-REMOTE-STORAGE-PROTOCOL), §3 step 2: the
coordinator checks the SCRATCH list against PLAN rows, signed notes, receipts and open cards and marks each item cleared.
**Input.** Compute inventory `compute/20261213-14`, `origin/coord/compute` @ `ecebe186d`,
`reports/20261213-14-remote-storage-inventory.md` and `evidence/inventory-classified.tsv` (sha256 `483c24db…`). The 62 rows with
`class == SCRATCH` total 221.5 GB.
**Bases searched.** `origin/main` `f30321feb` (rows re-checked against `76e9d6844`; the commits in between add nothing relevant),
`origin/coord/coordinator` `3aad7a72a` (cards, STATE.md, AUTHOR.md) and, for context, `origin/coord/compute` `4e75df6c8`.
**Scope.** Desk only. No SSH, no host read, nothing deleted. This document only marks items; Compute performs any removal
(§3 step 3), one item at a time, with a log entry for each.

## Method

For every row, `git grep -F` over `origin/main` and `origin/coord/coordinator` was run three ways: for the full path, for `parent/basename`
and for the basename. Prefix collisions were resolved by hand (for example `models` vs `models3`, `r1_trackg` vs `r1_trackg_20261125`,
`a4_preflight_20261211` vs `…i`). The hashes recorded for a row were searched as well (A4 manifests `aad9bb17…` and `5977d2ce…`,
dry-run receipt `ca281803…`, Qwen4 shard sha256s and the P.4 interpreter `8a652c48…`). Each hit was read in context. The rows were also
checked against these dependencies:
- **D.3c** (compute/20261213-10): staging `r1_tracks/d3c_smoke_20261213a|b` at `e277cf48`, A3/A5 staging, exam-x and harness `100dd560`.
  D.3c names none of the 62 rows. Its TASL paths are `r1_tracks/*`, `r1_trackp/venvs`, `r1_locks` and `exam-x`, and all of those are
  EVIDENCE or ACTIVE.
- **Budget pilot** (compute/20261213-13): gemma4_31b plus the frozen A5 Kev sidecar on Ada. A5 Kev is a LoRA adapter on
  Qwen3.5-4B-Base (`proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json`).
- **Batch** (compute/20261213-18): works in its own roots; none of the 62 rows.
- **Open card compute/20261213-15**: reads a table under `/work/dwong/htcondor_prep_20261114`.

Decision rule:
- **HOLD** when a PLAN row, signed note, record, receipt or open card cites or binds the row; when D.3c or the budget pilot needs it; or
  when its state or ownership cannot be established from the repository (protocol §3.3: "anything whose state is uncertain is left in
  place").
- **CLEARED** only for uncited, reproducible or superseded Paper B items.
- The **Reclassify** column marks rows that should not be SCRATCH at all.

## Result

| Host | CLEARED rows | CLEARED GB | HOLD rows | HOLD GB |
|---|---:|---:|---:|---:|
| Ada | 15 | 84.48 | 17 | 23.96 |
| TASL-2 | 2 | 0.15 | 4 | 3.78 |
| TASL-7 | 1 | 0.00 | 4 | 2.22 |
| deepthought | 4 | 22.06 | 15 | 84.89 |
| **Total** | **22** | **106.69** | **40** | **114.84** |

- **Largest cleared items.**
  - Ada `paperb_qwen4_20261206/models3`, 65.78 GB: Qwen4 development GGUF, public, every shard sha256-pinned on main.
  - deepthought `/ceph/dwong/cache`, 12.73 GB: purge with the tools' own commands only.
  - Ada `paperb_p4_20261127/uvcache`, 7.43 GB: hardlinked into the venv, so the space actually freed may be smaller.
  - deepthought `/ceph/dwong/envs`, 6.47 GB.
  - Ada Qwen4 `models` and `models2`, 4.55 and 1.99 GB.
  - Nine superseded pre-signature A4 attempt roots, 3.95 GB in total.
  - On Ada, 84.5 GB is cleared against 34 GB free (98% used).
- **30 rows are misclassified as SCRATCH: 19 EVIDENCE, 10 UNKNOWN, 1 ACTIVE.** These need correcting in the inventory before any
  reclamation round. The most important:
  - deepthought `/ceph/dwong/r1_prepare_20261025` holds the sweep-1 ledgers, the W2 read and the pinned audit venv/interpreter. Signed
    notes cite it.
  - Ada `a4_build_inputs_20261211l` and `a4_preflight_20261211i` are bound by the signed A4 note.
  - Ada `a4_predict_dryrun_20261211c` holds the passing R2-M2 dry-run that the signed A4 note requires; dry-runs `a` and `b` are earlier
    attempts under the same note.
  - Ada `paperb_p4_20261127/venv` and `uvpython` are bound by PLAN R1-D3B-ENV and R1-D3B-SIDECAR as the A5 sidecar interpreter.
  - Ada `paperb_p4_phase2_20261206/assets` is a dependency of the budget pilot.
  - TASL `r1_trackg_20261125` is bound by PLAN R1-T1-X-ENV.
  - TASL `r1_engineering` is the source of the T1-X host-check, G.5 and U2 records.
  - deepthought `/ceph/dwong/opt` holds the pinned Sweep-1 llama.cpp build.
  - deepthought `/work/dwong/htcondor_prep_20261114` is read by open card -15.
  - The 4 Dec offloads (`/ceph/dwong/offload-20261204` 42.77 GB, `/work/dwong/home-offload-20261204`) are undocumented and look like the
    author's own home offload. The pre-R1 dirs (`hf_cache`, `/ceph/dwong/work`, `dev_software`) are likewise author or other-paper data.
    Both groups are UNKNOWN, not SCRATCH.

## Per-row decisions

Sizes are decimal GB from the inventory. "Reclassify" is the class this note recommends Compute record instead of SCRATCH.

| # | Host | Path | GB | Decision | Reclassify | Reason / citation |
|---:|---|---|---:|---|---|---|
| 1 | Ada | `/data1/zli538/paperb_qwen4_20261206/models3` | 65.78 | **CLEARED** | — | Qwen4-35B-A3B Q4_K_M GGUF, development only. Public weights at `ggml-org/Qwen4-35B-A3B-GGUF@d41263c4`; all three shard sha256 are on main (`proposals/QWEN4_KEV_EXP1_PROTOCOL_20261206.md`, `reports/qwen4_kev_exp1_20261206/model-sha256.txt`). It is named only as server provenance in the Exp 3 dev reports (`qwen4_cifar10_exp3*/servers/*`, `launch_qwen.sh`). `QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md` says these are development experiments and not gate inputs. No signed note, PLAN row or open card names it. D.3c uses exam-x on TASL; the budget pilot uses gemma4_31b under `paperb_d3a_20261129/models` (EVIDENCE). Outputs stay in `exp2`/`exp3`/`exp3-r2` (EVIDENCE). Restore = re-download + sha check. |
| 2 | Ada | `/data1/zli538/paperb_p4_phase2_20261206/assets` | 11.43 | **HOLD** | ACTIVE | A5 base weights (`models/qwen3.5-4b-base`, `hf/hub`): `ASSETS=` in the D.3b env install/verify scripts (`reports/d3b_campaign_environment_20261208/captures/scripts/`). Cited by 136 A5/P.4 `complete.json` captures. **Budget pilot (compute/20261213-13) deploys the frozen A5 Kev sidecar on Ada**, a LoRA adapter on Qwen3.5-4B-Base (`proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json`). |
| 3 | Ada | `/data1/zli538/paperb_p4_20261127/uvcache` | 7.43 | **CLEARED** | — | uv download cache. No note, record or card names it, and nothing pins it. Precondition: `find /data1/zli538/paperb_p4_20261127/venv -lname '*uvcache*'` is empty. Use `uv cache clean --cache-dir …`. The venv was installed by hardlink, so it survives, but the space actually freed can be well below 7.43 GB. |
| 4 | Ada | `/data1/zli538/paperb_p4_20261127/venv` | 6.16 | **HOLD** | EVIDENCE | PLAN R1-D3B-ENV and R1-D3B-SIDECAR bind `/data1/zli538/paperb_p4_20261127/venv/bin/python` (sha256 `8a652c48…`, Py 3.12.10, torch 2.6.0+cu124) as the A5 sidecar interpreter. The budget pilot's A5 Kev sidecar on Ada needs it. Cited in 992 files on main and in AUTHOR.md and two cards on coord/coordinator. |
| 5 | Ada | `/data1/zli538/paperb_qwen4_20261206/models` | 4.55 | **CLEARED** | — | Qwen4-development model directory. The exact path is not cited anywhere on main, coord/coordinator or coord/compute (the only hits are prefix matches of `models3` and the inventory itself). No note binds it. Development only; public base weights. |
| 6 | Ada | `/data1/zli538/paperb_qwen4_20261206/models2` | 1.99 | **CLEARED** | — | Same as `models`: no citation on any branch, development only, no binding. |
| 7 | Ada | `/data1/zli538/a4_predict_dryrun_20261211c` | 1.11 | **HOLD** | EVIDENCE | This is the **passing R2-M2 train/dev dry-run** that the signed note `authorizations/c3_a4_predict_only_20261211.md` (R1-A4-PREDICT-ONLY) requires before production ("A failed check blocks prediction"). Receipt `ca281803…`, run_id `a4-predict-20261211a` (Compute 231 on coord/compute). It is the gate of a signed operation. |
| 8 | Ada | `/data1/zli538/a4_predict_dryrun_20261211b` | 1.11 | **HOLD** | EVIDENCE | Dry-run attempt under the signed R1-A4-PREDICT-ONLY note, 11 Dec 20:57Z, after the note was published. Prior attempt of a signed check; the preserved-attempt rule applies (journal in Compute 233–235). |
| 9 | Ada | `/data1/zli538/a4_build_inputs_20261211l` | 1.11 | **HOLD** | EVIDENCE | **Bound by the signed note** `c3_a4_predict_only_20261211.md` l.60: "immutable bundle is `/data1/zli538/a4_build_inputs_20261211l/inputs-20261211l`" (manifest `5977d2ce…` in PLAN and A4_SUPPLEMENTARY_20261212.md). |
| 10 | Ada | `/data1/zli538/a4_predict_dryrun_20261211a` | 0.57 | **HOLD** | EVIDENCE | Dry-run attempt under the signed R1-A4-PREDICT-ONLY note, 11 Dec 20:53Z. Same reasoning as dry-run `b`. |
| 11 | Ada | `/data1/zli538/paperb_p4_phase2_20261206/smoke-gridfix-20261207` | 0.57 | **HOLD** | EVIDENCE | Root of the grid-fix smoke that the record `reports/p4_phase2_grid_fix_20261207/RECORD.md` cites (l.26, l.108; captures on main). Its cost is a line in the P.4 phase-2 stage total (`p4_phase2_exports_20261207/EXPORTS.md` §5). |
| 12 | Ada | `/data1/zli538/a4_build_inputs_20261211k` | 0.53 | **CLEARED** | — | Pre-signature build-inputs attempt, superseded by `…l`, which the signed note binds. Named only in Compute's own engineering reports (219) and the closed card writer/20261211-02 (manifest `aad9bb17…`). No note, PLAN row or record on main cites it. |
| 13 | Ada | `/data1/zli538/a4_preflight_20261211i` | 0.51 | **HOLD** | EVIDENCE | **Bound by the signed note** `c3_a4_predict_only_20261211.md` l.115: `preflight_measurement_path: /data1/zli538/a4_preflight_20261211i/measurement-20261211i.json`. |
| 14 | Ada | `/data1/zli538/a4_build_inputs_20261211j` | 0.51 | **CLEARED** | — | Pre-signature build-inputs attempt (Compute 218), superseded by `k`/`l`. Not cited on main or coord/coordinator. |
| 15 | Ada | `/data1/zli538/a4_preflight_20261211f` | 0.49 | **CLEARED** | — | Pre-signature, values-free preflight attempt, superseded by `i`. Named only in Compute engineering reports; not cited on main or coord/coordinator. |
| 16 | Ada | `/data1/zli538/a4_preflight_20261211h` | 0.47 | **CLEARED** | — | As `f`. |
| 17 | Ada | `/data1/zli538/a4_preflight_20261211g` | 0.47 | **CLEARED** | — | As `f`. |
| 18 | Ada | `/data1/zli538/a4_preflight_20261211e` | 0.47 | **CLEARED** | — | As `f`. |
| 19 | Ada | `/data1/zli538/a4_preflight_20261211c` | 0.47 | **CLEARED** | — | As `f`. |
| 20 | Ada | `/data1/zli538/paperb_qwen4_20261206/repo-exp1` | 0.46 | **CLEARED** | — | Qwen4 Exp 3 development checkout. It appears only in a traceback inside `reports/qwen4_cifar10_exp3_20261206/pilot.log`; code is pinned by commit on GitHub. Precondition: `git worktree list` shows no linked worktrees. |
| 21 | Ada | `/data1/zli538/a4_preflight_20261211` | 0.45 | **CLEARED** | — | Pre-signature build-inputs STOP scene (Compute 197, runtime.json `a3cba915…`), values-free, no label read. Superseded; not cited on main or coord/coordinator. |
| 22 | Ada | `/data1/zli538/paperb_p4_20261129/fixed` | 0.40 | **HOLD** | — | Checkout bound by P.4 preflight records `reports/p4_labelfree_20261129/captures/preflight_record.json` and `p4_fix2_labelfree_20261129/captures/preflight_record.json`. |
| 23 | Ada | `/data1/zli538/paperb_p4_phase2_20261206/paper` | 0.36 | **HOLD** | — | P.4 phase-2 caller checkout (`caller=` in `p4_learning_fix_20261207/STOP_AND_RELAUNCH.md`; A5 predict-only `ps-snapshot.txt`). Cited by 13 records. |
| 24 | Ada | `/data1/zli538/paperb_p4_20261127/paper` | 0.36 | **HOLD** | — | P.4 phase-1 checkout. Its `pip_freeze_trackp-gpu.txt` (sha256 `50238e5a…`) is the lock of the PLAN-bound venv (`trackp_p4_20261127/ADA_P4_VENV_20261127_captures/setup.log` l.1–2); also cited by `d3b_image_route_20261130/REVIEW.md`. |
| 25 | Ada | `/data1/zli538/paperb_p4_20261129/relaunch_repo` | 0.32 | **CLEARED** | — | P.4 relaunch checkout. Not cited on main, coord/coordinator or coord/compute (only the inventory names it). Code pinned by commit. Precondition: no linked worktrees. |
| 26 | Ada | `/data1/zli538/paperb_p4_20261127/causal_src` | 0.11 | **HOLD** | — | Source of the `causal_conv1d` 1.7.0 CUDA extension built into the PLAN-bound P.4 venv (setup.log). Keeps the pinned venv rebuildable; 0.11 GB. |
| 27 | Ada | `/data1/zli538/paperb_p4_20261127/uvpython` | 0.08 | **HOLD** | EVIDENCE | **Interpreter of the PLAN-bound venv**: `venv/bin/python → uvpython/cpython-3.12.10…/bin/python3.12`, sha256 `8a652c48…` (`d3b_env_lock_20261208/RECORD.md` l.169, `captures/stageb-m4/interpreter.sha256`; R1-D3B-ENV). Removing it breaks the venv. |
| 28 | Ada | `/data1/zli538/a4_preflight_20261211d` | 0.07 | **CLEARED** | — | As `a4_preflight_20261211f`. |
| 29 | Ada | `/data1/zli538/paperb_p4_20261127/causal_wheel` | 0.03 | **HOLD** | — | Built wheel installed into the PLAN-bound venv (setup.log `+ causal-conv1d==1.7.0`). 0.03 GB. |
| 30 | Ada | `/data1/zli538/paperb_p4_20261127/harness` | 0.03 | **HOLD** | — | Pinned harness copy for the P.4/A5 runs: `HARNESS=` in the D.3b env scripts; 55 run scripts and records on main (A5 four-arm, L1/L2 replay, predict-only b); described as the "pinned harness" in the grid-fix record. |
| 31 | Ada | `/data1/zli538/paperb_p4_phase2_20261206/diag-out` | 0.0089 | **HOLD** | EVIDENCE | Receipt source for the "STOP/driver diagnostics (6 Dec)" line of the P.4 phase-2 stage cost (`p4_phase2_exports_20261207/EXPORTS.md` §5). |
| 32 | Ada | `/data1/zli538/paperb_p4_phase2_20261206/diag-out2` | 0.0089 | **HOLD** | EVIDENCE | Same as `diag-out` (EXPORTS §5 cites it as having no end receipt). |
| 33 | TASL-2 | `/home/dowling/r1_engineering` | 2.80 | **HOLD** | EVIDENCE | Source roots of many records on main: T1-X isolation host checks (`t1_tasl_x_hostcheck_*/records`), the T1 precheck, the AR-pin host check (`g1b_ar_20261122/*`), G.5 smoke/P11 runs (`g5_p11_engineering_20261128_rerun/tasl2`) and the U2 census results (`tasl_chain_20261122/*_U2_RESULT_*`). 728 files on main. Not a D.3c path. |
| 34 | TASL-2 | `/home/dowling/r1_trackg_20261125` | 0.95 | **HOLD** | EVIDENCE | **PLAN R1-T1-X-ENV** binds `/home/dowling/r1_trackg_20261125/venv_jax` (used in place; freeze `630ed6e1…`). Also cited by signed `authorizations/g1b_x_t1_tasl_20261126.md` and `c3_t1_labels_20261128_addendum_2.md`. Its `harness_*` dirs are git worktrees (MOUNTAINCAR_KIT git_refs). |
| 35 | TASL-2 | `/home/dowling/Agent_paper_B` | 0.15 | **CLEARED** | — | Old clean checkout at `b5a7aec` (Oct). Host-fact reports (`PORTAL_TRACKP_HOST_FACTS_20261026.md`, `OPS_O0_*`) record it as "not used for Track P work"; no note binds it. Precondition: clean, and `git worktree list` shows no linked worktrees. |
| 36 | TASL-2 | `/home/dowling/autoresearch_harness` | 0.03 | **HOLD** | — | Probably the main worktree (the `.git` holder) of the `r1_trackg_20261125/harness_*` worktrees. `MOUNTAINCAR_KIT_20261125_captures/git/git_refs.txt` lists `main 3c80b53 (/home/dowling/autoresearch_harness)` beside `…/r1_trackg_20261125/harness_etth1` and `harness_forestcover`. Removing it could orphan the worktrees of a PLAN-bound root; state uncertain. |
| 37 | TASL-2 | `/home/dowling/snap` | 0.0002 | **HOLD** | UNKNOWN | `~/snap` is snapd's per-user data directory, not project scratch. It is system-managed and 0.15 MB. |
| 38 | TASL-2 | `/home/dowling/r1_trackg` | 0.0000 | **CLEARED** | — | Empty or near-empty dir (12 KB). The exact path `r1_trackg/` is not cited anywhere; all `r1_trackg…` hits are `r1_trackg_20261125`. |
| 39 | TASL-7 | `/home/dowling/r1_engineering` | 1.26 | **HOLD** | EVIDENCE | As on TASL-2. TASL-7 roots back records on main: `metamaze_20261125/tasl7_cpu_stability_20261126` (593 refs), `g5_p11_engineering_20261128_rerun/tasl7`. |
| 40 | TASL-7 | `/home/dowling/r1_trackg_20261125` | 0.93 | **HOLD** | EVIDENCE | Same root as the PLAN-bound TASL-2 one (R1-T1-X-ENV; signed g1b_x_t1_tasl note covers the TASL pair). Worktree relationship as on TASL-2. |
| 41 | TASL-7 | `/home/dowling/autoresearch_harness` | 0.03 | **HOLD** | — | Same reasoning as on TASL-2 (possible `.git` holder for the `r1_trackg_20261125` worktrees). The Stage A review (`TRACKX_STAGEA_COOPERATIVE_REVIEW_20261101.md`) records it at `3c80b53c`. |
| 42 | TASL-7 | `/home/dowling/snap` | 0.0001 | **HOLD** | UNKNOWN | snapd per-user data directory, not project scratch (0.12 MB). |
| 43 | TASL-7 | `/home/dowling/work` | 0.0000 | **CLEARED** | — | Empty directory (4 KB). Not used by any note; R1-EXAM-STORAGE approves `exam-x/work`, not `~/work`. |
| 44 | deepthought | `/ceph/dwong/offload-20261204` | 42.77 | **HOLD** | UNKNOWN | Undocumented 4 Dec offload (no card, report or STATE entry). Its mtime (11:33) sits with `/ceph/dwong/cache` (11:30) and `/work/dwong/home-offload-20261204` (11:43), which looks like a manual home offload by the author. Live jobs use `/home/dwong/anaconda3` (HPO-REF workers, batch demo 13 Dec, the author's jepa job on dt2), so symlinks back into this offload are possible. Contents unknown; the author must confirm. |
| 45 | deepthought | `/ceph/dwong/hf_cache` | 19.13 | **HOLD** | UNKNOWN | HF blob cache, 27 files, mtime 9 Jul 2026, so it predates R1. Probably serves other papers (`MOVE_PLAN.md` skip list: "runbook §1 keeps large files on /ceph"). No Paper B note pins it, but it falls outside Paper B scope, like the other-paper roots Compute left UNKNOWN. |
| 46 | deepthought | `/ceph/dwong/cache` | 12.73 | **CLEARED** | — | Package/model cache created after 14 Nov (absent from the HTCondor-prep inventory). Not cited on any branch. **Precondition:** purge with each tool's own command (`pip cache purge`, `uv cache clean`, `huggingface-cli delete-cache`) and keep the directory itself, because `~/.cache` may be a symlink to it (4 Dec mtime matches the offloads). Before purging, check that no process has files open under it and that no venv symlink resolves into it. |
| 47 | deepthought | `/ceph/dwong/work` | 7.38 | **HOLD** | UNKNOWN | Author data from before R1 (mtime Jun 2026, carries POSIX ACLs). The 14 Nov HTCondor move left it untouched under the no-deletion rule (`htcondor_prep_20261114/moves/MOVE_LOG_NOTES.md`, question Q12). |
| 48 | deepthought | `/work/dwong/htcondor_prep_20261114` | 6.76 | **HOLD** | EVIDENCE | **Open card compute/20261213-15** reads `w2_3_rebuild_20261115/tables/c3_features_v3_20261115T232007Z/proposals.jsonl` (d0048567…) for comparison with the signed sweep-1 test receipt. Also cited by 67 files on main (HTCondor chain, `arms_a3_20261123/A3_RUN_20261123.md`, sweep-2 dry runs) and by the moves logs. |
| 49 | deepthought | `/ceph/dwong/envs` | 6.47 | **CLEARED** | — | Environment trees created 21 Nov, during the HTCondor/sweep-2 prep window. Not cited on main, coord/coordinator or coord/compute. No pinned interpreter resolves there: the pinned deepthought interpreters are `r1_prepare_20261025/venv` → `r1_prepare_20261025/python/cpython-3.13.15`, `arms_t0_20261123/venv` and `/home/dwong/anaconda3`. **Precondition:** `find` over the EVIDENCE roots on /work and /ceph finds no symlink into it, and no process uses it. |
| 50 | deepthought | `/ceph/dwong/deepthought_tasks_20261025` | 2.63 | **CLEARED** | — | Oct 25 bring-up staging containing a venv. Cited only in the HTCondor `MOVE_PLAN.md` skip list ("contains venv"). Sweep-1 records and the DT runbooks do not name it (they use `r1_prepare_20261025`, `opt`, `models`). **Precondition:** same symlink/open-file check as `envs`, plus `grep -r deepthought_tasks` over the `r1_prepare_20261025` configs returns nothing. |
| 51 | deepthought | `/work/dwong/arXiv-v1-polished-extended-preprint` | 2.62 | **HOLD** | UNKNOWN | Author manuscript data moved from /ceph during the author-approved 14 Nov HTCondor move (`moves/from_host/MOVE_BACKFILL.tsv`, manifest `060d63ed…`). This is the live copy; the original sits in the author-managed `_to_delete`. Not Paper B scratch. |
| 52 | deepthought | `/work/dwong/home-offload-20261204` | 2.26 | **HOLD** | UNKNOWN | Undocumented 4 Dec home offload, same set as `/ceph/dwong/offload-20261204`. Possibly live through symlinks from `/home/dwong`; the author must confirm. |
| 53 | deepthought | `/work/dwong/dev_software` | 1.77 | **HOLD** | UNKNOWN | mtime 3 Dec 2025, a year before R1, so it is the author's own tooling. Not Paper B scratch. |
| 54 | deepthought | `/ceph/dwong/r1_prepare_20261025` | 1.23 | **HOLD** | EVIDENCE | **EVIDENCE, not scratch.** `MOVE_PLAN.md` says it "holds the sweep-1 evidence (C3_sweep_append_only_summary/none, 288 ledgers) and the W2 read". `venv/bin/python` (→ `python/cpython-3.13.15`) is the pinned audit interpreter (A3 fit, HPO-REF audits). It was used as `AR_HARNESS_ROOT` on 12 Dec (test-release diag). Cited by 329 files on main incl. signed authorizations (C3_SWEEP1_LABEL_FREEZE, HPO_REF_*) and 4 cards incl. compute/20261209-01. |
| 55 | deepthought | `/ceph/dwong/opt` | 0.94 | **HOLD** | EVIDENCE | Holds the **pinned llama.cpp build** of the deepthought Sweep 1 (`build-gcc13/bin/llama-server`, `version 0.7.0-dev (build 1, commit 620d222)`; `DT_SWEEP1_READINESS_20261026.md`, `DEEPTHOUGHT_SWEEP1_RUNBOOK.md`, `BATCH_B_25OCT_HANDOFF.md`). `MOVE_PLAN.md`: "contains the pinned llama.cpp build". A rebuild is not guaranteed byte-identical. |
| 56 | deepthought | `/work/dwong/current-main-20261125` | 0.23 | **CLEARED** | — | Superseded checkout. Not cited on any branch. Precondition: clean, and no linked worktrees (`git worktree list`). |
| 57 | deepthought | `/ceph/dwong/ots_env` | 0.03 | **HOLD** | UNKNOWN | A venv tree from 13 Oct that no Paper B note, report or card names. The name matches no Paper B component, so it probably belongs to another project (0.03 GB). |
| 58 | deepthought | `/ceph/dwong/r1_bringup_20261025` | 0.0042 | **HOLD** | EVIDENCE | The "Raw batch" of `reports/LLAMACPP_PROBE_DT_20261025.md` (l.55); `MOVE_PLAN.md`: "engineering bring-up record". 4 MB. |
| 59 | deepthought | `/work/dwong/gridka_route_20261130` | 0.0002 | **HOLD** | EVIDENCE | Cited by the D.3 preflight records and reviews (`d3_preflight_retry_20261130/RECORD.md`, `REVIEW.md`; `d3_preflight_v100s_20261130/*`; `d3_gridka_route_20261130/job_760177.ad`). |
| 60 | deepthought | `/work/dwong/ceph_maintenance_20261022` | 0.0002 | **HOLD** | — | Operations log of the 22 Oct Ceph maintenance (listed in `htcondor_prep_20261114/raw/host_facts_B.txt`). Not cited as evidence, but at 0.17 MB there is nothing to gain from removing an audit trail. |
| 61 | deepthought | `/work/dwong/compute_htcondor_cleanup_20261128` | 0.0000 | **HOLD** | — | Log of an earlier Compute cleanup (14 KB). Removal logs are the audit trail that protocol §3.3 requires; there is nothing to gain from removing it. |
| 62 | deepthought | `/ceph/dwong/arXiv-v1-polished-extended-preprint` | 0.0000 | **HOLD** | UNKNOWN | 47-byte **symlink back** to `/work/dwong/arXiv-v1-polished-extended-preprint`, created by the 14 Nov author-approved move ("moved … with symlinks back", MOVE_LOG_NOTES). Removing it breaks the old path to author data. |

## Conditions on the CLEARED items (for Compute, §3 step 3)

1. Remove one item at a time and log host, path, size and UTC time. Use `git worktree remove` for registered worktrees. Purge caches
   with the tool's own command (`uv cache clean --cache-dir`, `pip cache purge`, `huggingface-cli delete-cache`); never use `rm` on a
   cache directory that `~/.cache` may point to.
2. Before each removal, check three things: no process has files open under the path (`lsof +D` or `fuser`); no symlink in a HOLD,
   EVIDENCE or ACTIVE root resolves into it (`find <roots> -lname '*<basename>*'`); and, for checkouts, the tree is clean and
   `git worktree list` shows no linked worktrees. Any positive result turns the item into HOLD and goes back to the coordinator.
3. Measure free space before and after each removal. The uv cache shares inodes with the P.4 venv, so its `du` size overstates the
   space that will actually be freed.
4. Ada's root filesystem is the only pressure point (34 GB free). Clear `models3`, then the rest of the Ada list, before anything on
   deepthought. Nothing on TASL-2 or TASL-7 is worth reclaiming this round (0.15 GB).

## Open questions for the author (not decided here)

- **4 Dec offloads.** What are `/ceph/dwong/offload-20261204` (42.77 GB) and `/work/dwong/home-offload-20261204` (2.26 GB)? Does
  `/home/dwong` (for example `anaconda3` or `.cache`) still point into them? They stay in place until the author answers.
- **Pre-R1 and other-paper directories on deepthought.** `hf_cache`, `/ceph/dwong/work`, `dev_software`, `ots_env` and the moved
  `arXiv-v1-polished-extended-preprint` are the author's to keep or remove, as with `_to_delete`.
