# local/20261216-01 — P0 · L1 grouped development split, provenance and leakage audit (tier 1/2)

for: coordinator / compute

## Stated before the work

- **Task ID.** `local/20261216-01` (P0 first; queue order from `origin/coord/coordinator:STATE.md` at
  `563c2d4ec5fb4682a2363491b865cb101b376f00`).
- **Pause and holder.** Owner restart is active in the fetched `STATE.md`; holder file `COORDINATOR` names
  Claude Code session `76a2b79d-65d0-4c04-a0d3-d6927049c233` (basis: owner restart of 16 Dec and
  `coordinator.md` on `main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`). No other holder was found.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`;
  `origin/coord/coordinator` `563c2d4ec5fb4682a2363491b865cb101b376f00`;
  `origin/coord/local` `5de9affffd1185e6ab59d677d4e60a650105507b`.
- **Inputs read.** Published `canon/SCIENTIFIC_AUTHORITY.md`, `canon/README.md`, `canon/LOCAL_BRANCHES.md`,
  `canon/WORKTREES.md`, `canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
  `canon/agents/local_worker/SOUL.md`, the ICML runbook, `BATCH_EXECUTION.md`, the Paper B ICML evidence
  handoff, PLAN §10 rows, the three Local cards, `P3_SPLIT_20261121.md`, the scope review
  `ABLATION_INVENTORY_SCOPE_REVIEW_20261213.md`, the `compute/20261213-12` report/inventory and its
  `compute/20261213-19` correction addendum. No label, test, evaluation, gate, C1, predict-only or T1 file
  was opened.
- **Next action stated before the work.** Build the split-restricted T0 train/dev collector with synthetic
  fixtures (allowlist-before-decode, approved label reader, grouped roots, three folds, overlap table,
  action support, verdicts), push it, and hand the deepthought run to Compute with exact paths and pins
  because Local has no SSH and the data live on deepthought.

## Result (five lines)

- **Delivered (code + synthetic tests on the remote task branch; actual deepthought counts handed to Compute).**
  Task branch `local-20261216-01-grouped-dev-audit` @
  `5469d1f7047dc2d1b5dea919ec3ecf91962be3f6` (tree `87bf710c5614961498438d31d8899f78e4a7a9fa`), base
  `origin/main` `bb4ab18d3`; pushed fast-forward and advertised SHA verified
  with `git ls-remote --refs`. Two files added: `r1/c3/grouped_dev_audit.py` (sha256
  `6383624d761519bf584b030d9dd8a1cc97429b0215439d41d06817f3c6578d03`) and
  `r1/tests/test_grouped_dev_audit.py` (sha256
  `3dd2799a105434cf8aab86d14f5199903fc114f36957ee8c3d112bea28202c9d`). No existing file, pinned release
  file, PLAN row or branch changed; no local branch was created.
- **Reader contract implemented.** The collector applies the P3 v1 (`b5967dd7…`) T0 train/dev allowlist
  before decoding a proposal-table line: disallowed lines are skipped by a metadata-only instance regex
  and are never `json.loads`-decoded; no count or value of them is emitted. Labels are read only through
  `release.traindev_labels` with the pinned receipt SHA-256 and re-checked for train/dev membership,
  no evaluation fields/seeds and no P3 test instance. `guard_table` runs before the proposal table is
  opened. Forbidden path names (`test`, `evaluation`, `r1_sealed`, `a5-predict-only`, test/evaluation
  label names) fail closed. The split file, checkout HEAD, receipt, label-block, table and build metadata
  SHA-256 values are recorded in `manifest.json`/`counts.json`.
- **Audit output schema.** `collect` writes exclusively to a new directory: `manifest.json` (root groups,
  task/underlying dataset and alternate OpenML names, shared OpenML family, instance/split/training seed,
  both sweeps and both modes grouped per root, pre-action performance from the lowest-budget row,
  proposer/audit seed namespaces, null parent/checkpoint/optimizer with the T0 reason, descendant/linked
  edit groups, action support), `folds.json` (three deterministic grouped folds per task over the 9
  permitted roots; linked campaigns share a root fold), `overlap.json` + `overlap.tsv` (stages SFT,
  normalization, early stopping, calibration, threshold fitting and selection against P3 train/dev/test
  and planned fold validation roots, plus disclosed leaks), `counts.json` (independent roots, edits,
  measured/known vs unknown action outcomes for skip/run+discard/run+keep, label kinds, frozen OOF
  forecast availability), `verdicts.json` (one line each for §4A donors, §4F selectors, M1 roster),
  and `OUTPUTS.json` with file SHA-256 values.
- **Tests.** Focused synthetic-fixture lane in the new Python 3.14.5 / NumPy 2.5.5 / SciPy 1.18.1 /
  threadpoolctl 3.8.0 / pytest 9.2.0 venv:
  `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_grouped_dev_audit.py` →
  **5 passed, 0 failed** (0.68 s). The fixtures check grouping across both sweeps/modes, folds, action
  support counts, label-free/secret-free output, allowlist-before-decode (malformed disallowed line
  skipped; malformed allowed line refused), forbidden path refusal, receipt refusal (evaluation rows),
  guard refusal, input hashes and no-overwrite. No full suite was run: this is a new module with target
  tests and no existing code changed (Tier 2, R1-BC-THREE-TIERS).
- **Review verdict.** Tier 1/2: no Science review, signature or formal review loop required; technical
  acceptance is Coordinator's. No defect found in local fixture checks. **Actual T0 counts are not yet
  produced** because deepthought is not reachable from Local; handoff below is the blocker and next action.

## Files, hashes and branch

| Item | Value |
|---|---|
| Task branch | `local-20261216-01-grouped-dev-audit` |
| Branch tip | `5469d1f7047dc2d1b5dea919ec3ecf91962be3f6` |
| Branch tree | `87bf710c5614961498438d31d8899f78e4a7a9fa` |
| Collector sha256 | `6383624d761519bf584b030d9dd8a1cc97429b0215439d41d06817f3c6578d03` |
| Tests sha256 | `3dd2799a105434cf8aab86d14f5199903fc114f36957ee8c3d112bea28202c9d` |
| P3 split pin | `b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569` (v1) |
| Proposed slot used | `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` @ `5469d1f7047dc2d1b5dea919ec3ecf91962be3f6` (clean, detached; reused after prior release and `--check-reuse` pass) |
| Report slot | `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` (clean, detached, based on `origin/coord/local` tip) |

## Compute handoff (for: compute)

Run from a clean checkout of the accepted task branch commit
`5469d1f7047dc2d1b5dea919ec3ecf91962be3f6` on deepthought, recording that HEAD (the collector records it):

```sh
python -B -m r1.c3.grouped_dev_audit collect \
  --sweep1-table /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table \
  --sweep1-release /work/dwong/s2_release_20261123/release_sweep1_traindev \
  --sweep1-receipt f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1 \
  --sweep2-table /work/dwong/s2_audit_20261122/table \
  --sweep2-release /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --sweep2-receipt de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c \
  --out /work/dwong/paperb/grouped_dev_audit_v1/attempt-01
```

- Compute chooses/verifies the external output directory (must not exist); nothing is written to Git or the
  Mac for the formal run. Only the receipted train/dev label partitions and the two mixed proposal tables'
  allowlisted train/dev rows are read; no test/evaluation/gate/C1/predict-only/T1 file is opened.
- The published table pins expected by the collector are `b713c423…` (sweep1 proposals) and
  `379b17ca…` (sweep2 proposals), receipts `f06e37a9…`/`de95b218…`, label blocks `6a6327a3…`/`7487b627…`;
  the collector records the actual hashes and guard reads. If `guard_table` or a receipt refuses, STOP that
  run and report the refusal; do not use a relaxed reader.
- Deliver the five outputs plus `OUTPUTS.json` (manifest, folds, overlap table, counts, verdicts) to the
  Coordinator. Expected nominal T0 universe: 8 tasks × 9 train/dev roots (6 train + 3 dev) = 72 independent
  roots; the collector reports actual counts and missing roots rather than filling them. The disclosed
  `trackp_sft/v1` overlap is expected to reproduce
  the published [5, 7, 6, 5, 6, 5, 6, 5] test-root counts; it is reported as a disclosed leak, not repaired.
- After Compute returns the outputs, card `local/20261216-03` A/B can use the folds/counts; card 03 B's
  out-of-fold forecast inventory is expected to be empty for existing frozen models unless refitted inside
  folds. No model fitting or scoring is part of this collector.

## What happens next / state

- **Coordinator:** accept the technical delivery, keep the task branch until acceptance collects any
  inherited temporary local name (none created; report branch is `coord/local`); record the handoff to
  Compute. No main publication requested by Local; publication belongs to the Coordinator.
- **Local next in same round:** `local/20261216-03` part C (M1 adapter contract), then `local/20261216-02`
  (LeadingOnes CPU acceptance), then `local/20261216-03` A/B. D.3c stays P2 and untouched.
- **Active jobs:** none started; no remote job/submission/billing ID was created or changed by Local.
  Existing Compute/remote jobs are untouched.
- **Slot state on release:** task slot path above is clean at full SHA `5469d1f7047dc2d1b5dea919ec3ecf91962be3f6`
  with no dependencies on the remote data (Compute run is independent); it is reused detached for the next
  Local card in this same round. Report slot is clean at the pushed `coord/local` commit. No local branches
  were created (20/20 maintained).
