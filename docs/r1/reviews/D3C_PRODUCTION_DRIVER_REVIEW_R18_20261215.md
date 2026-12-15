# Independent review round 18 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local-20261215-02-d3c-production-driver`
- **Target tip:** `a9d93b127f4b3844de34dd7d3290cf9572e5abc8`
- **Target tree:** `fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa` (verified)
- **Parent:** `a280d6dc2414bff076d57c044485df57c86dd6b9` (R17-reviewed tip; tree `060e693c673e4302475fce234f4137a6f57720ca`)
- **Base main:** `25c9355c9397dbaee27ee41f5073632fd9524faf` (code base `3ab5a3be680971647a19a05becb8754b35161139`)
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r18` at
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/review-20261215-02-d3c-production-driver-r18`
  (started at `a9d93b127`; this review adds only this document)
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** coordinator card `tasks/local/20261215-02-d3c-production-driver.md` (latest
  15 Dec ~21:30 section, on `origin/coord/coordinator`); integrated Tier-E report
  `reports/20261215-d3c-production-r3-review.md` (final section, ACCEPT WITH CHANGES on `a280d6dc`);
  prior independent review R17 at `origin/review-20261215-02-d3c-production-driver-r17`
  (`42fa85e92c664bf37ded50d8c5ffee4d42f80624`,
  `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R17_20261215.md`); full delta
  `a280d6dc2..a9d93b127`.
  **No production code was edited; no launch, lease, model call, credential/secret read,
  protected/sealed partition read, or main push was performed.** Only git fetch and the push of
  this review branch were network operations. Temporary probes used throwaway temp directories.

> Both bases are stated explicitly above: published **base main `25c9355c9`** and **code base
> `3ab5a3be6`**. The full matched `r1/tests` suite was **not** run by this review (handed to Compute
> for the Linux launch interpreter); the focused lane and targeted probes were run here.

## Scope check

`git diff --name-status a280d6dc2..a9d93b127` shows exactly the two intended files:

- `r1/c3/d3c_production.py` (+212/−29)
- `r1/tests/test_d3c_production.py` (+284/−6)

`git diff --check` is clean (exit 0). No 40/64-hex commit or digest literal was added by the code
diff (`git diff ... | grep '^+'` over contiguous 40/64-hex literals: none). No unrelated or pinned
paper/runtime file changed: every other path in the tree is byte-identical to `a280d6dc2` (diff
name-status lists only the two files above). Pinned files unchanged at the target tip include
`r1/c3/d3c_tree.py`, `r1/c3/d3c_runner.py`, `r1/c3/d3c_smoke.py`, `r1/c3/d3c_audit.py`,
`tools/d3c_production_wrapper.py`, `tools/d3c_proposer_heartbeat.py`,
`tools/d3c_proposer_release_watchdog.py`, `r1/tests/test_d3c_production_wrapper.py` and
`r1/tests/test_d3c_proposer_release_watchdog.py`.

## Files and SHA-256 at the target tip

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `323bfd721909799bf07cc0d2d796e0e6359817387697840206f82c7d29ed01c9` |
| `r1/tests/test_d3c_production.py` | `6c6c26546ad9831cd710c909140aa5a00e5ac7aa8ed4a07be1180988da62d4a3` |
| `r1/c3/d3c_tree.py` (unchanged) | `85581ef16391516b03242b7be5960f2b1c93af197b7eecd43cae52e29f62551d` |
| `r1/c3/d3c_runner.py` (unchanged) | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/c3/d3c_smoke.py` (unchanged) | `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` |
| `r1/c3/d3c_audit.py` (unchanged) | `dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e` |
| `tools/d3c_production_wrapper.py` (unchanged) | `9177031e389538d56baeacee47f760132f8cec37bbe309ce9aa3db6a1a646522` |
| `tools/d3c_proposer_heartbeat.py` (unchanged) | `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862` |
| `tools/d3c_proposer_release_watchdog.py` (unchanged) | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` |
| `r1/tests/test_d3c_production_wrapper.py` (unchanged) | `8ab70a1dd229083e08fce36cdbf0b5d5884429dea812f5166b292c1c84e780ec` |
| `r1/tests/test_d3c_proposer_release_watchdog.py` (unchanged) | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` |

## Focused test lane

Ran in the clean review worktree (macOS, gate-prep venv Python; `-rs` added to display skip
reasons):

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
TMPDIR=$(mktemp -d) \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q \
-p no:cacheprovider -rs r1/tests/test_d3c_production.py \
r1/tests/test_d3c_production_wrapper.py r1/tests/test_d3c_proposer_release_watchdog.py
```

→ **84 passed, 0 skipped, 0 failed in 232.77 s (exit 0)** (R17 was 82; this delta adds two test
functions plus the updated assertions).

Targeted read-only probes in throwaway temp directories (target code unmodified):

- Reclassification entry validation: valid record accepted; malformed `reclassified_loss_type`
  values (`host_or_kill`, unknown, `None`, int) → `ProductionStop`; duplicate path → `ProductionStop`;
  extra key → `ProductionStop`; `campaign_id: []` → `ProductionStop`; `campaign_id: null` accepted.
  Unhashable JSON values (`[]`, `{}`) for `reclassified_loss_type` raise raw `TypeError` (m1).
- STOP-bound reclassification validation: positive record accepted; wrong `stop_sha256`,
  unmatched `attempt`, `campaign_id` mismatch with sealed STOP, and duplicate matching records all
  refused with `ProductionStop`.
- Structured loss evidence propagation: injected `StructuredDriverLoss` through
  `run_campaign`/`RunnerStop` produced `STOP.json` with `loss_type=confirmed_lost_connection`,
  `loss_source=structured`, and `structured_loss_evidence={"watchdog_endpoint": "/health",
  "error_type": "ConnectionRefusedError"}`.
- Dispatch-gate-shaped failure (structured health loss raised before the first unit is set):
  `STOP.json` has `failed_unit: null`, `loss_type=confirmed_lost_connection`,
  `loss_source=structured`, preserved evidence, and `_validate_prior_attempts_data` reports
  `recoverable=True` with `completed={}`.

## Verification table

| Requirement | Result | Evidence / notes |
|---|---|---|
| ReleaseGuard transport errors and `released=true` → `StructuredDriverLoss(confirmed_lost_connection)` | **PASS** | `_open_json` catches transport/HTTP exceptions and raises `StructuredDriverLoss(HEALTH_LOSS_TYPE)` (`d3c_production.py:3222-3231`); `check_health` raises structured for `released is True` (`:3254-3264`); `HEALTH_LOSS_TYPE=confirmed_lost_connection` is allowlisted (`:208-216`). Test `test_production_release_guard_live_health_checks_identity_and_heartbeat` (`test_d3c_production.py:3399-3423`) covers transport URLError at the dispatch gate and `released=true`. |
| Identity mismatches remain plain `ProductionStop` | **PASS** | Identity comparison runs before `released` handling (`:3254-3257`); test asserts `not StructuredDriverLoss` for wrong `pid`, `proposer_dir`, `lease_path` (`test_d3c_production.py:3402-3408`). Malformed/stale/not-armed heartbeats also stay plain `ProductionStop`. |
| Structured loss survives wrapper exceptions (`run_campaign`/`RunnerStop`) into `STOP.json` `loss_type`/`loss_source`/evidence | **PASS** | `run_production` except block walks `exc` → `__cause__`/`__context__` (cycle-guarded) to recover `structured_loss_type`/`structured_evidence` (`:5293-5313`), sets `loss_source="structured"` (`:5318-5320`), and seals both into `STOP.json` (`:5384-5424`, fields `:5415-5416`). Probe confirmed evidence survives the `R.run_campaign` → `RunnerStop` chain; new test covers wrapper/recovery (`test_d3c_production.py:4563-4645`). |
| Recovery accepts structured health STOP and proceeds | **PASS** | `_validate_prior_attempts_data` accepts allowlisted `confirmed_lost_connection` and sets `recoverable=True` (`:2243-2271`); `run_production` checks latest terminal `STOP.json` and recoverable flag (`:4773-4781`), then reruns from the next roster unit; new test asserts the A0 campaign is rerun (`test_d3c_production.py:4626-4645`). Probe confirmed recovery acceptance also when `failed_unit` is `null`. |
| 3 failed `_CoTenancyMonitor` samples → structured `monitor_lost`; non-sample errors hard STOP; C6 audit path | **PASS** | `_monitor_failed_samples` matches only the monitor's retry-exhausted sample-failure prefix (`:3727-3738`); real `_CoTenancyMonitor.sample` appends that prefix only after its retry chain is exhausted (`d3c_smoke.py:1466-1485`). `_raise_monitor_failure` raises `StructuredDriverLoss(MONITOR_LOSS_TYPE)` for failed samples and plain `ProductionStop` otherwise (`:3740-3750`). Used at worker classification (`:3757-3760`), inert/no-record worker path (`:4026-4029`), and `_MonitoredAuditRunner` C6 audit path (`:4425-4431`), with audit prefix. Tests exercise worker/inert/audit sample-failure and non-sample warning/error (`test_d3c_production.py:1185-1204`, `1997-2015`). |
| `monitor_lost` allowlisted and accepted by `plan_recovery` | **PASS** | Added to `ALLOWLISTED_INFRA_LOSSES` (`:208-212`), not in `INELIGIBLE_LOSSES` (`:235-239`); `plan_recovery` accepts allowlisted and not ineligible (`:3142-3143`); test adds `monitor_lost` to the accepted-loss loop (`test_d3c_production.py:1678-1682`). |
| Symlinked/dangling freeze marker → malformed `ProductionStop`, no busy loop | **PASS** | `_read_freeze_marker_owner` raises `ProductionStop` on any symlink (`:317-319`); `_wait_for_heartbeat_resume` also checks `is_symlink()` before/inside its loop (`:339-348`) and handles marker disappearance cleanly. Test covers dangling and live symlinks returning malformed STOP (`test_d3c_production.py:3861-3874`). |
| Sleep/backoff in gate waits | **PASS** | `_wait_for_heartbeat_resume` sleeps `0.05` each loop iteration (`:354`); `_DispatchGate.wait_ready` now sleeps `0.05` when a freeze appears during the health check before re-checking (`:376-387`). Existing freeze/resume and freeze-during-health timing tests (`test_d3c_production.py:3839-3913`) exercise waiting; symlink test proves no spin on malformed marker. The new 50 ms post-health sleep itself is not directly timed (minor test-depth note only). |
| Reclassification schema `r1_d3c_loss_reclassification/v1` and exact keys | **PASS** | Constants at `:226-230` match the required keys exactly: schema, attempt, campaign_id, stop_sha256, reclassified_loss_type, note_sha256, signed_by, signed_utc, reason, evidence. Exact key-set/schema check at `:2396-2399`. |
| Reclassification receipt binding and validation of entries `{path, sha256}` | **PASS** | `_validate_loss_reclassification_entries` validates list shape, exact entry keys `{path, sha256}`, absolute path, lowercase sha256, duplicate path refusal, bound bytes hash, JSON/UTF-8 parse, schema/keys, attempt ≥ 1, canonical roster campaign, stop sha format, target allowlist, note digest, signed_by/signed_utc/reason/evidence (`:2366-2427`). Called at the start of `_validate_prior_attempts_data` (`:2016-2017`). |
| Exact STOP hash/attempt/campaign binding; only unclassified STOP; not `host_or_kill`; unmatched/duplicate/tampered refusal | **PASS** | STOP raw bytes hashed (`:2068-2073`); record matched on `attempt` + `stop_sha256` (`:2247-2254`); terminal must be `STOP.json` (`:2255-2256`); `campaign_id` must equal `failed_unit_id` (`:2257-2259`); only `loss_type is None` may be reclassified (`:2260-2262`); unmatched record count refusal (`:2285-2286`); duplicate matching records refused (`:2251-2252`); target set is `ALLOWLISTED_INFRA_LOSSES - {host_or_kill}` (`:231`, `:2410-2412`). Tests cover positive, tampered sha, wrong note, `host_or_kill` (`test_d3c_production.py:4648-4790`); probes additionally confirmed wrong STOP hash/attempt/campaign mismatch/duplicate matching refusal. |
| `attempt_info` / `recovery_info` surfacing | **PASS** | `attempt_entry` records `original_loss_type` and `loss_reclassification_sha256` (`:2281-2284`); `recovery_info` records `loss_reclassification_record_sha256` from latest prior attempt (`:4806-4808`); new test asserts both plus STOP recovery field (`test_d3c_production.py:4773-4790`). |
| Scope / pinned files / diff check / no 40/64-hex literal | **PASS** | Exactly two intended files; diff clean; no 40/64-hex literal added; all other pinned/unchanged files byte-identical to `a280d6dc2` (listed above). |
| Focused lane, 0 skipped | **PASS** | 84 passed, 0 skipped, 0 failed in 232.77 s (exit 0). |

## Findings

### Blocking findings

None.

### Major findings

None. R17 G1 (structured health/watchdog and monitor losses, reclassification record) and the
symlinked-marker stop are implemented and independently verified; the TASL-7 watchdog / live
health behavior is unchanged. Identity mismatches remain hard STOPs, and structured loss evidence
survives the `run_campaign`/`RunnerStop` wrapper chain into sealed `STOP.json`.

### Minor findings (non-blocking)

**m1 — Unhashable `reclassified_loss_type` raises raw `TypeError` instead of `ProductionStop`.**
`_validate_loss_reclassification_entries` does `record.get("reclassified_loss_type") not in
RECLASSIFIABLE_INFRA_LOSSES` (`d3c_production.py:2410`), which is a frozenset membership test. A
malformed JSON record with `"reclassified_loss_type": []` or `{}` raises `TypeError: unhashable
type` instead of a fail-closed `ProductionStop`. Probe reproduced both. The record is
coordinator-signed and receipt-hash-bound, and validation fails before the attempt root is created
(no fail-open), so this is a crash-edge strictness issue, not a launch-safety hole. Fix is
mechanical: require `isinstance(value, str)` before the set membership test.

**m2 — Reclassification rejection tests are narrower than the implemented checks.** The new test
covers positive recovery, tampered bound hash, wrong note digest and `host_or_kill`. It does not
directly test unmatched record/attempt, duplicate binding entries or duplicate matching records,
`campaign_id` mismatch, targeting a classified STOP, targeting `RECONCILIATION.json`, or malformed
schema/key sets. Targeted probes confirmed the implemented code refuses wrong stop hash/unmatched
attempt, campaign mismatch, duplicate matching records, duplicate path and extra key; the
classified-terminal refusal is also present in code (`:2255-2262`). Test depth only; no behavior
defect found.

**m3 — Requested >20 s partition / watchdog-exit flow is tested as separate links, not one
end-to-end test.** The gate-level test uses a fake opener raising `URLError` and proves
`StructuredDriverLoss(confirmed_lost_connection)` at dispatch (`test_d3c_production.py:3410-3423`),
while the recovery test injects `StructuredDriverLoss` inside the campaign factory (which
`run_campaign` wraps into `RunnerStop`), producing a STOP whose `failed_unit` is the A0 campaign
(`:4563-4645`). The actual dispatch-gate health failure occurs before the first unit is set and
therefore seals `failed_unit: null`; my probe confirmed that form also validates as recoverable
(`recoverable=True`, `completed={}`). Watchdog timeout default 20 s and timeout-driven release are
covered by existing watchdog tests (with a 1 s test timeout). No single test drives a real
`ReleaseGuard` gate failure from a timed-out watchdog through `run_production` STOP to recovery;
worth strengthening in Gate A / future test work, but behavior is implemented and verified across
the links.

**m4 — `ReleaseGuard._open_json` classifies HTTP status responses as recoverable transport loss.**
Because `urllib.error.HTTPError` subclasses `URLError`, the new `except (OSError,
urllib.error.URLError, http.client.HTTPException)` (`d3c_production.py:3227`) also wraps 4xx/5xx
watchdog responses as `StructuredDriverLoss(confirmed_lost_connection)`. For `/health` (which is
unauthenticated in the watchdog) a 5xx response is plausibly infrastructure; however a 403 on
`POST /heartbeat` from a wrong/missing token during `arm_release_guard` would also become a
recoverable structured loss rather than a hard configuration STOP. It remains a STOP (no dispatch
or fail-open), so non-blocking, but the distinction between transport errors and HTTP auth/config
errors should be documented in R8 or narrowed if auth failures must be hard STOPs.

**m5 — `campaign_id` accepts JSON null in the reclassification schema.** The record key is
required by `RECLASSIFICATION_KEYS`, but `_validate_loss_reclassification_entries` only validates
it when non-null (`:2402-2406`). `_validate_prior_attempts_data` then compares it to the sealed
STOP's `failed_unit_id`, so a non-null STOP requires the exact canonical campaign id and a null
campaign_id can only match a STOP whose `failed_unit` is also null (e.g., a dispatch-gate health
failure before unit setup). There is no cross-campaign mis-binding; if null is intentional for
pre-campaign STOPs it should be stated in R8, otherwise require a non-empty canonical string.

## Relationship to R17 / integrated Tier-E report

- R17 G1 (structured `confirmed_lost_connection` for watchdog transport and `released=true`;
  structured monitor failure with a new allowlisted type; hard identity mismatches; signed
  reclassification record) — **closed** by this delta, subject to minor m1–m5 above.
- R17 m1 (symlinked freeze marker busy loop) — **closed**; symlink/dangling marker now raises
  malformed `ProductionStop` and the gate backs off instead of spinning.
- R17 m2/m3 (test-depth minors on reconciliation `harness_root` / fresh-health-on-resume wiring)
  were not part of the 15 Dec ~21:30 required fixes and are unchanged; R17 m4 downstream
  launch-runtime/paper-pin rebinding remains a pre-signature/pre-launch action (outside this code
  delta).
- The integrated Tier-E report final section on `a280d6dc` is consistent with R17 and with the
  fixes reviewed here. R8 should bind the new tip/tree and record the loss taxonomy
  (`confirmed_lost_connection`, `monitor_lost`, reclassification schema/route, and the HTTP-error
  classification nuance).

## Disposition

- **Verdict: `ACCEPTED WITH MINORS`** — R17 G1 and the symlinked-marker fix are implemented
  correctly and independently verified; focused lane passes 84/84 with zero skips; only
  non-blocking minor findings remain (m1 crash edge on malformed hash-bound input, m2–m3 test
  depth, m4 HTTP-error classification nuance, m5 nullable `campaign_id` schema strictness).
- **Confirmation:** no production code or test was edited by this review; the review branch adds
  only `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R18_20261215.md`. No launch, lease, model
  call, credential/secret read, protected/sealed partition read, or main push was performed.
  Full focused lane result: **84 passed, 0 skipped, 0 failed (exit 0)**.
