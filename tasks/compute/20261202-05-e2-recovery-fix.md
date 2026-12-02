# compute/20261202-05 — E2 route recovery: diagnose and fix the brief-loss preflight failure (Paper B first; short rounds)

Preflight STOP (round 20261202-06): after killing the Mac `-L 127.0.0.1:18095` leg at 04:28:44Z the supervisor restarted a local hop (`restarting`
04:28:54Z) but the two loopback legs did not re-verify; it revoked at 04:29:16Z (`route did not recover within 20 s`) and the watcher revoked at 04:29:02Z.
1. Diagnose from the supervisor/watcher logs, one short step per round: whether the `-R` leg (Mac→deepthought2) also died or held a stale listener, whether
   the re-verification probe runs too early or against the wrong endpoint, whether the watcher revokes before the supervisor's window ends (watcher 04:29:02Z
   < supervisor 04:29:16Z), and whether 20 s is enough for an ssh hop to re-establish.
2. Propose the minimal fix (supervisor and/or watcher; coordinate any runner-side change with Local), with independent review; keep "ambiguous calls and
   persistent loss end the attempt" unchanged; any change to the 20 s window is stated explicitly in the reissue note for the author.
3. Re-run the label-free failure-injection preflight (brief loss recovers; persistent loss STOPs cleanly). No pilot job.
**Paper B first:** G.5 status and report first every round; at most one E2 step per round; never exceed the CLI limit.

**Update 08:55 (coordinator):** the reviewed fix is on `main` `f3dc7fe1` (R4 ACCEPTED WITH MINORS; full suite clean apart from known flakes). Next, in idle time and
one short step per round: re-run the label-free failure-injection preflight from that commit (brief loss recovers; persistent loss STOPs cleanly), record +
review. Then Local renders the exact a02 note for the author. Paper B first.
