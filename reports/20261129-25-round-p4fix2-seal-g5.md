# Compute round — P.4 second-guard preflight PASS (reviewed); P.4 phase 1 sealed; G.5 `mlab_imdb` 162/320

**Tasks:** `compute/20261129-15` items 1–2, `compute/20261129-14` (`kev-4b` end/seal), `compute/20261129-13`
item 2 (transfer route), `compute/20261126-06` with `compute/20261128-24` (G.5 main run), `compute/20261128-21`
(pool cadence). **Base:** `origin/main` `3c77d2d2e9f33f4c1a9272af40e69fcc8cb313e1`; the preflight base is
`421559da246170f3dcc53a815f5151b58821d6fb` (the second guard fix). **Report branch:**
`coord-compute-report-20261129-25`.

**Result: no evidence STOP and no duplicate submission.** The corrected label-free P.4 second-guard preflight
**PASSed** on Ada and a fresh review returned **ACCEPTED WITH MINORS**; the two minors are applied. `kev-4b`
attempt-3 is **sealed** (`exit 0`, `stop: null`, 2.3719 GPU-h), so **P.4 phase 1 has no running arm** and the
`compute/20261129-14` freeze condition is met. G.5 `mlab_imdb` `audits-wave2` is at **162/320** rows; its next
node is not started. No HTCondor job was submitted (the pool advertises no GPU slot).

## `compute/20261129-15` item 1 — P.4 second-guard label-free preflight

| Item | Value |
|---|---|
| Deliverable | `compute/20261129-15-p4-fix2-preflight` @ `cde7140345d7087f3b5e92d9a40854975b863edb` |
| Base | `421559da` (R1-P4-GUARD-FIX-2 second fix) |
| Signed pin cloned | `67292ac46a7d21a0bcd5a9434b344c5d27ea2531` (the spec's `paper.commit`) |
| Driver | `docs/r1/reports/p4_fix2_labelfree_20261129/preflight.py`, sha256 `e6cfcfc599afd93e9d5111b881c41b64cfc2d491466f4c117d3298f1e13dd0c1` |
| Record | `captures/preflight_record.json`, sha256 `d4d7e6fc57a9f751e4edc4ca3c25b0d4474a3d87335c2c274a68257ac593bf90` |
| Run | Ada `ucrtasl`, card 2 `GPU-f439cca8…`, `gpu2.lock`, 13:53:58Z–13:57:47Z, 228.7 s, empty card at start/end |
| Result | `PASS`; `label_read=false`, `sft_step=false`, `gpu_training=false`, `table_loaded=false` |

The real `trackp.py sft-data` entry was run with `sft_data.load_table` stubbed, so each call stops at the
published-authority guard before any table/label read. Eight cases assert their **reason**:

| Case | Outcome |
|---|---|
| published main at call (synthetic + real route) | PASS to label boundary |
| additions-only PLAN move after clone, stale tracking ref (synthetic + real route) | PASS |
| changed classification byte | REFUSED: `differs from evidence authority: results/r1/evidence/C3_sweep_classification_20261028.json` |
| deleted pinned PLAN line | REFUSED: `removed or changed a pinned P.4 PLAN line` |
| changed signed freeze record | REFUSED: `differs from evidence authority: docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md` |
| unreachable origin | REFUSED: `P.4 could not fetch published origin/main` |

The clone's tracking ref stayed `3c77d2d2…` in all eight calls while the fixture publisher's `main` moved to
`8b16ca08…` (additions-only) and varied per refusal case. The guard code hashes match base `421559da`:
`dataset.py 733f9cc9…`, `trackp.py a906ae45…`, `p4_lib.py a72edf30…`.

**Review.** First review (`compute/20261129-15-p4-fix2-review` @ `eb553c32`) was **NOT ACCEPTED**: the
`changed_freeze_record` case was committed on top of the PLAN-deletion case, so its refusal reason was the PLAN
error. Fixed in `5b528429` (freeze case rebased on the additions-only commit, every refusal reason asserted,
card census fails closed) and re-run as attempt `-g`. Re-review
(`compute/20261129-15-p4-fix2-review-2` @ `72512ac5`) is **ACCEPTED WITH MINORS** at reviewed tip `b0754c4b`;
the two wording minors are applied at the final tip `cde71403`, which changes only the record text. The `-f`
captures are superseded and are not evidence for the freeze case; attempts `-a`…`-e` are recorded engineering
iterations (job dir existed, argparse, `AR_HARNESS_ROOT`, publisher worktree, fixture fast-forward).

**Tests.** The branch is docs-only: `git diff --stat 421559da...cde71403` is eight files under
`docs/r1/reports/p4_fix2_labelfree_20261129/`; no `r1/` code changed, so the `r1/tests` suite does not apply.
The driver compiles (`py_compile`); all five captures pass `sha256sum -c captures/SHA256SUMS`.

## `compute/20261129-14` / `-13` — P.4 phase 1 complete: `kev-4b` sealed

| Item | Value |
|---|---|
| tmux / job dir | `p4-p1-kev4b-20261129-d`; `/data1/zli538/…/kev-4b/20261129T094524Z-3297221-e59853` |
| Card / stage | 2 `GPU-f439cca8…`; stage `ada-6b`; base `8757d8e1` |
| End | 12:07:43Z, `exit 0`; 8,667,258,880 B `out.tar` |
| Transfer | Ada→Mac→deepthought, `sha256sum -c`: `VERIFIED`; resumed from the recorded offset; **≈2.2 MB/s**, finish 13:51Z (not ~7 h) |
| Seal | `attempt-3`, `sums: verified`, `identity_verified: true`, `stop: null`, card exclusive, sealed 13:53:42Z |
| Receipt | `/ceph/srv/dwong/paperb/trackp_p4/trackp-p4-p1-20261122-a/kev-4b/attempt-3/SEAL_RECEIPT.json`, sha256 `af34c67198fd4e4ddd2c91c0f3299d84a063e443e0ccf6c3526caa71d9b18e14` |
| Charge | **2.3719 GPU-h** (`launcher_wall_clock_s` 8538.714, exit 0) |

**P.4 no arm running** at 12:07:43Z; `kev-4b` was the last arm. Phase-1 current-run accounting: **12 seal
receipts, 10.4173 GPU-h** (8.0454 before this attempt + 2.3719), below the 40 GPU-h reporting threshold. The
seal script's threshold block prints 13.5173 GPU-h because it sums every P.4 run id (probe runs included); the
phase-1 figure is the 10.4173 above. The coordinator may lift the `compute/20261129-14` freeze.

## `compute/20261129-15` item 2 — E-INT census review

Already complete from the prior round: deliverable `compute-eint-dev-census-20261129` @ `bf520e83`
(12/12 cells); independent review `compute-eint-dev-census-review-20261129` @ `28f6f52a`, **ACCEPTED WITH
MINORS**, the one wording minor applied at `bf520e83`. It waits only on coordinator publication. No new work
this round.

## G.5 main run — `mlab_imdb`

| Item | State at 14:00Z |
|---|---|
| tmux | `g5-a2-mlab-imdb-20261129` on TASL-2, pane pid `2278142` |
| Progress | **162 of 320 rows** (`u016`, 51 %); `NODE_EXIT` not written |
| Next | on `NODE_EXIT=0`: read `wave_checks_wave2.json`; if `stops: []`, start `mlab_ogbn_arxiv` `audits-wave1` from base `2178bc6e`, server record `8069cc55…` |

The audit runs at ≈1.2 rows/min; the next node is several hours out and is **not** launched this round. TASL-7
proposer server remains alive; no new submission.

## D.3 HTCondor preflight cadence

Read at 13:40Z from deepthought: 934 CPU slots advertised, **0 GPU slots** (`CUDADeviceName` is `undefined` on
all 934; no A100/L40S/V100S slot), `condor_q` for `dwong` has 0 jobs. There is no startable GPU, so no request
was submitted and no request was edited. The next cadence read is due ≥16:40Z. The D.3a route is Ada under
revision 7 and waits on the author's P9, not on the pool.

## Blocked / waiting

| Item | Blocker / dependency | Owner |
|---|---|---|
| P.4 re-sign round after the preflight | local re-pins the Ada spec/note to the launch commit carrying `421559da` (or its descendant); compute signs once | local → compute |
| Phase 2 / A5 SFT | re-signed P.4 note published | author / coordinator |
| D.3a (`compute/20261129-06`) | rev-7 freeze + author P9; production run ID unused (R1-D3A-RUNID-HOLD) | author / coordinator |
| G.5 `mlab_imdb` wave checks / `mlab_ogbn_arxiv` | `audits-wave2` completes | compute |
| G.5 P11 TASL-2, houseprice, four addenda | G.5 main run holds TASL-2 CPUs 0–7 and the TASL pair | G.5 main end |
| E-INT census record publication | coordinator publishes after the accepted review | coordinator |
| D.3 HTCondor preflight | pool advertises no GPU slot; next read ≥16:40Z | compute cadence |

## Journal, tests and rows

- New journal records: intent + submitted for `p4-fix2-labelfree-20261129-f` and `-g` (card 2/4); no other
  remote submission. Reused `p4-p1-kev4b-20261129-d` and `p4xfer-kev4b-20261129-e`; no duplicate transfer.
- No repository code changed under `r1/`; no `r1/tests` suite applies to the preflight or the seal.
- **Rows (g) acknowledged:** no request was edited to get a slot; no sealed/test/evaluation value was read; no
  other user's process was touched; no `main` push; no deletion.

**Decided alone:** to run attempt `-g` on empty card 2 when card 4 had another user's process (`jzhan744`) —
same Ada GPU model, empty-card rule kept; to treat `-f` as superseded rather than editing its captures; to
report the phase-1 figure from the 12 run-id receipts (10.4173) and name the seal script's all-runs total
separately.

## Exact next-round sequence

1. Re-read `origin/coord/coordinator`; take a new card if one exists. Otherwise continue G.5: at `NODE_EXIT=0`
   run/read `wave-checks --node mlab_imdb --wave 2`; on `stops: []` start `mlab_ogbn_arxiv` `audits-wave1`.
2. Pool read ≥16:40Z; submit the D.3 preflight only on a startable GPU slot.
3. When local reports the re-pin, verify the spec/note and sign the one re-sign round; then phase 2 / A5 SFT can
   start after publication.
4. D.3a stays blocked on P9; E-INT waits on coordinator publication.
