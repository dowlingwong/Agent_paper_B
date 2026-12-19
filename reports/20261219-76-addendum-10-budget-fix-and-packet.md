# compute/20261219-76 addendum 10 — Local -79 findings 1–7 fixed on branch c13afdfe0; Local attack tests merged unchanged; 30/30 affected tests pass; D.3c stage packet republished as revision 3

- **Task ID / base.** `compute/20261219-76` addendum 10 (P2 preparation/engineering; no launch, lease, GPU, campaign, model call or protected read). Fetched `origin/coord/coordinator` `06c983f1214c9b735515b6634b1c0b85995aed6b`; `origin/main` `d0316a5dd1cbead975cd552d2329b797bb1bf91a`; base `origin/coord/compute` `cfbed1e7a1dadc39729884caa4d734ac85c8e12e`. **Pause/holder checked first:** local `PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same holder; tmux pane `%40` live; queue RUNNING. **-63 first and untouched** (fresh read-only 03:16Z: watcher iteration 65, 185 complete attempts, 61 pair checks pass, 0 nonpass, 0 retried arms, 0 stopped terminals, `pair_hours_used=10.971371502214009` of 243.313125, services alive 2, `return_code=null`; relay last `SHARED_VERIFIED` 03:20:36Z files=86). No §4A/§4F/D.3c file, pair, root, service, lease or charge touched.

## Result

- **Branch `compute-20261219-76-d3c-budget` republished at `c13afdfe0cb382608b2c980b2aed7e0e0c47f641`** (parent chain: `4ec13689a` fixes → `1610e2778` initial guard → research main `542ccbe21b87b6e967e4ddb7b1053cbe4ba6aada`). Pushed without force; advertised SHA verified.
- **Local -79's five blocking findings fixed, plus non-blocking 6–7:**
  1. **Future/backward telemetry (`d3c_budget.py`):** `last_telemetry_at > now` or `< started_at`, negative/invalid values are untrusted (`invalid_telemetry`), never a fresh zero-gap heartbeat; counted wall card-seconds cannot suppress the hard deadline; invalid telemetry triggers a safe STOP.
  2. **STOP before release (`d3c_budget.py`):** the `budget_stop` event and stopped state are persisted **before** calling `stop_hook`; if the hook raises, the failure is recorded (`stop_hook_error`), the saved STOP remains, reloaded guard refuses admission, and the hook exception is re-raised.
  3. **No outcome after a deadline/uncertain/STOP/overrun unit (`d3c_budget.py`):** `settle` withholds any scientific outcome (`outcome=None`, `scientific_outcome_assigned=False`) whenever `deadline_triggered`, `uncertain`, `state["stopped"]` or overrun applies, regardless of caller status/outcome; interrupted evidence is kept.
  4. **Non-finite/overflow telemetry (`d3c_budget.py`):** NaN/inf/overflow/negative telemetry is sanitized to finite values (or a finite safe cap), gives a persisted safe STOP, and never raises `ValueError` from `allow_nan=False` leaving pre-STOP state; repeated watchdog calls after stop return `budget_stop` and do not call the hook twice.
  5. **Recursive history isolation (`d3c_audit_isolation.py`):** forbidden audit/outcome keys are rejected at any nesting depth in mappings and lists/tuples, not only top-level keys.
  6. **Attempt-bound audit reuse (`d3c_audit_isolation.py`):** `allow_audit_reuse` binds `source_attempt_id`/`current_attempt_id`; cross-attempt reuse and a mismatched current attempt are refused; same-unit/same-tree/same-attempt remains accepted.
  7. **Overrun clamp (`d3c_budget.py`):** `settle` charges at most the remaining cap, records `requested_card_seconds` and `overrun_clamped=True`, keeps balance non-negative, sets persistent `budget_stop_overrun_attempt`, and assigns no scientific outcome.
- **Local attack file merged unchanged.** `r1/tests/test_d3c_budget_isolation_attack.py`, sha256 `e443fc5dfc4dfe35094454b3d28ccacb7d82cf0dd324c59ab84ac0142cd8fadf`, byte-identical to `local-20261219-79-d3c-budget-isolation-review` @ `471f78d03`.
- **Tests (tier 2, affected tests only; no full suite):**
  `PYTHONPATH=. python3 -B -m unittest -v r1.tests.test_d3c_budget r1.tests.test_d3c_audit_isolation r1.tests.test_d3c_budget_isolation_attack`
  → **30 tests passed, 0 failed** (0.041 s): 13 original + 7 new regressions for findings 1–7 +
  10 Local -79 attack tests unchanged. Logs in
  `reports/20261219-76-d3c-budget-fix/evidence/` (`affected_tests_all30.log` sha `f74e4c69…`,
  `local79_attack_tests.log` sha `1a902fd4…`).
- **Code hashes:** `r1/c3/d3c_budget.py` `447b445f7dfbd8417f61ce9aed9fc2e92559bed4aae5019f3351cac6f1a96bbd`;
  `r1/c3/d3c_audit_isolation.py` `8894619fa665b642da1b2bd88e2abf115136840a7d23176330d6efb4fb47f124`;
  `r1/tests/test_d3c_budget.py` `93a60726eb1479f4f3a9f24f5805dcb64e38163af0c40aa4e68dfd3841307b94`;
  `r1/tests/test_d3c_audit_isolation.py` `25db241b700c364862d8d57478c5cd0624cf7014488561e0dd4df11e2a3f57cc`;
  `r1/tests/test_d3c_budget_isolation_attack.py` `e443fc5d…` (unchanged).

## Stage packet republished — revision 3

- Updated `reports/20261219-76-d3c-stage-record/` in place to bind the fixed branch commit and hashes:
  `D3C_STAGE_RECORD_20261219.md` sha256 `69df73d58be5295b803f321a7dcc7ac9d2250a16f93e7e6bea7d9e5a534db290`;
  `pins.json` sha256 `f8d68d6c6d6a40a09c44be45eb99bf97cd13bf9bb3ef406870f61e8e118681e3`;
  `budget.json` sha256 `7f86af1db7c1a80228bbd27976bc78c0479655ddc3d27f2b60bf9a7aaddb3715`;
  `evidence/d3c_budget_isolation/INDEX.json` sha256 `ffa250c1fdd4571f8e3f2de178da74bef82eef716f21db1524135a4b51cd1e2b`;
  `evidence/d3c_budget_isolation/` holds the four updated code/test copies, the unchanged Local attack
  file and the new 30-test log; `verification.json` sha256 `583c014f…`; `packet_hashes.json` sha256
  `70467d6484f00616de382f4e500c8473b67bd70ce975aee6466e4ef697880fc0`;
  `SHA256SUMS` sha256 `501a0855190636501bdd748ea7f66c242a2819a31b3840169024aeeba69471bb`.
- **Packet verification PASS:** `verify_packet.py` → `{"ok": true, "pins": 37, "root_bad": [], "merge_match": true}`;
  code evidence commit `c13afdfe0`, all code hashes match; candidate 37/37 pins match; merge tree
  `1f4593be…` unchanged; `shasum -a 256 -c SHA256SUMS` rc=0 (55/55 entries). Stage record now records
  Local -79's NOT ACCEPT, the revision-3 fixes, the merged attack tests and all 30/30 affected tests;
  all other stage terms, limits, roster/digests, prior attempts/STOPs and launch conditions unchanged.
- **No authority created:** no D.3c launch, lease, GPU use, campaign or protected read; D.3c remains
  P2 and waits for Local brief recheck of the five repros/findings 6–7, Coordinator resubmission to
  Science, exact ACCEPT/PLAN, TASL-2 availability and launch binding.

## Other ready/blocked items, next

- **-75** addendum 21 joint root-cause steps 1–4 reported separately
  (`reports/20261219-75-sidecar-context-rootcause.md`): production sidecar states are ≤467 tokens
  (0/50 >1,024), fixture used T0 manager prompts; revised pre-specification proposed; no submission.
- **-77** pilot bounds delivered; pilot waits for Local -78 delivery, Science ACCEPT and PLAN.
  **-68** parked; old STOPs and closed reads preserved.
- **TASL-2** still unreachable at 03:07Z (SSH alias unresolved; `100.120.160.70:22` timeout); clearing
  check unchanged. **TASL-7** reachable; locks/leases untouched, no D.3c/C job of ours.
- **Next:** Local brief recheck of the five Local -79 repros and findings 6–7; Coordinator resubmits
  revision 3 packet to Science; no D.3c GPU work or launch before that.
- **Slot / branches / inherited name.** Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused clean/detached at `cfbed1e7a` after `worktree_budget.py --check-reuse`; zero new worktrees
  and zero local branches created; pushed `HEAD:refs/heads/coord/compute` without force. Inherited
  worker-home local name `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf`
  unchanged (pre-existing WIP preserved; dependencies: live `-63` and that state).
