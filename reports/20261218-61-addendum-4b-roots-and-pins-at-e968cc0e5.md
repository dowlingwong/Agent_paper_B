# compute/20261218-61 addendum 4 part B — roots at main e968cc0e5 and final pins rebuilt (tier 2, no launch)

for: coordinator

## Task, base and stated next action

- **Task ID.** `compute/20261218-61` **addendum 4 part B** (P0, tier 2, no launch), card
  `tasks/compute/20261218-61-a4-confirmation-pins-and-path-check.md` from fetched
  `origin/coord/coordinator` `4e88414bb0376f3cf4d7b2837be06f2776a2d1fd` (the 08:54 CET
  signal); `origin/main` **`e968cc0e555d6523a2ddc6740758e28b41d6cbe7`** (= `ef936d76b` +
  Local -60 addendum 2 `a51f70757`, merge of the single-use release wrapper with linked
  records kept and ledger/prediction checks). Base report branch `origin/coord/compute`
  `5188740c5655387b02c2de9824cad97bb7104581`.
- **Pause and holder.** Checked first and again before delivery:
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md`
  records RUNNING under the 16 Dec owner restart. No pause or holder blocker. D.3c stays
  P2 and untouched; all STOPs, pins, attempts, limits and remote jobs are preserved.
- **Authority and changed inputs read.** PLAN §10 rows `R1-BC-THREE-TIERS`,
  `R1-BC-CONTINUOUS-DISPATCH`, `R1-BC-EXPERIMENT-TIME`, `R1-BC-STAGE-SCOPE`,
  `R1-BC-ICML-FOCUS`, `R1-LOCAL-BRANCH-LIMIT`, `R1-WORKTREE-LIMIT`,
  `R1-B-CONFIRMATION`/`R1-B-4A-*` on `origin/main`; canon README, LOCAL_BRANCHES,
  WORKTREES, PAPER_B_PLAN, PAPER_C_PLAN, COMPUTE, SCIENTIFIC_AUTHORITY, compute SOUL;
  runbooks AUTOML_AS_DAC_NEXT_PHASE_20261126 and BATCH_EXECUTION; ICML evidence handoff;
  changed inputs: card addendum 4 part B signal, Local -60 addendum 2 commit
  `a51f70757e11249709d2c6254bd787beb926c50c`, merged main `e968cc0e5`, and the two
  confirmation roots at `ef936d76b` from addendum 3.
- **Active jobs checked before each submission.** No tmux session and 0
  `condor_q -submitter dwong` jobs on deepthought2 and deepthought; no existing
  `pbc-20261218-61-add4b-*` key, work directory or report. Journal IDs read; every
  submission recorded as `intent` before launch and `submitted` immediately after.
- **Next action stated before the work.** On root A (`/var/tmp/pbc-20261218-59-a4c`,
  deepthought2) and copy root B (`/work/dwong/pbc-20261218-59-a4c/campaign-copy`,
  deepthought, alias `/var/tmp/pbc-20261218-59-a4c`): move `src` from `ef936d76b` to
  `e968cc0e5`; verify `git diff --name-only ef936d76b e968cc0e5` is exactly the two
  wrapper files and `src` is clean; rebuild both pin files with `a4_pin_builder`, limits
  `846c6cc5…` and the new environment record; report pin digests and the four ordered
  manifest list digests from `--dry-run` on A and B; say which pin fields differ from the
  addendum-3 pins; start checks on both roots; install nothing; report on `coord/compute`.
  Done.

## Result (five lines)

- **Both roots' `src` moved to `e968cc0e5` and cleaned; deployed root files untouched.**
  On A (deepthought2) and B (deepthought): fetched `origin/main` (`ef936d76b..e968cc0e5`),
  `git diff --name-only ef936d76b e968cc0e5` is exactly
  `r1/c3/a4_confirmation_release.py` and `r1/tests/test_a4_confirmation_release.py`,
  checked out detached `e968cc0e555d6523a2ddc6740758e28b41d6cbe7`, and both `src` trees
  have empty `git status --porcelain --untracked-files=all`. Root top-level entries and
  deployed sha256 lists are identical before/after on both roots (`diff -u` empty);
  `a4_job.py` **`de3cc563…`**, `a4_start_check.py` `978fab44…`, `launch_wrapper.py`
  `0b671b52…`, `lease_runner.py` `ba59d6d2…`; no pins exist on either root. The patched
  `a4_job.py` (`5aaeaeaf…`) remains only in work/evidence. Root B's copy-root steps ran
  on deepthought as in addendum 3; no `/work` stall blocked this task.
- **Final pins rebuilt at code commit `e968cc0e5`; nothing installed.** With the unchanged
  limits file sha **`846c6cc5d2f6a8ef321339ca7a828cebc05ee498640a59bbb12a7b4714ee2f62`**,
  roster `eefe6f51…`, roots file `68e63fcc…` and environment record differing from the
  addendum-3 environment (`55591993…`) only in `code_commit` (`ef936d76b` → `e968cc0e5`;
  new env sha **`c871059331947e65ffc564947d8bb1e14f0a0c07f00394de152565f199aff484`**):
  `pins-full.add4b.json` sha256
  **`199b9e76077426ed766962d5e3007d2cc55efe4d2ce32eb12a552fec2defb4e6`** (old
  `d48f3b15…`), `pins-first-pair.add4b.json` sha256
  **`28c0a90ba59289f02ece14638e3d5b08575ec3ee65646a8f201126b80015e582`** (old
  `fd6704a8…`). Both pass released `validate_pins` (987 full / 3 first admissible, F/L/X;
  limits exact, `bounded_pair_hours_per_campaign` `221.19375/987` =
  `0.22410714285714284`). Both files are kept in evidence and in both host work dirs.
- **Pin field differences are `code_commit` plus build-time storage snapshots; all binding
  fields unchanged.** Compared with the addendum-3 pins, the full and first files differ
  only in `code_commit` (`ef936d76b…` → `e968cc0e5…`) and the live storage readings
  `storage.checked_utc`, `storage.free_bytes`, `storage.free_entries`,
  `durable_root_storage.checked_utc`, `durable_root_storage.free_bytes`,
  `durable_root_storage.free_entries`. Roster/seed bindings, limits, durable roots,
  `a4_pins`, D3 templates, admissible ids and first-pair ids are value-identical. Ordered
  manifest list digests from `--dry-run` (987 full / 3 first, F/L/X, roster
  `604e0ba9…` unchanged): **A full
  `cbc46ea5595c1e868db889672de8b6da0c3a76a2f5d147b9d85acb7549316b31`**, **A first
  `23adf92fde843707528de1dc9db1de749f20360c6fe9f8790845ef5e1a280c26`**; **B full
  `b33d0911ee70577526ba9f9aaf43ec9a1f6d759d2537ce02faf7f4ba4c5de2b6`**, **B first
  `c4f5725dd4c63b78da025b4908741765f766b105413ac48999940c61e365b5d3`**. Manifest
  hashes change because each manifest embeds `a4.code_commit` and root-specific bindings;
  all other dry-run inputs are unchanged.
- **Start checks PASS on both roots.** Root A (deepthought2 `/var/tmp`, xfs): full free
  **593,421,193,216 bytes / 491,090,830 entries** vs required 1,911,160,390 / 391,370;
  first free 593,421,144,064 / 491,090,827 vs required 5,809,000 / 1,190. Root B
  (`/work` NFS): free **15,884,877,824 bytes / 31,023,895 entries** vs the same required
  values. All four receipts written with `pass=true`; root entries/sha lists unchanged
  before/after; src clean at `e968cc0e5`; no pins installed on either root.
- **Evidence only; no launch or model.** No service, model, campaign, audit fit, lease or
  protected read was used. No HTCondor job was submitted and no tmux session/owned
  process remains. D.3c stays P2; STOPs, pins, attempts and limits are preserved.

## New pin digests and manifest bindings

| Item | Value |
|---|---|
| `pins-full.add4b.json` sha256 | `199b9e76077426ed766962d5e3007d2cc55efe4d2ce32eb12a552fec2defb4e6` |
| `pins-first-pair.add4b.json` sha256 | `28c0a90ba59289f02ece14638e3d5b08575ec3ee65646a8f201126b80015e582` |
| Environment record `environment.add4b.json` sha256 | `c871059331947e65ffc564947d8bb1e14f0a0c07f00394de152565f199aff484` |
| Limits file sha256 (unchanged) | `846c6cc5d2f6a8ef321339ca7a828cebc05ee498640a59bbb12a7b4714ee2f62` |
| Roots file `roots.a.final.json` sha256 | `68e63fcc0216a2244dad678088727832d571836a40f27e553c78aed34dbfad96` |
| Roster sha256 (unchanged) | `eefe6f51a33da35db2569b8f354c5c4f5008c6b0046670aa534d052c078a6c49` |
| Full / first admissible ids | 987 (F/L/X = 329/329/329) / 3 (`digits_mlp__s11100001:F`, `:L`, `:X`) |
| `bounded_pair_hours_per_campaign` | `0.22410714285714284` (`221.19375 / 987`, computed by builder) |
| A full manifest list digest | `cbc46ea5595c1e868db889672de8b6da0c3a76a2f5d147b9d85acb7549316b31` |
| A first manifest list digest | `23adf92fde843707528de1dc9db1de749f20360c6fe9f8790845ef5e1a280c26` |
| B full manifest list digest | `b33d0911ee70577526ba9f9aaf43ec9a1f6d759d2537ce02faf7f4ba4c5de2b6` |
| B first manifest list digest | `c4f5725dd4c63b78da025b4908741765f766b105413ac48999940c61e365b5d3` |
| A first three manifest hashes | F `abcecbf3…`, L `56633408…`, X `bb856071…` |
| B first three manifest hashes | F `863c7337…`, L `b9da85d5…`, X `4c99489e…` |
| A start check (full / first) | PASS: 593,421,193,216 B & 491,090,830 entries / 593,421,144,064 B & 491,090,827 entries |
| B start check (full / first) | PASS: 15,884,877,824 B & 31,023,895 entries (both) |
| Required headroom (full / first) | 1,911,160,390 B & 391,370 entries / 5,809,000 B & 1,190 entries |

Pin files: only `code_commit` and the build-time storage snapshot fields listed above
differ from `d48f3b15…` / `fd6704a8…`; all other fields match the addendum-3 pin files.

## Jobs, journal keys and remote evidence

| Key | Host / kind | Remote ID and logs | Final state |
|---|---|---|---|
| `pbc-20261218-61-add4b-a` | deepthought2 / tmux | `pane_pid=2965514`; work `/var/tmp/pbc-20261218-61-add4b-work-a`; logs `run_add4b_a.{out,err,rc}`; script sha256 `356bce5f950b4e2242cedafbd418edbe4d1ceab9302350345828c35d75a9a3d3` | **rc 0**; move, env delta, pin build/validate/diff, dry-run and both start checks PASS; root A unchanged except `src` at `e968cc0e5`; journal intent then submitted |
| `pbc-20261218-61-add4b-b` | deepthought / tmux | `pane_pid=2863506`; work `/var/tmp/pbc-20261218-61-add4b-work-b`; logs `run_add4b_b.{out,err,rc}`; script sha256 `ac6b14a0bff43ff1c9653f0624f0d22718a1458d0e2dc521dc2f451399bd027b` | **rc 0**; pins sha verified, move, dry-run and both start checks PASS; root B unchanged except `src` at `e968cc0e5`; journal intent then submitted |

No HTCondor job was submitted; final checks show no tmux session, 0 `condor_q -submitter
dwong` jobs and no owned process on either host. All work dirs and evidence are preserved;
no production root, service, model, campaign, audit or managed input was modified.

## Slots, branches and inherited temporary name

- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `5188740c5655387b02c2de9824cad97bb7104581`; `tools/worktree_budget.py --check-reuse`
  passed before reuse; card `-61` addendum 4 was accepted at 08:29. This report and
  evidence are pushed from detached HEAD to `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** No worktree added, removed, pruned or
  detached for another worker; shared counts unchanged **321/32** worktrees (inherited
  excess, reserve from 24) and **24/20** local branches (inherited over-limit; Compute
  created none).
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local
  branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf`, with pre-existing staged/WIP changes
  preserved untouched. Remaining dependencies for Coordinator collection after
  acceptance: card `-61` addendum-4 part B acceptance/publication and the pre-existing
  worker-home staged/WIP state; no code branch was delivered by this task and no live
  remote job remains.

## Review verdict, tests and next

- **Tier 2 root/pin check complete.** Both roots moved to `e968cc0e5`, diff-name check
  exact (2 files), env delta exact, pin rebuild and validation PASS, both dry-runs PASS,
  all four start checks PASS. No repository code was changed by this task; no new full
  suite was needed. The Coordinator's merge receipt for `e968cc0e5` records the matched
  full suite (94 failed / 6,582 passed / 29 errors, 123 ids = base, 0 new; D8 ok);
  Local -60 addendum 2 affected tests (`50 passed`) and addendum 4 part A retest remain
  the code receipts.
- **Review verdict:** Coordinator technical acceptance pending; no Science review or
  extra author signature requested under the three-tier rule. This work authorizes no
  launch, pin installation, wrapper deployment, service, model or campaign.
- **Changed blockers / next.** No blocker found. Coordinator should record the
  confirmation stage v2/PLAN row after the author's budget answer, then install the
  wrapper/patch and these pins on the confirmation roots and dispatch only under the
  exact approved stage. D.3c stays P2; all STOPs, pins, attempts, limits and remote jobs
  preserved. Evidence is in
  `reports/20261218-61-addendum-4b-roots-and-pins-at-e968cc0e5/` (`SHA256SUMS` sha256
  `e744cb8a26adabb2415db67f5e7693118168033dadd5d59881805a2efce3c07f`).
