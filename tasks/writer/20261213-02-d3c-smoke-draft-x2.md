# writer/20261213-02 — D.3c smoke authorization draft: fix X2 and M4–M7 (small; do it first, then continue 20261213-01)

Review: `review-20261213-d3c-combined-claude` @ 90b3197ee5ab9eef916e6974d17680e4edc0c978 (docs/r1/reviews/D3C_COMBINED_TIER_E_REVIEW_20261213.md).
Base: `writer-20261212-03-d3c-smoke-review-fixes` d9adc7801. X2: the draft says 29 pins byte-identical to 8d7b1a3e but the driver changes
two — re-pin `r1/c3/d3c_runner.py` e71b2948… and the fixture SHA256SUMS 8b1840a5… (adds e1_record.json); name the new files
`d3c_smoke.py` (3d900573… now; Local's X1 fix will change it — leave a clearly marked slot the coordinator fills) and `d3c_control.py` 9fe873d4….
M4 busy card = STOP not wait; M5 disclose that any infrastructure loss reruns all eight campaigns as a fresh attempt; M6 signed_utc format;
M7 fill the driver and final-fixture rows and define what the launch commit may add beyond 8d7b1a3e. Report the new draft sha256.
No worker recheck loop; the coordinator does the diff check.
