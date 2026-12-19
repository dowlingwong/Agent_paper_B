# §4F campaign-executor pin and quoted rules (compute/20261219-75 addendum 33, item 1)

**Task:** `compute/20261219-75` addendum 33, item 1. **Code examined:** `compute-20261219-75-b4f-launch-binding` @ `2e2e192594552940fe8c163a8c39ad9066d5da04`. **Change made:** none. **Finding: GAP — no campaign executor exists yet that runs the K, P, L and X §4F search campaigns or produces the `paperb_b4f_audits/v1` audits schema consumed by `b4f_analysis`.**

## 1. What the §4F runner and wrapper require

- `r1/c3/b4f_runner.py:404-412`: `B4FUnitRunner.execute(*, arm_executor=None, audit_executor=None)` requires an injected callable; `arm_fn = arm_executor or self.arm_executor`; if missing it raises `B4FRunnerError("an arm_executor is required (no campaign launch from this draft)")`.
- `r1/c3/b4f_runner.py:432-444`: the four-arm loop calls `arm_fn(campaign_id=..., arm=arm, index=index, attempt_id=..., consumers=..., limits=..., refit_guard=...)` in roster `arm_order`; it does not implement any search campaign itself.
- `r1/c3/b4f_runner.py:445-468`: the audit phase is likewise an injected `audit_fn(unit_id=..., attempt_id=..., attempt_root=..., consumers=..., audit_fit=..., limits=...)`; no producer is bound.
- `tools/b4f_job_wrapper.py:100-111`: `load_callable(spec, what)` resolves only a launch-config `module:callable` string.
- `tools/b4f_job_wrapper.py:199-202`: `self.arm_executor = arm_executor or load_callable(self.config.get("arm_executor"), what="arm_executor")` and `self.audit_executor = ... self.config.get("audit_executor")`. The launch template (`reports/20261219-4f-extract-job-pins.json` / `execution_plan.json`) does **not** set `arm_executor` or `audit_executor`; `load_callable(None)` returns `None`.

## 2. What consumes the records (the schema has no producer)

- `r1/c3/b4f_analysis.py:37`: `AUDITS_SCHEMA = "paperb_b4f_audits/v1"`.
- `r1/c3/b4f_analysis.py:245-272`: `validate_audits` requires a top-level `starts` list with one record per roster start and exactly the four arms `K, P, L, X`.
- `r1/c3/b4f_analysis.py:277-295`: for each arm it reads `status` and `audit_raw_gains`; it accepts an endpoint only when `status == "COMPLETE"`, `audit_raw_gains` is a list of exactly 10 finite values; it counts `arm_doc.get("cap_stop") is True` only when supplied; invalid/missing endpoints become `MISSING_ENDPOINT` records.
- `r1/c3/b4f_analysis.py:369-379`: `primary_missing` yields `MISSING_PRIMARY`; a non-finite audit gain invalidates the endpoint (test `r1/tests/test_b4f.py:199-216`, which matches the binding).
- No module in the launch-binding code sets `status`, `audit_raw_gains` or `cap_stop`. The only producer of those fields would be the missing audit executor.

## 3. Quoted rules for divergent/failed runs, endpoint and retry

- `r1/c3/b4f_runner.py:441-444`: the runner calls `arm_fn`; it never inspects a search ledger, a perturbed run, an incumbent, a `final_outcome`, a per-run cap or a retry decision.
- `r1/c3/b4f_guards.py:1499+` (`class B4FCampaignLimits`): enforces only call/run/forecast caps (`manager_calls`, `runs`, `forecasts`); there is no search-run outcome/incumbent/retry state machine in the active launch binding.
- `r1/c3/d3c_audit_isolation.py:61-84` (shared history schema, reached via `r1/c3/b4f_consumers.py:236-246`): permits `final_outcome` kinds `ok`, `divergent` and `infrastructure_failure` only as a pre-action search-history field; it does not implement cap accounting, incumbent adoption, or no-retry behavior.
- **Missing (a):** no code sets a divergent/failed search run to `final_outcome` `divergent` or `infrastructure_failure`, counts it against caps, refuses its adoption as incumbent, or forbids retry.
- **Missing (b):** no code selects the terminal endpoint as the audited final incumbent or substitutes the start configuration with gain 0 when no valid incumbent exists; `b4f_analysis` only consumes supplied `audit_raw_gains` (`r1/c3/b4f_analysis.py:5-10,225-310`).
- **Matching (c):** a non-finite audit gain makes the endpoint invalid and yields `MISSING_ENDPOINT`/`MISSING_PRIMARY` (`r1/c3/b4f_analysis.py:278-295,174-180,369-379`; test `r1/tests/test_b4f.py:199-216`).
- **Matching:** `status` and `audit_raw_gains` are consumed exactly as quoted in §2; `cap_stop` is counted only if present (`r1/c3/b4f_analysis.py:293-294`).

## 4. Why the r4 qualification replay is not the executor

`reports/20261219-75-addendum-23-rehearsal/r4_job_files/replay75.py` (sha256 `d0aa7e6ce067ccce1fba8c0cfef7200cdd1f1d7d3dcc73e23e39f7478f5961f79`, job `760398.0`) is a synthetic service/timing qualification:
- `replay75.py:446-490` (`ledger_replay`) builds fixture ledger decisions from the cleared fixture's `delta_hat` and model responses; it is not a campaign search over a task.
- `replay75.py:643-655` compares those fixture decisions/ledger hashes across isolated and co-resident service modes; no `arm_executor`/`b4f_runner` import or invocation exists, no `paperb_b4f_audits/v1` record is produced, and no model training/audit campaign is run.
- The replay therefore supplies **no** campaign executor and does not justify assuming one exists.

## 5. Existing §4A machinery (not the §4F executor)

`r1/c3/a4_campaign_runner.py` @ `2e2e192594552940fe8c163a8c39ad9066d5da04` sha256 `df455b9937de35a901ab692b54e829a566d70971842c1328931495fcd1ae3ab2` runs `§4A` campaigns (`run_campaign_from_manifest`, line 1709; `LIVE_ARMS = ("F", "X", "L")`, line 58) on the released D.3 `run_chunk` path; it is not pinned into §4F, does not run arms `K/P/L/X` with the §4F policy routing, and does not emit `paperb_b4f_audits/v1`. Its `final_outcome`/terminal/retry rules (`a4_campaign_runner.py:1813-1918`) are §4A-specific and cannot be quoted as the §4F binding.

## 6. Required next owner action

A §4F campaign executor (and audit executor) must be implemented and pinned by commit, path and SHA-256, including the quoted rules in §3, before §4F Science stage ACCEPT + PLAN and any launch. This extract changes no binding, pin, launch or count.
