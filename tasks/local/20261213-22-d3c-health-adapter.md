# local/20261213-22 — D.3c: TASL-7 loopback health-attestation adapter (small; P0 for the D.3c smoke)

Ruling A on Compute's /health STOP (report 5054b2ca; card compute/20261213-10). Build a tiny adapter process (stdlib only, one file, e.g.
tools/d3c_health_adapter.py): listens on the endpoint the driver uses; GET /health returns {"status": <from upstream /health>, "pid": <upstream
llama-server pid>, "gpu_uuid": <from nvidia-smi for that pid>, "lease_path": <lease file whose holder is that pid>} computed live each request
(never cached, never hard-coded), refusing (non-200) if any fact cannot be established; all /v1/* requests proxied byte-for-byte to
127.0.0.1:8095 (streaming preserved, no body change). Tests: unit tests with a fake upstream and fake /proc / nvidia-smi / lease; refusal cases;
a test that the driver's own `_validate_live_proposer` accepts the adapter's /health given a matching attestation and rejects a mismatched one.
Provide the pin (file sha256) for proposer_identity. Matched suite, worker review; the coordinator routes tier-E (D.3c reviewer). No host access.
