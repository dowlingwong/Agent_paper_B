# local/20261130-12 — D.3b A5 integration: wire the serialized view and frozen calibration into the sidecar path (closes the desk STOP of local/20261130-11)

Verified by the coordinator on `main` `b5c8d10a`: `r1/c3/serve.py:162-164` (`TorchLoraLoader`) refuses a row without `row["prompt"] = {state, proposal}`;
`r1/c3/control.py:219` (`RuleController._fill`, used by `D3SidecarRuleController`) builds `proposal_row(node, features, edit)` with no prompt. Implement
acceptance item 1 of `docs/r1/proposals/D3B_SIDECAR_CHECKS_20261130.md`: the approved causal serialized view through A5 E1 and E2 re-forecasts with SFT's
tokenization/truncation contract; frozen A3 checkpoint/temperature and A5 base/adapter/heads/manifest/calibration bound by hash to the arms-frozen record
(use placeholders/synthetic pins until it exists); calibrator applied once in bin order; no-op/duplicate, E1 reuse/E2 re-forecast, partial reply, invalid
vector, zero sidecar LLM calls, the exact 1% fallback boundary; integration with G1 wrapper, G7 outcome builder, rev 7 seed check. Tests with a stubbed
model boundary; no label read. Do not change frozen rev 7. Independent review (tier E, code). Priority: first — D.3b is on the critical path after freeze.
