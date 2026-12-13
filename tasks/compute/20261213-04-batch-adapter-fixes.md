# compute/20261213-04 — batch adapter: fix tier-E blockers B1–B6 (after compute/20261213-03)

Coordinator tier-E review: `review-20261213-batch-adapter-claude` @ 0ca773112b98ffb1ccae92b4494e05e6eb1e2002 —
docs/r1/reviews/BATCH_ADAPTER_TIER_E_REVIEW_20261213.md + probe file BATCH_ADAPTER_TIER_E_PROBES_20261213.py.txt (21 probes; each finding
reproduces). Verdict CHANGES REQUIRED before production; batch tests 100/100 and matched full suite 0 new IDs (inert code).
Base: `compute-20261213-02-batch-host-adapter` 21a47d9e. Fix, each with a regression test derived from the reviewer's probe:
B1 streak by manifest order, not completion order (monitor.py:223-240): store each root's first-attempt outcome; check adjacent roster pairs;
   implement the out-of-order gap rule (reference: tools/check_paired_batch_protocol.py:77-78, 96-100 on 461c572e).
B2 no retry without reconciled charges and adapter-verified terminal evidence (monitor.py:257-268, 306-321; the lost-ack path).
B3 ssh failure ≠ absent (adapter.py:494-496): report unreachable/unknown; respect the claim and launched.json (adapter.py:320-324);
   use `tmux has-session`; ssh timeouts (monitor.py:565-572).
B4 fence: heartbeat/epoch check immediately before submit and pass the writer epoch to the adapter (monitor.py:353-380); scan_orphans must
   poll earlier attempts and freeze if any is not verifiably absent (monitor.py:468-471).
B5 exclusions: resolve paths (symlinks) before the allowlist (manifest.py:336-342); refuse broad roots (e.g. "/"); clean environment for the
   unit child with no repo on PYTHONPATH (adapter.py:301, wrapper.py:225); coordinator-pinned script hashes.
B6 cancel must not trust a unit-writable PID (adapter.py:385-404): verify ownership token + process identity before signalling.
Minors where cheap: conflicting receipts halt the stage; scientific failures get a receipt (no retry, no freeze); one lane per card per tick,
set CUDA_VISIBLE_DEVICES, probe GPU on the remote host, post-spawn occupancy; disk/caps per BATCH_EXECUTION §2; batch boundaries + batch receipt.
Matched suite, fresh worker review, report. The coordinator re-runs the same tier-E reviewer. Not before: production use of any kind.
