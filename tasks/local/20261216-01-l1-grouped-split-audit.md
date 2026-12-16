# local/20261216-01 — P0 FIRST · L1 grouped development split, provenance and leakage audit (tier 1/2)

Source: runbook §4F "Establish independence" and "Rank candidates on development data"; docs/r1/reports/p3_split_20261121/P3_SPLIT_20261121.md; split file sha256 b5967dd7…; ablation inventory + correction
addendum (coord/compute reports/20261213-12, -19). This is the input three other cards wait for.

1. Root manifest, train + dev only (nominal T0: six train + three dev starts per task): task and underlying dataset, split seed, training seed, start config, parent run, checkpoint/optimizer hashes where they
   exist, pre-action performance, proposer and audit seed namespaces, sweep, memory mode, descendants, fold. Group linked roots first: both sweeps, both modes, sibling checkpoints, revisions and forks of one
   start stay together. Note the shared OpenML family and alternate dataset names.
2. Overlap matrix for every existing model/constant (Sweep 1 Kev, pooled A5 Kev-4B, A3 LightGBM, G2 constants for A2 and LADDER, Track P SFT): roots used for SFT, normalization, early stopping, calibration,
   threshold fitting and selection, against train / validation / calibration / test roots. Report each leak; do not repair silently.
3. Three grouped folds inside each task. Publish actual counts: independent roots, edits, measured outcomes per action (skip / run+discard / run+keep) = action support, frozen out-of-fold forecasts available per model.
4. One verdict line per planned use (§4A donors, §4F selectors, M1 roster): supported, supported with limits, or unsupported + reason.

Reader contract (compute/20261213-19): apply the train/dev allowlist BEFORE decoding rows; approved split-restricted reader; record the checkout; never open test, evaluation, gate, C1, predict-only or T1 files;
never edit the 11 pinned release files. Data are on deepthought. If you cannot run there, push the script + synthetic-fixture tests and hand it to Compute in your report (`for: compute`).
Done when: manifest, fold file, overlap table, counts and the collector with tests are on one branch, with SHA-256 values. No model fitting in this card. Deliver the counts first if the rest takes longer.

**Rules for this card.** R1-BC-THREE-TIERS: tier 1/2 work needs no Science review, no signature and no formal review loop; run the affected tests and
report. Anything meant to support a paper claim is tier 3 and waits for its Science stage. No new worktree (321/32, additions frozen) and no local branch:
use the slot named in STATE.md "Slots" after you confirm your own release and run `tools/worktree_budget.py --check-reuse`. Push detached HEAD to the remote
task branch. Deliver partial results as soon as they exist. If this card blocks, report the blocker once and take the next card in the same round.

## 16 Dec addendum — fields the §4A design now needs (blanks Local.GROUPS and Local.SUPPORT)
Read §3 and §9 of reports/20261216-4a-design-ruling.md. Add for the 181-row roster: rows per cell and per parent INCLUDING zeros (task × proposer/decoding × memory mode × structural/local × worker half 1–10/11–20), the same after collapsing worker halves,
the hold-one-parent-out check (≥ 2 remaining donor parents per lookup), the list of every legally reachable live cell with ≥ 2 parents or not, prompt/history metadata and masked dropped-line availability, and reconciliation of the two different 371-row populations.
These counts alone decide the primary contrast (aligned − donor, or aligned − history-only). Report counts only: no gain, no forecast ranking. An unverified count is "unverified", not "failed".
