# local/20261217-43 — P0 §4A confirmation exports and three-arm walkthrough (tier 2)

for: coordinator / writer

## Stated before the work

- **Task ID.** `local/20261217-43` (P0, tier 2): write the three §4A confirmation exports (accounting, F/X switches, exposure), the opportunity extractor feeding `a4_exposure_map classify`, and a synthetic three-arm walkthrough from roster N=112 through confirmation analysis to the three exports, including rejected first proposal, unparseable proposal, controller stop, training failure, one infrastructure retry and one missing audit. Synthetic records only; no real root, protected data, outcome value or launch.
- **Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` names `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same session; `STATE.md` and `coordinator.md` record RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** Task base `origin/main` `2b065ae67554359e74b4bbbfebd06d5acabd76c9`; `origin/coord/local` `e9e6f0ea088e142ad05ab7a1e7f7ff6f12ffaa83`; `origin/coord/coordinator` `e8b17ca35d6e141eace565a705ad796c290434b5`. Zero local branches created; local branches **20/20**; worktrees **321/32** (additions frozen at 32). Reused the owner-released detached task slot `.scratch/gate-wrapper-base-20261213` after `--check-reuse` passed at the published `-41` tip `9a0a70f491cbbe53d244cfa012a5b2eb0b65dc5a` (accepted/merged in main `bf44ae920`), then switched detached to the approved base. Never allocated per poll, report or revision.
- **Next action stated before the work.** Run the three-arm walkthrough on current code, report what breaks with file, line and case, then fix only missing/defective export paths without touching the pilot path, frozen analysis or 11 pinned release files; deliver one branch, affected tests, one matched full suite and column definitions for Writer.

## What broke first, then fixes

1. **The three exports and the ledger opportunity extractor did not exist.** `r1/c3/a4_confirmation_exports.py` was absent; `r1/c3/a4_exposure_map.py` had the frozen map builder/classifier and `classify` CLI but no campaign-ledger opportunity extractor. Added one new module with the three exports and the extractor; no existing file changed.
2. **Failed retry attempt without `ledger.jsonl` (walkthrough case).** On the infrastructure retry, `attempts/<campaign>/L/attempt-01/chunk/campaigns/<campaign>/` held `a4_ledger.jsonl`, `events.jsonl` and `snapshots/final.json` but no `ledger.jsonl` because the transport failed before the first proposal was answered (terminal spending `worker_runs=0`, `manager_requests=2`, reconciled). The first reader refused `attempt_records_missing` at `r1/c3/a4_confirmation_exports.py:241` `_reconcile_attempt` (record-load block near lines 276-303). Fixed there: a non-COMPLETE attempt with zero terminal worker runs may treat the missing ledger as empty, while still reconciling terminal `manager_requests` against `events.jsonl` and `a4_ledger.jsonl`; failed attempts are counted apart from accepted attempts.
3. **No defect found in the existing pilot path or frozen analysis.** The walkthrough exercised `a4_pilot_batch`, `a4_pair_check`, `a4_audit_plan`, `a4_audit_runner`, and the frozen `a4_confirmation_analysis` with three arms and the six faults; existing checks accepted the fault cases (pair checks passed all 112 starts; audit recorded one missing audit; analysis returned `OK_PRIMARY_SECONDARY_MISSING`). `a4_confirmation_analysis.py` and the 11 pinned release files were not read for modification or changed; diff vs base is three added files only.

## Result

- **Module `r1/c3/a4_confirmation_exports.py`** (CLI `python -m r1.c3.a4_confirmation_exports {accounting,switch,exposure,extract-opportunities}`):
  - Every command first applies the frozen analysis's PLAN §10 guard (`R1-B-4A-CONFIRMATION`; `a4_confirmation_analysis.require_stage_plan_row` or `check_stage_plan_row_text`), then reads accepted attempts (highest attempt number per campaign/arm; earlier superseded attempts counted apart and reconciled), and writes exactly one file with `O_EXCL` + full write + fsync. Refusals print fixed codes only; no campaign outcome value or path appears in an error/log.
  - **Accounting** reconciles each accepted attempt's `terminal.json` spending against `ledger.jsonl` (charged runs via pair-check helpers, verify runs 2*r), `events.jsonl` (worker events, sends) and `a4_ledger.jsonl` (request count), and checks outcome categories (`complete`, `early_ends`, `cap_ends`, `failures`) against the roster denominator. Plants in tests prove named refusals for worker-run/request mismatches and unreconciled terminal spending.
  - **Switch summary** uses `a4_pair_check._load_arm` and `_compare_arm_pair` for F/X; a pair-check failure refuses with `switch_<pair-code>`. It reports each start's first difference once by direction, starts that agree throughout, the overall denominator, and all later action/decision differences as a separate shadow count.
  - **Exposure** extracts one opportunity per accepted ledger trial (skips and invalid proposals included) by replaying kept structured edits over `snapshots/final.json` start files with the released normal form (`r1.c3.features`/`train.serialize`) and validating every prompt with `a4_exposure_map.parse_prompt_opportunity`. The extractor writes JSONL accepted by `a4_exposure_map classify`; the exposure export verifies the map digest, cross-checks official `a4_exposure_map.classify_opportunities` on F/X and reconciles offers/runs/keeps to the accepted ledger rows. It reports offers, skips, runs and keeps by task, arm (F, X, L) and frozen class.
  - **Walkthrough test** `r1/tests/test_a4_confirmation_walkthrough.py` runs roster N=112 → pins → 336 manifests → 336 scripted F/X/L campaigns + 1 infrastructure retry → 112 pair checks → audit plan → scripted audit with one missing L audit → frozen confirmation analysis (`OK_PRIMARY_SECONDARY_MISSING`) → the three exports. Fault start: all three arms include rejected first proposal, unparseable proposal, training failure at trial 3 and controller stop at E0 trial 4 (early end, w=1); the F/X pair and L both carry them. Switch start: F runs/X skips; reverse start: F skips/X runs; two starts per task also give F/X variation; verify actions at E2 trial 2 on verify-start F/X; verify-start L attempt-01 is the one infrastructure retry; verify-start L audit is the one missing audit. All 112 pair checks pass; 337 attempts (336 accepted + 1 failed apart); accounting totals reconcile; analysis retains full primary F-X and reports missing secondary L.
- **Column definitions for Writer** (also embedded in export JSON):

| Export · column | Definition |
|---|---|
| Accounting · `starts` | roster start × arm assignments for the task (N/7 starts per arm; 16 for N=112) |
| Accounting · `present` | accepted campaign attempts found for the task and arm |
| Accounting · `complete` | accepted COMPLETE at final snapshot `ended_on=worker_runs`, spending `worker_runs=W=20` |
| Accounting · `early_ends` | accepted COMPLETE with documented early end `ended_on=stop` or `no_fundable_candidate` |
| Accounting · `cap_ends` | accepted COMPLETE at `ended_on=llm_call_cap` with `manager_requests=80` and `<20` worker runs |
| Accounting · `failures` | accepted STOP/INFRASTRUCTURE_STOP/BUDGET_STOP/other non-complete terminal, or absent roster campaign (`failure_causes` has causes; `ended_on` has end reasons) |
| Accounting · `trials` | ledger trial rows of accepted attempts |
| Accounting · `invalid_proposals` | invalid/failed_invalid trials with a structured edit rejected before/at edit application (`proposal_precondition_failed`/`edit_failed`) |
| Accounting · `unparseable_proposals` | invalid/failed_invalid trials without a structured edit (`proposal_precondition_failed`, parse failed) |
| Accounting · `rule_skips` | skipped trials with `control.skip_reason` `rule_noop`/`rule_duplicate` |
| Accounting · `value_skips` | skipped trials with `control.skip_reason` `prior_no_gain` |
| Accounting · `other_skips` | skipped trials with another recorded reason (e.g. `inactive_key`) |
| Accounting · `training_failures` | executed worker trials ending invalid with a failure other than precondition/edit application |
| Accounting · `verify_runs` | extra charged worker runs from verify actions (`2*r` per verify record) |
| Accounting · `keeps` | ledger decisions kept (first valid trial included) |
| Accounting · `executed_runs` | ledger trials whose worker ran once (base runs, exclusive of verify runs) |
| Accounting · `worker_runs` | terminal spending `worker_runs` summed over accepted attempts; equals `executed_runs + verify_runs` |
| Accounting · `manager_requests` | terminal spending `manager_requests` (sends) summed over accepted attempts |
| Accounting · `unused_budget` | unused worker-run budget `20 - worker_runs` over accepted attempts (= `unused_worker_runs`) |
| Accounting · `unused_manager_requests` | unused manager-send budget `80 - manager_requests` over accepted attempts |
| Accounting · `failed_attempts` | superseded attempts counted apart: attempts, trials, worker_runs, manager_requests, verify_runs, keeps by task/arm/status/cause |
| Switch · `roster_starts` | roster starts for the task |
| Switch · `denominator` | starts with both F and X accepted attempts and a passing F/X pair check (overall denominator is the sum over tasks) |
| Switch · `unpaired_starts` | roster starts without both F and X accepted attempts |
| Switch · `agree_throughout` | denominator starts with no differing F/X action or keep decision on the common prefix |
| Switch · `first_difference` | one count per denominator start at its first differing action/decision: `F_runs_X_skips`, `F_skips_X_runs`, `F_keeps_X_discards`, `F_discards_X_keeps`, `other_action_difference`, `other_decision_difference` |
| Switch · `later_differences` | shadow count of differing actions/decisions after the first difference across common trials/epochs |
| Switch · `starts_with_later_differences` | starts with at least one later difference |
| Exposure · `exact` | task, active configuration and edit all match a cleared train/dev training row |
| Exposure · `same_task_edit_other_config` | same task and edit, different active configuration |
| Exposure · `neither` | neither exact nor same-task-edit match |
| Exposure · `offers` | every ledger trial of accepted attempts, skips and invalid proposals included |
| Exposure · `skips` | offers whose normalized ledger decision is skipped |
| Exposure · `runs` | offers whose worker ran once (base run) |
| Exposure · `keeps` | offers whose ledger decision is kept |

## Tests and hashes

- **Affected tests:** `r1/tests/test_a4_confirmation_exports.py` **5 passed in 5.68 s** (targeted log `sha256 `b44b349fa00893615f46fd9f7a9363a68f6e33ab74414410b4802a350243ac6d``); `r1/tests/test_a4_confirmation_walkthrough.py` **1 passed in 331.15 s** (standalone run; also included in the final full suite). D8 guard passes.
- **Full suite on final code `f45f820131b06921ae971809fbae8f1e2a586f19`:** `127 failed, 5581 passed, 174 skipped, 56 errors, 61 subtests passed in 2152.79 s (0:35:52); **183 unique failing/error IDs, set sha256 `00737122a128cc1357a6014db5884dc6e235f614d26d8a406b9aa438f1f399dd`, identical to the base known set (0 new, 0 missing)**`. Log `full_suite.log` sha256 `18a20b4572fed34bbdf5b3fbd5a4fe0b8284e66d3d7fbe5828bee82a42cec751`; failing-ID set ``final_fail_ids.txt` sha256 `00737122a128cc1357a6014db5884dc6e235f614d26d8a406b9aa438f1f399dd``.
- **Files at final tip `f45f820131b06921ae971809fbae8f1e2a586f19`:** `r1/c3/a4_confirmation_exports.py` sha256 `15d4926129fb0bd96571ac99c9da3a3855cc0454691290b406e423fa1e2a2bca`; `r1/tests/test_a4_confirmation_exports.py` sha256 `382eddea011cf8411bbb1e73cfd86065a46c9938d9b8035a12be462fb07bbec9`; `r1/tests/test_a4_confirmation_walkthrough.py` sha256 `8e6d4e832b86feb12156a106438a9212fba169b540ea7d88c470efd8b7fcc2d8`.
- **Branch and slots.** Task branch **`local-20261217-43-a4-confirmation-exports`** at full SHA `f45f820131b06921ae971809fbae8f1e2a586f19`, based on `2b065ae67554359e74b4bbbfebd06d5acabd76c9`; pushed from detached HEAD without force, advertised SHA verified. Task slot `.scratch/gate-wrapper-base-20261213` clean/detached at that SHA, `--check-reuse` passed; dependency: Coordinator technical acceptance and publication. Report slot `.scratch/local-report-20261213-90-storage-inventory` clean/detached at fetched `origin/coord/local`; this report is pushed from detached HEAD to `HEAD:refs/heads/coord/local` without force; dependency: Coordinator collection after acceptance. No worktree added, removed, pruned or force-removed; zero local branches created by Local. Shared counts at start: local branches **20/20** and worktrees **321/32**; after the later -46 card arrived, the shared repo has **21/20** local branches because of the Coordinator-owned `coord-20261217-46-a4-v6-points` branch (`ae007a759df54bd55a15556ebcdcbb127739e407`, worktree `.compute-supervisor/rd-20261215-pbc/main`), not created by Local; worktrees **321/32**; Coordinator collection/reconciliation needed.
- **Inherited temporary local name.** Assigned worktree `/Users/wongdowling/Documents/agent_paper_B-workers/local` remains on `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` with its old dirty/untracked screening WIP preserved and untouched; remaining dependency: old screening WIP for Coordinator collection after acceptance. No other inherited local name; zero local branches created (including for reports, retries, reviews and this round).
- **Jobs and next.** Active jobs/recorded IDs checked before starting work: no remote job, submission or billing ID created or changed. Full-suite local job `bash-ef0456b414944b86` completed. No Science review needed (tier 2; Coordinator technical acceptance). Next: Coordinator accepts and publishes `f45f820131b06921ae971809fbae8f1e2a586f19`; fetch the queue again and continue any new ready Local card in the same round.
