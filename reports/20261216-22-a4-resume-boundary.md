# compute/20261216-22 — §4A resume keeps the two-campaign boundary; scripted run of the real scripts (tier 2, NO launch)

for: coordinator / science

## Statement

- **Task ID.** `compute/20261216-22` (P0 first; tier 2 engineering, NO launch). D.3c remains P2 and untouched.
- **Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` names session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; `STATE.md` says RUNNING under the explicit owner restart. No pause blocker.
- **Base SHAs at start.** `origin/main` `93ae747221a34afd8f0ab7edea02c38f2694eefa`; `origin/coord/coordinator` `a4f02d7b4ced74ced260f2c1e4287e9f292d4b5e`; `origin/coord/compute` `be619a38abaf0fdfdb800a8202b63ea2514ba77e` (report slot reused at this tip).
- **Next action stated before the work.** Fix `a4_job.py resume`/`resume_after_stop.sh` so the phase selects the pin file and `full` requires a complete first pair plus a prior continuation start-check receipt; deploy the two files to the durable `/work` root; run one scripted end-to-end sequence through the real scripts in a `/tmp` copy on deepthought with fake `nvidia-smi`, scripted manager/worker, deterministic audit runner and stub sidecar; report the two new digests and the result.

## Result (five lines)

- **Resume boundary fixed (two files only).** `a4_job.py resume <job_id> <first-pair|full>` is a required argument: `first-pair` uses `pins-first-pair.json`; `full` uses `pins-full.json` and is refused before any side effect unless both first-pair campaigns are COMPLETE and a passing `continuation-*.json` start-check receipt exists; `first-pair` is also refused once a continuation has started. `resume_after_stop.sh <job_id> <phase>` validates the phase, selects the matching pin file for the lease wrapper and passes the phase to `a4_job`.
- **New digests.** `a4_job.py` sha256 `fddc8580b529a06bfe3e6b6249a2b3f397ca65f945998d237443e1c4fd3151fe` (old `ba8a3464…`); `scripts/resume_after_stop.sh` sha256 `79ab1aeb9c6ae4807ba1091893d5d73411aa27f6f36e88af288b434604e72436` (old `618717ec…`). Pin files, `launch_wrapper.py`, `lease_runner.py`, `observed.json`, roster, X model and the other five scripts keep their digests. Both fixed files are installed in `/work/dwong/pbc-20261216-19-a4`.
- **Scripted run PASS (37/37 checks, exit 0).** Attempt 3 at `/tmp/pbc-20261216-22c` on deepthought: first pair `F` COMPLETE, `X` attempt-01 `INFRASTRUCTURE_STOP` (`service_lost`, `SidecarLost`, retryable), automatic attempt-02 COMPLETE; `resume first-pair` left exactly the two campaigns and added no attempt and no next start; `resume full` before continuation refused (`STOP: full resume refused: continuation has not been started`), changing no attempt, batch result or start-check receipt; continuation reached four COMPLETE campaigns; audit records COMPLETE for 4 campaigns / 2 shared starts; blinded summary `MISSING` with no N and `upper_planning_sd=null`; publication list generated.
- **Publication-list content check PASS.** 52 entries, each digest/size metadata only and no sealed path (`chunk/**`, `audit/**`); terminal/intent entries carry only path/relative/category/bytes/sha256, with no `records_written`, `spending`, `exposure`, `parsed_metrics` or `y_raw` content; scanning every listed file against 74 sealed campaign/audit outcome values gave 0 hits. The `observed.json` entry matches the immutable `lease-running-test-job-22-pub-01-…json` copy because the publication-list command runs under the lease wrapper and the at-rest bytes are restored on release.
- **Kev fits watch.** Active job on TASL-7 unchanged: `pbc-20261216-12-kev-fits-rest26` (tmux session alive; no new intent/submission). At 17:25Z 15/26 remaining fits done plus the original fit = **16/27**, active `f1_lr1e-4_s1`, `used_gpu_s_all_fits=29411` of the 72000 s guard; selector still waits for 27/27.

## Fix (card item 1)

- `a4_job.py` modes unchanged except `resume` now requires `first-pair|full`; `cmd_resume` checks `_first_pair_campaigns_complete()` (both first-pair campaign ids have latest terminal `COMPLETE`, independent of the later full `batch_result.json`) and `_continuation_start_check_exists()` (a passing `paperb_a4_storage_start_check/v1` `continuation-*.json` receipt) before any reconciliation, start check or write. The phase pin file is passed to `PB.run_batch`.
- `resume_after_stop.sh` accepts `<launcher_job_id> <first-pair|full> [--reconcile-attempt DIR --reason CODE]`, selects `pins-first-pair.json` or `pins-full.json` for `lease_runner.py`, and invokes `launch_wrapper.py job resume "$JOB_ID" "$PHASE" "$@"`. Missing job id still exits 64.
- No change to `pins-full.json`, `pins-first-pair.json`, `launch_wrapper.py`, `lease_runner.py`, `a4_start_check.py`, `observed.json`, manifests, limits, STOPs or attempts.

## Scripted run (card item 2)

Throwaway copy `/tmp/pbc-20261216-22c/root` of the durable root with copied scripts' `ROOT` pointing to the copy, its own test pins, and test roster blocks `start=[13000001,13000056]`, `audit=[13200001,13200560]` (no real-roster seed used). Fake `nvidia-smi` (two synthetic L40S UUIDs, no GPU), a small compiled ELF proposer returning `/health` with matching process identity, production `r1.c3.serve.Sidecar` stub, and a test-only `sitecustomize` injecting `ScriptedRandomManager`, `SeededConfigMetricWorker` and a deterministic audit runner. No GPU, real model, service, real campaign, protected read or real-root write occurred.

| Step | Result |
|---|---|
| `01_first_pair` (`start_first_pair.sh`, fail target `digits_mlp__s13000001:X` attempt 1) | rc 0; exactly 3 attempt dirs: `F/attempt-01` COMPLETE, `X/attempt-01` INFRASTRUCTURE_STOP `service_lost`, `X/attempt-02` COMPLETE; 2 campaigns total, no second-start dirs; `batch_result.json` COMPLETE 2/2 |
| `02_resume_first_pair` (`resume_after_stop.sh <job> first-pair`) | rc 0; `attempts_run=0`, exactly the same 2 campaigns/3 attempts and terminal digests; no `digits_mlp__s13000002` campaign; passing `resume-…` start-check receipt; `observed.json` restored |
| `03_resume_full_early` (`resume_after_stop.sh <job> full` before continuation) | rc 1; `STOP: full resume refused: continuation has not been started (no passing continuation start-check receipt)`; no new attempt, batch result unchanged, no start-check receipt, observed restored |
| `04_continuation` (`start_continuation.sh`) | rc 0; 4 campaigns COMPLETE (2 starts × F/X), later 2 attempts only; passing `continuation-…` start-check receipt; pins/wrappers digests unchanged |
| `05_audit` (`run_audit.sh`) | rc 0; `audit_records.json` status COMPLETE, 4 campaigns, 2 shared starts, 0 failures; audit CPU resume receipt present |
| `06_summary` (`run_blinded_summary.sh`) | rc 0; status `MISSING`, `upper_planning_sd=null`, `pooled_rms_sd=null`, no `starts_total` (108 missing arms; no N with two starts) |
| `07_publication_list` (`make_publication_list.sh --summary`) | rc 0; 52 entries, 0 entry problems, 0 sealed files, 0 content hits across 74 sealed outcome values, terminal records digests only |

Attempts 1 (`/tmp/pbc-20261216-22a`) and 2 (`/tmp/pbc-20261216-22b`) are preserved: attempt 1 stopped on a test-harness `IsADirectoryError` after first-pair checks; attempt 2 passed all checks except an over-strict observed-digest check that did not account for the lease wrapper's running copy. Attempt 3 (`/tmp/pbc-20261216-22c`) is the passing receipt. Journal intents/submissions: `pbc-20261216-22-a4-resume` (pane `%0` pid 2516094), `…-a2` (pane `%0` pid 2517243), `…-a3` (pane `%0` pid 2520045), all on deepthought; each session ended, remaining matching processes `[]`, no GPU or scheduler job.

## Evidence

Under `reports/20261216-22-a4-resume-boundary/evidence/` (SHA256SUMS in that directory):

| File | SHA-256 |
|---|---|
| `a4_job.py` | `fddc8580b529a06bfe3e6b6249a2b3f397ca65f945998d237443e1c4fd3151fe` |
| `resume_after_stop.sh` | `79ab1aeb9c6ae4807ba1091893d5d73411aa27f6f36e88af288b434604e72436` |
| `run_test.py` (test harness) | `b6c2bb5519b9cbcefa078461899b052e00adf82b38b0e47934f82da5bd572573` |
| `attempt3/result.json` | `ee57cf8aff3503bf8676648f875a0d1494fd3ea780bdd633e4c37e34c36ec9d9` |
| `attempt3/run.log` | `2cb8b193e5b6625c31f827d2f3be445cbb482ae6b174d656987f96ea945072f1` |
| `attempt3/root/publication-list.json` | `54e9beb2a3ec049bf0b16975652c58605d486c574f284dcb4038bd603507bd2c` |
| `attempt3/root/summary.json` | `b09beedf5568df6c825acb0068fcc3ff737d135c71f4c6ada20fb7490ba585d3` |
| `real_root_sha256.txt` | before/after root digests, unchanged pins/wrappers/scripts |
| `sitecustomize.py`, `fake_server.c`, `nvidia_smi.py`, `stub_sidecar.py` | test fixtures |

Key run digests: first-pair terminals `3a839972a61cd66ec0c597ea26e7b657dc1dbdb666fe79d5d61cc3d77bb909c5` (F attempt-01), `0d407c8bf29f51b9c247c29e06da57e9a6ad225a8f9b8fac674f79610029a8c3` (X attempt-01 infrastructure stop), `0fa1352a9bde194c6e97e69ea0dfc4c5428e6e80fb9337934a48127403c50c43` (X attempt-02). Real root after deploy: old digests `ba8a3464…`/`618717ec…` replaced by the two new digests; pins `2536f12f…`/`26ed4d2c…`, wrapper `d48c9281…`, lease wrapper `9e00c86d…`, `observed.json` `4fee0fcf…`, roster `499f677f…`, X model `cbab9912…` unchanged; no batch-output, audit, start-checks, lease-records, summary or publication-list left in the real root.

## Tests, tier and review

- **Affected checks on final code/root:** Python AST parse, `bash -n`, missing-job-id rc 64, both `PB.load_pins` checks, dry-run plans (4 full / 2 first-pair, common manifests byte-identical), and the 37-check scripted end-to-end run above. No repository code, test suite source or pinned file changed, so no full suite was warranted.
- **Tier 2; Coordinator technical acceptance owns acceptance.** No Science review, PLAN row, author signature, STOP change, attempt limit change or resource allowance change. No launch of §4A services/campaigns on the real root; Science/PLAN row still govern any real start. D.3c remains P2 untouched.

## State, slots, jobs, next

- **Slots/limits.** Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` reused at `be619a38abaf0fdfdb800a8202b63ea2514ba77e` after `--check-reuse` passed; clean/detached; dependency: this report's delivery on `coord/compute`. No new local branch or worktree; local branches 20/20; worktrees 321/32 (additions frozen).
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned local worktree with old WIP preserved/untouched; dependency: Coordinator collection after acceptance; no other inherited local name.
- **Remote jobs.** No new scheduler or detached session left running for task -22. Kev fits job `pbc-20261216-12-kev-fits-rest26` continues unchanged (16/27 at 17:25Z; selector waits).
- **Next.** Coordinator technical acceptance of this delivery, then the §4A stage record/pins packet can go to Science for the first-pair approval; `resume full` remains refused until a continuation receipt exists. Publication to `main` belongs to the Coordinator.
