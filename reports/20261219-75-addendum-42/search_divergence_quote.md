### Search-run divergence rule, bound to the deployed code

Sources at the active launch-binding commit `2abadb8861471cbfa393018556561766e9e32e6c` (harness `9bb416805175149eb87b71f28d77530572aa4bce`; `src/autoresearch/control_plane/campaign.py` sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`).

**1 · Failed and divergent search runs.** A campaign ledger row with `decision == "failed_invalid"` or a non-finite primary metric is recorded as `final_outcome.kind = "divergent"`; every other numeric metric is `ok` with its value. The governed campaign loop appends every trial record, including `failed_invalid`, to the ledger and restores the editable state whenever the decision is not `KEPT`; divergent trials are never adopted. The executor counts divergent entries into `terminal.json:divergent_runs` and the audit record carries `divergent_runs`, but a sealed final snapshot with 50 complete audit fits still yields a COMPLETE arm endpoint; divergent trials are never replaced or retried.
**executor mapping** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 517-533:
```text
517:         decision = str(row.get("decision") or "")
518:         outcome = None
519:         if decision == "failed_invalid":
520:             outcome = {"kind": "divergent"}
521:         elif metric is not None and not _finite_metric(metric):
522:             outcome = {"kind": "divergent"}
523:         elif metric is not None:
524:             outcome = {"kind": "ok", "value": float(metric)}
525:         entry = {
526:             "campaign_id": campaign_id,
527:             "attempt_id": attempt_id,
528:             "trial_index": int(row.get("budget_index", index)),
529:             "decision": decision,
530:         }
531:         if outcome is not None:
532:             entry["final_outcome"] = outcome
533:         entries.append(entry)
```

**governed ledger append** (`src/autoresearch/control_plane/campaign.py` @ `9bb416805`; sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`):
lines 1953-1954:
```text
1953:         else:
1954:             store.append_many([record])
```

**state restore after non-KEPT** (`src/autoresearch/control_plane/campaign.py` @ `9bb416805`; sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`):
lines 1971-1972:
```text
1971:         if record.decision != TrialDecision.KEPT:
1972:             _restore_editable_state(editable_snapshot)
```

**divergent count in executor terminal record** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 815-816:
```text
815:     divergent = sum(1 for e in validated_entries
816:                     if (e.get("final_outcome") or {}).get("kind") == "divergent")
```
lines 846-846:
```text
846:         "divergent_runs": divergent,
```

**audit carries divergent_runs** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 1194-1203:
```text
1194:             arm_docs[arm] = {
1195:                 "status": "COMPLETE",
1196:                 "audit_raw_gains": gains,
1197:                 "cap_stop": cap_stop,
1198:                 "final_snapshot": str(final_path),
1199:                 "final_snapshot_sha256": _sha256_file(final_path),
1200:                 "final_config_sha256": snap.get("config_sha256"),
1201:                 "divergent_runs": int(term.get("divergent_runs", 0)),
1202:                 "search_status": term.get("status"),
1203:             }
```

**2 · Cap accounting.** Every sidecar forecast, manager call and worker run is charged before the underlying call; caps are 80 manager calls, 20 runs and 80 sidecar forecasts per campaign, and exceeding a cap raises `B4FBudgetStop`. The released campaign loop consumes one trial-budget unit after every trial (including `failed_invalid`) and charges every executed worker run and every LLM call; its loop stops when the budget is exhausted. Divergent/failed trials are therefore counted in the caps, not excluded.
**charging wrappers** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 87-89:
```text
87:     def forecast(self, *args: Any, **kwargs: Any) -> Any:
88:         self._limits.sidecar_forecast()
89:         return self._inner.forecast(*args, **kwargs)
```
lines 101-103:
```text
101:         def propose_next_trial(*args: Any, **kwargs: Any) -> Any:
102:             self._limits.manager_call()
103:             return call(*args, **kwargs)
```
lines 127-129:
```text
127:     def run_trial(self, *args: Any, **kwargs: Any) -> Any:
128:         self._limits.worker_run()
129:         return self._inner.run_trial(*args, **kwargs)
```

**campaign caps and refusal** (`r1/c3/b4f_guards.py` @ `2abadb886`; sha256 `51a31979d1a515ba42c634b0fda419dd6d12071d04ecd427cdccfb57dc77c263`):
lines 923-930:
```text
923: CAMPAIGN_MANAGER_CALL_CAP = 80
924: CAMPAIGN_RUN_CAP = 20
925: CAMPAIGN_FORECAST_CAP = 80
926: CAMPAIGN_CAPS = {
927:     "manager_calls": CAMPAIGN_MANAGER_CALL_CAP,
928:     "runs": CAMPAIGN_RUN_CAP,
929:     "forecasts": CAMPAIGN_FORECAST_CAP,
930: }
```
lines 1579-1585:
```text
1579:     def _charge(self, key: str, amount: int = 1) -> int:
1580:         cap = CAMPAIGN_CAPS[key]
1581:         new = self.counts[key] + int(amount)
1582:         if new > cap:
1583:             raise B4FBudgetStop(f"campaign {self.campaign_id} {key} cap {cap} exceeded")
1584:         self.counts[key] = new
1585:         return new
```

**guard limits used by executor** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 740-745:
```text
740:     guard_limits = cfg.get("budget_limits", {
741:         "charged_runs": 20, "manager_requests": 80,
742:         "charged_runs_first": 20, "manager_requests_first": 80,
743:         "manager_request_timeout_s": R4.MANAGER_REQUEST_TIMEOUT_S,
744:     })
745:     guard = R4.BudgetGuard(dict(guard_limits), 1, None)
```

**campaign loop and charged worker run/trial** (`src/autoresearch/control_plane/campaign.py` @ `9bb416805`; sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`):
lines 1317-1317:
```text
1317:     while not budget_state.exhausted and not compute_budget.exhausted:
```
lines 1699-1699:
```text
1699:                             compute_budget = compute_budget.consume_worker_run(time.perf_counter() - worker_run_t0)
```
lines 1988-1988:
```text
1988:         budget_state = budget_state.consume_one()
```

**3 · Incumbent adoption.** Only `KEPT` records update `current_best`, the live incumbent configuration and the incumbent stack; non-`KEPT` records restore the previous editable state. The audit reads the sealed `final.json` `incumbent_config` and audits it against the shared `start_config` over the ten shared seeds; the final snapshot carries the live post-decision incumbent (at `w=0` it is the start configuration).
**incumbent update** (`src/autoresearch/control_plane/campaign.py` @ `9bb416805`; sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`):
lines 1974-1988:
```text
1974:         if record.decision == TrialDecision.KEPT and node_spec.metric_name in record.parsed_metrics:
1975:             current_best = record.parsed_metrics[node_spec.metric_name]
1976:         if record.decision == TrialDecision.KEPT and candidate_effective is not None:
1977:             incumbent_effective = candidate_effective
1978:             incumbent_active = candidate_active
1979:         if record.decision == TrialDecision.KEPT:
1980:             incumbent_stack.append(
1981:                 _IncumbentEntry(
1982:                     snapshot=editable_snapshot,
1983:                     current_best_before=record.current_best_before,
1984:                     metric=record.parsed_metrics.get(node_spec.metric_name),
1985:                     verified=bool(control_meta.get("verify", {}).get("response") == "keep"),
1986:                 )
1987:             )
1988:         budget_state = budget_state.consume_one()
```

**audit uses final snapshot incumbent_config vs shared start_config** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 1143-1152:
```text
1143:         try:
1144:             snap = G6.load_snapshot(final_path, stage=B4F_STAGE, arm=arm, node=task,
1145:                                     repetition=0, instance_id=campaign_id)
1146:         except G6.AuditStop as exc:
1147:             arm_docs[arm] = {"status": "FAILED", "missing_reason": str(exc),
1148:                              "cap_stop": bool(term.get("cap_stop"))}
1149:             continue
1150:         snapshots[arm] = (final_path, snap, term)
1151:         if start_config is None:
1152:             start_config = dict(snap["start_config"])
```
lines 1181-1193:
```text
1181:         config = dict(snap["incumbent_config"])
1182:         try:
1183:             final_runs = {}
1184:             for seed in seeds:
1185:                 final_runs[seed] = run_fit(task, config, seed)
1186:             gains: list[float] = []
1187:             for seed in seeds:
1188:                 delta = float(final_runs[seed].metric) - float(start_runs[seed].metric)
1189:                 if not math.isfinite(delta):
1190:                     raise G6.AuditStop("non-finite audit gain")
1191:                 gains.append(delta)
1192:             if len(gains) != R.AUDIT_K:
1193:                 raise G6.AuditStop("audit gain count differs from 10")
```

**final snapshot live incumbent and w=0 start config** (`r1/c3/d3/snapshots.py` @ `2abadb886`; sha256 `5a48e1d37777af48cfe33da5502fe125858d4ad5fe5632d39de24d0b1c51d84a`):
lines 705-709:
```text
705:         contents = dict(incumbent_config) if incumbent_config is not None else read_worker_config(worker, node_spec)
706:         if int(w_final) == 0:
707:             contents = dict(contents or self.start_config or {})
708:         elif not contents:
709:             raise SnapshotStop("a kept campaign must provide its live final config contents")
```
lines 729-732:
```text
729:         payload = self._final_payload(w=int(w_final), ended_on=ended_on, incumbent_config=contents,
730:                                       last_kept_trial_index=last_kept_trial_index,
731:                                       llm_calls=llm_calls, controller_state_sha256_value=state_sha,
732:                                       trial_id=trial_id, step_index=step_index, pending=pending)
```

**4 · Retries.** Each arm invocation is one attempt: `retry_attempted` is `false` in the terminal record; only `SidecarLost` and proposer transport loss set `retry_allowed` true (`INFRASTRUCTURE_STOP`), while limit hits, budget stops, science/pin/fallback stops and other exceptions are terminal with `retry_allowed` false. Stage recovery is refused unless the prior attempt has an explicit zero-exposure admission-failure receipt; at most one recovery per start and no recovery after exposure. A `failed_invalid` trial inside a campaign does not trigger a retry; it remains in the ledger and the campaign continues within its caps.
**terminal status/retry mapping** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 762-789:
```text
762:     status, retry_allowed, stop_class, error, private_error = "COMPLETE", False, None, None, None
763:     summary = None
764:     try:
765:         summary = run_chunk(spec, chunk_dir, factory, manifest=chunk_manifest, observed=observed)
766:     except R4.WorkerLimitHit as exc:
767:         status, retry_allowed, stop_class, error = "STOP", False, "limit_hit", "WorkerLimitHit"
768:         private_error = f"{type(exc).__name__}: {exc}"
769:     except R4.BudgetStop as exc:
770:         status, retry_allowed, stop_class, error = "BUDGET_STOP", False, "budget_stop", "BudgetStop"
771:         private_error = f"BudgetStop: {exc.operation}"
772:     except R4.ScienceStop as exc:
773:         status, retry_allowed, stop_class, error = "STOP", False, exc.stop_class, type(exc).__name__
774:         private_error = f"{type(exc).__name__}: {exc.message}"
775:     except SidecarLost as exc:
776:         status, retry_allowed, stop_class, error = "INFRASTRUCTURE_STOP", True, "service_lost", "SidecarLost"
777:         private_error = f"SidecarLost: {exc}"
778:     except SidecarPinMismatch as exc:
779:         status, retry_allowed, stop_class, error = "STOP", False, "digest_or_pin_drift", "SidecarPinMismatch"
780:         private_error = f"SidecarPinMismatch: {exc}"
781:     except Exception as exc:  # noqa: BLE001 - preserve every failure as a terminal STOP
782:         transport = R4.classify_proposer_transport_loss(exc)
783:         private_text = f"{type(exc).__name__}: {exc}"
784:         if transport is not None:
785:             status, retry_allowed, stop_class = "INFRASTRUCTURE_STOP", True, "service_lost"
786:             error = f"ProposerTransportLoss({transport})"
787:         else:
788:             stop_class = R4.classify_stop_class(private_text, exc)
789:             status, retry_allowed, error = "STOP", False, type(exc).__name__
```
lines 823-824:
```text
823:         "retry_allowed": bool(retry_allowed),
824:         "retry_attempted": False,
```

**single zero-exposure recovery only** (`r1/c3/bc_lease_guard.py` @ `2abadb886`; sha256 `a1a95e24690412a807a06d33f98cefe270bfcc8e349f9a4641b176da9ac51b40`):
lines 731-765:
```text
731: def check_recovery_eligibility(
732:         unit_id: str, attempt_id: str,
733:         ledger_entries: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
734:     """Allow only the single recovery after an explicit zero-exposure admission failure."""
735:     entries = list(ledger_entries or [])
736:     attempt_number = _attempt_number(attempt_id)
737:     start_id = _start_id(unit_id)
738:     if any(str(e.get("attempt_id")) == str(attempt_id) for e in entries):
739:         return {"allow": False, "reason": "attempt_id_already_consumed"}
740:     prior = [
741:         e for e in entries
742:         if e.get("attempt_id") != attempt_id
743:         and _start_id(str(e.get("unit_id") or _start_id(str(e.get("attempt_id"))))) == start_id
744:     ]
745:     if attempt_number is None or attempt_number <= 1:
746:         if prior:
747:             return {"allow": False, "reason": "first_attempt_id_reused"}
748:         return {"allow": True, "reason": "first_attempt"}
749:     if attempt_number > 2:
750:         return {"allow": False, "reason": "single_recovery_allowance_exhausted"}
751:     if not prior:
752:         return {"allow": False, "reason": "recovery_without_prior_attempt_record"}
753:     if len(prior) > 1 or any(
754:             (_attempt_number(str(e.get("attempt_id") or "")) or 1) >= 2 for e in prior):
755:         return {"allow": False, "reason": "single_recovery_allowance_exhausted"}
756:     if any(bool(e.get("exposed")) for e in prior):
757:         return {"allow": False, "reason": "prior_attempt_had_exposure"}
758:     for entry in prior:
759:         receipt = entry.get("receipt") if isinstance(entry.get("receipt"), Mapping) else {}
760:         merged = dict(entry)
761:         merged.update(receipt)
762:         if not _zero_exposure_evidence(merged):
763:             return {"allow": False,
764:                     "reason": "prior_attempt_not_zero_exposure_admission_failure_receipt"}
765:     return {"allow": True, "reason": "zero_exposure_admission_failure_recovery"}
```

**5 · Terminal fallback.** The sidecar fallback rule counts attempted sidecar requests including non-200 and fallback calls; a fallback share above 1 %, any non-context-overflow sidecar error or any proposer error sets `action = "STOP"`, `endpoint_status = "MISSING"`, `scored = false`, `retry_allowed = false`. When that STOP fires on an otherwise COMPLETE campaign, the executor sets status `STOP` with `fallback_stop` and writes an early final; the audit marks the arm MISSING (`fallback_rule_stop`). If no sealed final snapshot exists, the audit marks the arm MISSING/FAILED. There is no code path that substitutes a start-configuration gain of 0 for a missing/invalid endpoint; when no keep occurred, the final snapshot's live incumbent is the start configuration and the audited final-minus-start difference is naturally 0.
**fallback rule contract** (`r1/c3/b4f_contracts.py` @ `2abadb886`; sha256 `e9f81704cde98237eeb2828140a8a2fb7e4d9fcb2622f66a68a63ecdec241db5`):
lines 473-500:
```text
473:         _require(fallback_calls <= sidecar_calls_attempted,
474:                  "fallback_calls cannot exceed sidecar_calls_attempted")
475:         denominator = int(sidecar_calls_attempted)
476:         share = (float(fallback_calls) / float(denominator)) if denominator else 0.0
477:         over_threshold = bool(denominator and share > cls.THRESHOLD)
478:         stop = bool(over_threshold or non_context_overflow_errors > 0 or proposer_errors > 0)
479:         reasons = []
480:         if over_threshold:
481:             reasons.append("sidecar_fallback_share_over_1pct")
482:         if non_context_overflow_errors > 0:
483:             reasons.append("non_context_overflow_sidecar_error")
484:         if proposer_errors > 0:
485:             reasons.append("proposer_non_200_or_error")
486:         return {
487:             "schema": cls.SCHEMA,
488:             "campaign_id": campaign_id,
489:             "denominator": denominator,
490:             "denominator_definition": cls.DENOMINATOR,
491:             "counting_interval": cls.COUNTING_INTERVAL,
492:             "numerator_fallback_calls": int(fallback_calls),
493:             "fallback_share": share,
494:             "threshold": cls.THRESHOLD,
495:             "over_threshold": over_threshold,
496:             "action": "STOP" if stop else "continue",
497:             "endpoint_status": "MISSING" if stop else "PRESENT",
498:             "scored": not stop,
499:             "retry_allowed": False,
500:             "reasons": reasons,
```

**executor fallback STOP and early final** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 798-803:
```text
798:     fallback_rule = _evaluate_fallback_rule(cdir / "events.jsonl", campaign_id)
799:     if fallback_rule.get("action") == "STOP" and status == "COMPLETE":
800:         status, retry_allowed, stop_class, error = "STOP", False, "fallback_stop", "B4FFallbackRule"
801:     early_final_error = None
802:     if status != "COMPLETE":
803:         early_final_error = R4._write_early_final(runtime_state, cdir, final_path)
```

**audit missing fallback/no final snapshot** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 1123-1141:
```text
1123:         fallback_rule = term.get("fallback_rule") if isinstance(term, dict) else None
1124:         if (term.get("endpoint_status") == "MISSING"
1125:                 or (isinstance(fallback_rule, Mapping)
1126:                     and fallback_rule.get("endpoint_status") == "MISSING")):
1127:             arm_docs[arm] = {
1128:                 "status": "MISSING",
1129:                 "missing_reason": "fallback_rule_stop",
1130:                 "cap_stop": bool(term.get("cap_stop")),
1131:                 "fallback_rule": dict(fallback_rule) if isinstance(fallback_rule, Mapping) else None,
1132:                 "search_status": term.get("status"),
1133:             }
1134:             continue
1135:         if not final_path.is_file():
1136:             arm_docs[arm] = {
1137:                 "status": str(term.get("status") or "MISSING"),
1138:                 "missing_reason": str(term.get("error") or "no_final_snapshot"),
1139:                 "cap_stop": bool(term.get("cap_stop")),
1140:                 "endpoint_status": term.get("endpoint_status"),
1141:             }
```

**6 · Invalid endpoints.** Non-finite audit deltas or a count other than ten raise `AuditStop`; the audit executor records the arm as FAILED with its cause. The downstream analysis accepts an endpoint only when status is `COMPLETE` with ten finite gains; otherwise it records the arm as missing with cause `invalid_or_missing_endpoint`, sets `primary_missing` when K or P is missing, sets `status = "MISSING_PRIMARY"`, and reports `no_replacement_or_retry = true`; the planned complete-pair interpretation is blocked without replacement, retry or resizing.
**audit non-finite/count failure** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 1186-1193:
```text
1186:             gains: list[float] = []
1187:             for seed in seeds:
1188:                 delta = float(final_runs[seed].metric) - float(start_runs[seed].metric)
1189:                 if not math.isfinite(delta):
1190:                     raise G6.AuditStop("non-finite audit gain")
1191:                 gains.append(delta)
1192:             if len(gains) != R.AUDIT_K:
1193:                 raise G6.AuditStop("audit gain count differs from 10")
```
lines 1204-1213:
```text
1204:         except BaseException as exc:  # noqa: BLE001 - missing endpoint preserved
1205:             arm_docs[arm] = {
1206:                 "status": "FAILED",
1207:                 "missing_reason": f"{type(exc).__name__}: {exc}",
1208:                 "failure": type(exc).__name__,
1209:                 "cap_stop": cap_stop,
1210:                 "final_snapshot": str(final_path),
1211:                 "divergent_runs": int(term.get("divergent_runs", 0)),
1212:                 "search_status": term.get("status"),
1213:             }
```

**analysis validation and missingness** (`r1/c3/b4f_analysis.py` @ `2abadb886`; sha256 `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`):
lines 277-292:
```text
277:             status = arm_doc.get("status")
278:             gains = arm_doc.get("audit_raw_gains")
279:             valid = (
280:                 status == "COMPLETE"
281:                 and isinstance(gains, list)
282:                 and len(gains) == R.AUDIT_K
283:                 and all(_finite(g) for g in gains)
284:             )
285:             if not valid:
286:                 missing.append({
287:                     "campaign_id": cid, "task": task, "start_seed": int(seed),
288:                     "arm": arm, "status": status,
289:                     "cause": arm_doc.get("failure") or arm_doc.get("missing_reason")
290:                     or "invalid_or_missing_endpoint",
291:                 })
292:                 continue
```
lines 306-314:
```text
306:     missingness = {
307:         "total_missing_endpoints": len(missing),
308:         "by_arm": missing_by_arm,
309:         "by_task": missing_by_task,
310:         "records": missing,
311:         "primary_missing": bool(missing_by_arm["K"] or missing_by_arm["P"]),
312:         "cap_stops_by_arm": cap_stops_by_arm,
313:         "no_replacement_or_retry": True,
314:     }
```

**analysis status and contrast** (`r1/c3/b4f_analysis.py` @ `2abadb886`; sha256 `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`):
lines 176-190:
```text
176:     planned_complete = missing_starts == 0
177:     status = "OK"
178:     if not planned_complete:
179:         status = "MISSING_ENDPOINT"
180:     elif not inference["estimable"]:
181:         status = "DEGENERATE"
182:     estimable = bool(planned_complete and inference["estimable"])
183:     doc = {
184:         "arms": f"{arm_a}_minus_{arm_b}",
185:         "role": role,
186:         "descriptive_only": True,
187:         "equivalence_claim": False,
188:         "planned_complete_pair_interpretation": bool(planned_complete),
189:         "missing_endpoint_starts": int(missing_starts),
190:         "status": status,
```
lines 367-380:
```text
367:     primary = _contrast(roster, values, *PRIMARY, role="primary")
368:     primary["predicted_direction"] = "K > P"
369:     refusal_flags = {
370:         "primary_missing": bool(missingness["primary_missing"]),
371:         "primary_degenerate": primary["status"] == "DEGENERATE",
372:         "reference_missing": any(
373:             _contrast(roster, values, a, b, role="reference")["missing_endpoint_starts"] > 0
374:             for a, b in REFERENCE_CONTRASTS),
375:     }
376:     status = "OK"
377:     if missingness["primary_missing"]:
378:         status = "MISSING_PRIMARY"
379:     elif primary["status"] == "DEGENERATE":
380:         status = "DEGENERATE_PRIMARY"
```
