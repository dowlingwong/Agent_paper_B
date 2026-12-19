# local/20261219-80 addendum 16 — §4F endpoint repairs and versioned attacks at `58b8a6fd7` (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 16 (card addendum 15 part 2, following the Local addendum 15 D.3c report `4fd190123`; tier 2; Mac CPU only; endpoint/attack re-check of Compute -75 addendum 50 at `58b8a6fd7` with record 8f; no launch, lease, GPU, campaign, model call, data read, protected read, or edit to Compute production files).
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; `STATE.md` RUNNING. No blocker.
- **Base SHAs.** Reviewed tip `58b8a6fd757d9865387803da89e78023b11cbe28` (parent `05c32619037954906b051e211b664985bcca7269`; Compute -75 addenda 50/51; `coord/compute` `59f03ccfe`); `origin/coord/coordinator` `4389649b7`; `origin/main` `282da3cb4`; `origin/coord/local` at start and delivery `4fd190123ca16578eb51d33f2275410d4fb7b1d9`. Reused clean detached `.scratch/gate-wrapper-recovery-20261213` after `--check-reuse` passed (released by Local addendum 15); zero new local branches; worktrees **281/32** (full, inherited excess); local branches **20/20** (Local created none).
- **Changed inputs only.** Card addendum 15 part 2 and note at 21:15; Compute -75 addendum 50 report, record 8f, `search_divergence_quote.md`, diff `05c326190..58b8a6fd7`; prior Local add.6–14 attack files. D.3c P2 and STOPs/attempts/limits/remote jobs preserved.
- **Next action stated before the work.** Write versioned copies of the affected Local attack files (old files unchanged; hash pins set to `58b8a6fd7`), re-check self-referential terminal authentication and the eligible-terminal allowlist, run the new versioned attacks and affected suites, verify record 8f, and return one verdict. Done.

## Verdict

**§4F endpoint repairs at `58b8a6fd7` (record 8f) — ACCEPT. Both addendum 14 blockers are closed.** The analysis now authenticates each arm document against the external runner settlement and start seals, and the endpoint allowlist is explicit: only `worker_runs` and `llm_call_cap`, each with `cap_stop is True`, with `COMPLETE` or a matching cap `STOP`. All other endings (`error`, `no_fundable_candidate`, `stop`, unknown/empty/None) are refused as `MISSING_ENDPOINT`. The 23 record 8f code pins, both prediction copies, the quote, receipts and allowances independently match. Prediction revision 4 may be published by the Coordinator from the addendum 50 quote; record 8f stays HOLD and the remaining stage conditions/authorities are unchanged.

### Verified fixes

1. **Authentication is no longer self-referential.** `authenticated_endpoint` (`r1/c3/b4f_analysis.py:269-283`) requires a keyword-supplied durable runner `start` and `settlement`; `_sealed_start` (`:254-266`) checks the settlement's `unit_id`, the start/evidence `attempt_id`, and `evidence.audit_start_sha256 == terminal_digest(start)`; the arm document must equal the sealed start arm, and `search_terminal_sha256 == terminal_digest(term) == seals[arm]`. `validate_audits`/`analyze` pass `settlements` through (`:285-439`). Without a settlement, or with a wrong unit/attempt/start digest/terminal seal, every endpoint is `MISSING_ENDPOINT`; a fabricated arm document with a self-consistent digest is refused. The runner persists the binding evidence (`r1/c3/b4f_runner.py:1115-1123`: `attempt_id`, `audit_start_sha256`, `terminal_seals`) and `audit_executor` emits `audit_start_sha256 = terminal_digest(record["starts"][0])` (`r1/c3/b4f_executor.py:1296`). Attack files `addendum_14_v2` (`:133-238`) pass.
2. **Explicit eligible-terminal allowlist.** `eligible_terminal` (`r1/c3/b4f_analysis.py:231-251`) accepts only `ended_on in ("worker_runs", "llm_call_cap")`, `cap_stop is True`, and `status == "COMPLETE"` or a `STOP` whose `stop_class` equals `ended_on`, with `endpoint_status != "MISSING"` and no `early_final_error`. Source: `r1/c3/accounting.py:235-252` `table_ended_on` with `d3/adapter.py:476-479` `_ended_on` (default `unfundable=False`) returns only `worker_runs` or `llm_call_cap` for the four B4F policies (or raises if not ended / over budget); no FIXR3/EGATE unfundable exit exists for K/P/L/X. `COMPLETE` with `ended_on=error`, `no_fundable_candidate`, `stop`, unknown, empty or None, and non-cap or mismatched STOPs, are refused by `eligible_terminal` and excluded from `validate_audits` (`:340-347`). Attack files `addendum_14_v2` (`:201-210,240-255`) pass.
3. **Record 8f and candidate identity.** Independent check (`record8f-check.txt`): 23/23 code pins match `58b8a6fd7`; `b4f_executor.py` `41d68e8b…` equals the runner's `PINNED_EXECUTOR_MODULE_SHA256` (`r1/c3/b4f_runner.py:62`); canonical `bc_lease_guard.py` `a1a95e24…` and `d3c_audit_isolation.py` `f7468b4f…` unchanged; both prediction-rev-3 copies hash `78d5ccb3…`; quote sha `9cb6bda9…`; record sha `787d9a7c…`; 6/6 receipts and the allowances digest match; status HOLD.
4. **Scoring caller contract (not a blocker to these repairs).** No in-repo production orchestrator yet builds `settlements`; record 8f's analysis contract requires the later scoring/release path to load them from the durable runner `terminal.json` records (unit id, evidence `attempt_id`, `audit_start_sha256`, `terminal_seals`), never derive them from scoring input. This is the external trusted input the analysis now requires.

## Tests, branches and artifacts

- **New versioned Local files (old files unchanged; pins set to `58b8a6fd7`):**
  - `test_local_80_addendum_8_v2_b4f_attack.py` sha256 `f7d85ac2…` — KEPT non-finite now refused; sealed COMPLETE terminal fixture for per-fit charging;
  - `test_local_80_addendum_10_v2_b4f_attack.py` sha256 `08ea7edd…` — environment-refusal fixture uses a sealed terminal;
  - `test_local_80_addendum_12_v2_b4f_attack.py` sha256 `1ce36fbe…` — final-tip executor hash parameter (`41d68e8b…`), pinned hook set includes `audit_runner`;
  - `test_local_80_addendum_13_v2_b4f_attack.py` sha256 `fedc9c1b…` — final-tip executor hash parameter (`41d68e8b…`);
  - `test_local_80_addendum_14_v2_b4f_attack.py` sha256 `5748399b…` — endpoint matrix with external seals, allowlist/forged-settlement attacks, kept-metric/zero-keep/worker-boundary checks.
- **New versioned v2 files only:** **49 passed** (`new-v2-tests.log`).
- **Governing combined set** (7 Compute `test_b4f*.py` files + unchanged Local add.6/add.9/add.11 + 5 v2 copies): **169 passed**, 284 warnings (`combined-governing.log`); Compute's 94-test affected suite reproduces.
- **Old unchanged affected files** (add.8/10/12/13/14 at this candidate): **42 passed, 7 failed** (`old-unchanged-conflicts.log`) — expected conflicts from the new add.48 semantics/external-settlement API and stale pins; old files remain unchanged and the v2 copies govern.
- **No full suite:** tier-2 re-check of endpoint repairs, not a final code release candidate.
- **Review branch:** `local-20261219-80-addendum-16-b4f-v2-recheck` @ **`7560bee4cee9921016390e4059341eeaad986cc2`** (parent `58b8a6fd757d9865387803da89e78023b11cbe28`), adding old Local add.6–14 files unchanged plus the five v2 copies; pushed detached without force; advertised SHA verified.
- **Artifacts:** `reports/20261219-80-addendum-16-b4f-endpoint-v2-recheck/` (logs, `code-SHA256SUMS`, `record8f-check.txt`, `tests-env.txt`, `SHA256SUMS`).
- **Delivery:** report committed from detached report-slot HEAD `4fd190123ca16578eb51d33f2275410d4fb7b1d9` and pushed to `HEAD:refs/heads/coord/local` without force; advertised SHA verified.

## Slots, jobs, limits

- **Code slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` clean/detached at `7560bee4cee9921016390e4059341eeaad986cc2`; `--check-reuse` passed before reuse; released for reuse after push (remaining dependency: Coordinator/Compute use remote review branch tests; technical acceptance/publication).
- **Report slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report; remaining dependency: Coordinator collection after acceptance.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved (pre-existing staged/WIP untouched); remaining dependencies: Coordinator collection after acceptance; WIP preserved. No other inherited local name.
- **Jobs/limits:** No background or remote job, submission, intent or job ID; no new local branch or worktree; no worktree add/remove/prune. Worktrees 281/32 full (inherited excess, no additions); local branches 20/20 (no new). §4A/-63 untouched; D.3c P2 held (Local add.15 NOT ACCEPT); pins, STOPs, attempts, limits and remote jobs preserved.

## Next

Coordinator publishes prediction revision 4 from the addendum 50 quote and records technical acceptance; record 8f remains HOLD pending the other recorded conditions (owner guard ruling, matched full suite, Ada deployment/containment evidence, rehearsal/qualification, distinct consumed K/P refits, roster/balances, Science ACCEPT, PLAN). No §4F launch or exposure is authorized by this Local verdict. D.3c awaits Compute's fixes for the two add.15 blockers; Local re-checks when delivered. Queue fetched after delivery; no idle report or push.
