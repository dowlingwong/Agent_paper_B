# compute/20261206-05 — Exp 3 (proposer pilot, mlab_cifar10): servers + paired campaigns — owner Compute, PRIORITY 2

Runbook §2 "Qwen4 and Kev priority experiments (6 Dec 2026)" on `main` `1171f19f` (author-directed, 6 Dec). Development data and independent resources only; this card approves no other pending item and changes no canonical plan. Resources: do NOT use deepthought2 GPUs (the signed Paper C fork holds card 0; card 1 is foreign) and keep TASL-2 free for the T1 train/dev rerun when the author signs it (that run is short and goes first on TASL-2 only).

**First runnable action (now):** identify independent resources for two proposer servers (Qwen4-35B-A3B and Gemma 4 31B with matched settings) and
the CIFAR-10 workers; record availability and a cost/time projection; smoke-test both servers once provisioned (can share the Qwen4 server from
compute/20261206-03 if the settings match and Exp 1 is not starved). **Blocked for collection on:** local/20261206-06's accepted spec.
**Acceptance:** launch record and final sealed results with audits, per-arm calls/runs/tokens/wall time; independent review.

**Update 6 Dec 14:05:** the Paper C fork finished and is sealed (merged `90af5eba`); deepthought2 L40S card 0 is free and may now be used for Qwen4 (card 1 stays foreign — do not touch). Prefer the host that is ready first.

**Update 6 Dec 14:45:** the Exp 3 spec is accepted and published (`main` `03f9b247`: `docs/r1/proposals/qwen4_cifar10_pilot_20261206/` PROTOCOL.md, SPEC.json, validation_only.patch; `r1/scripts/qwen4_cifar_pilot.py`; review ACCEPTED WITH MINOR @ cee53b2a). Collection is now unblocked: run it exactly per SPEC.json on independent resources once both proposer servers pass their smoke test.

**Update 6 Dec 18:20:** STOP at the pinned sandbox mount defect is routed to `local/20261206-11` (dev-only patch fix + re-pinned SPEC revision). After its acceptance and publication, rerun from a fresh preflight and smoke with a fresh attempt ID; keep the a1 scene preserved.

**Update 6 Dec 19:20:** the sandbox fix and re-pinned SPEC are published (`main` `282b8574`; fix ACCEPTED @ eee82412; coordinator: `test_qwen4_cifar_pilot.py` 7/7 with the pinned harness repo). Rerun now: fresh preflight, both server smokes, fresh attempt ID, exactly per the re-pinned SPEC.json; keep the a1 scene preserved; commit every manifest-listed file with `git add -f`. This rerun goes before compute/20261206-09.
