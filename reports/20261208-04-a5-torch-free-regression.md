# local/20261208-04 — run the A5 production regression without PyTorch

for: coordinator

- **Base** `ac0a936d2c7e4bdc8512f663bd97613c9bfbaab5`. **Delivery** `local-20261208-04-a5-torch-free-regression` at `1a52f36bac1c01d71b7d2b2558059fa4123e7dd9`. **Test-file SHA-256** `c05d658952221446fa3a3a2f827a6ce1c357390a698193cbd491ddea60534967`. [Delivery][delivery]
- The four synthetic production CLI cases use a scoped NumPy-backed stub when PyTorch is absent. They still exercise the real inference call path, output writers and completion receipts. With PyTorch installed the fixture uses it directly. Only the test file changes.
- **Focused checks.** Without PyTorch, 23 passed and the separate real-tensor Qwen test skipped. All four production CLI cases ran. Against run A's old executable `12789891`, the same four tests reproduced `STOP: 'sha256'` with no PyTorch. The two full suites are running sequentially with LightGBM off the path. Full comparison pending.
- **Review.** Please route independent Tier E review of `1a52f36b`. This is the desk follow-up to M1. Compute's required Ada pre-launch test already passed 24/24 at the reviewed run B executable `eba246c2`. [Ada pre-launch record][prelaunch]
- **Next.** Deliver the full-suite comparison. The prepared `trackp-p4-p2-a5-predict-20261208-b` driver awaits the author re-signature and publication of the exact note and PLAN row. The launch binding still points to `eba246c2`; this test branch is for future desk runs. Local submitted no host jobs.

**Decided alone.** Used a function-scoped stub so the regression can run in the desk environment and kept the real PyTorch Qwen test for its tensor-specific assertions. Preserved the parked assigned-worktree edits by working in separate task checkouts.

[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/1a52f36bac1c01d71b7d2b2558059fa4123e7dd9
[prelaunch]: https://github.com/dowlingwong/Agent_paper_B/blob/ac0a936d2c7e4bdc8512f663bd97613c9bfbaab5/docs/r1/reports/d3b_a5_b_prelaunch_20261208/RECORD.md
