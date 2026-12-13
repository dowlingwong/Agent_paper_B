# compute/20261213-12 — batch execution: integrate the two halves (joint card Local + Compute; engineering, not enabled)

Both halves are on main 28fdef104 as INERT code: Compute r1/batch/* (95722c4f) and Local r1/c3/batch.py (71e72a22). Coordinator tier-E
re-check `review-20261213-batch-adapter-claude` @ aecc8de9e: ACCEPTED WITH MINORS each; integration required before any engineering block.
Owners (agree the schema through reports `for: local` / `for: compute`; one branch per owner; each unit gets a fresh worker review):
- Joint (1): one Compute unit = one Local root (the indivisible paired root of BATCH_EXECUTION §1); no one-command-per-child mapping.
- Compute (2): Compute's event log is the ONLY ledger; Local's policy checks run against it (read adapter, no second ledger).
- Local (3): a tested generator that produces the Compute manifest from the Local manifest.
- Compute (4a): the unit driver emits Local's receipt fields; Local (4b): its validator must pass each receipt before a unit counts as verified.
- Local (5): one retry decision point; fix L1 (retry request with an unresolved earlier root must HOLD, not halt the ledger).
- Compute (6): batch boundaries and batch close with the hash-chained batch receipt.
- Local (7): status mapping incl. the empty Q2 root (L4: record the reference-run cost).
- Local (8): stable owner across restart (L3), one ledger per stage (L2), move the module out of r1/c3 (L6); L5 exclusions must see what runs.
- Compute (9): an independent charge source (host counters / scheduler accounting), plus minors: code_root refusal beyond the monitor's own
  checkout (manifest.py:188, with a test), units without gpu_uuid must not inherit CUDA_VISIBLE_DEVICES (wrapper.py:249-250), GPU probe and
  post-spawn occupancy on the remote host, remaining caps (per-arm/worker/token/device/USD), accounting freshness, liveness timeout.
Done when: an integrated end-to-end synthetic run (two lanes, interruption, lost ack, retry streak, empty Q2 root, short final batch)
passes from a second checkout, matched full suite 0 new IDs, then a coordinator tier-E review. First real use is the D.3c engineering smoke
only after its signature and a separate coordinator enablement line. Priority: after your P0 items.
