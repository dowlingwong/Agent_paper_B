# `compute/20261215-99` — R1-WORKTREE-LIMIT freeze compliance and Compute worktree inventory TSV

**Task ID, base SHA and next action stated before work.** Task `compute/20261215-99-worktree-freeze`
(card on `origin/coord/coordinator` `9f1e098864f7f0e6c9026bae259eaea556f28c30`, "ALL ROLES —
R1-WORKTREE-LIMIT freeze (coordinator, 15 Dec ~23:45)"). Base refs at this round: `origin/main`
`0a295f7b3fd0f3f314762244eb18935f8afd8eea` (R1-WORKTREE-LIMIT), `origin/coord/coordinator`
`6b8b1ab34de1f6c095677e2d6800a9aa7b29a97c`, `origin/coord/compute`
`b0dd4717d9a3431796057688306cc233ae451b72` (after this round's Linux-receipts STOP and
SGD-DL costing reports), planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. **Next action stated
before work:** obey the freeze (add no worktree/clone; reuse one released detached slot);
inventory the registered worktrees Compute owns, classify clean/idle/remote-ref candidates vs
paths to keep (live job, evidence, recovery), and report the TSV; remove nothing.

## Result (five lines)

- **Freeze obeyed.** `python3 -B tools/worktree_budget.py` from the shared checkout reports
  **604 registered (590 detached, 14 attached), limit 32, over_by 572, state FULL**. Compute
  created **zero** worktrees this round and removed nothing. All three deliverables of the round
  (Linux-receipts attempt-b STOP report, `compute/20261215-11` SGD-DL costing, and this report)
  reused the **same single released detached slot**
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  after `tools/worktree_budget.py --check-reuse` passed for each reuse; it was detached-switched
  to the current `origin/coord/compute` base before each deliverable and is clean at the push tip.
- **Compute owns 386 registered worktrees** (paths under
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` and
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/`): **243 candidates**
  (clean including untracked/ignored, idle, detached, HEAD reachable from a remote ref), **2
  candidate-branch** (clean, idle, attached to a local branch whose HEAD is on a remote ref:
  `wt-report-linux-receipts-20261215` @ `4276ff6ae154` on
  `compute-report-20261215-10-linux-receipts-launch`, and `wt-report-watchdog-fix-20261215` @
  `8b6eac6b2399` on `compute-report-20261215-10-watchdog-fix`; coordinator may detach/collect
  them), and **141 keep** (1 assigned primary worktree with preserved staged/untracked work, 1
  active current report slot, 138 with uncommitted/untracked/ignored files, and 1 whose HEAD is
  not on a remote ref: `.worktrees/e2-fix-20261202-review`, preserve).
- **TSV delivered** at `reports/20261215-99-worktree-freeze/evidence/worktree_inventory_compute.tsv`
  (386 rows + header, columns `path`, `class`, `reason`, `head`, `head_on_remote_ref`,
  `detached_or_branch`, `dirty_entries`, `untracked_entries`); sha256
  `4bf71ad1068d729dc8c63615983741ecd09bc81dc15477c75030348cac48c406`; manifest `SHA256SUMS` seal
  **`e73b884378d9180dd77f69ce98ef521e03244b709d6903824a14fc32010cb60c`** (`shasum -a 256 -c`
  passes 1/1). Candidate classification is conservative: any tracked, untracked or ignored file
  makes a path `keep`, and no age/lsof filter was applied (the coordinator's proposed
  clean+detached+remote-ref+untouched>24h+no-process rule can filter these candidates).
- **Protected non-worktree Compute state stays at its current path** per the author's 13 Dec
  rule: `$PAPERB_COMPUTE_STATE` (`round.json`, `journal.lock`, intent/evidence dirs, task
  ledger), the assigned primary worktree, and all remote job records/evidence roots; the report
  slot stays available for reuse. No files were deleted, moved, pruned, reset or detached by
  Compute; the assigned worktree's staged/untracked entries were not touched.
- **Queue/next.** No runnable Compute card remains after this round: `compute/20261215-11` is
  delivered (branch `compute-20261215-11-sgd-dl-costing` @ `b0dd4717d`) and the Linux-receipts
  job-b STOP is reported (branch `compute-report-20261215-10-linux-receipts-b-stop` @
  `683585758`); D.3c production remains blocked on Local's test-only flake fix + merge + rerun,
  joint Tier-E, author report, coordinator signature/launch note, and TASL-2/TASL-7 availability;
  DACBench definitions went to writer v1.1 (design review M4/M4b/M5 affect future SGD-DL costing
  and are noted in the `-11` report). Next round: re-fetch queue, keep the freeze (reuse one
  slot, add none), wait for coordinator batch removal decision, and check TASL-2/TASL-7/pool.

## Method and evidence

Inventory computed read-only from `git worktree list --porcelain -z` (604 entries), filtered to
the 386 paths under the Compute primary checkout and `.compute-supervisor`; for each path:
`git --no-optional-locks -C <path> status --porcelain=v1 --untracked-files=all
--ignored=matching --ignore-submodules=none`; HEAD membership tested against all commits
reachable from fetched `refs/remotes/*` (9,354 commits). 16-worker parallel read-only status
calls; no worktree was modified. `candidate` requires detached + zero tracked/untracked/ignored
changes + HEAD in remote history; `candidate-branch` is clean/remote but attached to a local
branch; everything else is `keep` with its reason. Evidence seal
`e73b884378d9180dd77f69ce98ef521e03244b709d6903824a14fc32010cb60c`.

**Tests.** None (read-only inventory; no code/test/pinned file changed). **Review verdict:** not
applicable to this read-only inventory report; no removals or changes requested. **Decided
alone:** classified ignored/untracked files as non-clean (conservative keep) and did not run an
lsof/age filter per path; reused the single owned detached slot sequentially for all three
deliverables; no new worktree or local branch created.

**Required hashes / refs.** TSV `4bf71ad1068d729dc8c63615983741ecd09bc81dc15477c75030348cac48c406`;
manifest seal `e73b884378d9180dd77f69ce98ef521e03244b709d6903824a14fc32010cb60c`; card commit
`9f1e09886…`; refs `origin/main` `0a295f7b3…`, `origin/coord/coordinator` `6b8b1ab34…`,
`origin/coord/compute` `b0dd4717d…`, planning `d24a0159…`. Publication to `main` belongs to the
coordinator; this report is on branch `compute-report-20261215-99-worktree-freeze` and
`coord/compute` only. No new remote job, intent or submission; no deletion or removal.
