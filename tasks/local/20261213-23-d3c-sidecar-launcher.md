# local/20261213-23 — D.3c: reviewed A5 sidecar launcher (blocker P-1; small, P0 for the smoke)

Review `review-20261213-d3c-combined-claude` @ a41e00d73: the health adapter 7492984 (tools/d3c_health_adapter.py 02e74522…) is ACCEPTED;
the pin map is rejected on P-1: no reviewed D.3c A5 sidecar launcher exists. Write one (tools/ or r1/c3/, stdlib + the existing serve.py
70062c60): starts the A5 sidecar exactly per DEPLOYMENT_PINS.json 8f507a54 (base Qwen3.5-4B 1001bb4d, frozen checkpoint, temperature, host
config bb0c7251), on the assigned card per Q6(a) with max_foreign_processes=0 and the R1-CARD-SHARE free-memory check, binds an ownership
token and port, writes its PID/GPU/command to a record, refuses on any hash mismatch; tests with fakes; give its sha256 for `pins.sidecar` and
the `sidecar_runtime_path` value. Matched suite, worker review; the D.3c reviewer does tier-E.
