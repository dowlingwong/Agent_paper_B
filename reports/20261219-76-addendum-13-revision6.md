# compute/20261219-76 addendum 13 — D.3c stage record revision 6: cross-references, one admission predicate, acquisition-to-release launch binding, final_outcome guard

- **Task ID / base.** `compute/20261219-76` addendum 13 (P2 D.3c preparation, tier 2 CPU only; no
  D.3c launch, lease, GPU, campaign, model call or protected read). Card on fetched
  `origin/coord/coordinator` `bdc646d309f3b81e84818d7a988ea40829ea5037` (addendum 13; Science
  ruling `D3C_144_STAGE_R4_SCIENCE_RULING.md`; Coordinator note revision 5); `origin/main`
  `a4c3262c6bf3ba7b16a1f53f3361b40d58547d8a`; base `origin/coord/compute`
  `35fffb2948e30bfe9a9e92f2a1b7db1354e5d0bf` (my `-75` add. 26 revision-2 report). **Pause /
  holder checked first:** local `PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`;
  fetched `COORDINATOR` names the same holder; tmux pane `%40` live; queue RUNNING. **-63 first
  and untouched:** watcher `2026-12-19T06:26:28Z` iteration 84: `complete_attempts=234`,
  `attempt_dirs=235`, `pair_checks_pass=78`, `pair_checks_nonpass=0`, `retried_arms=0`,
  `stopped_terminals=0`, `pair_hours_used=14.143568477365706` of `243.313125`,
  `last_verified_campaign=openml_breast_w__s11100078`, `services_alive=2`, `return_code=null`;
  relay `06:23:55Z SHARED_VERIFIED files=102 list_sha256=06685b92… attempt=1`; live sessions
  unchanged. No §4A/§4F/D.3c file, pair, root, service, charge, lease or protected read touched.

## Result (five lines)

- **Code branch `compute-20261219-76-d3c-budget` fast-forwarded** `fb31ff281` →
  **`d791ec17e82099bcf9d89388f2e693aab96586c8`** (parent `fb31ff281`, pushed without force,
  advertised SHA verified). Changed/new files (sha256): `r1/c3/d3c_budget.py`
  `2c1655b47ed1a8adcbc1fa9168424e6e13dc200c57ea4b72997487e056b2e9a6`;
  `r1/c3/d3c_audit_isolation.py` `f7468b4fc8286d123dc3dad75c42be1fc470c82dba244673339fb9e816f50a5d`;
  `r1/c3/d3c_launch_binding.py` `c0c61108dbc609a2b9c7cd226654f80c157c42fb42dc6fa6b750218c4afe6293`;
  `r1/tests/test_d3c_revision4.py` `cf3602aa187e2d0feeeec05e1663d5c00f21aa48e4cb065de4c6ec094075c83a`;
  `r1/tests/test_d3c_revision6.py` `3aa243b8f27ae2a21fa04d25c21dfff254ff877ca3c817aa1a9f3e170e5e7bff`.
  **Affected tests: 57 passed in 0.47 s** (CPU-only, Python 3.12.8; log sha256
  `f56779193f539bb42a3eb58c4c1e65b3ef709b53294cafebab705c00753615ce`).
- **Stage packet republished as revision 6** in `reports/20261219-76-d3c-stage-record/`:
  `D3C_STAGE_RECORD_20261219.md` `27c66c06…`; `budget.json` `ca3ee218…`; `pins.json`
  `4b19c032…`; `storage_projection.json` `32294575…`; `PATH_BINDINGS.json` and top-level
  `reports/20261219-76-d3c-path-bindings.json` `9648684b…`; `reports/20261219-76-d3c-pins-extract.json`
  `397dcb33…` (21,717 B ≤ 40 KB); `verify_packet.py` `7b2a6a92…`; `verification.json`
  `6f78c50e…`; `packet_hashes.json` `e95ee443…`; `SHA256SUMS` `c1978c23…`.
  **`verify_packet.py` → `ok:true`** (cross-references ok, no stale active hash, all 37
  candidate pins and merges match, extracts ≤ 40 KB, stage revision-6 terms present);
  `shasum -a 256 -c SHA256SUMS` → **64/64 OK**. Evidence copies updated in
  `evidence/d3c_budget_isolation/` with commit `d791ec17e` and 57-test output.
- **Item 1 · cross-references fixed.** `budget.json`, `pins.json` and the pin extract now point
  to the actual `PATH_BINDINGS.json` (`9648684b…`) and `storage_projection.json` (`32294575…`)
  hashes; stale active references (`1d3119e9…`, `31e773c4…`, `9ffb67cf…`) are removed and
  `verify_packet.py` scans active docs and fails on any stale hash; historical candidate
  `e5f6413b9`, revision-4 `85169a97a`, revision-5 `fb31ff281` are labeled separately from
  current guard commit `d791ec17e`.
- **Items 2–4 implemented and tested.** One authoritative admission predicate — **projected <=
  U_max and B = 128 - S - Q >= 9.3446785 GPU-h for every admission and recovery; S cumulative
  actual uncapped spend across all attempt directories from the reconciled ledger; Q worst-case
  remainder of outstanding units** — quoted verbatim in record, `budget.json`, pins and
  `d3c_launch_binding.py:ADMISSION_PREDICATE`; `D3CBudgetGuard.reconcile_ledger` sums attempt
  entries and refuses malformed/duplicate/error/scheduler-mismatched ledgers, `can_admit` applies
  the predicate to first attempt and recovery alike. `D3CLeaseLaunchBinding` starts accounting
  and the independent dead-man at lease acquisition (`acquire_and_admit` calls `budget.admit`
  immediately after acquiring TASL-2/TASL-7), keeps the poller alive until both lease releases
  are confirmed (`release_and_settle`), bounds stalled release callbacks (`_bounded_call`) and
  only then settles/stops the poller; complete 60 s per-host bound = **detection 5 s + poll
  interval 1 s + release <= 54 s** (`H = 2×60 s = 120` card-seconds unchanged).
  `d3c_audit_isolation.py:61-84` restricts top-level `final_outcome` to search keys
  `kind ∈ {ok, divergent, infrastructure_failure}` and optional finite scalar `value`; direct
  extra keys and nested audit information are refused. Tests: `test_one_admission_predicate_with_reconciled_cumulative_spend`,
  `test_unreconciled_ambiguous_or_mismatched_ledger_refuses`,
  `test_admission_predicate_quoted_verbatim`,
  `test_only_pre_action_search_final_outcome_is_allowed`,
  `test_accounting_and_deadman_start_at_acquisition_and_poller_stays_until_confirmed_release`,
  `test_stalled_release_callback_is_bounded_and_poller_stays_alive_until_confirmed`,
  `test_complete_60s_per_host_bound_includes_polling_latency` (all PASS).
- **No launch, review verdict pending, remote jobs preserved.** No D.3c lease, GPU, campaign,
  audit, model or protected read; D.3c remains blocked on Science ACCEPT + PLAN, healthy TASL-2
  and Local review of the launch integration (`-79` addendum 5). No new remote submission in
  this task; prior CPU-only measurement job `760399.0` is terminal; `-63` sessions/IDs unchanged
  and running; HTCondor queue empty. All STOPs, pins, attempts and limits preserved.

## Delivery, slots and next

- **Artifacts:** `reports/20261219-76-addendum-13-revision6/` has `affected-tests.log`
  `f5677919…`, `verification-run.json` `11aa39d9…`, `sha256sums-check.txt` `39ce2f6e…`.
- **Report push / slots:** pushed from detached HEAD of reused slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  (`--check-reuse` passed; switched from `d791ec17e` to fetched `origin/coord/compute` tip
  `35fffb294`) to `HEAD:refs/heads/coord/compute` without force; advertised SHA verified. **Zero
  new worktrees and zero local branches created;** worktrees **321/32** (full, inherited
  excess), local branches **24/20** (over-limit inherited); no prune/delete/detach of another
  worker. Inherited worker-home local name `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing staged/WIP preserved;
  remaining dependencies: live `-63` and that state; Coordinator collection after acceptance).
  Remote task branch `compute-20261219-76-d3c-budget` @ `d791ec17e` remains for Local/Coordinator
  review.
- **Changed inputs:** card `-76` add. 13 and `-75` add. 26 at `bdc646d30`; Science D.3c r4
  ruling; Coordinator note revision 5. No new Compute card after addendum 26.
- **Next:** refetch queue; `-77` waits Local `-78` add. 11 matched suite and Science ACCEPT +
  PLAN; `-75` §4F revision 2 waits Local `-74` add. 5 review and Science; `-69` add. 7
  delivered; `-68` parked; `-63` continues first.
