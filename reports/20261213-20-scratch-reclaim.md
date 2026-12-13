# `compute/20261213-20` — remote SCRATCH reclamation: cleared rows, preconditions and HOLDs

**Result: 13 of 15 Ada rows and 2 of 4 deepthought rows removed; 3 cleared checkouts and 1 deepthought
row held by §3 preconditions; one deepthought row held on a classification discrepancy.**
Base `origin/main` `737ca469d`; clearance `SCRATCH_CLEARANCE.md` (main `737ca469d`, sha256 `b171bf73…`);
protocol `R1-REMOTE-STORAGE-PROTOCOL`. No evidence, ACTIVE or HOLD row was touched.

## 1. Ada — 13/15 removed, 78.21 GB freed

Log `evidence/ada-reclaim.log`, driver `evidence/ada-reclaim-ada-b.sh`, `ALLDONE`.
`df` before `2,234,689,097,728` B → after `2,312,897,736,704` B (**+78.21 GB**). The nominal cleared
figure was 84.48 GB; the gap is the `uvcache` hardlink shortfall (7.43 GB nominal, 1.40 GB actually
freed), as the clearance predicted.

Removed: `paperb_qwen4_20261206/models3` (65.78 GB), `…/models` (4.55), `…/models2` (1.99),
`paperb_p4_20261127/uvcache` (1.40 freed via `uv cache clean`), `a4_build_inputs_20261211k/j`,
`a4_preflight_20261211`, `…c`, `…d`, `…e`, `…f`, `…g`, `…h`. Each logged with path, bytes, UTC time,
`EXTERNAL_HITS 0` and `df` before/after.

**Held (2):**
- `paperb_qwen4_20261206/repo-exp1` — **4 untracked Paper B files would be deleted**:
  `docs/r1/proposals/qwen4_cifar10_pilot_20261206/`, `r1/c3/train/kev_distill_pilot.py`,
  `r1/scripts/qwen4_cifar_pilot.py`, `r1/scripts/qwen4_kev_infer.py`; it also shares a Git directory
  with five linked worktrees.
- `paperb_p4_20261129/relaunch_repo` — clean, but its Git directory also holds the
  `paperc_eint_20261129/paper` worktree; §3's "no linked worktrees" check fails.

## 2. TASL-2 and TASL-7 — nothing removed

- TASL-2 `/home/dowling/Agent_paper_B` — clean at `b5a7aeca`, but `git worktree list` shows six
  checkouts, including four under the EVIDENCE root `r1_engineering`. **HOLD** (would orphan linked
  worktrees).
- TASL-2 `/home/dowling/r1_trackg` — already absent (nothing to remove).
- TASL-7 `/home/dowling/work` — already absent.

## 3. deepthought — 2/4 removed; 1 precondition HOLD; 1 classification discrepancy

Detached job `tmux:scratch-reclaim-dt-20261213a`, pane_pid `3779375`, log
`/ceph/dwong/scratch_reclaim_20261213a/reclaim.log`, completed `19:48:39Z` (`ALLDONE`).

- `/ceph/dwong/envs` — **removed**, 6,473,809,851 B; `df` +5.35 GB (Ceph delayed release). No open
  files, no symlink into it, no pinned interpreter, no live process.
- `/ceph/dwong/cache/apptainer` — **purged with `apptainer cache clean --force`** under
  `APPTAINER_CACHEDIR`, directory kept. `du` 12.73 GB → 11.0 GB (1.7 GB); the remaining entries are
  the blob store and were not removed by the tool. `/home/dwong/.apptainer/cache` still resolves into
  the kept directory. `df` did not move measurably at the time (Ceph reporting).
- `/ceph/dwong/deepthought_tasks_20261025` — **HELD, classification discrepancy.** The clearance
  marked it CLEARED as "Oct 25 bring-up staging containing a venv", but the tree contains other-paper
  outputs: `exp_e2x/`, `exp_hcp/` (`pmt_frontend_v2_final.png`, `noise_module_tutorial.ipynb`,
  `NPML/`, `2026-09-02_md_sweep/`), `ms/figures/` (`p5_ks_pvalue_vs_k.jpg`,
  `paper2_nfpa_demo_results.png`, `studyA_overview.pdf`), `phase1-4/` (`FITS.jsonl`, `Sref/`,
  `QUALIFICATION.json`). Under protocol §3.3 this is not Paper B scratch and its owner cannot be
  established; it must stay in place pending a coordinator/author reclassification.
- `/work/dwong/current-main-20261125` — clean at `5d4f1b09`, but its Git directory holds five linked
  worktrees (`s2_audit_20261122/paper`, `rel-baseline-1402`, `rel-sweep1-compat-20261122`,
  `s2_diag_ab79`, `test_release_20261212/paper`). **HOLD.**

## 4. Inventory reclassification (30 rows)

`evidence/reclassification-30.tsv` and `evidence/inventory-classified-v2.tsv` apply the clearance's
`Reclassify` column to the 296-row inventory: 19 → EVIDENCE, 10 → UNKNOWN, 1 → ACTIVE. Updated totals:
169 EVIDENCE / 1,669.9 GB, 6 ACTIVE / 11.7 GB, **32 SCRATCH / 108.0 GB**, 89 UNKNOWN / 769.7 GB.

## 5. What the next round should check

1. Coordinator: confirm the `deepthought_tasks_20261025` discrepancy (do not clear it as SCRATCH
   without an owner).
2. The three held checkouts can be released only after their untracked files are preserved and the
   linked-worktree relationship is resolved; `repo-exp1`'s four untracked Paper B files are the
   immediate risk.
3. A second `apptainer cache clean` pass or a decision on the remaining 11.0 GB blob store.
4. No job remains active on Ada, TASL-2, TASL-7 or deepthought from this task.

## 6. Decided alone

Held every item whose §3 precondition failed rather than forcing the clearance: dirty/linked
checkouts, and the other-paper tree. Used `apptainer cache clean` rather than `rm` on the cache, and
kept the directory so `~/.apptainer/cache` still resolves.

## 7. Evidence hashes

`SHA256SUMS` in this directory covers the Ada/deepthought logs, the two drivers, the clearance copy,
the reclassification tables and the inventory v2.

**Record completion.** The three logs are force-added (`*.log` is gitignored). Each was fetched from
its host after the first commit, and each matches the hash already recorded in `SHA256SUMS`:
`ada-reclaim.log` `f886760c…`, `deepthought-reclaim.log` `227de528…`, `deepthought-wrapper.log`
`86a27b2f…`. `shasum -a 256 -c SHA256SUMS` passes on the committed tree. No re-run occurred.
