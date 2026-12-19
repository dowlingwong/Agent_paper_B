# §4F executor quoted rules extract (compute/20261219-75 addendum 34, item 2)

**Source:** `r1/c3/a4_campaign_runner.py` at `6c9fcd392e889aaab4976df0c01ae837f9520aad` (file sha256 `df455b9937de35a901ab692b54e829a566d70971842c1328931495fcd1ae3ab2`; unchanged from the active §4F base).
**Range:** lines 1813-1918 (verbatim). These are the §4A terminal status, retry classification and terminal-record rules reused unchanged by the §4F executor. The released D3 `run_chunk` / `run_real_campaign` loop used by both §4A and §4F performs failed-invalid trial recording, worker/manager cap consumption, incumbent adoption and final-snapshot sealing unchanged; the §4F executor adds only the pre-action `final_outcome` view (`failed_invalid` or non-finite metric -> `divergent`) required by the accepted design v2 and the audit executor's `paperb_b4f_audits/v1` producer. No §4F deviation from §4A cap, incumbent, retry or terminal-endpoint semantics was introduced.

```text
1813:     status, retry_allowed, error, stop_class = "COMPLETE", False, None, None
1814:     private_error = None
1815:     summary = None
1816:     try:
1817:         summary = run_chunk(spec, chunk_dir, factory, manifest=chunk_manifest, observed=observed)
1818:     except WorkerLimitHit as exc:
1819:         exclusive = bool(observed.get("exclusive") is True or info.doc.get("a4", {}).get("exclusive_host") is True)
1820:         status = "STOP" if exclusive else "INFRASTRUCTURE_STOP"
1821:         retry_allowed = False
1822:         stop_class = "limit_hit"
1823:         error = "WorkerLimitHit"
1824:         private_error = _write_private_error(out, cdir, f"{type(exc).__name__}: {exc}")
1825:     except BudgetStop as exc:
1826:         status, retry_allowed = "BUDGET_STOP", False
1827:         stop_class = "budget_stop"
1828:         error = "BudgetStop"
1829:         private_error = _write_private_error(out, cdir, f"BudgetStop: {exc.operation}")
1830:     except ScienceStop as exc:
1831:         status, retry_allowed = "STOP", False
1832:         stop_class = exc.stop_class
1833:         error = type(exc).__name__
1834:         private_error = _write_private_error(out, cdir, f"{type(exc).__name__}: {exc.message}")
1835:     except SidecarLost as exc:
1836:         status, retry_allowed, stop_class = "INFRASTRUCTURE_STOP", True, "service_lost"
1837:         error = "SidecarLost"
1838:         private_error = _write_private_error(out, cdir, f"SidecarLost: {exc}")
1839:     except SidecarPinMismatch as exc:
1840:         status, retry_allowed, stop_class = "STOP", False, "digest_or_pin_drift"
1841:         error = "SidecarPinMismatch"
1842:         private_error = _write_private_error(out, cdir, f"SidecarPinMismatch: {exc}")
1843:     except Exception as exc:  # noqa: BLE001 - preserve every failure as a terminal STOP
1844:         transport = classify_proposer_transport_loss(exc)
1845:         private_text = f"{type(exc).__name__}: {exc}"
1846:         if transport is not None:
1847:             status, retry_allowed, stop_class = "INFRASTRUCTURE_STOP", True, "service_lost"
1848:             error = f"ProposerTransportLoss({transport})"
1849:         else:
1850:             stop_class = classify_stop_class(private_text, exc)
1851:             status, retry_allowed, error = "STOP", False, type(exc).__name__
1852:         private_error = _write_private_error(out, cdir, private_text)
1853: 
1854:     final_path = cdir / "snapshots" / "final.json"
1855:     if status == "COMPLETE" and (not isinstance(summary, Mapping)
1856:                                  or int(summary.get("campaigns", 0) or 0) != 1
1857:                                  or not final_path.is_file()):
1858:         status, retry_allowed, error = "STOP", False, "released chunk summary/final snapshot missing"
1859:     early_final_error = None
1860:     if status != "COMPLETE":
1861:         early_final_error = _write_early_final(run_state, cdir, final_path)
1862:     arm_obj = captured[-1] if captured else None
1863:     runs_path = cdir / "runs.jsonl"
1864:     records_written = 0
1865:     if runs_path.is_file():
1866:         records_written = sum(1 for line in runs_path.read_text(encoding="utf-8").splitlines()
1867:                               if line.strip())
1868:     ledger_path = cdir / "a4_ledger.jsonl"
1869:     spending, exposure = measure_spending_and_exposure(cdir, chunk_dir / "summary.json")
1870:     recorder = run_state.get("recorder") if isinstance(run_state, Mapping) else None
1871:     start_config = dict(getattr(recorder, "start_config", None) or {}) if recorder is not None else {}
1872:     if not start_config and final_path.is_file():
1873:         try:
1874:             start_config = dict(_strict_json(final_path.read_bytes(), "final snapshot").get("start_config") or {})
1875:         except (OSError, RunnerError):
1876:             start_config = {}
1877:     start_files_sha = config_sha256(start_config) if start_config else None
1878:     ledger_sha = _sha256_file(ledger_path)
1879:     shadow_sha = _sha256_file(cdir / "shadow.jsonl")
1880:     terminal = {
1881:         "schema": TERMINAL_SCHEMA, "status": status, "retry_allowed": bool(retry_allowed),
1882:         "stop_class": stop_class, "error": error, "private_error_path": private_error,
1883:         "out_dir": str(out), "manifest_path": str(mpath),
1884:         "manifest_sha256": info.sha256, "attempt": attempt, "stage": STAGE,
1885:         "arm": info.arm, "campaign_id": info.campaign_id, "task": info.task,
1886:         "start_seed": info.start_seed, "repetition": info.repetition,
1887:         "job_id": job_id,
1888:         "spending_reconciled": bool(spending["reconciled"]),
1889:         "spending": spending, "exposure": exposure,
1890:         "scientific_exposure": exposure.get("scientific_exposure"),
1891:         "scientific_access": exposure.get("scientific_access"),
1892:         "early_final_error": early_final_error,
1893:         "memory_mode": A.MEMORY_MODE, "W": A.W, "llm_cap": A.LLM_CAP,
1894:         "verify_runs": A.VERIFY_RUNS, "verify_seed_base": A.VERIFY_SEED_BASE,
1895:         "arm_order": list(info.arm_order), "audit_seeds": list(info.audit_seeds),
1896:         "binding": binding_verified, "bindings": verified_bindings,
1897:         "start_files_sha256": start_files_sha,
1898:         "prediction_ledger_sha256": ledger_sha,
1899:         "completed_utc": _utc_now(),
1900:         "campaign_dir": str(cdir), "chunk_dir": str(chunk_dir),
1901:         "records_written": int(records_written),
1902:         "decide_calls": int(getattr(arm_obj, "decide_calls", 0) or 0),
1903:         "ledger_entries": int(getattr(getattr(arm_obj, "ledger", None), "count", 0) or 0),
1904:         "shadow_records": len(getattr(arm_obj, "shadow_records", []) or []),
1905:         "ledger_sha256": ledger_sha,
1906:         "forecast_ledger_sha256": ledger_sha,
1907:         "harness_ledger_sha256": _sha256_file(cdir / "ledger.jsonl"),
1908:         "shadow_sha256": shadow_sha,
1909:         "events_sha256": _sha256_file(cdir / "events.jsonl"),
1910:         "runs_sha256": _sha256_file(runs_path),
1911:         "final_snapshot_sha256": _sha256_file(final_path),
1912:         "campaign_sha256": _sha256_file(cdir / "campaign.json"),
1913:         "chunk_summary_sha256": _sha256_file(chunk_dir / "summary.json"),
1914:         "chunk_sha256": _sha256_file(chunk_dir / "chunk.json"),
1915:         "chunk_sums_sha256": _sha256_file(chunk_dir / "SHA256SUMS"),
1916:     }
1917:     _write_exclusive_json(out / "terminal.json", terminal)
1918:     return terminal
```
