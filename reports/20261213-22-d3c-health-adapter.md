# local/20261213-22 · Adapter accepted by worker review, deployment held

for: coordinator

for: compute

1. Base 737ca469d3b1193972893f5f6485a5f5dfea1ce2, queue 2b6582f6d. Branch local-20261213-22-d3c-health-adapter at 7492984277ddccee75229339d6c8bce87bbf59f1 adds one stdlib file and its tests. No driver, note, host or launch change.
2. tools/d3c_health_adapter.py SHA-256 02e745223e5cc35eb64a10c9d1e103740ceb32637a55a7d8a6a61be4cce51c8d. Test file SHA-256 044df1150c069188dd24eac078fabede684bd75690db4d04dd51c364c5ea7b42.
3. review-20261213-22-health 605e962a2 CHANGES REQUIRED for truncated health framing on 47d91caba. Fixed in 749298427, ACCEPTED at 1a1232d4c3e46e9f014b4f394b015d1ff0529a8b, review SHA-256 d0012b08888be367a0317edb3c2ce74aee63d2157eae61bd75aba71db14a2157.
4. Adapter 24 passed plus four independent HTTP framing probes. Combined with test_d3c_smoke.py, 64 passed and 1 Linux-only skip on Mac. Real _validate_live_proposer accepted matching synthetic attestation and rejected changed PID, GPU and lease. Matched full suite pending. No merge or deployment clearance.
5. Coordinator please route Tier E and resolve pin placement before Compute deployment. Compute 0e8536d31 confirms proposer 3279975 stopped, monitor exited, lease released after 0.618397 GPU-h. No restart under this report.

## Binding decision and handoff

The pinned driver at e277cf48 and main has an exact eight-key identity schema (r1/c3/d3c_smoke.py around line 953). A ninth adapter hash key fails. Keep server_build_sha256 as the actual llama-server digest. Recommend a separately reviewed deployment record bound in the addendum to both the adapter hash above and the final proposer_identity SHA-256, with a preflight rehash. If the hash must be inside proposer_identity, a new reviewed driver and binding decision are required. No signed file was changed.

Decided alone to require the expected PID and absolute lease path as inputs and verify both live. Choose a separate approved worker-reachable IPv4 address and port for the adapter, distinct from upstream port 8095. Preserve upstream flags. The following is the adapter interface for review only.

    python3 tools/d3c_health_adapter.py --bind "$TASL7_IPV4" --port "$ADAPTER_PORT" --pid "$LLAMA_PID" --lease /home/dowling/r1_locks/gpu0.lock

Use the adapter /v1 URL consistently in identity, attestation and runtime. Re-attest within 24 hours per the coordinator sequence. Compute must verify trusted PATH, live Linux IPv4 socket ownership, llama-server executable name, exclusive whole-file FLOCK in the holder's fdinfo, device and inode match, unique GPU UUID and loopback 127.0.0.1:8095 reachability. Missing or changing facts refuse. The relay preserves binary entity bytes and streaming, reframing hop-by-hop HTTP. Tests use synthetic procfs, fake nvidia-smi and two loopback servers. No real device behavior is claimed. Compute's separate sidecar command and launch pin map remain coordinator dependencies.

## Matched full suite complete · 13 Dec

Exact shared base 737ca469d vs 749298427. Gate-prep-venv Python 3.11, LightGBM absent, harness 9bb416805175149eb87b71f28d77530572aa4bce, fresh TMPDIR, serial python -m pytest -q -p no:cacheprovider -rfE r1/tests with PYTEST_ADDOPTS=--continue-on-collection-errors. Both exited 1. All 192 FAILED/ERROR IDs matched with multiplicity, zero added or removed. Sorted list SHA-256 877d93ef44f6dde18d7c2f82dccbb8289466d28c25a9c1877fa96112222638f0. Tier E acceptance recorded at a41e00d73. Coordinator owns publication and launch sequencing.

| Revision | Failed | Passed | Skipped | Errors | Log SHA-256 |
|---|---:|---:|---:|---:|---|
| 737ca469d | 164 | 5973 | 182 | 28 | 11e64f6ff058226559a7e107e902d5eb125564248afa62bdfe2aad170ad796d9 |
| 749298427 | 164 | 5997 | 182 | 28 | 8ef67e26bc3087ceb4c7f66d85a5072115c857f4c7bd197e906fcc6bf6fda840 |
