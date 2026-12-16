# local/20261216-19 — §4A confirmation: arm L, roster generator, frozen analysis (tier 2)

for: coordinator / compute / science

## Statement

- **Task ID.** `local/20261216-19` (P0, directly after accepted `local/20261216-18`; tier 2 code/analysis only). D.3c remains P2 and untouched.
- **Pause and holder.** Checked first: no `.work-edits/paperbc-flow/PAUSED`; `ENABLED` names session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` records the explicit owner restart. No pause blocker.
- **Base SHA.** Task base = `origin/main` `974f215c081b0fa46dbe215d45f17586ca9c52ef`; `origin/coord/coordinator` `b33301efc7d3ce7c41f8be7bbbbfbbee51ee7324` at start (later `a1b51a7bb` carries compute -20); `origin/coord/local` `52c2d83c1577da8c802ab33ce0d3d9e983162835` at start.
- **Next action stated before the work.** Read card -19 and the §4A design ruling, add three-arm confirmation support to batch/audit plan/audit runner where needed, add the N-parameterized confirmation roster generator and the frozen confirmation analysis program with its synthetic check and PLAN-row/input guards, run targeted tests then one matched full suite on final code, push the detached task branch, report, and fetch the queue again.

**Stated before work:** `local/20261216-19`; base `974f215c081b0fa46dbe215d45f17586ca9c52ef`; next action: implement the three items on `origin/main`, test, push detached HEAD, report.

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-19-a4-confirmation` @ `bb64865780511eb3d7f200b7fdec76db9049e5d2` (parent `974f215c081b0fa46dbe215d45f17586ca9c52ef`), pushed from detached HEAD and advertised SHA verified. No new local branch, worktree, remote job, protected read, model call or launch.
- **Third arm L and three-arm confirmation support:** batch accepts the confirmation roster and per-arm D3 templates, builds black-box manifests for L under the released stage-a LADDER environment and F/X under stage-b A5 with one shared runtime contract; L now seals an empty `shadow.jsonl` so the audit plan and runner bind all three arms uniformly; the audit plan checks shared start files, ten audit seeds and bindings across all arms of a start; the audit runner accepts `R.LIVE_ARMS` (F, X, L) and audits the start configuration once shared by all three arms. Verified with scripted manager/worker through batch, audit plan and audit runner.
- **Confirmation roster generator:** `r1/c3/a4_confirmation_roster.py` (`paperb_a4_confirmation_roster/v1`) takes N in 112..427 (divisible by seven), uses the reserved starts `11,100,001..11,100,427` and the free confirmation audit block `11,200,561..11,204,830`, balances the three arm orders within every task, checks every published registry, and commits no roster; N comes from the pilot.
- **Frozen analysis program:** `r1/c3/a4_confirmation_analysis.py` implements the F−X equal-task mean, Welch–Satterthwaite two-sided 95 % t interval and df, task estimates, raw task units, paired within-task whole-start bootstrap sensitivity, leave-one-start/task-out and influential-loss sensitivities, degenerate-variance and unstable-tail flags, the conditional F−L Holm test, missingness by task/arm/cause with primary missingness withholding the confirmatory verdict and showing complete-pair summaries descriptively, worst/best only with prospective finite metric bounds, the 0.20 margin decision categories, the committed PLAN-row guard (`R1-B-4A-CONFIRMATION`) and rejection of pilot inputs. Built-in synthetic check passes known effect, no effect, one arm missing and one task degenerate.
- **Tests and review:** affected tests on final code `bb6486578`: **89 passed in 42.14 s** (7 new + 82 existing A4 tests across 8 files). Matched full suite on final code `bb6486578`: **136 failed / 5,429 passed / 169 skipped / 56 errors / 61 subtests passed in 1,239.32 s (20:39)**; sorted unique FAILED/ERROR IDs 192 = 192, canonical set identical to the base receipt (0 new, 0 missing; base 136 failed / 5,422 passed / 169 skipped / 56 errors / 61 subtests; the +7 passes are exactly the new tests). Log `.scratch/card19-suite-20261216/final-bb6486578.log` sha256 `016b7c9693c6c2b4148dd7ce3497dd876c873414d908b3bc7842621e12c1e4c6`, fresh `TMPDIR` in `.scratch/card19-suite-20261216/tmpdir.txt`, matched harness `.scratch/frozen18h` @ `9bb416805175149eb87b71f28d77530572aa4bce`, Python 3.14.5 venv `venv-bc-20261216`, thread limits 1, LightGBM off path, one run at a time. Base list `.scratch/card18-suite-20261216/final_fail_ids.txt` sha256 `28ac27453700fb3454302c3ee86771c351f7d211d37d32cf62bfaa547778a5fe`; canonical sorted final list `.scratch/card19-suite-20261216/final_fail_ids.txt` sha256 `c18ed17764d8661dd5bfc5c279ff6468dd407ad16952281edca1c4a731d819e6`; failing ID set identical (192 = 192, 0 new, 0 missing). Tier 2 engineering; Coordinator technical acceptance owns acceptance; no Science review, formal review loop or author signature requested. D.3c P2 untouched.

## Delivered files and SHA-256 at `bb6486578`

| File | SHA-256 |
|---|---|
| `r1/c3/a4_confirmation_roster.py` (new) | `1011845afb2e7f292f8b1750069e8906194f1a1aef6901a047e302a61b450c98` |
| `r1/c3/a4_confirmation_analysis.py` (new) | `1ea38ea6857d71940941dc70a75cbc9c4038b85e17f8ba364b6205882806e205` |
| `r1/c3/a4_pilot_batch.py` | `10a5c2a9afbba5f11fe651fcce4e3f1dc5688c8339741dd82b06324648ea8af5` |
| `r1/c3/a4_audit_plan.py` | `bbbcd7dcaf3345910e1175cce361fa41d97dd55cdea48837706d36cabec7608f` |
| `r1/c3/a4_audit_runner.py` | `5e47e21ee8d6516617f7adca4e414fd59bca68d1bf785c597b7eb8196a29702f` |
| `r1/c3/a4_campaign_runner.py` | `f7d03fbe564284a513952efa54add0559905ea1974b6e8276340e3821579310f` |
| `r1/tests/test_a4_confirmation.py` (new) | `4fad15cf9059989d92158961906c21c75b63871493fa6f9402ec5e371b4d5781` |
| `r1/tests/test_a4_confirmation_three_arms.py` (new) | `1108776aa128522f4b2bb07a26a6af83f6599551fbad5a60c1c02425633275f1` |

## What was implemented

1. **Three arms of one start (card item 1).**
   - `r1/c3/a4_pilot_batch.py`: pins may add `d3_templates` keyed by arm (for example `{"L": <stage-a LADDER template>}` beside the stage-b A5 `d3` default for F/X); all templates must agree on `campaign_model`, `harness_commit`, `proposer.base_url`, `proposer.model_sha256` and `route.llama_server_sha256`. The batch accepts `paperb_a4_seed_roster/v1` or `paperb_a4_confirmation_roster/v1`, chooses the template by arm, caps the plan by the roster's own arm count, and uses the common template runtime fields for proposer checks. Pilot pin files remain valid unchanged.
   - `r1/c3/a4_campaign_runner.py`: every arm seals `shadow.jsonl` (empty for L, which has no shadow calculations), so the audit plan/runner bind the same campaign record uniformly; previously the missing L shadow file refused the audit plan.
   - `r1/c3/a4_audit_plan.py`: shared-start check messages generalized; group checks already bind arms of one start to identical start files, audit seeds, start configuration and input bindings.
   - `r1/c3/a4_audit_runner.py`: plan arms accept `R.LIVE_ARMS` (F, X, L); the shared start configuration is audited once per start across all three arms and each arm's final configuration is audited on the same ten seeds.
   - Integration test `test_three_arms_one_start_through_batch_audit_plan_and_audit_runner` runs the first confirmation start's actual `arm_order` through the real campaign runner with `ScriptedRandomManager` and `SeededConfigMetricWorker`, then builds the audit plan and runs the audit runner with a synthetic audit runner: 3 manifests, 3 completed campaigns, one shared start audit (10 calls), three completed audit campaigns with ten runs each.

2. **Confirmation roster generator (card item 2).**
   - CLI: `python3 -B -m r1.c3.a4_confirmation_roster --n <N> --out <file>` (refuses an existing output; `--seed` defaults to `20261216`).
   - Validates N: integer 112..427 and divisible by 7 (equal starts per task, at least 16).
   - Starts use the prefix of the reserved block `11,100,001..11,100,427`; audit seeds use the free confirmation block `11,200,561..11,204,830` (after pilot audits `11,200,001..11,200,560`), ten per start. Collision check covers all published registries and both full reserved blocks; the pilot block is rejected as overlap.
   - Balanced arm order of three within every task: the six permutations of F/X/L occur as equally as possible (max-min ≤ 1) and each arm appears first as equally as possible (max-min ≤ 1), generated deterministically and checked by `check_confirmation_roster`.
   - No roster file is committed; no N is chosen.

3. **Frozen confirmation analysis (card item 3).**
   - `r1/c3/a4_confirmation_analysis.py` with schema `paperb_a4_confirmation_analysis/v1` and config schema `paperb_a4_confirmation_analysis_config/v1` requiring `bootstrap_seed`, `bootstrap_replicates` and `practical_margin` (must equal the design 0.20); optional `metric_bounds` for worst/best missingness bounds.
   - Primary F−X: per-task mean paired difference, sample variance, n; equal-task mean θ = Σ_d mean_i(D_di)/7; v_d = s_d²/n_d; SE = √(Σv_d)/7; Welch–Satterthwaite df = (Σv_d)²/Σ(v_d²/(n_d−1)); two-sided 95 % t interval and p-value; per-task estimates; raw task units alongside the normalized primary; decision categories positive/adverse/practical null/imprecise with the 0.20 margin and small-magnitude qualification.
   - Sensitivity: paired within-task whole-start bootstrap (all three arms kept together; same resample used for both contrasts; requires no missing arms), leave-one-start-out, leave-one-task-out, influential-loss ranking, maximum absolute theta change, verdict-changing starts/tasks, explicit degenerate-variance task list and unstable-tail flag (a leave-one-out changes the primary positive/reject/decision category).
   - Contrasts: F−L is tested in its one-test two-sided Holm family at 0.05 only when the primary F−X lower bound is above zero; otherwise F−L is reported descriptively. No retrospective family expansion.
   - Missingness: every assigned roster arm is reconciled against the roster, start audit, shared start configuration, exact ten seeds, finite `y_raw`/`Y` and run deltas; missingness is reported by task, arm and cause. Any primary (F/X) missingness withholds the confirmatory verdict and reports complete-pair summaries descriptively; a missing L only leaves primary F−X complete but marks F−L descriptive/withheld; no zero imputation, carry-forward or seed substitution. Worst/best sensitivity is computed only when the config supplies prospective finite metric bounds for all seven tasks; otherwise it is explicitly not computed.
   - Guards: refuses without exactly one committed PLAN §10 row `R1-B-4A-CONFIRMATION` (worktree PLAN must equal committed HEAD), refuses pilot-schema roster / pilot seed blocks and foreign audit rows, and writes no output on refusal. No pilot data is an input.
   - Synthetic check: `python3 -B -m r1.c3.a4_confirmation_analysis --synthetic-check` passes the four required cases (known effect POSITIVE, no effect PRACTICAL_NULL, one arm missing MISSING_PRIMARY/WITHHELD with missingness map, one task degenerate DEGENERATE_PRIMARY/WITHHELD).

## Open choices left for Science (one recommendation each)

1. **PLAN row id.** Code requires the confirmation stage row to be exactly `R1-B-4A-CONFIRMATION` in committed PLAN §10. Recommendation: use this row id when the confirmation stage is published.
2. **Bootstrap seed and replicates.** The design names the paired whole-start bootstrap but not its seed or replicate count; the program requires both in the frozen analysis config and does not choose them. Recommendation: bind `bootstrap_seed = 20261216` and a fixed large replicate count (for example 10,000) in the stage record/config.
3. **Metric bounds for worst/best missingness sensitivity.** The design requires prospectively verified finite metric bounds; none are in the current record, so the program refuses to compute worst/best unless the config supplies all seven tasks' `[lo, hi]`. Recommendation: Science binds the verified per-task bounds in the confirmation stage record/config; otherwise report missingness without worst/best.
4. **Balance of three arm orders when N/7 is not divisible by 6.** Exact six-permutation balance would require N/7 divisible by 6 (N multiple of 42, excluding the 112 floor). Implemented: permutation counts and first-arm counts differ by at most 1 within every task. Recommendation: keep this maximal balance so any allowed balanced N from the pilot remains usable.
5. **Missing L only.** Recommendation (implemented): only primary F/X missingness withholds the confirmatory F−X verdict; L-only missingness is reported and leaves F−L descriptive/withheld.
6. **Unstable tails and influential-loss operationalization.** Recommendation (implemented): unstable tails flags any leave-one-start/task-out change in the primary decision category/reject/positive; influential losses reports the top ten negative-pair starts by change in θ on removal plus up to 20 verdict-changing starts. Report ranges and extremes alongside so no hidden threshold decides.
7. **Worst/best bound arithmetic.** Recommendation (implemented): a missing primary arm's `y_raw` lies in `[lo−hi, hi−lo]`, so a missing F−X pair spans ±2(hi−lo) before task normalization; compute the equal-task extreme means only when all bounds are supplied.

## Pin/contract changes for Compute

- Confirmation pins may add `d3_templates` keyed by arm; with `d3` (stage b, A5) and `d3_templates.L` (stage a, LADDER), batch emits stage-b manifests for F/X and stage-a manifests for L. All templates must share `campaign_model`, `harness_commit`, `proposer.base_url`, `proposer.model_sha256`, `route.llama_server_sha256`. Pilot pin files need no change.
- Confirmation pins admit 3N campaign ids in the roster order; `admissible_campaign_ids` accepts `campaign_id:arm`, `campaign_id/arm` or campaign id forms as before.
- Confirmation analysis config needs `bootstrap_seed`, `bootstrap_replicates`, `practical_margin: 0.20`, and optionally `metric_bounds`/`metric_bounds_source`.
- No code commit in this report binds a launch, roster or stage; Compute/Science still own pins, PLAN row and stage submission.

## State, slots, jobs, next

- **No active Local job after this report.** Full-suite background job `bash-29c54807ccf142b8` finished; targeted tests ran sequentially; no remote job, submission or billing ID was created or changed.
- **Slots (reuse-only; additions frozen at 321/32).** Task slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` is clean/detached at `bb64865780511eb3d7f200b7fdec76db9049e5d2`; remaining dependency: Coordinator technical acceptance and publication of this task branch. Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` (detached, previously at `52c2d83c1577da8c802ab33ce0d3d9e983162835`, `--check-reuse` passed before reuse) carries this report on `coord/local`. Local branches remain **20/20**; worktrees remain **321/32**; no worktree added, removed, pruned, force-removed or detached other worker's checkout; the ignored `r1/c3/__pycache__` from the test/compile environment was preserved outside the slot at `.scratch/preserved-pycache-20261216T1730` and the task slot is clean.
- **Inherited temporary local name.** The assigned local worktree `/Users/wongdowling/Documents/agent_paper_B-workers/local` remains on local branch `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` with its old dirty/untracked WIP preserved and untouched; remaining dependency: old screening work in that worktree for Coordinator collection after acceptance. No other inherited temporary local name.
- **Next.** Coordinator technical acceptance and publication of `local-20261216-19-a4-confirmation` @ `bb6486578`; then Science/Compute may bind the confirmation roster generator, analysis config/open choices and §4A confirmation stage row; D.3c remains P2. Publication to `main` belongs to the Coordinator.
