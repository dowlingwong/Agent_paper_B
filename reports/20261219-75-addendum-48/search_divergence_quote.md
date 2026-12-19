### Search divergence and invalid endpoints · 05c32619037954906b051e211b664985bcca7269

r1/c3/b4f_executor.py:111–140 · SHA-256 b79a3811888816b7269a16b74de9fbc0302b9de5159507288c09539663958adb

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

r1/c3/b4f_executor.py:220–223 · SHA-256 b79a3811888816b7269a16b74de9fbc0302b9de5159507288c09539663958adb

```python
def _finite_metric(value: Any) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(float(value)))

```

r1/c3/b4f_executor.py:506–561 · SHA-256 b79a3811888816b7269a16b74de9fbc0302b9de5159507288c09539663958adb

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

r1/c3/b4f_executor.py:787–899 · SHA-256 b79a3811888816b7269a16b74de9fbc0302b9de5159507288c09539663958adb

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

r1/c3/b4f_executor.py:1131–1277 · SHA-256 b79a3811888816b7269a16b74de9fbc0302b9de5159507288c09539663958adb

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
        from r1.c3 import b4f_analysis as analysis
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
```

r1/c3/b4f_runner.py:1038–1081 · SHA-256 ccca8fb94629d2b16fb1dddb8e92af3209e2bcaef8c67e9e8702546bd0f8b260

```python
        complete_arms: list[str] = []
        invalid_arms = []
        if self.consumers is not None:
            self.consumers.terminal_seals = {}
        audit_unit_open = False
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
                        executor_config=self.executor_config)
```

r1/c3/b4f_runner.py:1106–1121 · SHA-256 ccca8fb94629d2b16fb1dddb8e92af3209e2bcaef8c67e9e8702546bd0f8b260

```python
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
                             evidence={"completed_arms": complete_arms, "invalid_arms": invalid_arms,
                                       "terminal_seals": getattr(self.consumers, "terminal_seals", {}),
                                       "error": error,
                                       "stop_reason": self._stop_reason,
                                       "weight_gate": self.weight_gate_result,
```

r1/c3/b4f_analysis.py:226–259 · SHA-256 711f433a89e00abdc9b32db4a76c137642950780584808aa51388449a9bbad1d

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
    cap = term.get("ended_on") in ("worker_runs", "llm_call_cap")
    return (term.get("schema") == "paperb_b4f_arm_terminal/v1"
            and term.get("unit_id") == unit_id and term.get("arm") == arm
            and term.get("campaign_id") == f"b4f:{arm}:{unit_id}"
            and term.get("attempt_id") == attempt
            and term.get("final_snapshot_sha256") == snapshot_hash
            and term.get("endpoint_status") != "MISSING"
            and term.get("cap_stop") is cap
            and term.get("ended_on") not in (None, "", "stop")
            and (term.get("status") == "COMPLETE" or (
                cap and term.get("status") == "STOP"
                and term.get("stop_class") == term.get("ended_on")))
            and not term.get("early_final_error"))


def authenticated_endpoint(doc, unit_id, arm, attempt):
    term = doc.get("search_terminal")
    return (eligible_terminal(term, unit_id, arm, attempt, doc.get("final_snapshot_sha256"))
            and doc.get("search_status") == term["status"]
            and doc.get("cap_stop") is term["cap_stop"]
            and doc.get("search_terminal_sha256") == terminal_digest(term))


```

r1/c3/b4f_analysis.py:289–331 · SHA-256 711f433a89e00abdc9b32db4a76c137642950780584808aa51388449a9bbad1d

```python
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
        for arm in ARMS:
            arm_doc = arms[arm]
            if not isinstance(arm_doc, Mapping):
                raise B4FAnalysisError(f"audit start {cid} arm {arm}: record must be an object")
            status = arm_doc.get("status")
            gains = arm_doc.get("audit_raw_gains")
            valid = (
                status == "COMPLETE"
                and authenticated_endpoint(arm_doc, cid, arm, rec.get("attempt_id"))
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
```
