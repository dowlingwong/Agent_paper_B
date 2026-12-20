# §4F · prediction and analysis commitment · revision 5 · 19 Dec 2026

Rebound 20 Dec 2026 for stage record 8h r3: §3 names the successor commit only. Every other byte equals candidate SHA-256 `7bf240928ed639bfc17769a4433d611f32c2dd78e82297f7990a7f3b22136f4a` (`coord/compute` reports/20261219-75-66/PREDICTION_AND_ANALYSIS.md).

This file is the prediction and analysis artefact for §4F. Bind its SHA-256 in PLAN and stage record 8h r3 **before any scientific exposure**. Every quoted line is copied verbatim from the controlling Science ruling `20261219-b-4f-design-v2`, ACCEPT, request digest `b47c030fd53df56796a633d2fd273897af8170d3cddafcbc0285bb22471c7956`, filed at `reports/20261219-sci-packets/B4F_DESIGN_V2_SCIENCE_RULING.md`.

**Proposer condition for every claim.** Under the prospective option (b) ruling BC_WIDE_CASE_ESTIMAND_R1, all four arms have at most 1,024 generated tokens per proposal. Each length stop consumes one invalid call. Discard the whole edit, dispatch no worker and grant no free retry. Preserve matched settings and the 20/80/80 limits. Apply this condition throughout search, including controller search replay. The 128-token conformance probes and separately specified non-proposal contexts retain their own bounds.

Estimate the equal-task mean paired K−P difference in terminal audited gain on new matched starts of the seven familiar T0 tasks under this proposer condition. Average oriented gains over ten common audit seeds and divide once by positive frozen task sigma. Keep eligibility, weighting and uncertainty rules unchanged. This design estimates neither the unrestricted effect nor the effect of changing the limit.

Within each blinded arm report total prompt and generated tokens and attempted proposal calls. Divide length stops and all invalid proposals (including length stops once) separately by all attempted calls. Report undefined rates for zero calls. Missing usage or incomplete evidence blocks certification. Freeze balanced sample size and expected precision from timing and prespecified assumptions before formal outcome exposure.

## 1 · Directional prediction

> 2. Predict Kev-Decision exceeds Kev-Pred. Retain the locked utility-selected 1e−4 and RPS-selected 3e−5 refits, fitted LADDER and History-only. Match proposer settings, legality, 20-run and 80-call caps and ten common audit seeds per start. Preserve arm-specific information and verification rules.

**Prediction.** Kev-Decision (K: utility-selected refit, at 0.1 and lr 1e−4) has a higher equal-task mean audited terminal gain than Kev-Pred (P: mean-RPS-selected refit, lr 3e−5) on new starts of the seven familiar T0 tasks. The predicted sign of K − P is **positive**.

## 2 · Estimation and interpretation

> 3. Retain descriptive estimation at every feasible N under this N-only revision. The sole primary contrast is the equal-task mean paired Kev-Decision minus Kev-Pred audited terminal gain. Average oriented final-minus-start differences over seeds, divide once by frozen task σ_node and use a two-sided 95% stratified paired t interval with Satterthwaite degrees of freedom. Report its position relative to zero and separately to +0.20, the smallest useful gain. All reference contrasts remain descriptive. No equivalence claim.

The prediction is directional, but the **estimation is descriptive**. It is not designated confirmatory, so there is no superiority test and no equivalence claim.

**Two independent classifications.** The K − P interval is classified **separately** against 0 and against +0.20. Each classification uses the quantised interval endpoints [low, high] that `b4f_analysis._position` reports, with these strict inequalities:

| Threshold | Above | Below | Includes (boundary cases go here) |
|---|---|---|---|
| 0 | low > 0 | high < 0 | low ≤ 0 ≤ high, including low = 0 or high = 0 |
| +0.20 | low > 0.20 | high < 0.20 | low ≤ 0.20 ≤ high, including low = 0.20 or high = 0.20 |

**Combined reading.** Every possible pair of classifications has a fixed reading:

| vs 0 | vs +0.20 | Reading |
|---|---|---|
| above | above | Consistent with the predicted sign, and at or beyond the smallest useful gain. |
| above | includes | Consistent with the predicted sign; whether the gain reaches the useful threshold is undetermined. |
| above | below | Consistent with the predicted sign, but **below the useful threshold**: a positive gain smaller than +0.20. |
| includes | below | Sign not resolved; a useful gain of +0.20 or more is **excluded**. |
| includes | includes | Neither the sign nor usefulness is resolved. |
| below | below | **Contradicts** the predicted sign. |

The pairs "below 0 with above or includes +0.20" and "includes 0 with above +0.20" cannot occur, because 0 < 0.20.

**Divergent search runs and invalid endpoints: scoring consequences.** Bound verbatim from the deployed code at launch-binding commit `58b8a6fd757d9865387803da89e78023b11cbe28`, which Local -80 addendum 16 (`coord/local` 0c0fdce16) gives ACCEPT. The source is Compute -75 addendum 50, `coord/compute` 59f03ccfe, file `reports/20261219-75-addendum-50/search_divergence_quote.md`. The quote below is that file unchanged, except that its headings are demoted to level 4. It **replaces** the revision 3 quote taken at 2abadb886, which is superseded because the endpoint-validity repairs of addendum 48 and addendum 50 changed the code:
- a missing or non-finite executed metric is never KEPT;
- zero keeps equal the start;
- only COMPLETE, or a cap stop on `worker_runs` or `llm_call_cap`, is a valid endpoint, and everything else is `MISSING_ENDPOINT`;
- endpoints are authenticated against the external runner seals.

The rule is what the code does, and nothing is added.

<!-- BEGIN VERBATIM QUOTE (Compute -75 add. 50) -->

#### Search divergence and invalid endpoints · 58b8a6fd757d9865387803da89e78023b11cbe28

r1/c3/b4f_executor.py:111–140 · SHA-256 41d68e8bd864257a1b5939c39cdc87e6537b3fda90598336c53c219aaa15607b

```python
def _checked_worker_result(result, metric):
    from dataclasses import replace
    values = result.parsed_metrics
    if not result.success or (isinstance(values, Mapping) and _finite_metric(values.get(metric))):
        return result
    return replace(result, success=False, parsed_metrics={},
                   failure_message="missing or non-finite executed primary metric",
                   extra={**(result.extra or {}), "failure_category": "metric_missing"})


class _B4FLimitedWorker:
    """Charge every worker run (including verification) to the 20-run cap."""

    def __init__(self, inner: Any, limits: Any, metric: str):
        self._metric = metric
        self._inner = inner
        self._limits = limits
        self.mode = getattr(inner, "mode", "unknown_worker")
        if hasattr(inner, "run_trial_at_seed"):
            def run_trial_at_seed(*args: Any, **kwargs: Any) -> Any:
                self._limits.worker_run()
                return _checked_worker_result(self._inner.run_trial_at_seed(*args, **kwargs), self._metric)
            self.run_trial_at_seed = run_trial_at_seed

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)

    def run_trial(self, *args: Any, **kwargs: Any) -> Any:
        self._limits.worker_run()
        return _checked_worker_result(self._inner.run_trial(*args, **kwargs), self._metric)
```

r1/c3/b4f_executor.py:220–223 · SHA-256 41d68e8bd864257a1b5939c39cdc87e6537b3fda90598336c53c219aaa15607b

```python
def _finite_metric(value: Any) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(float(value)))

```

r1/c3/b4f_executor.py:506–561 · SHA-256 41d68e8bd864257a1b5939c39cdc87e6537b3fda90598336c53c219aaa15607b

```python
def _arm_terminal_entries(ledger_path: Path, *, campaign_id: str, attempt_id: str,
                          metric_name: str | None = None) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    if not ledger_path.is_file():
        return entries
    for index, line in enumerate(ledger_path.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise B4FExecutorError(f"campaign ledger line {index} is not JSON: {exc}") from exc
        metric = None
        metrics = row.get("parsed_metrics")
        if isinstance(metrics, Mapping):
            if metric_name is not None:
                metric = metrics.get(metric_name)
            else:
                for candidate in _KNOWN_PRIMARY_METRICS:
                    if candidate in metrics:
                        metric = metrics.get(candidate)
                        break
        decision = str(row.get("decision") or "")
        if decision.lower() in ("keep", "kept") and not _finite_metric(metric):
            raise B4FExecutorError("KEPT without finite executed primary metric")
        outcome = None
        if decision == "failed_invalid":
            outcome = {"kind": "divergent"}
        elif metric is not None and not _finite_metric(metric):
            outcome = {"kind": "divergent"}
        elif metric is not None:
            outcome = {"kind": "ok", "value": float(metric)}
        entry = {
            "campaign_id": campaign_id,
            "attempt_id": attempt_id,
            "trial_index": int(row.get("budget_index", index)),
            "decision": decision,
        }
        if outcome is not None:
            entry["final_outcome"] = outcome
        entries.append(entry)
    return entries


def _validate_final(snapshot, entries):
    kept = [row for row in entries if row["decision"].lower() in ("keep", "kept")]
    for row in kept:
        outcome = row.get("final_outcome", {})
        if outcome.get("kind") != "ok" or not _finite_metric(outcome.get("value")):
            raise B4FExecutorError("invalid KEPT snapshot metric")
    start = snapshot.get("start_config")
    if not kept and (not start or snapshot.get("incumbent_config") != start
                     or snapshot.get("last_kept_trial_index") is not None):
        raise B4FExecutorError("zero-keep snapshot differs from shared start")


```

r1/c3/b4f_executor.py:787–899 · SHA-256 41d68e8bd864257a1b5939c39cdc87e6537b3fda90598336c53c219aaa15607b

```python
    status, retry_allowed, stop_class, error, private_error = "COMPLETE", False, None, None, None
    summary = None
    try:
        summary = run_chunk(spec, chunk_dir, factory, manifest=chunk_manifest, observed=observed)
    except R4.WorkerLimitHit as exc:
        status, retry_allowed, stop_class, error = "STOP", False, "limit_hit", "WorkerLimitHit"
        private_error = f"{type(exc).__name__}: {exc}"
    except R4.BudgetStop as exc:
        status, retry_allowed, stop_class, error = "BUDGET_STOP", False, "budget_stop", "BudgetStop"
        private_error = f"BudgetStop: {exc.operation}"
    except R4.ScienceStop as exc:
        status, retry_allowed, stop_class, error = "STOP", False, exc.stop_class, type(exc).__name__
        private_error = f"{type(exc).__name__}: {exc.message}"
    except SidecarLost as exc:
        status, retry_allowed, stop_class, error = "INFRASTRUCTURE_STOP", True, "service_lost", "SidecarLost"
        private_error = f"SidecarLost: {exc}"
    except SidecarPinMismatch as exc:
        status, retry_allowed, stop_class, error = "STOP", False, "digest_or_pin_drift", "SidecarPinMismatch"
        private_error = f"SidecarPinMismatch: {exc}"
    except Exception as exc:  # noqa: BLE001 - preserve every failure as a terminal STOP
        transport = R4.classify_proposer_transport_loss(exc)
        private_text = f"{type(exc).__name__}: {exc}"
        if transport is not None:
            status, retry_allowed, stop_class = "INFRASTRUCTURE_STOP", True, "service_lost"
            error = f"ProposerTransportLoss({transport})"
        else:
            stop_class = R4.classify_stop_class(private_text, exc)
            status, retry_allowed, error = "STOP", False, type(exc).__name__
        private_error = private_text

    cdir = chunk_dir / "campaigns" / roster_row["campaign_id"]
    final_path = cdir / "snapshots" / "final.json"
    if status == "COMPLETE" and (not isinstance(summary, Mapping)
                                 or int(summary.get("campaigns", 0) or 0) != 1
                                 or not final_path.is_file()):
        status, retry_allowed, error = "STOP", False, "released chunk summary/final snapshot missing"
    fallback_rule = _evaluate_fallback_rule(cdir / "events.jsonl", campaign_id)
    if fallback_rule.get("action") == "STOP" and status == "COMPLETE":
        status, retry_allowed, stop_class, error = "STOP", False, "fallback_stop", "B4FFallbackRule"
    early_final_error = None
    if status != "COMPLETE":
        early_final_error = R4._write_early_final(runtime_state, cdir, final_path)
    ledger_path = cdir / "ledger.jsonl"
    history_entries = _arm_terminal_entries(
        ledger_path, campaign_id=campaign_id, attempt_id=attempt_id,
        metric_name=metric_name)
    validated_entries = consumers.history_validate(campaign_id, history_entries)
    history_path = consumers.history_write(campaign_id, search_root / "history.jsonl")
    with history_path.open("w", encoding="utf-8") as handle:
        for entry in validated_entries:
            handle.write(json.dumps(entry, sort_keys=True, allow_nan=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    divergent = sum(1 for e in validated_entries
                    if (e.get("final_outcome") or {}).get("kind") == "divergent")
    if private_error is not None:
        err_path = consumers.search_write(campaign_id, search_root / "private-error.txt")
        err_path.write_text(private_error + "\n", encoding="utf-8")
    final = json.loads(final_path.read_text()) if final_path.is_file() else {}
    if status == "COMPLETE" or final.get("ended_on") in CAP_STOP_ENDED_ON:
        _validate_final(final, validated_entries)
    terminal = {
        "ended_on": final.get("ended_on"),
        "ledger_sha256": _sha256_file(ledger_path) if ledger_path.is_file() else None,
        "schema": TERMINAL_SCHEMA,
        "status": status,
        "retry_allowed": bool(retry_allowed),
        "retry_attempted": False,
        "stop_class": stop_class,
        "error": error,
        "private_error_path": str(search_root / "private-error.txt") if private_error else None,
        "campaign_id": campaign_id,
        "unit_id": consumers.admission_unit_id,
        "attempt_id": attempt_id,
        "arm": arm,
        "arm_index": int(index),
        "task": task,
        "start_seed": start_seed,
        "audit_seeds": list(roster_row["audit_seeds"]),
        "roster_arm_order": list(roster_row["arm_order"]),
        "campaign_dir": str(cdir),
        "chunk_dir": str(chunk_dir),
        "search_root": str(search_root),
        "final_snapshot": str(final_path),
        "final_snapshot_sha256": _sha256_file(final_path) if final_path.is_file() else None,
        "early_final_error": early_final_error,
        "metric_name": metric_name,
        "routing": dict(routes[arm]),
        "limits": limits.snapshot() if limits is not None and hasattr(limits, "snapshot") else None,
        "divergent_runs": divergent,
        "history_entries": len(validated_entries),
        "history_sha256": _sha256_file(history_path),
        "cap_stop": bool(
            final_path.is_file() and json.loads(final_path.read_text()).get("ended_on")
            in CAP_STOP_ENDED_ON),
        "sidecar_calls_attempted": int(fallback_rule["sidecar_calls_attempted"]),
        "fallback_calls": int(fallback_rule["fallback_calls"]),
        "non_context_overflow_errors": int(fallback_rule["non_context_overflow_errors"]),
        "proposer_errors": int(fallback_rule["proposer_errors"]),
        "fallback_rule": fallback_rule,
        "endpoint_status": str(fallback_rule["endpoint_status"]),
        "search_semantics": "released D3 run_chunk/run_real_campaign unchanged; "
                            "terminal status/retry mapping per a4_campaign_runner.py:1813-1918",
        "completed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "binding": {
            "executor_commit_sha256": _sha256_file(Path(__file__)),
            "routing_table_sha256": _sha256_json(routing_full),
            "d3_manifest_nodes": list(d3_manifest.nodes),
            "proposer_sha256": _sha256_json(dict(d3_manifest.raw.get("proposer") or {})),
        },
    }
    terminal_path = _write_arm_record(consumers, campaign_id, search_root / "terminal.json", terminal)
    return {**terminal, "terminal_path": str(terminal_path)}
```

r1/c3/b4f_executor.py:1131–1299 · SHA-256 41d68e8bd864257a1b5939c39cdc87e6537b3fda90598336c53c219aaa15607b

```python
    arm_docs: dict[str, dict[str, Any]] = {}
    start_config: dict[str, str] | None = None
    start_runs: dict[int, Any] = {}
    start_error: str | None = None
    for arm in R.ARMS:
        arm_docs[arm] = {"status": "MISSING", "missing_reason": "search_not_run"}
    # Locate search outputs first so all four arms share one start configuration.
    # Every search-tree read passes through the consumer read guard.
    snapshots: dict[str, tuple[Path, dict[str, Any], dict[str, Any]]] = {}
    from r1.c3 import b4f_analysis as analysis
    search_roots: dict[str, Path] = {}
    for arm in R.ARMS:
        root_path = _guard_search_read(
            consumers, arm, attempt_root / "search" / arm / attempt_id)
        search_root = root_path if root_path.is_dir() else None
        if search_root is None:
            continue
        search_roots[arm] = search_root
        term_path = _guard_search_read(consumers, arm, search_root / "terminal.json")
        term = _read_audit_doc(term_path) if term_path.is_file() else {}
        final_path = _guard_search_read(
            consumers, arm,
            search_root / "chunk" / "campaigns" / campaign_id / "snapshots" / "final.json")
        seal = getattr(consumers, "terminal_seals", {}).get(arm)
        if (not seal or seal != analysis.terminal_digest(term)
                or not final_path.is_file()
                or not analysis.eligible_terminal(term, unit_id, arm, attempt_id,
                                                  _sha256_file(final_path))):
            arm_docs[arm] = {"status": "MISSING_ENDPOINT", "missing_reason": "invalid search terminal",
                             "search_status": term.get("status")}
            continue
        fallback_rule = term.get("fallback_rule") if isinstance(term, dict) else None
        if (term.get("endpoint_status") == "MISSING"
                or (isinstance(fallback_rule, Mapping)
                    and fallback_rule.get("endpoint_status") == "MISSING")):
            arm_docs[arm] = {
                "status": "MISSING",
                "missing_reason": "fallback_rule_stop",
                "cap_stop": bool(term.get("cap_stop")),
                "fallback_rule": dict(fallback_rule) if isinstance(fallback_rule, Mapping) else None,
                "search_status": term.get("status"),
            }
            continue
        if not final_path.is_file():
            arm_docs[arm] = {
                "status": str(term.get("status") or "MISSING"),
                "missing_reason": str(term.get("error") or "no_final_snapshot"),
                "cap_stop": bool(term.get("cap_stop")),
                "endpoint_status": term.get("endpoint_status"),
            }
            continue
        try:
            snap = G6.load_snapshot(final_path, stage=B4F_STAGE, arm=arm, node=task,
                                    repetition=0, instance_id=campaign_id)
        except G6.AuditStop as exc:
            arm_docs[arm] = {"status": "FAILED", "missing_reason": str(exc),
                             "cap_stop": bool(term.get("cap_stop"))}
            continue
        ledger = _guard_search_read(consumers, arm, final_path.parent.parent / "ledger.jsonl")
        if not ledger.is_file() or _sha256_file(ledger) != term.get("ledger_sha256"):
            raise B4FExecutorError("sealed search ledger changed")
        entries = _arm_terminal_entries(ledger, campaign_id=term["campaign_id"],
                                        attempt_id=attempt_id, metric_name=term["metric_name"])
        _validate_final(snap, entries)
        if (snap.get("ended_on") != term["ended_on"] or len(entries) != term["history_entries"]
                or _sha256_file(final_path) != term["final_snapshot_sha256"]):
            raise B4FExecutorError("search snapshot binding changed")
        snapshots[arm] = (final_path, snap, term)
        if start_config is None:
            start_config = dict(snap["start_config"])
        elif dict(snap["start_config"]) != start_config:
            arm_docs[arm] = {"status": "FAILED",
                             "missing_reason": "start_configuration_differs_across_arms"}
            snapshots.pop(arm, None)
    traces = {
        arm: _trace_steps(consumers, arm, search_roots[arm], campaign_id)
        if arm in search_roots else []
        for arm in ("K", "P")
    }
    if start_config is not None:
        try:
            for seed in seeds:
                start_runs[seed] = run_fit(task, start_config, seed)
        except BaseException as exc:  # noqa: BLE001 - preserve audit failure
            start_error = f"{type(exc).__name__}: {exc}"
    else:
        start_error = "no_sealed_search_snapshot_for_any_arm"
    for arm in R.ARMS:
        if arm in arm_docs and arm_docs[arm]["status"] != "MISSING":
            continue
        if arm not in snapshots:
            continue
        final_path, snap, term = snapshots[arm]
        cap_stop = bool(term.get("cap_stop"))
        if start_error is not None:
            arm_docs[arm] = {"status": "FAILED", "missing_reason": start_error,
                             "cap_stop": cap_stop}
            continue
        config = dict(snap["incumbent_config"])
        try:
            final_runs = {}
            for seed in seeds:
                final_runs[seed] = run_fit(task, config, seed)
            gains: list[float] = []
            for seed in seeds:
                delta = float(final_runs[seed].metric) - float(start_runs[seed].metric)
                if not math.isfinite(delta):
                    raise G6.AuditStop("non-finite audit gain")
                gains.append(delta)
            if len(gains) != R.AUDIT_K:
                raise G6.AuditStop("audit gain count differs from 10")
            arm_docs[arm] = {
                "status": "COMPLETE",
                "search_terminal": term,
                "search_terminal_sha256": consumers.terminal_seals[arm],
                "audit_raw_gains": gains,
                "cap_stop": cap_stop,
                "final_snapshot": str(final_path),
                "final_snapshot_sha256": _sha256_file(final_path),
                "final_config_sha256": snap.get("config_sha256"),
                "divergent_runs": int(term.get("divergent_runs", 0)),
                "search_status": term.get("status"),
            }
        except BaseException as exc:  # noqa: BLE001 - missing endpoint preserved
            arm_docs[arm] = {
                "status": "FAILED",
                "missing_reason": f"{type(exc).__name__}: {exc}",
                "failure": type(exc).__name__,
                "cap_stop": cap_stop,
                "final_snapshot": str(final_path),
                "divergent_runs": int(term.get("divergent_runs", 0)),
                "search_status": term.get("status"),
            }
    record = {
        "schema": AUDITS_SCHEMA,
        "starts": [{
            "attempt_id": attempt_id,
            "campaign_id": campaign_id,
            "task": task,
            "start_seed": start_seed,
            "audit_seeds": seeds,
            "arms": arm_docs,
            "traces": traces,
        }],
        "executor": {
            "attempt_id": attempt_id,
            "fits_started": len(fit_seconds),
            "fit_cpu_seconds": length_summary(fit_seconds),
            "fits_precharged_via_audit_fit": True,
            "audit_code_path": "r1.c3.d3.audit load_snapshot/audit_config/Cache",
            "schema": "paperb_b4f_audit_executor/v1",
        },
        "failures": [
            {"arm": arm, "reason": arm_docs[arm].get("missing_reason")}
            for arm in R.ARMS if arm_docs[arm].get("status") != "COMPLETE"
        ],
    }
    out_path = consumers.audit_write(
        consumers.campaign_id("K"), attempt_root / "audits" / f"audits-{attempt_id}.json")
    _atomic_json(out_path, record)
    return {
        "fits": len(fit_seconds),
        "fit_cpu_seconds": fit_seconds,
        "audit_records_path": str(out_path),
        "audit_records_sha256": _sha256_file(out_path),
        "audit_start_sha256": analysis.terminal_digest(record["starts"][0]),
        "arm_statuses": {arm: arm_docs[arm]["status"] for arm in R.ARMS},
        "failures": record["failures"],
    }
```

r1/c3/b4f_runner.py:1038–1081 · SHA-256 c6cfbd6ceefb91fcdad0de4dc5fd42a27ab8b2823b323ece5fe2390b287a4e56

```python
        complete_arms: list[str] = []
        invalid_arms = []
        if self.consumers is not None:
            self.consumers.terminal_seals = {}
        audit_unit_open = False
        audit_result = None
        audit_settled = False
        try:
            for index, arm in enumerate(self.arm_order):
                if self._stop_event.is_set() or self.budget.state["stopped"]:
                    break
                hb = self.heartbeat_once()
                if hb.get("action") == "budget_stop":
                    break
                campaign_id = f"b4f:{arm}:{self.unit_id}"
                limits = (self.consumers.campaign_limits(arm)
                          if self.consumers is not None else None)
                result = arm_fn(campaign_id=campaign_id, arm=arm, index=index,
                       attempt_id=self.attempt_id, consumers=self.consumers,
                       limits=limits, refit_guard=self.refit_guard,
                       executor_config=self.executor_config)
                if not isinstance(result, Mapping) and getattr(arm_fn, "__module__", "") == "r1.c3.b4f_executor":
                    raise B4FRunnerError("production arm returned no terminal")
                if isinstance(result, Mapping):
                    from r1.c3 import b4f_analysis as analysis
                    term = dict(result)
                    term.pop("terminal_path", None)
                    if not analysis.eligible_terminal(term, self.unit_id, arm, self.attempt_id,
                                                      term.get("final_snapshot_sha256")):
                        invalid_arms.append(campaign_id)
                        continue
                    self.consumers.terminal_seals[arm] = analysis.terminal_digest(term)
                complete_arms.append(campaign_id)
            if not self._stop_event.is_set() and not self.budget.state["stopped"] and audit_fn is not None:
                hb = self.heartbeat_once()
                if hb.get("action") != "budget_stop":
                    self.admit_audit_unit()
                    audit_unit_open = True
                    audit_limits = (self.consumers.campaign_limits("K")
                                    if self.consumers is not None else None)
                    audit_result = audit_fn(
                        unit_id=self.unit_id, attempt_id=self.attempt_id,
                        attempt_root=self.attempt_root, consumers=self.consumers,
                        audit_fit=self.charge_audit_fit, limits=audit_limits,
```

r1/c3/b4f_runner.py:1106–1136 · SHA-256 c6cfbd6ceefb91fcdad0de4dc5fd42a27ab8b2823b323ece5fe2390b287a4e56

```python
                except Exception:
                    pass
        stopped = bool(self._stop_event.is_set() or self.budget.state["stopped"])
        status = "stopped" if stopped else ("interrupted" if error is not None else "complete")
        if invalid_arms and status == "complete":
            status = "interrupted"
        sample = self._telemetry()
        started = (self.budget.state.get("active") or {}).get("started_at")
        observed = sample.get("observed_card_seconds")
        if observed is None and started is not None:
            observed = max(0.0, float(sample["now"]) - float(started))
        record = self.settle(status=status, actual_card_seconds=observed,
                             evidence={"attempt_id": self.attempt_id,
                                       "audit_start_sha256": (audit_result.get("audit_start_sha256")
                                                              if isinstance(audit_result, Mapping) else None),
                                       "completed_arms": complete_arms, "invalid_arms": invalid_arms,
                                       "terminal_seals": getattr(self.consumers, "terminal_seals", {}),
                                       "error": error,
                                       "stop_reason": self._stop_reason,
                                       "weight_gate": self.weight_gate_result,
                                       "telemetry": sample})
        record["error"] = error
        record["completed_arms"] = complete_arms
        if record.get("settled") is None and "charged_card_seconds" not in record:
            self.terminal = record
            raise B4FRunnerError(
                "lease release unconfirmed; unit remains unsettled and active")
        if "charged_card_seconds" in record and self.attempt_root.exists():
            _atomic_json(self.attempt_root / "terminal.json", record)
        self.terminal = record
        if error is not None:
```

r1/c3/b4f_analysis.py:226–380 · SHA-256 526d2aecb933423c4068091446afcbc495f82b54b43de4c92e4e6fb48ea3e4fc

```python
def terminal_digest(term: Mapping[str, Any]) -> str:
    payload = json.dumps(term, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def eligible_terminal(term, unit_id, arm, attempt, snapshot_hash):
    if not isinstance(term, dict) or not isinstance(attempt, str) or not attempt:
        return False
    if not isinstance(snapshot_hash, str) or len(snapshot_hash) != 64 or any(
            c not in "0123456789abcdef" for c in snapshot_hash):
        return False
    # b4f_executor -> d3.adapter._ended_on -> accounting.table_ended_on.
    # No FIXR3/EGATE unfundable exit exists for these four policies.
    if term.get("ended_on") not in ("worker_runs", "llm_call_cap"):
        return False
    return (term.get("schema") == "paperb_b4f_arm_terminal/v1"
            and term.get("unit_id") == unit_id and term.get("arm") == arm
            and term.get("campaign_id") == f"b4f:{arm}:{unit_id}"
            and term.get("attempt_id") == attempt
            and term.get("final_snapshot_sha256") == snapshot_hash
            and term.get("endpoint_status") != "MISSING"
            and term.get("cap_stop") is True
            and (term.get("status") == "COMPLETE" or (
                term.get("status") == "STOP"
                and term.get("stop_class") == term.get("ended_on")))
            and not term.get("early_final_error"))


def _sealed_start(start, unit_id, attempt, settlement):
    """The caller supplies the independent durable runner settlement, never audit metadata."""
    if not isinstance(settlement, Mapping) or settlement.get("unit_id") != unit_id:
        return False
    evidence = settlement.get("evidence")
    if not isinstance(evidence, Mapping) or not isinstance(start, Mapping):
        return False
    try:
        return (start.get("campaign_id") == unit_id and start.get("attempt_id") == attempt
                and evidence.get("attempt_id") == attempt
                and evidence.get("audit_start_sha256") == terminal_digest(start))
    except (ValueError, TypeError):
        return False


def authenticated_endpoint(doc, unit_id, arm, attempt, *, start=None, settlement=None):
    if not _sealed_start(start, unit_id, attempt, settlement):
        return False
    arms = start.get("arms")
    seals = settlement["evidence"].get("terminal_seals")
    if not isinstance(arms, Mapping) or not isinstance(seals, Mapping):
        return False
    if not isinstance(doc, Mapping) or terminal_digest(doc) != terminal_digest(arms.get(arm)):
        return False
    term = doc.get("search_terminal")
    return (eligible_terminal(term, unit_id, arm, attempt, doc.get("final_snapshot_sha256"))
            and doc.get("search_status") == term["status"]
            and doc.get("cap_stop") is term["cap_stop"]
            and doc.get("search_terminal_sha256") == terminal_digest(term) == seals.get(arm))


def validate_audits(audits: Mapping[str, Any], roster: Mapping[str, Any],
                    task_scales: Mapping[str, Any], *, settlements=None) -> tuple[dict, dict]:
    """Validate audit records against the roster, endpoint rules and frozen sigma."""
    try:
        roster_report = R.check_roster(roster)
    except R.RosterError as exc:
        raise B4FAnalysisError(str(exc)) from exc
    if isinstance(task_scales, Mapping) and "sigma_node" in task_scales:
        sigma_raw = task_scales["sigma_node"]
    else:
        sigma_raw = task_scales
    if not isinstance(sigma_raw, Mapping) or set(sigma_raw) != set(TASKS):
        raise B4FAnalysisError("task_scales must provide sigma_node for the seven primary tasks")
    sigma = {}
    for task in TASKS:
        value = sigma_raw[task]
        if not _finite(value) or float(value) <= 0:
            raise B4FAnalysisError(f"{task}: frozen sigma_node must be positive and finite")
        sigma[task] = float(value)
    if not isinstance(audits, Mapping) or audits.get("schema") != AUDITS_SCHEMA:
        raise B4FAnalysisError(f"audits schema must be {AUDITS_SCHEMA!r}")
    starts = audits.get("starts")
    if not isinstance(starts, list) or len(starts) != len(roster["starts"]):
        raise B4FAnalysisError("audits must contain one record for every roster start")
    roster_by_id = {row["campaign_id"]: row for row in roster["starts"]}
    seen: set[str] = set()
    values: dict[tuple[str, int, str], float] = {}
    raw_values: dict[tuple[str, int, str], float] = {}
    missing: list[dict[str, Any]] = []
    cap_stops_by_arm = {arm: 0 for arm in ARMS}
    traces_report: dict[str, Any] = {}
    for rec in starts:
        if not isinstance(rec, Mapping):
            raise B4FAnalysisError("audit start record must be an object")
        cid = rec.get("campaign_id")
        if cid not in roster_by_id or cid in seen:
            raise B4FAnalysisError(f"audit start {cid!r} is unknown or duplicated")
        seen.add(cid)
        row = roster_by_id[cid]
        task = rec.get("task")
        seed = rec.get("start_seed")
        if task != row["task"] or seed != row["start_seed"]:
            raise B4FAnalysisError(f"audit start {cid}: task/start_seed differ from roster")
        if "audit_seeds" in rec and list(rec["audit_seeds"]) != list(row["audit_seeds"]):
            raise B4FAnalysisError(f"audit start {cid}: audit_seeds differ from roster")
        arms = rec.get("arms")
        if not isinstance(arms, Mapping) or set(arms) != set(ARMS):
            raise B4FAnalysisError(f"audit start {cid}: arms must contain exactly K, P, L, X")
        settlement = settlements.get(cid) if isinstance(settlements, Mapping) else None
        for arm in ARMS:
            arm_doc = arms[arm]
            if not isinstance(arm_doc, Mapping):
                raise B4FAnalysisError(f"audit start {cid} arm {arm}: record must be an object")
            status = arm_doc.get("status")
            gains = arm_doc.get("audit_raw_gains")
            valid = (
                status == "COMPLETE"
                and authenticated_endpoint(arm_doc, cid, arm, rec.get("attempt_id"),
                                           start=rec, settlement=settlement)
                and isinstance(gains, list)
                and len(gains) == R.AUDIT_K
                and all(_finite(g) for g in gains)
            )
            if not valid:
                missing.append({
                    "campaign_id": cid, "task": task, "start_seed": int(seed),
                    "arm": arm, "status": status,
                    "cause": arm_doc.get("failure") or arm_doc.get("missing_reason")
                    or "invalid_or_missing_endpoint",
                })
                continue
            if arm_doc.get("cap_stop") is True:
                cap_stops_by_arm[arm] += 1
            raw_mean = math.fsum(float(g) for g in gains) / R.AUDIT_K
            raw_values[(task, int(seed), arm)] = raw_mean
            values[(task, int(seed), arm)] = raw_mean / sigma[task]
        # Optional first-disagreement traces for K vs P.
        if "traces" in rec and _sealed_start(rec, cid, rec.get("attempt_id"), settlement):
            traces = rec["traces"]
            if not isinstance(traces, Mapping) or "K" not in traces or "P" not in traces:
                raise B4FAnalysisError(f"audit start {cid}: traces must include K and P")
            traces_report[cid] = first_actionable_disagreement(traces["K"], traces["P"])
    missing_by_arm = {arm: sum(1 for m in missing if m["arm"] == arm) for arm in ARMS}
    missing_by_task = {task: sum(1 for m in missing if m["task"] == task) for task in TASKS}
    missingness = {
        "total_missing_endpoints": len(missing),
        "by_arm": missing_by_arm,
        "by_task": missing_by_task,
        "records": missing,
        "primary_missing": bool(missing_by_arm["K"] or missing_by_arm["P"]),
        "cap_stops_by_arm": cap_stops_by_arm,
        "no_replacement_or_retry": True,
    }
    return values, {"raw": raw_values, "sigma_node": sigma, "missingness": missingness,
                    "traces": traces_report, "roster_report": roster_report}

```

r1/c3/b4f_analysis.py:419–435 · SHA-256 526d2aecb933423c4068091446afcbc495f82b54b43de4c92e4e6fb48ea3e4fc

```python
def analyze(audits: Mapping[str, Any], roster: Mapping[str, Any],
            scoring_config: Mapping[str, Any], task_scales: Mapping[str, Any], *, settlements=None) -> dict[str, Any]:
    """Run the frozen descriptive §4F analysis and return the report document."""
    try:
        scoring = R.check_scoring_rules(scoring_config)
    except R.RosterError as exc:
        raise B4FAnalysisError(str(exc)) from exc
    values, meta = validate_audits(audits, roster, task_scales, settlements=settlements)
    raw_map = meta["raw"]
    sigma = meta["sigma_node"]
    missingness = meta["missingness"]
    primary = _contrast(roster, values, *PRIMARY, role="primary")
    primary["predicted_direction"] = "K > P"
    refusal_flags = {
        "primary_missing": bool(missingness["primary_missing"]),
        "primary_degenerate": primary["status"] == "DEGENERATE",
        "reference_missing": any(
```

r1/c3/d3/adapter.py:476–479 · SHA-256 ca3988810dc6a0b3e07cf78d13d1d4917c18563ca7a18595a452d7dde8a62c76

```python
def _ended_on(recorder: SnapshotRecorder, arm: str) -> str:
    budget = recorder._last_budget
    _require(budget is not None, "the recorder saw no compute budget")
    return table_ended_on(worker_runs=int(recorder.count), llm_calls=int(budget.llm_calls), arm=arm)
```

r1/c3/accounting.py:235–252 · SHA-256 a4c2cbcfe9d1929965060b7a8c5516d5d708738e0025ed4f5be755c13145e7d5

```python
def table_ended_on(*, worker_runs: int, llm_calls: int, arm: str, unfundable: bool = False) -> str:
    """``ended_on`` of an outcome-table row (§8), by the pinned analysis's rule (``d3_analysis._check_ended_on``).

    ``worker_runs`` iff runs = W; else ``llm_call_cap`` iff calls = the cap; else ``no_fundable_candidate`` for
    FIXR3/EGATE whose next required step could not be funded.  Runs above W or calls above the cap are a STOP
    (``OverBudget``); a campaign that matches none of these has not ended (refused).
    """
    from r1.c3 import d3_analysis as D3
    if worker_runs > D3.W or llm_calls > D3.LLM_CALL_CAP:
        raise OverBudget("a campaign over W or over the LLM-call cap is a STOP (§10)")
    if worker_runs == D3.W:
        return "worker_runs"
    if llm_calls == D3.LLM_CALL_CAP:
        return "llm_call_cap"
    if unfundable and arm in D3.REPLICATE_ARMS:
        return "no_fundable_candidate"
    raise ValueError("the campaign has not ended: below W, below the cap and no unfundable step of FIXR3/EGATE")

```

<!-- END VERBATIM QUOTE -->

**Divergent audit fits: scoring consequences.**
- If any of the ten audit gains for an arm at a start is non-finite, or the arm is not COMPLETE, that arm's endpoint at that start is **invalid**.
- It is recorded with its cause, and there is no replacement seed and no refit.
- Any invalid or missing K or P endpoint makes the primary contrast `MISSING_ENDPOINT`. The planned complete-pair interpretation is then not made, and no primary θ or interval is interpreted.
- The coverage, the missingness by arm and task, and the causes are reported in full. Reference contrasts follow the same rule.

**Always reported.**
- **Reference contrasts.** The five contrasts against L and X are descriptive.
- **Reported per task.** Task-level effects, uncertainty, failures, divergences and actual cost.
- **Agreements and switching.** Agreements and legitimate cap stops are included. If there are zero actionable disagreements, no switching interpretation is made.
- **Resizing.** There is no outcome-dependent resizing.
- **Scope.** No inference to unseen edits or unseen tasks.

## 3 · Analysis code

The active analysis is `r1/c3/b4f_analysis.py` at compute-20261219-75-b4f-launch-binding commit `232e8b6f4120ab8c354eb37fffdbbae4701656c1` (add. 80 successor of `bf8522c1a209a6abab77cc7cad76600e38aa87f7`; no commit in between touches the file), SHA-256 `526d2aecb933423c4068091446afcbc495f82b54b43de4c92e4e6fb48ea3e4fc`. Verify deployed bytes before release. Main 034b1556130db911437293a8224c0042faf62c81 carries historical SHA-256 `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`, excluded from this stage.

Scoring is recomputed independently by the Coordinator, without importing that module, before any interpretation.

## 4 · Correction

Coordinator note revision 1 said "no directional prediction … as in design v2". **That was wrong.** It carried over the D.3c ruling, which has no separate directional prediction (R2 item 1), into §4F. Design v2 for §4F predicts K > P. Revision 2 of the note withdraws the sentence, and this file controls.
