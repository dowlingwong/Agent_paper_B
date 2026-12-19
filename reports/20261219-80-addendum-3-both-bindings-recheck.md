# local/20261219-80 addendum 3 — four residual blockers on both bindings: ACCEPT for §4F and D.3c; module diff clean

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 3 (tier 2; Mac CPU only; no launch, lease, GPU, campaign, refit, audit, model call or protected read; no edit to Compute's production files), per card addendum 3 on `origin/coord/coordinator` `08ef1d7dba8cb4d03b9b7cd34a0391af3ec25b83` (fetched tip).
- **Pause and holder.** Checked before work and before delivery: `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; queue RUNNING; tmux session `40` present. No blocker.
- **Base SHAs / slot.** §4F tip `compute-20261219-75-b4f-launch-binding` @ **`d008d6b11eab155afb892293655519734c19b988`**; D.3c tip `compute-20261219-76-d3c-budget` @ **`ffa8eb5715140aa73ac9ad429ca0b4e0a39eb379`**. `origin/main` `179fbbbdc74118f7d790c5df146dc472debce4d9`; `origin/coord/coordinator` `08ef1d7dba8cb4d03b9b7cd34a0391af3ec25b83`; `origin/coord/local` `70d1931f3b17c78fcfb29e3fcaafb4c607dbeeba`; `origin/coord/compute` `89248fc53d314f2b422a7041e2bb178107bb6ce7` at the reviewed inputs (later unrelated `-63` Ceph add. 3 `dfe2c603202e9941b8a58e422798e757b0bd28f7`; the two reviewed tips did not change). Reused clean detached `.scratch/gate-wrapper-base-20261213` after `tools/worktree_budget.py --check-reuse` passed, switching between the two approved tips for this one task. Zero new local branches; worktrees **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited; Local created none). Report slot `.scratch/local-report-20261213-90-storage-inventory` @ `70d1931f3`.
- **Changed inputs only.** Card -80 addendum 3; both Compute tips and changed paths; Compute reports -81 addendum 1 (`reports/20261219-81-addendum-1-residual-blockers.md`) and -75 addendum 29 (`reports/20261219-75-addendum-29-stage-records.md`); prior Local -80 addendum 2 report and `blocker-probes.txt`; canonical module diff `b370ee61…` → `a1a95e24…`; unchanged Local joint files. No §4A/-63, D.3c execution, C pilot, pins, STOPs, attempts, limits or remote jobs touched.
- **Next action stated before the work.** Re-check only the four residual blockers on both tips using the prior probes turned into tests; review the module diff; run affected tests only; give one verdict covering both stages. Done.

## Verdict

**ACCEPT — §4F launch binding at `d008d6b11` ACCEPT; D.3c launch binding at `ffa8eb571` ACCEPT.** All four residual blockers are repaired on the changed paths, the prior probes are now committed adversarial tests and pass, and the canonical module diff adds no regression on the tested paths. **No blocker remains.** `r1/c3/bc_lease_guard.py` is `a1a95e24…` byte-identical on both tips; `r1/c3/d3c_audit_isolation.py` is unchanged `f7468b4f…` on both; `r1/tests/test_bc_lease_guard.py` is `2cc617ac…` identical on both.

## The four residual blockers closed

1. **§4F-4 cross-arm write/read before the owner.**
   - Fix: `r1/c3/b4f_consumers.py:126-163` pre-registers the seven arm roots plus `<unit>/<arm>` and `<unit>/b4f:<arm>`; `:151-163` derives the campaign from the first arm/campaign directory component (and refuses unknown `b4f:` components); `:183-190` enforces the structural claim before any write or owner update; `:215` re-registers in `prepare_roots`. Construction alone now registers roots (`:87`).
   - Re-check: the prior probe (campaign `P` writing `search/K/intruder.jsonl` before `K` writes, then `K` later refused) is now refused before any directory/file is created; `K` still writes its own path. Additional variants refused: `b4f:K`, `b4f:K:<unit>`, unknown `b4f:baseline_shared`, `<unit>/K`, and a symlink alias to `K`; own `P` and `b4f:P:<unit>` paths remain allowed. Test: `r1/tests/test_local_80_addendum_3_b4f_attack.py::test_add3_cross_arm_p_first_write_and_read_refused` and `::test_add3_structural_arm_roots_registered_before_prepare_roots`.

2. **D.3c charged-only ledger fallback.**
   - Fix: `r1/c3/bc_lease_guard.py:471-523,576-668` parameterises `reconcile_ledger_entries` / `scan_attempt_directories` with `allow_charged_fallback` (default `True`, passed through every error path and the final call). Only uncapped `actual_card_seconds` / `actual_gpu_h` are accepted when false. D.3c `r1/c3/d3c_budget.py:326-349` passes `allow_charged_fallback=False`; a refusal resets both `ledger_reconciled` and `_reconciled_this_process`.
   - Re-check: D.3c rejects `charged_gpu_h`, `charged_card_seconds`, and entries where the actual field is `None` with `invalid_actual_spend`, leaving S unreconciled and admission refused; explicit `actual_gpu_h: 0.0` and `actual_card_seconds: 3600.0` are accepted; a failure after a prior success re-clears the same-process flag. §4F intentionally still accepts charged-only entries through its stage guard. Tests: `r1/tests/test_local_80_addendum_3_d3c_attack.py::test_charged_only_entries_refused_and_actual_fields_accepted`, `::test_module_poll_bound_and_charged_scan_parameter`; §4F retention in `r1/tests/test_local_80_addendum_3_b4f_attack.py::test_add3_charged_fallback_parameter_and_b4f_retention`.

3. **§4F poll interval above the release bound.**
   - Fix: `r1/c3/bc_lease_guard.py:294-300` rejects `poll_interval_s > release_bound_s` in the `bound_includes_poll` branch; `r1/c3/b4f_guards.py:284-290` rejects non-finite, negative or `> 1.0 s` poll intervals; `tools/b4f_job_wrapper.py:135-155,256` validates both its parameter and config value (including `None`/`NaN`/inf/negative) and passes the validated value to the runner.
   - Re-check: canonical module rejects poll `56`/`100` with release bound `55` and accepts `55` with `effective_release_timeout_s = 0` (`5 + 55 + 0 = 60`); §4F guard rejects `1.0000001`, `1.1`, `100`, `NaN`, `inf`, `-0.1`; wrapper rejects the same plus string `"nan"` and `None` in config, rejects invalid parameter, and accepts `0.5`. Test: `r1/tests/test_local_80_addendum_3_b4f_attack.py::test_add3_poll_bound_module_guard_and_wrapper`.
   - Arithmetic confirmed: §4F 5 s detection + 1 s poll + 54 s effective release = **60 s per host**, H = 1 × 60 card-s = 60 card-s; D.3c 5 + 1 + 54 = **60 s per host**, H = 2 × 60 = 120 card-s. `B4FJobWrapper` uses the validated config poll rather than re-reading raw config.

4. **D.3c reloaded guard with stale `ledger_reconciled: true`.**
   - Fix: `r1/c3/d3c_budget.py:242-290` clears any loaded `ledger_reconciled` when `require_reconciled_ledger=True`, forces the loaded requirement to the constructor value, and initialises `_reconciled_this_process=False`; `:326-349` sets it true only on a successful same-process reconciliation; `:366-375` requires both flags in `can_admit`. `r1/c3/d3c_launch_binding.py:77-86` requires the guard to require reconciliation, the persisted state flag, and the same-process flag before `acquire_and_admit`.
   - Re-check: a state file persisted with `ledger_reconciled: true` from a prior process yields a reloaded guard with `ledger_reconciled=False`, `_reconciled_this_process=False`, `can_admit()["admit"]=False`, `admit()` raising `BudgetStop`, and the binding refusing **before any host acquisition** (`acquired == []`, no active unit, no dead-man). A fresh reconciliation in that process then allows binding admission and confirmed release. Test: `r1/tests/test_local_80_addendum_3_d3c_attack.py::test_reloaded_stale_reconciled_flag_refused_until_fresh_reconcile`.

## Canonical module diff `b370ee61…` → `a1a95e24…`

- `r1/c3/bc_lease_guard.py` at both tips has SHA-256 `a1a95e24690412a807a06d33f98cefe270bfcc8e349f9a4641b176da9ac51b40`; previous module at `84184b737` was `b370ee614af21aa70772e4e263613e2960f764967c94c24df3ae7d9ec081147e`.
- The diff is limited to two changes: (i) the poll-versus-release-bound rejection in the `bound_includes_poll` branch; (ii) the `allow_charged_fallback` parameter passed through `reconcile_ledger_entries` and every branch of `scan_attempt_directories`, default `True`. No other code path changed.
- The shared module test `r1/tests/test_bc_lease_guard.py` `2cc617ac…` and the Local joint attack files `6d970bc3…` (§4F) / `26b2fafa…` (D.3c) are byte-identical to the prior tips and passed unchanged.

## Tests and artifacts

- **§4F at `d008d6b11` (baseline):** existing affected tests **79 passed in 5.82 s**. Log `reports/20261219-80-addendum-3-both-bindings-recheck/b4f-79-affected-baseline.log`.
- **§4F at review tip `1b438b9aa` (base + 4 Local tests):** **83 passed in 5.05 s**. Log `.../b4f-83-affected-review.log`.
- **D.3c at `ffa8eb571` (baseline):** existing affected tests **Ran 81 tests, OK in 0.657 s**. Log `.../d3c-81-affected-baseline.log`.
- **D.3c at review tip `4dd2fc731` (base + 3 Local tests):** **Ran 84 tests, OK in 0.650 s**. Log `.../d3c-84-affected-review.log`.
- **New review tests (remote task branches; production files untouched):**
  - `local-20261219-80-addendum-3-b4f-recheck` @ **`1b438b9aa89044a27513ec8c2d0af1584593f320`** (parent `d008d6b11`), adding `r1/tests/test_local_80_addendum_3_b4f_attack.py`, SHA-256 `060cdf361c478d3961fd9a6843b91cce2fb01abad24c7a91b6951e3a3fe928f6`.
  - `local-20261219-80-addendum-3-d3c-recheck` @ **`4dd2fc7318eeaab75c37c28f0626cb9d7830de85`** (parent `ffa8eb571`), adding `r1/tests/test_local_80_addendum_3_d3c_attack.py`, SHA-256 `b01e71dae67360657b6c461b0df8f9e9ce60c041f6b1466fc6319da3e307b0ea`.
- **Environment:** `.scratch/venv-bc-20261216/bin/python -B` Python 3.14.5, pytest 9.2.0 (D.3c via `unittest`), `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/frozen18h`, `PYTHONDONTWRITEBYTECODE=1`, fresh `TMPDIR` per run, serial one run at a time. Receipt `.../tests-env.txt`.
- **Code hashes:** `.../code-SHA256SUMS` includes both tips, changed files, module (`a1a95e24…`), isolation (`f7468b4f…`), joint files and review-test hashes. Artifact hashes in `.../SHA256SUMS`.
- **No formal operation, no launch/read:** no §4F/D.3c launch, lease, GPU, campaign, refit, audit, model call or protected read; §4A/-63, C pilot, pins, STOPs, attempts, limits and remote jobs untouched.

## Delivery, slots, jobs and next

- **Review branches:** both remote task branches pushed from detached HEAD without force; advertised SHAs verified before leaving.
- **Report push:** this report and `reports/20261219-80-addendum-3-both-bindings-recheck/` committed from detached report-slot HEAD `70d1931f3b17c78fcfb29e3fcaafb4c607dbeeba` and pushed to `HEAD:refs/heads/coord/local` without force; advertised SHA verified.
- **Slots:** review slot `.scratch/gate-wrapper-base-20261213` clean/detached at `4dd2fc7318eeaab75c37c28f0626cb9d7830de85`; `tools/worktree_budget.py --check-reuse` passed before release; released for reuse. Report slot `.scratch/local-report-20261213-90-storage-inventory` released at its new report tip after push. Zero new local branches; worktrees **321/32** and local branches **24/20** inherited unchanged; no prune/delete/detach of another worker. **Remaining dependencies:** Coordinator technical acceptance/publication; on Local ACCEPT the Coordinator submits the §4F stage record revision 3 + JSON (binding `d008d6b11`) and D.3c record r7/rebind (binding `ffa8eb571`) to the single Science role. §4F remains P1 pending Science ACCEPT + PLAN and live checks; D.3c remains P2 pending Science ACCEPT + PLAN, healthy TASL-2, reviewed launch integration and final technical receipts. B and C stay separate.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved (existing WIP and staged changes untouched); Coordinator collection after acceptance.
- **Jobs:** no background or remote job open; no HTCondor submission, intent or job ID added. Existing -63/§4A, §4F, D.3c and other workers' jobs/IDs untouched.
- **Next:** fetch the queue again after this report and continue with the next ready Local task; if none is ready, end the quiet round without an idle report.
