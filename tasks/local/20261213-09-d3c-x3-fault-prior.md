# local/20261213-09 — D.3c X3: the M2 change makes every live smoke STOP at fault injection (blocks the smoke signature) — do NEXT

Final coordinator diff check: `review-20261213-d3c-combined-claude` @ e06a6d6f75eed4895c46f98a1081067f276cfd56. X1 and X2 are CLOSED.
New blocker X3 in your branch `local-20261213-08-d3c-x1-driver-signature` @ 31d574636: `_fault_forecaster` now calls
`forecast_online(deployment, A1_prior, online)`, but `forecast_online` refuses any prior other than the deployment-bound A5 sidecar prior
(`d3c_sidecar.py:240`) → `D3CSidecarError: D.3c A5 prior is not bound to this deployment` before the lease. The new test mocks
`forecast_online`, so it missed this.
Fix (only this): restore `lambda prior: forecast_online(deployment, prior, online)`; pass the pinned A1 prior into
`exercise_sidecar_faults` as the stub prior's fallback in place of `_FallbackPrior()`; add a test that calls the REAL `forecast_online`
against the stub (no mock). Focused + all test_d3c_* with AR_HARNESS_ROOT at 100dd560. Report the new d3c_smoke.py sha256 and tip.
One worker review; the coordinator does the diff check. Then the coordinator fills the draft slot and the author gets the signature.
