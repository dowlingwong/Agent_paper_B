# compute/20261218-61 addendum 2 — Linux recheck of Local -60 addendum 1 changed wrapper parts (tier 2, no launch)

for: coordinator

## Task, base and stated next action

- **Task ID.** `compute/20261218-61` **addendum 2** (P0, tier 2, no launch), card
  `tasks/compute/20261218-61-a4-confirmation-pins-and-path-check.md` from
  `origin/coord/coordinator` (addendum 2 committed at
  `0130376a08b58b45ac494e3871e6ca5cb7b55684`; fetched tip at delivery
  `0ff5e5b6ea3f604bac598a1134c1235e75c3a8be`, writer -20 only). Local -60 addendum 1
  (`origin/coord/local` `733269b2242f130ab640a09395c7e63f5e833217`), task branch
  `local-20261218-60-a4-confirmation-analysis-release` @
  `eb005d947e0a7b2d1e0e22d0ee6a30cf3448414f`, wrapper sha256
  **`205224289962a8cd4600607136e666f74ee549ee9159e4607ece3c0b3e68aaa2`**. Authority: PLAN rows
  `R1-BC-THREE-TIERS`, `R1-BC-STAGE-SCOPE`, `R1-BC-CONTINUOUS-DISPATCH`,
  `R1-BC-EXPERIMENT-TIME`, `R1-BC-ICML-FOCUS`, `R1-LOCAL-BRANCH-LIMIT`,
  `R1-WORKTREE-LIMIT`, `R1-B-CPU-ADMISSION-RETRY` policy and
  `R1-B-4A-VARIANCE-PILOT-RESULT` on `origin/main`
  `18d745b3a59b97f127e8bbd3045a2fde255e9e91`.
- **Pause and holder.** Checked first and again before delivery:
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`;
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md`
  records RUNNING under the 16 Dec owner restart. No pause or holder blocker. D.3c remains P2
  and untouched; all STOPs, pins, attempts, limits and remote jobs preserved.
- **Base SHAs at start.** `origin/main` `18d745b3a59b97f127e8bbd3045a2fde255e9e91`;
  task card addendum 2 `origin/coord/coordinator`
  `0130376a08b58b45ac494e3871e6ca5cb7b55684`; `origin/coord/compute`
  `a00d1727c8b248aa5c516c7b52deda0a1c430126`; `origin/coord/local`
  `733269b2242f130ab640a09395c7e63f5e833217`; Local code commit
  `eb005d947e0a7b2d1e0e22d0ee6a30cf3448414f`.
- **Read from fetched refs.** `canon/README.md`, `LOCAL_BRANCHES.md`, `WORKTREES.md`,
  `PAPER_B_PLAN.md`, `PAPER_C_PLAN.md`, `COMPUTE.md`, `SCIENTIFIC_AUTHORITY.md`,
  `agents/compute/SOUL.md`; `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` and
  `BATCH_EXECUTION.md`; `docs/r1/proposals/PAPER_B_ICML_EVIDENCE_HANDOFF_20261216.md`;
  relevant `docs/r1/PLAN.md` §10 rows. Changed inputs: Local -60 addendum 1 report and commit
  `eb005d947` (wrapper `20522428…`), Local card addendum 1, Compute card -61 addendum 2, and
  Compute -61 addendum 1 evidence (wrapper base `f2264508…`).
- **Active jobs checked before each submission.** No tmux session and 0
  `condor_q -submitter dwong` jobs on deepthought2 and deepthought; no existing
  `pbc-20261218-61-add2-*` key, fixture root, bare repository or remote work directory.
  Journal IDs read; every submission recorded as `intent` before launch and `submitted`
  immediately after.
- **Next action stated before the work.** On fresh scratch fixture roots on deepthought2
  (`/var/tmp/pbc-20261218-61-add2`) and `/work/dwong/pbc-20261218-61-add2`, with synthetic
  sealed inputs and seals published to a local bare repository: (1) normal path once through the
  new wrapper; (2) copy root unwritable → probe refusal with no record, then writable retry
  succeeds; (3) planted copy-probe hang → refusal within the production bound with no record;
  (4) planted kill between the copy link and run link → consumed, later calls refused from
  either root. Report each line and the wrapper digest; keep the patch/pins off the confirmation
  roots; report on `coord/compute`.

## Result (five lines)

- **Changed wrapper only, new two-host fixture roots; no production root touched.** Wrapper
  `a4_confirmation_release.py` on `eb005d947e0a7b2d1e0e22d0ee6a30cf3448414f` sha256
  **`205224289962a8cd4600607136e666f74ee549ee9159e4607ece3c0b3e68aaa2`** (tests
  `a34186fb…`); unchanged deployed patch `49663e61…` / patched `a4_job.py` `5aaeaeaf…`.
  Four fresh fixture pairs: run roots `/var/tmp/pbc-20261218-61-add2/{run-normal,run-probe_unwritable,run-probe_timeout,run-kill_between}`
  on deepthought2 local xfs and copy roots
  `/work/dwong/pbc-20261218-61-add2/{copy-normal,copy-probe_unwritable,copy-probe_timeout,copy-kill_between}`
  on `/work` NFS; seal published in `/work/dwong/pbc-20261218-61-add2/publish.git`. Confirmation
  roots A/B unchanged: `a4_job.py` still `de3cc563…`, no canonical pins or analysis outputs; the
  patch and wrapper remain in work/evidence only.
- **Normal path PASS.** `fixture-add2-normal-1` rc 0; both consumption records valid and the
  copy record written from deepthought2 over `/work` (copy sha
  `208426fc1bad414eaeeb6bb526a2306ae1afddbdbf808ed08db70584c8d9a880`, run sha
  `a19a225295f85caf130963165497c32ee44b4d774e5f1285efd444425e979399`); release receipt
  `2e5d42d0…` verified, receipt records copy root then run root, analysis result sha
  `9148a874…`, three exports written, no temp files left on either root.
- **Unwritable copy root refused before any record, retry allowed.** Copy root mode `0500`:
  `fixture-add2-probe-unwritable-1` rc 2 **`STOP: release_copy_probe_failed`**; no consumption
  record, temp file, analysis, export or receipt on either root. After `chmod 0700`,
  `fixture-add2-probe-unwritable-2` rc 0 with valid records on both roots (receipt
  `2155fe4d…`, copy record `91e2b22b…`, run record `13e79f0d…`).
- **Planted probe hang refused within the production bound.** `planted_runner.py` replaced
  `_probe_copy_root_once` with `sleep(60)` while keeping `COPY_IO_TIMEOUT_SECONDS = 30.0`;
  `fixture-add2-probe-timeout-1` returned rc 2 **`STOP: release_copy_probe_failed`** in
  **31.382 s**, with no record, temp file, analysis, export or receipt on either root.
- **Kill between copy link and run link consumed; refused from either root.** `planted_runner.py`
  replaced `_write_run_consumption_record` with `SIGKILL` after the copy link;
  `fixture-add2-kill-between-1` died rc -9 with a valid copy record sha
  `0016d1453e50add3ec2e6f60911494f4d41f706f228d8e09c9cbadb9970774de`, no run record and no
  outputs. Later calls returned rc 2 **`STOP: release_already_consumed`** from the run root on
  deepthought2 and from the copy root on deepthought (direct and production-shape `/var/tmp`
  alias), writing nothing. **All 38 checks pass** (18 setup, 15 deepthought2 run, 5 deepthought
  copy-call); no remote job, tmux session or owned process remains; no service, model, campaign,
  audit fit or protected read was used.

## Result lines

| Requirement | Result line | Detail |
|---|---|---|
| (1) Normal path once on new wrapper | `rc=0`; both records + verified release receipt | job `fixture-add2-normal-1`; copy record `208426fc…`; run record `a19a2252…`; receipt `2e5d42d0…`; analysis `9148a874…`; receipt order copy then run; no temp files |
| (2) Copy root unwritable (`0500`) | `rc=2 STOP: release_copy_probe_failed`; no record on either root | no consumption/temp/analysis/export/receipt on either root |
| (2) Writable second call | `rc=0`; both records valid | job `fixture-add2-probe-unwritable-2`; receipt `2155fe4d…`; copy record `91e2b22b…`; run record `13e79f0d…` |
| (3) Copy-probe hang (planted `sleep(60)`, default 30 s bound) | `rc=2 STOP: release_copy_probe_failed` in 31.382 s; no record | no consumption/temp/analysis/export/receipt on either root |
| (4) Kill between copy link and run link | killed `rc=-9`; copy record present, run record absent, no reads | copy record `0016d145…`; no output/receipt |
| (4) Later call from run root (deepthought2) | `rc=2 STOP: release_already_consumed` | job `fixture-add2-kill-between-2`; wrote nothing |
| (4) Later call from copy root (deepthought, direct) | `rc=2 STOP: release_already_consumed` | root `/work/dwong/pbc-20261218-61-add2/copy-kill_between`; wrote nothing |
| (4) Later call from copy-root alias (deepthought) | `rc=2 STOP: release_already_consumed` | alias `/var/tmp/pbc-20261218-61-add2/run-kill_between -> /work/.../copy-kill_between`; wrote nothing |

## Fixture inputs, sealed fixture and substitutions

- **Published local bare repository** `/work/dwong/pbc-20261218-61-add2/publish.git`: `main`
  `f0d7a882d0821c6aebd5a423a1a789bb5137d584` (synthetic `docs/r1/PLAN.md` with one
  `R1-B-4A-CONFIRMATION` row); `coord/coordinator`
  `5e2c83d32f7410312ce33abc6b83f607cc3b6f65` (forecast commit `af728427…`; four synthetic
  seals under `reports/20261218-61-add2/<job_id>/audit-seal.json`).
- **Synthetic sealed inputs** (same construction as Compute -61 addendum 1 from cleared -61
  fixture): synthetic N=112 confirmation roster, forged synthetic audited records, synthetic
  audit plan, synthetic constants and forecast digests; each pair has its own pins and seal.
  Source checkout is sparse detached `eb005d947e0a7b2d1e0e22d0ee6a30cf3448414f`
  (`r1`, `paperC/seeds`); `PB.validate_pins` passed; export smoke passed for all four pairs.
- **Substitutions recorded.** Synthetic roster N=112, synthetic PLAN row, synthetic seals and
  forecast digests; copied six scripted attempts from the cleared -61 fixture with paths
  rewritten to each fixture run root; no real model, service, campaign, audit fit, sealed input
  or production root opened.
- **Planting method (stated because the card asks).** A fixture-only `planted_runner.py` imports
  the real `r1.c3.a4_confirmation_release` from the fixture `src` checkout and replaces one
  internal function before calling `CR.main(argv)`: `_probe_copy_root_once` with `sleep(60)`
  for the hang (default `COPY_IO_TIMEOUT_SECONDS = 30.0` kept), and
  `_write_run_consumption_record` with `os.kill(os.getpid(), SIGKILL)` for the between-link
  kill. All other code, files, roots and NFS paths are the production code path.

## Jobs, journal keys and remote evidence

| Key | Host / kind | Remote ID and logs | Final state |
|---|---|---|---|
| `pbc-20261218-61-add2-a1` | deepthought2 / tmux | pane `%0` pid `2276831`; work `/var/tmp/pbc-20261218-61-add2-work-a` | **failed before fixtures**: `deployed-release-patch.diff`/`a4_job.patched.py` missing from work dir (`FileNotFoundError`); preserved in `failed-a1/` and remote work dir |
| `pbc-20261218-61-add2-a2` | deepthought2 / tmux | pane `%0` pid `2278248`; work `/var/tmp/pbc-20261218-61-add2-work-a2` | **failed before fixtures**: setup script `WORK` still pointed at the a1 work dir, so the same missing-patch check failed; no fixture/record created; preserved in `failed-a2/` and remote work dir |
| `pbc-20261218-61-add2-a3` | deepthought2 / tmux | pane `%0` pid `2279445`; work `/var/tmp/pbc-20261218-61-add2-work-a3`; driver `driver.log`; setup rc 0, run rc 0 | **success**; 18 setup + 15 run checks pass |
| `pbc-20261218-61-add2-b1` | deepthought / tmux | pane `%0` pid `2790114`; work `/var/tmp/pbc-20261218-61-add2-work-b`; waited for `copy-kill_between` record then copy-root calls; copycall rc 0 | **success**; 5 checks pass |

No HTCondor job was submitted; no tmux session or owned process remains on either host;
`condor_q -submitter dwong` has 0 jobs. Failed attempts a1/a2 (and all fixture roots/evidence)
are preserved; no production root, confirmation root, pilot root, service, model, audit or
campaign directory was modified.

## Slots, branches and inherited temporary name

- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `a00d1727c8b248aa5c516c7b52deda0a1c430126`; `tools/worktree_budget.py --check-reuse` passed
  before reuse; previous card -61 addendum 1 was accepted at 06:27. This report and evidence are
  pushed from detached HEAD to `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** No worktree added, removed, pruned or
  detached for another worker; shared counts unchanged **321/32** worktrees (inherited excess)
  and **24/20** local branches (inherited over-limit; Compute created none).
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local
  branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf`, with pre-existing staged/WIP changes preserved
  untouched. Remaining dependencies for Coordinator collection after acceptance: card `-61`
  addendum-2 acceptance/publication and the pre-existing worker-home staged/WIP state; no code
  branch was delivered by this task and no live remote job remains.

## Review verdict, tests and next

- **Tier 2 Linux recheck complete on both hosts.** 38/38 fixture/setup checks passed (18 setup,
  15 deepthought2 run, 5 deepthought copy-call) on the changed wrapper `20522428…` with the
  unchanged deployed patch; Local's focused tests (`41 passed`) and the Coordinator's full suite
  remain the code-test receipts; this task changed no repository code and ran no full suite.
- **Review verdict:** Coordinator technical acceptance pending; no Science review or extra author
  signature requested. No launch, pin installation, patch deployment, service, model or campaign
  is authorized by this work.
- **Changed blockers / next.** All four changed-wrapper fixtures fail closed as required and the
  normal path remains intact; no blocker found. Coordinator should accept Local -60 addendum 1
  and this Linux recheck, merge `eb005d947` (and the deployed patch) into the confirmation
  candidate after its suite, send confirmation stage v2 to Science, and only after the PLAN row
  install the wrapper/patch and final pins on the confirmation roots. The author's budget answer
  is still needed before launch. D.3c stays P2; all STOPs, pins, attempts, limits and remote jobs
  preserved; evidence is in
  `reports/20261218-61-addendum-2-release-wrapper-add1-linux/` (`SHA256SUMS` sha256 `3422afd551433d1ff2c1cedbcd2619346eb0fb38e964d01c04fc8783db08ee3b`).
