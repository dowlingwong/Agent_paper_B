# compute/20261218-61 addendum 3 — roots at main ef936d76b and final pins rebuilt (tier 2, no launch)

for: coordinator

## Task, base and stated next action

- **Task ID.** `compute/20261218-61` **addendum 3** (P0, tier 2, no launch), card
  `tasks/compute/20261218-61-a4-confirmation-pins-and-path-check.md` from
  `origin/coord/coordinator` `d62b461bb651c9002ce12b404af28bfe88e52d99`; `origin/main`
  **`ef936d76b7be9adf4d9d3a13a8506172dee6be8f`** (= `18d745b3a` + the merged single-use
  analysis release wrapper and its test). Authority: PLAN rows `R1-BC-THREE-TIERS`,
  `R1-BC-STAGE-SCOPE`, `R1-BC-CONTINUOUS-DISPATCH`, `R1-BC-EXPERIMENT-TIME`,
  `R1-BC-ICML-FOCUS`, `R1-LOCAL-BRANCH-LIMIT`, `R1-WORKTREE-LIMIT`, the
  `R1-BC-CPU-ADMISSION-RETRY` policy and `R1-B-4A-VARIANCE-PILOT-RESULT` on `origin/main`.
- **Pause and holder.** Checked first and again before delivery:
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`;
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md`
  records RUNNING under the 16 Dec owner restart. No pause or holder blocker. D.3c remains
  P2 and untouched; all STOPs, pins, attempts, limits and remote jobs preserved.
- **Base SHAs at start.** `origin/main` `ef936d76b7be9adf4d9d3a13a8506172dee6be8f`;
  task-card tip `origin/coord/coordinator`
  `d62b461bb651c9002ce12b404af28bfe88e52d99`; `origin/coord/compute`
  `22f419fa6fd128fe421d47bb292ac261b33067b1`; both confirmation roots were at
  `18d745b3a59b97f127e8bbd3045a2fde255e9e91` with clean `src` and no pins installed.
- **Read from fetched refs.** `canon/README.md`, `LOCAL_BRANCHES.md`, `WORKTREES.md`,
  `PAPER_B_PLAN.md`, `PAPER_C_PLAN.md`, `COMPUTE.md`, `SCIENTIFIC_AUTHORITY.md`,
  `agents/compute/SOUL.md`; `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`
  (Paper B submission priorities and work order) and `BATCH_EXECUTION.md`;
  `docs/r1/proposals/PAPER_B_ICML_EVIDENCE_HANDOFF_20261216.md`; relevant
  `docs/r1/PLAN.md` §10 rows; changed inputs: card addendum 3, Local -60 addendum 1
  commit `eb005d947e0a7b2d1e0e22d0ee6a30cf3448414f`, Compute -61 addendum 2 report and
  root A/B state.
- **Active jobs checked before each submission.** No tmux session and 0
  `condor_q -submitter dwong` jobs on deepthought2 and deepthought; no existing
  `pbc-20261218-61-add3-*` key, work directory or report. Journal IDs read; every
  submission recorded as `intent` before launch and `submitted` immediately after.
- **Next action stated before the work.** On root A (`/var/tmp/pbc-20261218-59-a4c`,
  deepthought2) and copy root B (`/work/dwong/pbc-20261218-59-a4c/campaign-copy`,
  deepthought, alias `/var/tmp/pbc-20261218-59-a4c`): move `src` to `ef936d76b`; show
  `git diff --name-only 18d745b3a ef936d76b` is exactly the two wrapper files and `src` is
  clean; rebuild both pin files with `a4_pin_builder`, limits file `846c6cc5…` and code
  commit `ef936d76b`; report the two pin digests and the four ordered manifest list
  digests from `--dry-run` on A and B; say which pin fields differ from `b96c3b1b…` /
  `ef4dabf8…`; start checks on both roots; keep pins and patched `a4_job.py` in
  work/evidence, install nothing; report on `coord/compute`.

## Result (five lines)

- **Both roots' `src` moved to `ef936d76b` and cleaned; deployed root files untouched.**
  On A (deepthought2) and B (deepthought): fetched `origin/main` (`18d745b3a..ef936d76`),
  `git diff --name-only 18d745b3a ef936d76b` is exactly
  `r1/c3/a4_confirmation_release.py` and `r1/tests/test_a4_confirmation_release.py`,
  checked out detached `ef936d76b7be9adf4d9d3a13a8506172dee6be8f`, and both `src` trees
  have empty `git status --porcelain --untracked-files=all`. Root top-level entries and
  deployed sha256 lists are identical before/after on both roots: `a4_job.py`
  **`de3cc563…`**, `a4_start_check.py` `978fab44…`, `launch_wrapper.py` `0b671b52…`,
  `lease_runner.py` `ba59d6d2…`; no pins exist on either root. The patched
  `a4_job.py` (`5aaeaeaf…`) remains only in work/evidence.
- **Final pins rebuilt at code commit `ef936d76b`; nothing installed.** With the same
  limits file sha **`846c6cc5d2f6a8ef321339ca7a828cebc05ee498640a59bbb12a7b4714ee2f62`**,
  roster `eefe6f51…`, roots `68e63fcc…` and an environment record differing from the
  published `-61` environment (`0eec69fc…`) only in `code_commit`
  (`18d745b3a` → `ef936d76b`; new sha **`55591993…`**):
  `pins-full.add3.json` sha256
  **`d48f3b1580c97dcce451c911ff186432e197bc9a516a283fd5166849093c6214`** (old
  `b96c3b1b…`), `pins-first-pair.add3.json` sha256
  **`fd6704a81a38ad720b79198730c876259e77dd4634bdcc5b17655cc000132cc8`** (old
  `ef4dabf8…`). Both pass released `validate_pins` (987 full / 3 first admissible, F/L/X;
  limits exact, `bounded_pair_hours_per_campaign` `221.19375/987` =
  `0.22410714285714284`). Both files are kept in evidence and in both host work dirs.
- **Pin field difference is `code_commit` plus build-time storage snapshots; all binding
  fields unchanged.** `pins-field-diff` over full and first pins: `code_commit`
  `18d745b3a59b97f127e8bbd3045a2fde255e9e91` → `ef936d76b7be9adf4d9d3a13a8506172dee6be8f`,
  and the live storage readings `storage.checked_utc`, `storage.free_bytes`,
  `storage.free_entries`, `durable_root_storage.checked_utc`,
  `durable_root_storage.free_bytes`, `durable_root_storage.free_entries` (recorded at
  build time). Roster/seed bindings, limits, durable roots, `a4_pins`, D3 templates,
  admissible ids and first-pair ids are value-identical. Ordered manifest list digests
  from `--dry-run` (987 full / 3 first, F/L/X, roster `604e0ba9…` unchanged): **A full
  `6c923737b3814ccfcfde667c7195d0581edf2684043ae9c5afd1f254676caeb1`** (old
  `2400c7fd…`), **A first `873ff21c80efe917c4e8a92df648373e665b66b0fa688654b3c2a350dd0d4b7e`**
  (old `f3407a89…`); **B full
  `2b69f7ad17c4e73fc6f9f6ac5bee0d1c749a01b199a99e8cc6b14cbe81ace86e`** (old
  `43ece661…`), **B first
  `702c41c4af650a27bebd3cc5e3e9a59cc06fbd89c202f50f237cc5b206b7675c`** (old
  `6ddcf68e…`). Manifest hashes change because each manifest embeds `a4.code_commit`;
  all other manifest inputs are unchanged.
- **Start checks PASS on both roots.** Root A (deepthought2 `/var/tmp`, xfs): full free
  **593,769,426,944 bytes / 491,173,372 entries** vs required 1,911,160,390 / 391,370;
  first free 593,769,377,792 / 491,173,369 vs required 5,809,000 / 1,190. Root B
  (`/work` NFS): free **15,905,849,344 bytes / 31,064,513 entries** vs the same required
  values. All four receipts written with `pass=true`; root entries/sha lists unchanged
  before/after; src clean at `ef936d76b`; no pins installed on either root.
- **Evidence only; no launch or model.** No service, model, campaign, audit fit, lease or
  protected read was used. No HTCondor job was submitted and no tmux session/owned
  process remains. D.3c stays P2; STOPs, pins, attempts and limits are preserved.

## New pin digests and manifest bindings

| Item | Value |
|---|---|
| `pins-full.add3.json` sha256 | `d48f3b1580c97dcce451c911ff186432e197bc9a516a283fd5166849093c6214` |
| `pins-first-pair.add3.json` sha256 | `fd6704a81a38ad720b79198730c876259e77dd4634bdcc5b17655cc000132cc8` |
| Environment record `environment.add3.json` sha256 | `55591993cfea271853a8527268d1707b83078623693c322db4671b616a096e14` |
| Limits file sha256 (unchanged) | `846c6cc5d2f6a8ef321339ca7a828cebc05ee498640a59bbb12a7b4714ee2f62` |
| Roots file `roots.a.final.json` sha256 | `68e63fcc0216a2244dad678088727832d571836a40f27e553c78aed34dbfad96` |
| Roster sha256 (unchanged) | `eefe6f51a33da35db2569b8f354c5c4f5008c6b0046670aa534d052c078a6c49` |
| Full / first admissible ids | 987 (F/L/X = 329/329/329) / 3 (`digits_mlp__s11100001:F`, `:L`, `:X`) |
| `bounded_pair_hours_per_campaign` | `0.22410714285714284` (`221.19375 / 987`, computed by builder) |
| A full manifest list digest | `6c923737b3814ccfcfde667c7195d0581edf2684043ae9c5afd1f254676caeb1` |
| A first manifest list digest | `873ff21c80efe917c4e8a92df648373e665b66b0fa688654b3c2a350dd0d4b7e` |
| B full manifest list digest | `2b69f7ad17c4e73fc6f9f6ac5bee0d1c749a01b199a99e8cc6b14cbe81ace86e` |
| B first manifest list digest | `702c41c4af650a27bebd3cc5e3e9a59cc06fbd89c202f50f237cc5b206b7675c` |
| A first three manifest hashes | F `5c3c2984…`, L `174c71c7…`, X `8d973e2d…` |
| B first three manifest hashes | F `d4e2a2bb…`, L `ee291882…`, X `75725989…` |
| A start check (full / first) | PASS: 593,769,426,944 B & 491,173,372 entries / 593,769,377,792 B & 491,173,369 entries |
| B start check (full / first) | PASS: 15,905,849,344 B & 31,064,513 entries (both) |
| Required headroom (full / first) | 1,911,160,390 B & 391,370 entries / 5,809,000 B & 1,190 entries |

A JSON diff of the old vs new A dry-run output showed only
`manifests[*].manifest_sha256` and top-level `pins_sha256` changed; every other top-level
dry-run field (`campaigns`, `manifests`, `arms`, `roster_sha256`, `first_three` ids/arms,
first-pair ordering) is unchanged. Pin files: only `code_commit` and the build-time
storage snapshot fields listed above differ; all other fields match the
`b96c3b1b…` / `ef4dabf8…` pin files.

## Jobs, journal keys and remote evidence

| Key | Host / kind | Remote ID and logs | Final state |
|---|---|---|---|
| `pbc-20261218-61-add3-a1` | deepthought2 / tmux | work `/var/tmp/pbc-20261218-61-add3-work-a`; logs `run_add3_a.{out,err,rc}` | **failed rc=1 before `MOVE_SRC`**: helper heredoc missing closing `PYEOF` (`SyntaxError`); fetch and diff-name check completed; root A `src` still `18d745b3a` clean; partial logs preserved in `failed-a1/` and remote work dir |
| `pbc-20261218-61-add3-a2` | deepthought2 / tmux | `pane_pid=2330471`; work `/var/tmp/pbc-20261218-61-add3-work-a2`; logs `run_add3_a2.{out,err,rc}`; script sha256 `93c65da19ca4e238f3d2ea6b922470f034ca7752c6671fd5cc37cbde6528806a` | **rc 0**; move, pin build/validate/diff, dry-run and both start checks PASS; root A unchanged except `src` at `ef936d76b`; journal intent then submitted |
| `pbc-20261218-61-add3-b1` | deepthought / tmux | `pane_pid=2816117`; work `/var/tmp/pbc-20261218-61-add3-work-b`; logs `run_add3_b.{out,err,rc}`; script sha256 `d8d6c5ca7f367ca34799e139c7c40b9fc55acd0e2f615bc4b9e109f5e1ca80e4` | **rc 0**; move, pin sha verify, dry-run and both start checks PASS; root B unchanged except `src` at `ef936d76b`; journal intent then submitted |

No HTCondor job was submitted; final checks show no tmux session, 0 `condor_q -submitter
dwong` jobs and no owned process on either host. All work dirs and evidence are preserved;
no production root, service, model, campaign, audit or managed input was modified.

## Slots, branches and inherited temporary name

- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `22f419fa6fd128fe421d47bb292ac261b33067b1`; `tools/worktree_budget.py --check-reuse`
  passed before reuse; task `-61` addendum 2 was accepted at 07:06. This report and
  evidence are pushed from detached HEAD to `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** No worktree added, removed, pruned or
  detached for another worker; shared counts unchanged **321/32** worktrees (inherited
  excess, reserve from 24) and **24/20** local branches (inherited over-limit; Compute
  created none).
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local
  branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf`, with pre-existing staged/WIP changes
  preserved untouched. Remaining dependencies for Coordinator collection after acceptance:
  card `-61` addendum-3 acceptance/publication and the pre-existing worker-home staged/WIP
  state; no code branch was delivered by this task and no live remote job remains.

## Review verdict, tests and next

- **Tier 2 root/pin check complete.** Both roots moved to `ef936d76b`, diff-name check
  exact (2 files), pin rebuild and validation PASS, both dry-runs PASS, all four start
  checks PASS. No repository code was changed by this task; no new full suite was needed.
  The Coordinator's merge receipt for `ef936d76b` records the matched full suite with 0
  new failures and D8 ok; `-61` addendum 2 and Local's focused wrapper tests remain the
  code receipts.
- **Review verdict:** Coordinator technical acceptance pending; no Science review or extra
  author signature requested under the three-tier rule. This work authorizes no launch,
  pin installation, wrapper deployment, service, model or campaign.
- **Changed blockers / next.** No blocker found. Coordinator should record the confirmation
  stage v2/PLAN row after the author's budget answer, then install the wrapper/patch and
  these pins on the confirmation roots and dispatch only under the exact approved stage.
  D.3c stays P2; all STOPs, pins, attempts, limits and remote jobs preserved. Evidence is
  in `reports/20261218-61-addendum-3-roots-and-pins-at-ef936d76b/` (`SHA256SUMS` sha256
  `f9adcb48fa5d9801a4356e4f9c4363b5148cda43eeedd155e846c1c83f6c72f7`).
