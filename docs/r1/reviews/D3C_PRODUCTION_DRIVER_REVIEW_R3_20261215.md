# Independent review round 3 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local/20261215-02-d3c-production-driver`
- **Target tip:** `fbbf58b80013baf9770b0f87bd71f90b5147ebf2`
- **Base:** `3ab5a3be680971647a19a05becb8754b35161139` (`origin/main`)
- **Review branch:** `review-20261215-02-d3c-production-driver-r3`
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** prior reviews `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_20261215.md` (round 1, CHANGES REQUIRED, B1–B4 / M1–M5) and `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R2_20261215.md` (round 2, CHANGES REQUIRED, F1–F3 blocking); fix commit `fbbf58b80` (`git diff e8a3c5f2e..fbbf58b80`) and full diff `3ab5a3be..fbbf58b80` (`r1/c3/d3c_production.py`, `r1/c3/d3c_runner.py`, `r1/tests/test_d3c_production.py`); coordinator card `tasks/local/20261215-02-d3c-production-driver.md` at `origin/coord/coordinator`; Compute production delta `PRODUCTION_DRIVER_DELTA_20261215.md`; reviewed watchdog tool `tools/d3c_proposer_release_watchdog.py` and its test at `compute-20261215-10-watchdog-fix` / `8f137627e` (not merged into this branch/base). **No production code was edited.**

## Files reviewed (SHA-256)

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `1ddbc372ebee63c9597222359a3ab1f6c43751c0e1b5300c5743bdd2b08f48ab` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/tests/test_d3c_production.py` | `36e1eca96b4d77776b0627ce8e8aecb8e80ae7d56d2900676c54af79920af8ab` |

`r1/c3/d3c_runner.py` is unchanged from rounds 1–2 (same SHA-256); the fix commit touches only
`r1/c3/d3c_production.py` and `r1/tests/test_d3c_production.py`.

## Test evidence

- Focused lane (23 tests, 0 skips):
  `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_production.py -rs`
  → **23 passed in 59.89s**, exit 0, 0 skipped.
- Full `r1/tests` was **not** run (Local is running base/tip matched suites).
- **Real loopback watchdog protocol probe** (extracted `tools/d3c_proposer_release_watchdog.py` from
  `compute-20261215-10-watchdog-fix` / `8f137627e`, started on `127.0.0.1`, token file):
  - `Authorization: Bearer <token>` control on `POST /heartbeat` → **403 `{"status":"forbidden"}`**.
  - `PX.ReleaseGuard(base_url, token).heartbeat(...)` using the real tool →
    **`status: ok`, nested `heartbeat.armed: true`** (`guard.armed` True, `count` 1).
  - `PX.ReleaseGuard(...).release(...)` → **`status: RELEASED`**, `guard.released` True,
    `lease_lock_free: true`, `errors: []`; `release-record.json` written with
    `status: RELEASED`, `trigger: http_release`, `heartbeat.count: 1`.
  - Platform caveat: the watchdog tool's release target check reads `/proc/<pid>/cmdline`, so on
    macOS a release with live dummy adapter/server PIDs records `FAILED` (Linux-only marker check;
    not a protocol or driver defect). The `RELEASED` probe therefore used dead PIDs to isolate the
    HTTP auth/response protocol; on the signed TASL Linux host the tool's own focused test expects
    `200 RELEASED`. Local also independently observed heartbeat ok/armed true.
- **Additional focused probes run by this reviewer (all against the review worktree):**
  1. `_resolve_relative`: `r1/c3/foo.py` level 1 module `bar` → `r1.c3.bar`; `__init__.py` level 1
     → `r1.c3`; nested level 2 → `r1.c3.x`; `src/autoresearch/trackg/runner.py` level 1
     `extra_local` → `src.autoresearch.trackg.extra_local`. Temp-tree `import_closure` on
     `from . import b` / `from .c import value` returned `pkg/__init__.py, pkg/a.py, pkg/b.py,
     pkg/c.py`.
  2. `_walk_path_fields` on a runtime snippet returned `environments.torch312.python`,
     `nodes.n.interpreter`, and scalar `lease_paths[0..1]` entries (absolute and relative paths).
  3. Renewal digest alignment probe: `production_root_check` at `base+9 h` added one renewal;
     `renewal_digest == effective_attestation_digest` (`243c2dc8…`) and
     `effective_observed_utc == renewal["observed_utc"]`; `proposer_renewals.jsonl` written.
  4. `apply_production_resource_classification` negative test (`monitor.errors`) and
     `card_to_itself` normal-run assertions are in the green focused lane
     (`test_d3c_production.py:1135-1150`).

## Disposition of round-2 blocking findings

### F1 — FIXED (M5 / PD-8 / PD-10): `ReleaseGuard` now matches the reviewed watchdog wire protocol

- `ReleaseGuard.TOKEN_HEADER = "X-D3C-Release-Token"` and `_post` sends that header
  (`r1/c3/d3c_production.py:1804,1810`). `heartbeat` requires `status == "ok"` and nested
  `heartbeat.armed is True` (`:1814-1825`); `release` requires `status == "RELEASED"`
  (`:1827-1836`). The focused test now mocks the real nested/`RELEASED` shape and includes a
  `FAILED` release negative (`test_d3c_production.py:926-955`); `arm_release_guard` test asserts
  the token header on both calls (`:1232-1260`).
- Real loopback probe above confirms 403 for Bearer, token-authenticated heartbeat
  `ok`/`heartbeat.armed=true`, and release `RELEASED` against the actual tool from `8f137627e`.
- Residual non-blocking note: the real watchdog tool and its focused test remain on the unmerged
  `compute-20261215-10-watchdog-fix` branch; the production focused `watchdog` expected test path
  now points to `r1/tests/test_d3c_production.py` (see minor M1 below). The live runtime still
  binds the actual watchdog path and SHA-256 (`validate_watchdog_config`), so this is a
  launch-binding/evidence-lane item, not a driver protocol defect.

### F2 — FIXED (B2 / PD-6): co-tenancy monitor errors STOP production again

- `apply_production_resource_classification` now checks `getattr(monitor, "errors", None)` first
  and raises `ProductionStop(f"co-tenancy monitoring failed: {list(monitor.errors)[:3]}")` before
  any classification/`None` return (`r1/c3/d3c_production.py:2032-2033`).
- Negative test present and green (`test_d3c_production.py:1135-1141`), and it matches the smoke
  helper's fail-closed behavior (`d3c_smoke.py:1579-1580`).

### F3 — FIXED (B4 / PD-8 residual): static walk covers interpreter/lease paths; relative import closure fixed

- `PATH_FIELD_KEYS` now includes `python` and `interpreter` (`r1/c3/d3c_production.py:128-130`);
  `_walk_path_fields` walks scalar entries of lists whose trail ends in `lease_paths`/`_paths`
  (`:1679-1697`). Missing `environments.*.python`, `nodes.*.interpreter` and a missing
  `lease_paths[]` entry are refused by `walk_production_paths` (tests at
  `test_d3c_production.py:1171-1182`; independent extraction probe confirms the fields).
- `_resolve_relative` now computes the package base correctly for both non-`__init__` and
  `__init__` modules and levels ≥ 1 (`r1/c3/d3c_production.py:232-243`). Tests cover both absolute
  and relative unpinned harness imports (`test_d3c_production.py:1195-1208`) and the relative
  closure is included in `required_harness_pins`; independent resolver/closure probes pass.

## Previous blockers/minors disposition

| Item | Disposition |
|---|---|
| B1 PD-2 renewal / B2 A5-OOM wiring / B3 fixtures / B4 sidecar argv + walk | **FIXED** in round 2; unchanged and still green in round 3 |
| F4 driver `python_version` unbound | **FIXED** — `EXPECTED_DRIVER_ENV` binds exact `python_version: "3.12.15"` (`d3c_production.py:99`), compared for all keys (`:1172-1173`); negative test `:1009-1012`; matches trackp-gpu venv evidence (Python 3.12.15) |
| F5 absent focused watchdog test path | **FIXED as scoped** — expected path now exists; `_validate_production_matched_suite` checks each expected test file is a file (`:1396-1399`). Residual minor M1 |
| F6 `enforce_sidecar_peak` dead code | **FIXED** — called at `d3c_production.py:2858-2862`; stop reason appended on `ProductionStop` |
| F7 `card_to_itself` on normal runs | **FIXED** — set on `result.record` and co-tenancy record before the `None` return (`:2038-2041`); test `:1144-1150` |
| F8 matched-suite `required_skips` schema change documentation | **OPEN (minor)** — receipt validation still requires `required_skips == 0`; no production receipt generator/tooling doc change in this commit. Launch-binding tooling must emit it (M2) |
| F9 prior-pin supersession errors raise `SmokeStop` | **FIXED** — `_pin_supersessions`/`_check_pin_supersessions` and every `_require_prior_pins` call are wrapped into `ProductionStop` (`:1487-1491,1561-1565,1577-1581,1621-1625`); additionally `ProductionStop = PUBLIC_ERROR` (`:163-166`) unifies the type (see minor M5) |
| F10 live wiring only by inspection | **PARTIALLY FIXED (minor residual)** — full synthetic run now exercises real `production_root_check` renewal through `proposer_probe` and persists `proposer_renewals.jsonl` (`d3c_production.py:2714-2718`; test `:1312-1349`); `TimedRunner.run` classification wiring, `pre_admit_a5`, and real fixture exercise are still helper/inspection tested (M4) |
| Prior `sidecar_idle` always true | **ADDRESSED with residual nit** — factory now writes `sidecar_state["forecast_active"]` true/false (`:2192,2210`); however admissions bracket campaigns outside forecast windows, so `sidecar_idle` still evaluates `True` at every admission (M3) |
| Prior effective attestation digest mismatch | **FIXED** — `production_root_check` returns `attestation_digest(added)` for the effective digest when a renewal is added, aligned with `effective_observed_utc` (`:1013-1016`); independent probe confirms alignment |
| Prior `child_pid`, skip equality, 144-campaign test | **FIXED** (round 2; unchanged) |
| Live Linux cgroup / nvidia-smi / real sidecar on macOS | Desk-synthetic, as previously noted; TASL-2 rehearsal remains |

## Remaining findings (none blocking)

### M1 — MINOR (F1/M5 evidence lane): production focused `watchdog` path points at the production test file, not the real watchdog test

- `PRODUCTION_FOCUSED_TESTS["watchdog"]` is now `("r1/tests/test_d3c_production.py",)`
  (`d3c_production.py:76`), so the `:1396-1399` existence check passes. That file's watchdog test
  (`test_d3c_production.py:926-955,1232-1260`) uses a mock opener and synthetic watchdog config;
  it does not execute `tools/d3c_proposer_release_watchdog.py`, SIGKILL loss, or stalled-client
  release. The real tool/test remain on `compute-20261215-10-watchdog-fix` (`8f137627e`).
- No driver blocking effect (the live runtime binds the real watchdog path/SHA and rejects
  mismatches), and the wire protocol is verified against the real tool by this review's loopback
  probe. Before launch, either merge the watchdog branch or explicitly bind its focused test path
  and reconcile `PRODUCTION_FOCUSED_TESTS["watchdog"]` with the evidence producer.

### M2 — MINOR (round-2 F8): production matched-suite receipt `required_skips` schema/tooling handoff still open

- `_validate_production_matched_suite` requires `receipt.get("required_skips") == 0`
  (`d3c_production.py:1359-1360`), while the existing smoke receipt fixture/validator has no such
  key (`required_skips` appears in this branch only in `test_d3c_production.py:366`). The
  production receipt generator/launch-binding tooling must emit it; no note/doc change in this
  commit.

### M3 — MINOR: `sidecar_idle` state update does not change production admission observations

- The factory now updates `sidecar_state["forecast_active"]` around `timed_a5_forecast`
  (`:2192,2210`), and admissions read `sidecar_idle=not sidecar_state.get("forecast_active")`
  (`:2763,2790`). Admissions occur before/after campaigns, never while a forecast is running, so
  the observation is still always `True`. Semantically cleaner state, but the admission check
  remains effectively vacuous (pre-existing smoke parity limitation).

### M4 — MINOR (round-2 F10 residual): live wiring coverage still partial

- The full synthetic 144-campaign test now exercises `production_root_check` renewal through
  `run_production` (root checks 36, one renewal in `proposer_renewal_chain`, `proposer_renewals.jsonl`
  written; test `:1312-1349`), closing the renewal part of F10. It still injects
  `campaign_factory` and `admission_factory`, so `TimedRunner.run`'s call to
  `apply_production_resource_classification`, `pre_admit_a5`, and
  `exercise_production_real_fixture` in the live branch remain tested only through helpers /
  inspection.

### M5 — LOW/COSMETIC: `ProductionStop` is now an alias of `SmokeStop`

- `ProductionStop = PUBLIC_ERROR` where `PUBLIC_ERROR = S.SmokeStop` (`d3c_production.py:163-166`).
  All refusals remain fail-closed, but exception `type(exc).__name__` and the `STOP.json` `error`
  prefix (`:2929`) now report `SmokeStop: ...`, the prior-pin `try/except` wrappers are redundant,
  and `except ProductionStop` also catches smoke errors. No test or downstream consumer depends on
  a distinct class name (repo-wide grep shows only the production module/tests reference it).
- Small companion nit: `ReleaseGuard.heartbeat` computes `record.get("heartbeat") if
  isinstance(record, dict) else None` then calls `record.get("status")` unguarded (`:1819-1821`);
  a non-dict JSON response raises `AttributeError` rather than `ProductionStop` (still fails closed
  inside `run_production`, and `release` guards the type correctly). Cosmetic robustness fix.

## Blocking summary

None. All round-2 blocking findings F1–F3 are fixed and independently verified; the focused lane
passes 23/23 with 0 skips, and the real-watchdog loopback probe confirms the protocol. Remaining
items M1–M5 are minor/low and non-blocking for this code review.

`ACCEPTED WITH MINORS`
