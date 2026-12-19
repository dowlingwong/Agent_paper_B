# local/20261219-80 addendum 14 — §4F endpoint-validity repairs at `05c326190` (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 14 (tier 2; Mac CPU only; attack re-check of Compute -75 addendum 48 endpoint-validity repairs at `05c326190`; no launch, lease, GPU, campaign, model call, data read, protected read or edit to Compute production files). This is the Local re-review STATE records at 20:45 ("Local re-review after") and record 8e records as pending.
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; `STATE.md` RUNNING under the owner restart. No blocker.
- **Base SHAs.** Reviewed tip `05c32619037954906b051e211b664985bcca7269` (parent `2abadb8861471cbfa393018556561766e9e32e6c`); `origin/coord/compute` at start `6f277913f` (add.48/record-8e commit `b32a8ea7c`); `origin/coord/coordinator` `a52085e95348125cd9e1790ae25163b6fe0a3d6f`; `origin/main` `282da3cb4465d95ccab23bea0f21b56fea30d579`; `origin/coord/local` at start and delivery `52d0d95e737dfa0b649de608efab76ff01f22a16`. Reused clean detached `.scratch/gate-wrapper-recovery-20261213` after `--check-reuse` passed (released by Local -80 addendum 13), switched to `05c326190`; zero new local branches; worktrees **281/32** (full, inherited excess); local branches **20/20** (Local created none).
- **Changed inputs only.** Compute -75 addendum 48 report, stage record revision 8e, `search_divergence_quote.md`, diff `2abadb886..05c326190` (`b4f_analysis.py`, `b4f_executor.py`, `b4f_runner.py`, new `test_b4f_endpoint.py`), prior Local add.6–13 attack files unchanged. §4A/-63, C pilot, D.3c, pins, STOPs, attempts, limits and remote jobs untouched.
- **Next action stated before the work.** Attack the three repaired invariants (KEPT non-finite/missing, zero-keep final equality, invalid non-cap STOP with early final), the audit/analysis terminal authentication, and the affected suites; list every blocker at once and return one Local verdict. Done.

## Verdict

**§4F endpoint-validity repairs at `05c326190` — NOT ACCEPT (2 blocking findings on the repair path; 8 affected-test failures also need the Coordinator's fixture decision).**

The three requested divergence invariants hold on the normal path: KEPT with a missing/non-finite executed metric is rejected at the worker boundary and at extraction (`b4f_executor.py:111-118,529-530`), zero-keep finals require `incumbent_config == start_config` and no last keep (`:550-559`), and an invalid non-cap STOP with an early final is excluded from the endpoint (`b4f_analysis.py:231-249,313-320`; `b4f_endpoint.py` E2E passes 3/3). The remaining issues are:

### Blocking findings

1. **Analysis terminal authentication is self-referential.** `authenticated_endpoint` (`r1/c3/b4f_analysis.py:252-257`) compares `doc["search_terminal_sha256"]` only with `terminal_digest(doc["search_terminal"])`; `validate_audits`/`analyze` receive no expected runner terminal seal, sealed unit evidence or expected audit-record digest. A fabricated arm document with any terminal and its own recomputed digest passes `authenticated_endpoint` and is counted as a valid endpoint by `validate_audits` (missingness 0). Reproducer: `test_self_consistent_fabricated_terminal_is_not_authenticated` (FAIL). This does not meet add.48's "audit and the analysis require an authenticated successful terminal record bound to the snapshot" unless analysis verifies against the runner's sealed `terminal_seals`/attempt evidence (or another independent expected hash). If release-time reconciliation of the sealed audit packet and runner evidence is intended to be the only check, record that explicitly and have analysis refuse an unanchored terminal.
2. **A `COMPLETE` terminal with `ended_on="error"` or `"no_fundable_candidate"` is accepted as a valid endpoint.** `eligible_terminal` (`r1/c3/b4f_analysis.py:241-249`) accepts any `status == "COMPLETE"` whose `cap_stop` is false and whose `ended_on` is not `None`, `""` or `"stop"`; `error` and `no_fundable_candidate` pass. Such a malformed terminal is then counted by `validate_audits` (missingness 0) instead of `MISSING_ENDPOINT`. Reproducer: `test_complete_terminal_with_noncap_ended_on_is_not_a_valid_endpoint` (FAIL). The current pinned factory's resolver does not produce `ended_on="error"` (it stops before COMPLETE), but the validator should fail closed and require `ended_on` in the legitimate cap set (`worker_runs`, `llm_call_cap`) for completed endpoints.

### Affected-suite conflicts needing Coordinator decision

- `test_b4f.py` (Compute-owned) has 2 failures because its `_audits` fixture constructs successful records with no `attempt_id`/authenticated terminal (`test_engineering_epoch_divergence_unreachable_from_b4f_and_nonfinite_audit_endpoint`, `test_analysis_primary_references_position_and_missingness`).
- Local add.8 has 2 conflicts with the intentional new semantics: `test_arm_terminal_entries_marks_nonfinite_task_metric_divergent` expects a KEPT infinity to pass as divergent (now refused), and `test_audit_executor_charges_durable_guard_per_fit_via_audit_fit` uses a bare COMPLETE terminal with empty snapshot and no seal (now refused before fits).
- Local add.10 `test_always_passing_probe_plus_real_failure_after_fit_is_not_environment_refusal` uses the same unsealed fixture and now gets 0 fits charged.
- Local add.12 and add.13 pin old module hashes (`23c459f2…`; `1ccfc6a9…`), stale at `b79a3811…` (add.12 was already stale before add.48; add.13 was bound to `2abadb886`). No old attack file was edited.

## Verified

- **New add.14 attack file:** **3 passed, 2 failed** (`add14-new-tests.log`; failures are the two blockers above). Passing tests verify the terminal matrix, invalid STOP exclusion with gains present, KEPT missing/non-finite rejection at extraction/snapshot, zero-keep file-map drift (text, extra/missing file, binary hash, last-kept index, empty start), worker boundary rejection, and legitimate cap stops.
- **Compute's new endpoint file:** `test_b4f_endpoint.py` **3 passed** (`endpoint-tests.log`), including the scripted invalid STOP/non-finite E2E on both MLP and OpenML tasks.
- **Combined affected set** (all 7 `r1/tests/test_b4f*.py` files plus Local add.6–14): **158 passed, 10 failed** (`combined-all.log`); the 10 failures are itemized in the conflicts/blockers above. Compute's own add.48 log (6 failures/148 passed on its file set) reproduces.
- **Record 8e verification:** temporary-archive `verify_packet.py` **PASS** — 21 code pins, both prediction copies, executor identity, verbatim quote, receipts and allowances; record status HOLD (`verify-packet-8e.log`). Independent hash check at `05c326190` matched all 21 pins and prediction `78d5ccb3…` on main `282da3cb4`.
- **Code hashes at `05c326190`** (`code-SHA256SUMS`): `b4f_executor.py` `b79a38118888…`, `b4f_runner.py` `ccca8fb94629…`, `b4f_analysis.py` `711f433a89e0…`, `test_b4f_endpoint.py` `1a028952955a…`, new add.14 test `0c2a3e5155e8…`; unchanged canonical `a4_campaign_runner.py` `df455b99…`, `bc_lease_guard.py` `a1a95e24…`, `d3c_audit_isolation.py` `f7468b4f…`, `b4f_guards.py` `51a31979…`, wrapper `d0ae4a47…`.

## Tests, branches and artifacts

- **Review branch:** `local-20261219-80-addendum-14-b4f-endpoint-recheck` @ **`eef40f61c2daf4142ba27ef38993463e215c218a`** (parent `05c32619037954906b051e211b664985bcca7269`), adding `r1/tests/test_local_80_addendum_14_b4f_attack.py` sha256 `0c2a3e5155e87633f2b2ba143d5764d9c7429832f822484eaf76e1de38d4ae54` plus unchanged Local add.6/8/9/10/11/12/13 attack files. Pushed detached without force; advertised SHA verified.
- **Artifacts:** `reports/20261219-80-addendum-14-b4f-endpoint-recheck/` (logs, `code-SHA256SUMS`, `tests-env.txt`, `tmpdir*.txt`, `SHA256SUMS`).
- **Delivery:** report committed from detached report-slot HEAD `52d0d95e737dfa0b649de608efab76ff01f22a16` and pushed to `HEAD:refs/heads/coord/local` without force; advertised SHA verified.

## Slots, jobs, limits

- **Code slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` clean/detached at `eef40f61c2daf4142ba27ef38993463e215c218a`; `--check-reuse` passed before reuse; released for reuse after push (remaining dependency: Coordinator/Compute use the remote review branch tests; technical acceptance/publication).
- **Report slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report; remaining dependency: Coordinator collection after acceptance.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved (pre-existing staged/WIP untouched); remaining dependencies: Coordinator collection after acceptance; WIP preserved. No other inherited local name.
- **Jobs/limits:** No background or remote job, submission, intent or job ID; no new local branch or worktree; no worktree add/remove/prune. Worktrees 281/32 full (inherited excess, no additions); local branches 20/20 (no new). §4A/-63 first and untouched; D.3c remains P2 held on its Ada/Linger lane; pins, STOPs, attempts, limits and remote jobs preserved.

## Next

Coordinator/Compute resolve the two repair-path blockers and decide the affected-test fixture refresh (do not waive terminal authentication to make tests pass); then Local re-checks the changed code. Record 8e remains HOLD; prediction revision 4, Ada qualification, final matched suite, stage ACCEPT/PLAN and Science ruling all remain pending, so §4F stays blocked. D.3c remains P2; no idle report or push.
