# compute/20261218-61 addendum 4 — §4A confirmation wrapper addendum 2 Linux retest (tier 2, no launch)

for: coordinator

## Task, base and stated next action

- **Task ID.** `compute/20261218-61` **addendum 4** (P0, tier 2, no launch), card
  `tasks/compute/20261218-61-a4-confirmation-pins-and-path-check.md` at
  `origin/coord/coordinator` `db92df79501679171d6c6f26eb40102f68e1ee68`; `origin/main`
  `ef936d76b7be9adf4d9d3a13a8506172dee6be8f`; Local -60 addendum 2 branch
  `local-20261218-60-a4-confirmation-analysis-release` at
  `a51f70757e11249709d2c6254bd787beb926c50c` (report `coord/local` `bc49846e6`).
  Base report branch `origin/coord/compute`
  `a3a91b0a8e86e7758a46e4f6fd5fa09476a4b640`.
- **Pause and holder.** Checked before work and delivery: `PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session;
  `STATE.md` RUNNING under the 16 Dec owner restart. No pause/holder blocker.
  D.3c remains P2 and untouched; all STOPs, pins, attempts, limits and remote jobs preserved.
- **Authority and changed inputs read.** PLAN §10 rows `R1-BC-THREE-TIERS`,
  `R1-BC-CONTINUOUS-DISPATCH`, `R1-BC-EXPERIMENT-TIME`, `R1-BC-STAGE-SCOPE`,
  `R1-WORKTREE-LIMIT`, `R1-LOCAL-BRANCH-LIMIT`, `R1-B-CONFIRMATION`/`R1-B-4A-*`
  rows on `origin/main`; canon README, COMPUTE, PAPER_B_PLAN, PAPER_C_PLAN,
  SCIENTIFIC_AUTHORITY, compute SOUL, LOCAL_BRANCHES, WORKTREES; runbooks
  AUTOML_AS_DAC_NEXT_PHASE_20261126 and BATCH_EXECUTION; ICML evidence handoff;
  changed inputs: card addendum 4, Local -60 addendum 2 report/commit and Science
  ruling v2 (`5ba75cf1…` REVISE, two points). Wrapper digest
  **`0653411397599c39813f0e8aa25887270ed2d7de2d66c43385170a3a1c032923`**, test file
  digest **`a34c2ebb7660459081cec01ee6ed8c3f5b61bd54a36348db4ab7ac4272b056a9`**.
- **Next action stated before the work.** Build fresh cleared two-host fixture pairs
  (deepthought2 run root on local `/var/tmp`, copy root under `/work/dwong/...`,
  deepthought alias symlink), using the real roster (329 starts, 987 campaigns) and the
  real published prediction/config bytes at commit `1bbee028…`; run the listed wrapper
  cases at `a51f70757`; report each line and wrapper digest. Done.

## Result (five lines)

- **Normal path at real scale passes.** Fixture roster 329 starts / 987 campaigns, plus
  one valid retried campaign (attempt-01 retryable `INFRASTRUCTURE_STOP`, attempt-02
  final; 988 terminal attempts). Job `fixture-add4-normal-1` returned rc 0; consumption
  records written on both roots (`61e7ecc7…` copy over `/work` from deepthought2,
  `0fb6bfcb…` run root); release receipt verified; receipt carries prediction
  commit/path/sha `1bbee028…` / `reports/20261218-4a-confirmation-stage-v2/prediction.json` /
  `43072b059d8dd20cfc4fba04992dd0a2677cbc02e20e4e3039bf2737b603750b`, analysis-config
  sha `87d2db995358f1121cf2fed181d46e6d915b27c242608be729f29adb507c38c2`, ledger
  `plan_sha256 370a515342d966300258cdc1f572ed9dfc69d6dfed00f57e9f32e047a51f374f`,
  campaigns 987, attempts 988, `final_attempts_sha256 7d8a35706c835380bd5a35ba544ab664f34acede53966719d2d5380aa14a5e82`;
  analysis result `d28e7e03…`, three exports verified, publication list
  `publication_export_entries` returns 3 entries, no temp files left.
- **Stall after copy link is irreversible consumption.** Planted copy-root directory
  `fsync` sleeps 60 s inside the default 30 s bound (CLI returned in 32.19 s): rc 2
  `STOP: release_already_consumed`; copy record `7dcf1305643597412d1cd3dc2efbbfa175d1eadfec68c2b42abb4a2ee2719ac9`
  kept, no run record, no analysis/receipt/exports. Later calls with other job ids
  from the run root (`after-stall-root`), copy root (`after-stall-copy`), and on
  deepthought from copy root and `/var/tmp` alias (`after-stall-copy-dt`,
  `after-stall-alias-dt`) all returned rc 2 `STOP: release_already_consumed`; copy
  record unchanged. (A stale temp file remains beside the linked record after the
  killed child; the final record is never removed.)
- **fsync error after link and pre-link failure behave as specified.** Planted copy-root
  directory fsync error: rc 2 `STOP: release_already_consumed`, copy record
  `cbcb3d08…` kept, no run record/no outputs; later run/copy/alias calls all refused
  `release_already_consumed`, record unchanged. Planted copy `link` error before the
  final name (one-shot marker): rc 2 `STOP: release_copy_write_failed`, no record on
  either root, no outputs; retry `fixture-add4-prelink-retry` succeeded rc 0 with both
  records and release receipt.
- **Ledger and published prediction checks refuse before any record.** On the negative
  pair: removed terminal, changed attempt number, extra campaign attempt directory, and
  changed terminal bytes each returned rc 2 `STOP: release_ledger_mismatch` with no
  record on either root and no outputs; prediction digest difference (planted) and
  changed root analysis-config digest each returned rc 2
  `STOP: release_prediction_mismatch` before any record; restored files passed digest
  checks. All 41 deepthought2 checks and 10 deepthought checks PASS, zero failures.
- **Isolation preserved.** Production roots A (`/var/tmp/pbc-20261218-59-a4c`) and B
  (`/work/dwong/pbc-20261218-59-a4c/campaign-copy`) snapshots identical before/after;
  no pins installed on production roots; no service, model, campaign, audit fit,
  protected read, HTCondor job or remaining tmux/process. D.3c untouched.

## Fixture, evidence and hashes

- **Fixture repository (cleared synthetic, no authority).** Local bare
  `/work/dwong/pbc-20261218-61-add4/pub.git`; fixture seal commit `334e7b12…`,
  forecast commit `d8ca32a0…`, synthetic PLAN `main` commit `e1f4d2556376e70f5d72c5101b684756d899a2fd`;
  actual published commit `1bbee028…` is an ancestor of fixture `coord/coordinator`
  and supplies the real prediction/config blobs. Real SHA-256s: roster file
  `eefe6f51a33da35db2569b8f354c5c4f5008c6b0046670aa534d052c078a6c49`, audits
  `a960b9ce102767bcf2418c0bf75335b2cbdebad61e19be7065d28c2a624e12c3`, audit plan
  `370a515342d966300258cdc1f572ed9dfc69d6dfed00f57e9f32e047a51f374f`, forecast digests
  `067ecc4f0bf71ada14ce4ea839de003e30b578dbc9ce8b81201ec58c3d5b7cce`, exposure map
  `782e8c755e6ee45dfe33a25c832912c1432a64338646b66a82e140f4ebd771df`. All synthetic
  pins/audits/terminals/PLAN text are fixture-only; no production root changed.
- **Result hashes.** `run_results_a.json` `b1ccb74e0dc60421c611f0cbb32fe49a9ddc2b38e5e4a5d442580379abb46df4`;
  `alias_results.json` `dad26770b64860bbf7908a5c1098ab724dcd4305247ff20ec12b502152cb5f14`;
  normal release receipt `5af3733c3c4cb48e8bbf45d069a757e2191962cf73086b390b9c77f77f930fae`;
  normal analysis `d28e7e033a3b9b469bae24b5215bae859af0decf21ba55be0a179662fc402b86`.
  Evidence directory `reports/20261218-61-addendum-4-release-wrapper-add2-linux/`
  (`SHA256SUMS` sha256 `3968aa2c5dc2d5880c8df8151eacbd8255ffd80138f29f53abdf0ec14b01a128`).
- **Wrapper writing over `/work` from deepthought2.** Same layout as production: run
  root on deepthought2 local `/var/tmp`; copy root `/work/dwong/...` over NFS. The
  bounded copy-root probe and copy record run in a 30 s child; a `/work` stall or error
  before link leaves no record and refuses `release_copy_probe_failed` /
  `release_copy_write_failed`; after the final copy link, timeout/error/kill leaves the
  record and refuses `release_already_consumed`. Smallest remedy if `/work` hangs before
  link is retry after the mount is healthy; after link the allowance is consumed.

## Jobs, journal keys and remote evidence

| Key | Host / kind | Remote ID and logs | Final state |
|---|---|---|---|
| `pbc-20261218-61-add4-a1` | deepthought2 / tmux | session a1, work `/var/tmp/pbc-20261218-61-add4-work-a-failed1` | stopped before fixture: setup snapshot `git status` on production B `/work` tree blocked; no fixture created; logs preserved |
| `pbc-20261218-61-add4-a2` | deepthought2 / tmux | session a2, work `…-work-a-failed2` | stopped during NFS copy of full trees; no tests run; logs preserved |
| `pbc-20261218-61-add4-a3` | deepthought2 / tmux | session a3, work `…-work-a-failed3` | stopped during template `git fetch` from fixture repo; no tests run; logs preserved |
| `pbc-20261218-61-add4-a4` | deepthought2 / tmux | `pane_pid=2891107`, work `/var/tmp/pbc-20261218-61-add4-work-a4`, logs `setup.{out,err,rc}`, `run_a.{out,err,rc}` | **PASS rc 0**, 41 checks |
| `pbc-20261218-61-add4-b1` | deepthought / tmux | session b1, `pane_pid=2839221`, work `/var/tmp/pbc-20261218-61-add4-work-b` | wrapper calls failed `ModuleNotFoundError r1` (old script path); no state changed; logs preserved |
| `pbc-20261218-61-add4-b2` | deepthought / tmux | `pane_pid=2844645`, work `/var/tmp/pbc-20261218-61-add4-work-b2`, logs `run_b.{out,err,rc}` | **PASS rc 0**, 10 checks; `alias_results.json` |

No HTCondor job was submitted (0 `condor_q -submitter dwong` before and after). Final
checks: no tmux server/session, no owned add4 process on deepthought/deepthought2;
directories preserved (`/var/tmp/pbc-20261218-61-add4*`, `/work/dwong/pbc-20261218-61-add4`).
Journal intents/submissions recorded for a1–a4 and b1–b2. Note: the submitted journal
entry for a2 carried an incorrect `pane_pid` value (actual pane pid was `2825315`); the
session name/work directory were correct and the actual state is recorded above. The
current a4 submitted record carries the actual pane pid `2891107`.

## Slots, branches and inherited temporary name

- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `a3a91b0a8e86e7758a46e4f6fd5fa09476a4b640`; `tools/worktree_budget.py --check-reuse`
  passed before reuse. This report and evidence are pushed from detached HEAD to
  `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** No worktree added, removed, pruned
  or detached for another worker; shared counts unchanged **321/32** (inherited excess;
  reserve from 24) and **24/20** local branches (inherited over-limit; Compute created
  none).
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local
  branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf`, with pre-existing staged/WIP changes
  preserved untouched. Remaining dependencies for Coordinator collection after
  acceptance: card `-61` addendum-4 acceptance/publication and the pre-existing
  worker-home staged/WIP state; no code branch was delivered by this task and no live
  remote job remains.

## Tests, review verdict and next

- **Tier 2 Linux retest complete.** 41 checks on deepthought2 + 10 on deepthought, all
  PASS; wrapper digest `06534113…`. No repository code was changed; Local -60 addendum 2
  affected tests (`50 passed`) and the Coordinator's final candidate suite are the code
  receipts. Part A only; no launch, pin installation, wrapper deployment, service, model
  or campaign. Review verdict: Coordinator technical acceptance pending; no Science
  review or extra signature requested under the three-tier rule.
- **Changed blockers / next.** No blocker found for Part A. Part B (move both confirmation
  roots' `src` to the merged main, diff from `ef936d76b` only the two wrapper files,
  rebuild pins with limits `846c6cc5…`, report pin/manifest digests and start checks;
  install nothing) waits for the Coordinator's merge of `ef936d76b` and `a51f70757` and
  explicit signal. D.3c stays P2; all STOPs, pins, attempts, limits and remote jobs
  preserved.
