# compute/20261218-61 addendum 1 — Linux two-host check of Local's release wrapper (tier 2, no launch)

for: coordinator

## Task, base and stated next action

- **Task ID.** `compute/20261218-61` **addendum 1** (P0, tier 2, no launch), card
  `tasks/compute/20261218-61-a4-confirmation-pins-and-path-check.md` from
  `origin/coord/coordinator` `24e921c436bb654401b23d0a4e6768994fa8782a`; Local -60
  (`origin/coord/local` `2a6c452ccaa585fe372ae6d9dfe5c70eea4945a5`, task branch
  `local-20261218-60-a4-confirmation-analysis-release` @
  `c231fe6001bf5a6681fac33616147794687d6ec5`). Authority: PLAN rows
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
  `origin/coord/coordinator` `24e921c436bb654401b23d0a4e6768994fa8782a`;
  `origin/coord/compute` `35ebcf40c8fc1773711eba591d377b418fc9b3e6`;
  `origin/coord/local` `2a6c452ccaa585fe372ae6d9dfe5c70eea4945a5`.
- **Read from fetched refs.** `canon/README.md`, `LOCAL_BRANCHES.md`, `WORKTREES.md`,
  `PAPER_B_PLAN.md`, `PAPER_C_PLAN.md`, `COMPUTE.md`, `SCIENTIFIC_AUTHORITY.md`,
  `agents/compute/SOUL.md`; `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` and
  `BATCH_EXECUTION.md`; `docs/r1/proposals/PAPER_B_ICML_EVIDENCE_HANDOFF_20261216.md`;
  relevant `docs/r1/PLAN.md` §10 rows. Changed inputs: Local -60 code and report, card -61
  and addendum 1, `deployed-release-patch.diff` (`49663e61…`), deployed `a4_job.py`
  (`de3cc563…`), and the cleared `-61` fixture files.
- **Active jobs checked before each submission.** No tmux session and 0 `condor_q -submitter
  dwong` jobs on deepthought2 and deepthought; no existing `pbc-20261218-61-add1-*` key,
  fixture root, bare repository or copy root. Journal IDs read; every submission recorded as
  `intent` before launch and `submitted` immediately after.
- **Next action stated before the work.** Build cleared synthetic sealed-input fixture pairs
  on deepthought2 local disk and `/work/dwong` shared NFS with a seal published to a local bare
  repository; run the release wrapper from the run root on deepthought2 (normal path,
  consumption on both roots, release receipt, publication list with the patched `a4_job.py`);
  test a second job id, a copy-root call on deepthought, a kill after consumption before the
  receipt, and an unwritable copy root; state the `/work` NFS risk and smallest remedy; keep
  the patch in work/evidence, not installed on the confirmation roots; report on
  `coord/compute`.

## Result (five lines)

- **Two-host fixture built on cleared synthetic inputs; patch not installed on confirmation roots.** Wrapper
  `a4_confirmation_release.py` sha256 **`f22645081ece6b9c1e78db8c020cab67e33f18047cb5e1170c5322c97c9ac250`** on
  `c231fe6001bf5a6681fac33616147794687d6ec5`; patched `a4_job.py` sha256
  **`5aaeaeaf63919de57893d3bd35061b1e6478fead992f2048f3f07bc321977f32`** (base `de3cc563…`, patch
  `49663e61d54c2e17d87133c685706c008f87f70a334c25436ccf54468c506b92`). Three fixture pairs: run roots
  `/var/tmp/pbc-20261218-61-add1/{run-normal,run-kill,run-unwritable}` on deepthought2 local xfs and copy roots
  `/work/dwong/pbc-20261218-61-add1/{copy-normal,copy-kill,copy-unwritable}` on `/work` NFS; seal published in local
  bare `/work/dwong/pbc-20261218-61-add1/publish.git` (`main` `7b2b4a60…`, forecast `b90975d6…`, seal commit
  `75df9678…`). Production roots A/B unchanged: `a4_job.py` still `de3cc563…`, no canonical pins, no analysis outputs;
  patched file and patch kept in work/evidence and fixture roots only.
- **Normal path PASS.** Wrapper exited 0 with job id `fixture-add1-release-1`: durable consumption record on **both**
  roots (run-record sha **`e25904ab1bb0494601c8c0af75d0008c7d65d0889c248e989ce29907f057054d`**, copy-record sha
  **`90f6188308eb53ccff8d312827c2c33011b5e9c2b0fcee75e95a8413616701d9`** written from deepthought2 over `/work` and
  visible on deepthought); release receipt sha **`368c9b0d45d5680eaec4120518b3d804a48300ca9472c4e3019d115a36c1df86`**;
  frozen analysis result sha **`c8dd814a97f970dc626e46a77f346ebb240b428fcc0940bed7369994a125c06e`**; three export
  digests accounting `fd33fb17…`, switch `6efb6ac7…`, exposure `25a8390c…`; `verify_release_for_publication`
  accepted. Patched `a4_job.py` publication list rc 0 (list sha `763c07c3…`, 50 entries) accepted the release
  receipt (`confirmation-release-receipt.json`, category `stage-pin-or-wrapper`), the analysis
  (`released-confirmation-analysis`) and all three exports (`released-confirmation-export`).
- **Single-use refusals PASS.** A second call with another job id on the run root and a call from the copy root on
  deepthought (direct `/work/dwong/.../copy-normal` and the production-shape alias
  `/var/tmp/pbc-20261218-61-add1/run-normal -> copy-normal`) all returned rc 2 `STOP: release_already_consumed` and
  wrote nothing (copy-root top-level entries and consumption digest unchanged).
- **Kill after consumption before receipt PASS.** The kill fixture was killed (`SIGKILL`, rc -9) 1.198651 s after launch
  while the wrapper was in the slow post-consumption analysis step (`bootstrap_replicates=200000`) and before any
  receipt/result/export existed; both consumption records were durable and present. A later call with another job id
  returned rc 2 `STOP: release_already_consumed`; no analysis output or receipt was ever created.
- **Unwritable copy root PASS.** With copy root mode `0500`, the wrapper returned rc 2 `STOP: release_copy_write_failed`
  with no analysis output, export directory or release receipt on either root; the run-root consumption record was
  present (fail-closed) and the copy root had none. A later call refused `STOP: release_already_consumed`.
  **All 34 checks pass** (14 setup, 15 deepthought2 run, 5 deepthought copy-call); no remote job, tmux session or owned
  process remains; no service, model, campaign, audit fit or protected read was used.

## Result lines

| Operation | Result line | Detail |
|---|---|---|
| Normal path once (run root on deepthought2) | `rc=0`; summary JSON printed | `job_id=fixture-add1-release-1`; receipt `368c9b0d…`; analysis `c8dd814a…`; exports `fd33fb17…` / `6efb6ac7…` / `25a8390c…` |
| Second call, another job id (`fixture-add1-release-2`) | `rc=2 STOP: release_already_consumed` | both consumption records still name `fixture-add1-release-1`; no file changed |
| Call from copy root on deepthought (direct) | `rc=2 STOP: release_already_consumed` | `--root /work/dwong/pbc-20261218-61-add1/copy-normal`; consumption visible sha `90f61883…` |
| Call from copy-root alias on deepthought | `rc=2 STOP: release_already_consumed` | alias `/var/tmp/pbc-20261218-61-add1/run-normal -> /work/dwong/pbc-20261218-61-add1/copy-normal`; wrote nothing |
| Kill after consumption before receipt | killed `rc=-9`; both consumption records present; no receipt/result; later call `rc=2 STOP: release_already_consumed` | kill at 1.198651 s; `receipt_before_kill=false`, `result_before_kill=false` |
| Copy root made unwritable (`0500`) | `rc=2 STOP: release_copy_write_failed` | no analysis/exports/receipt; run-root consumption present, copy-root consumption absent; later call `rc=2 STOP: release_already_consumed` |
| Patched `a4_job.py` publication list | `rc=0`, 50 entries | release receipt entry `confirmation-release-receipt.json` + analysis entry + 3 export entries accepted; list sha `763c07c3…` |

## How the wrapper writes the copy-root consumption record and `/work` NFS risk

- **Path and mount.** From the run root on deepthought2, the wrapper resolves the expected copy root
  `/work/dwong/<stage>/campaign-copy` (fixture: `/work/dwong/pbc-20261218-61-add1/copy-normal`) and writes
  `confirmation-analysis-consumed.json` there with `os.open(O_WRONLY|O_CREAT|O_EXCL, 0600)`, a full write, `os.fsync`
  of the file, then `os.open(dir, O_RDONLY)` + `os.fsync` of the directory. On deepthought2 `/work` is NFSv4
  (`work:/work_storage/work`, options `hard,relatime,vers=4.2,timeo=600,retrans=2,proto=tcp`), while `/var/tmp` is
  local xfs. The fixture wrote the copy record from deepthought2 over `/work` and deepthought read the same file; a
  fresh timed `open + write + fsync + unlink` probe in the fixture copy directory from deepthought2 at
  05:25:42Z succeeded in **0.019 s** (`NFS_DEEPTHOUGHT2.txt`).
- **Could the 16 Dec NFS trouble block it?** **Yes.** The known deepthought2 `/work` condition (opening a file at
  times hangs while `stat` answers and deepthought reads the same file; `nfs4_schedule_state_manager` kernel log)
  can block the copy-root `open`/`write`/`fsync`/dir-`fsync` because the mount is `hard` and the wrapper places no
  time bound on that I/O. The copy write is step 3, after seal/identity/spend checks and the **run-root consumption
  write**, and before any analysis or export.
- **Fail-closed outcome.** If the copy write returns an error, the wrapper raises `release_copy_write_failed` before
  `_run_analysis`/`_run_exports` (confirmed by the unwritable-copy-root fixture): no analysis result, export or
  release receipt exists, but the run-root consumption record is already durable, so the single-use allowance is
  consumed and any later call refuses `release_already_consumed`. If the write *hangs* and the process is killed,
  the same run-root consumption record remains and blocks retry; no analysis/exports/receipt were produced. If NFS
  recovers, the call either completes normally or fails closed as above; never retry outside the ledger.
- **Smallest remedy.** No wrapper code change is required for correctness (it is already fail-closed). Per
  `canon/COMPUTE.md`, before starting the one-shot release on deepthought2 run a **bounded open/fsync probe on the
  exact copy-root directory** (e.g. `timeout 15` creating, writing, fsyncing and unlinking one probe file there)
  and do not start the wrapper if it stalls or fails; if `/work` is unhealthy, wait for the host administrator or
  change the copy root only by a reviewed stage/pin change. A bounded timeout inside the wrapper's copy-root
  consumption write (failing closed with `release_copy_write_failed`) would be the smallest code remedy should the
  Coordinator want a hang-proof wrapper before stage v2; nothing was changed here.

## Fixture inputs, publication repository and substitutions

- **Published local bare repository** `/work/dwong/pbc-20261218-61-add1/publish.git`: `main`
  `7b2b4a60fb865be501de62aace5e88806db4a404` (synthetic `docs/r1/PLAN.md` with exactly one
  `R1-B-4A-CONFIRMATION` row); `coord/coordinator` `75df96782d04a8dbfa9b2b94be5844d917c2d02d` (forecast commit
  `b90975d64ab70f80fbf8c3af61cb541f8621fa58`; three published seals under `reports/20261218-61-add1/<job_id>/audit-seal.json`).
- **Synthetic sealed inputs** (same across pairs): roster file sha `b7a1669d…` (canonical `93142296…`, synthetic N=112
  confirmation roster), forged synthetic audited records sha `77c957c0…`, synthetic audit plan sha `132050aa…`
  (canonical `plan_canonical_sha256`), synthetic constants sha `e1b64a67…`, synthetic forecast digests sha
  `f127815d…`. Each pair has its own pins (`normal` full `cb3729b7…` / first `fd741e01…` / map `64006f6f…` / seal
  `43bc5b11…`; `kill` full `2b908b81…` / first `b82ec22b…` / map `76a849f6…` / seal `e62c9bc8…`; `unwritable`
  full `4934920c…` / first `77c0d3f5…` / map `da28f760…` / seal `0fca6d8c…`; configs `3ee05cc1…` normal/unwritable
  and `b83451fc…` kill).
- **Source checkout.** Sparse detached `c231fe6001bf5a6681fac33616147794687d6ec5` (`r1`, `paperC/seeds`) in each
  fixture root `src`; origin set to the fixture bare repository. `PB.validate_pins` passed for every pair.
- **Substitutions recorded.** Synthetic roster N=112 (not production N=329), synthetic sealed audit records via
  `CA._synthetic_audits`, synthetic constants (sigma 1.0 per task), synthetic PLAN row, synthetic forecast digests
  and seal; copied 6 scripted attempts from the cleared -61 fixture into `batch-output` with paths rewritten to the
  fixture run root and terminal `manifest_sha256` updated; no real model, service, campaign, audit fit, sealed
  input or production root opened. The kill pair's config uses `bootstrap_replicates=200000` (normal/unwritable 4)
  solely to make the post-consumption window observable for the SIGKILL test. For the publication-list call only,
  `_verify_copy_records` was stubbed (the scratch fixture has no production `durable-copy/records.sha256`; durable
  copy is already proven by `-54`/`-59` receipts).

## Jobs, journal keys and remote evidence

| Key | Host / kind | Remote ID and logs | Final state |
|---|---|---|---|
| `pbc-20261218-61-add1-a1` | deepthought2 / tmux | pane_pid `2226249`; `/var/tmp/pbc-20261218-61-add1-work-a/failed-a1/` | setup failed before fixture creation: sparse checkout lacked `paperC/seeds/registry_v1.json`; preserved |
| `pbc-20261218-61-add1-a2` | deepthought2 / tmux | pane_pid `2227379`; `work-a/failed-a2/`; partial dirs `/var/tmp/pbc-20261218-61-add1-failed-a2`, `/work/dwong/pbc-20261218-61-add1-failed-a2` | setup failed copying old `fake-sidecar-pin` path; no wrapper call; preserved |
| `pbc-20261218-61-add1-a3` | deepthought2 / tmux | pane_pid `2229072`; `work-a/failed-a3/`; partial dirs `/var/tmp/pbc-20261218-61-add1-failed-a3`, `/work/dwong/pbc-20261218-61-add1-failed-a3` | setup smoke-check KeyError after normal pair built; no wrapper call; preserved |
| `pbc-20261218-61-add1-a4` | deepthought2 / tmux | pane_pid `2230846`; `work-a/setup.{out,err,rc}` (`rc 0`), `run_a.{out,err,rc}` (`rc 0`); active fixtures `/var/tmp/pbc-20261218-61-add1/` and `/work/dwong/pbc-20261218-61-add1/` | **success**; 14 setup + 15 run checks pass; journal intent → submitted |
| `pbc-20261218-61-add1-copycall-b1` | deepthought / tmux | pane_pid `2765671`; `/var/tmp/pbc-20261218-61-add1-work-b/copycall.{out,err,rc}` (`rc 0`); result `/work/dwong/pbc-20261218-61-add1/copy_call_b_results.json` sha `8c996380…` | **success**; 5 checks pass; journal intent → submitted |

No HTCondor job was submitted; no tmux session or owned process remains on either host; `condor_q -submitter dwong`
has 0 jobs. Failed fixture attempts a1–a3 and all fixture roots/evidence are preserved; no production root,
confirmation root, pilot root, service, model, audit or campaign directory was modified.

## Slots, branches and inherited temporary name

- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip `35ebcf40c8fc1773711eba591d377b418fc9b3e6`;
  `tools/worktree_budget.py --check-reuse` passed before reuse. This report and evidence are pushed from detached
  HEAD to `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** No worktree added, removed, pruned or detached for another
  worker; shared counts unchanged **321/32** worktrees (inherited excess) and **24/20** local branches (inherited
  over-limit; Compute created none).
- **Inherited temporary local name (not released):** worker home `/Users/wongdowling/Documents/agent_paper_B-workers/compute`
  remains on inherited local branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf`, with pre-existing staged/WIP changes preserved untouched. Remaining
  dependencies for Coordinator collection after acceptance: card `-61` addendum-1 acceptance/publication and the
  pre-existing worker-home staged/WIP state; no code branch was delivered by this task and no live remote job
  remains.

## Review verdict, tests and next

- **Tier 2 Linux checks complete on both hosts.** 34/34 fixture checks passed (14 setup, 15 deepthought2 run,
  5 deepthought copy-call); affected wrapper/publication paths exercised on Linux with the patched deployed
  `a4_job.py`; Local -60's focused tests (36 passed) and the Coordinator's full suite on merge candidate
  `034a1266d` remain the code-test receipts; this task changed no repository code and ran no full suite.
- **Review verdict:** Coordinator technical acceptance pending; no Science review or extra author signature
  requested. No launch, pin installation, patch deployment, service, model or campaign is authorized by this work.
- **Changed blockers / next.** Normal, second-call, copy-root, post-kill and unwritable-copy-root paths all fail
  closed as required; the only operational caution is the `/work` NFS write from deepthought2 (bounded open/fsync
  probe before the one-shot release). Coordinator should accept Local -60, merge `c231fe600` and the deployed patch
  into the confirmation candidate after its suite, send confirmation stage v2 to Science, and only after the PLAN
  row install the wrapper/patch and final pins on the confirmation roots. The author's budget answer is still
  needed before launch. D.3c stays P2; all STOPs, pins, attempts, limits and remote jobs preserved; evidence is
  in `reports/20261218-61-a4-confirmation-release-wrapper-linux/` (`SHA256SUMS` sha256 `32374b29…`).
