# local/20261213-16 — P0 gate: fix the §3.3 template sweep-1 table (tier-E B1) before step-5 attempt 2 — FIRST

Tier-E re-check `review-20261213-gate-wrapper-claude` @ c0e3440e: the T1 δ_n fix (829a709d) is correct, but the plan §3.3 template passes the
arms v3 table `c3_features_v3_20261115T232007Z` (proposals.jsonl d0048567…) for sweep1, while the committed sweep-1 test receipt binds
b713c423… = the sealed table `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table` used by both sweep-1 releases. The new preflight
would refuse ("sweep1: inconsistent table or partition inputs") and consume attempt 2. Fix on your -13 branch: point table_dirs["sweep1"]
at the sealed table (after Compute's read-only hash confirmation, compute/20261213-15) or make the wrapper accept the arms-frozen sweep-1
table pin — choose the option that matches what the receipts and the arms-frozen record bind, and explain. Add a test that ties EVERY
template table/receipt path to its pin (no stub of that check). Also: "$PY" in the three capture lines and utility; the attempt-02 sequence
(exclusive ATTEMPT.json recording attempt-1 hash 7e7028f6…). Never edit the 11 pinned files. Focused + matched suite + worker review; report.
