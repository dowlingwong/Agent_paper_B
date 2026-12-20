# Science ruling · 20261220-4f-isolation-reassessment-r2 · REVISE · 20 Dec 2026

Revision 2 of the isolation reassessment, on changed inputs only (Compute DESIGN_146, b98533bb6). Request digest `d2814aba75778fe95dd257ac3eb886c938fd33c7937993365e516b236ad78c00`.
- **W2(a):** ACCEPT in principle; REVISE the fault schedule and measurement contract.
- **W2(b):** a monotonic or clock-bound safeguard is needed, and it is a protocol change.
- **W2(c):** **both long GPU proofs are retained.**
- **W1:** the serial gate is ACCEPTED conditionally.
- **W3:** ACCEPTED with amendments.

## Handoff

Science draft · 20261220-4f-isolation-reassessment-r2 · changed inputs only

W2(a) — ACCEPT the two full-duration Ada CPU tests in principle. REVISE the fault schedule and measurement contract before freezing.

1. Retain one isolated test per watchdog, T=30,579, F=t0+30,583, R=30,604. Require the active watchdog to reach its deadline branch with a live workload. The proposed leader exit at F−0.2 and host kill at F−0.5 can preempt that branch. Exercise those races separately with trigger-specific expectations. Retain launcher loss at +3,600 and re-sessioning at +7,200. Verify the actual interpreter stall, descendant identities, containment after reparenting and continuous lock ownership through attributed release. Parallelism requires genuinely independent permitted lanes. Otherwise serialize.
2. Pin production monitoring load and deployed dependencies. Verify the disabled path stays inert. The independent observer must survive controller loss without helping termination. Use timestamped send, handler and exit evidence with bounded measurement error. One-second disappearance observations cannot establish 0.5-second delivery, distinguish KILL or exclude transient descendants. Require handler acknowledgments only from responsive members. Independently establish signal targeting, escalation and death for ignoring or stalled members.
3. Adopt these prospective limits per deadline run. TERM issuance within F+[0,1] s and elapsed [30,583,30,584] s on the anchored monotonic clock. Responsive delivery within 0.5 s of send. Three empty scans by F+5, exactly one durable settlement by F+21. No additive grace beyond those deadlines. Demonstrate that the escalation sequence can meet them. Retain wake-up p99 ≤0.25 s, maximum ≤1 s and gap ≤5 s across scheduled observations, with actual watchdog timing distinguished from recorder timing.
4. Retain maximum absolute REALTIME-minus-RAW offset change ≤0.5 s and the >10 ms one-second offset-change flag. This measures relative drift. Require bounded sampling skew and independent clock-step and synchronization evidence. Report RAW elapsed directly using the signed offset change. A step, missing critical evidence or unresolved timing precision is INCONCLUSIVE and cannot pass. Preserve any observed safety failure regardless. No retry.
5. ACCEPT T=95/F=+99/R=120 per path as rehearsal only. Compress all fault onsets explicitly, including the stall. Preserve contact spacing. Compute owns the inactive payload, fault evidence and frozen tolerances. Local checks deployment and isolation. Coordinator reconciles lanes and attempts. The long pair costs 61,208 aggregate elapsed seconds, zero GPU-s without card reservation, with recorded engineering time outside the audit cap.

W2(b) — The current wall-clock implementation can be tested as deployed. For an elapsed-duration containment guarantee, require an independently enforced clock bound or a monotonic deadline safeguard. The supplied record establishes neither. Preserve the sealed UTC cutoff, carry original elapsed anchors across controller loss, account for suspend and fail closed on clock disagreement. Test backward and forward steps and slews. Changing deadline logic is a frozen protocol change requiring assessment of the changed binding before use.

W2(c) — Retain BOTH long GPU proofs. One 30,604 GPU-s proof becomes defensible only if all residual lifetime uncertainty is demonstrably common. Establish path-specific age independence through matched target-GPU termination traces for both paths and verified implementation bounds or equivalent aged evidence covering ownership, signal order, reparenting, context holders, escalation and release. Establish lease survival, exclusion, mapping, billing and failure recovery independently. Preselect the conservative residual path. Require live CUDA and busy evidence at F−5, TERM at F, empty by +5, drain by +15, attributed release by +18, settlement by +21 and subsequent idle. Zero requires equivalent aged evidence or verified duration independence for every GPU-specific dependency. Short W1 observations and CPU passes alone establish neither reduction.

W1 — ACCEPT the serial gate design conditionally. Preserve 01c→02c→3b→4b→5b→6b, all listed checks, fresh single-use admission and exclusion through written hand-back. For a guaranteed six-proof window, check all remaining R, outstanding gate bounds, contact spacing and hand-back at each admission. Measure the proposed bounds on target before relying on them. Replacing the Coordinator receipt changes the protocol and requires explicit amendment. Retain existing receipts meanwhile.

W3 — ACCEPT with amendments. Inherited fixed sizing is non-timing only where independent of measured runtime and completion. Runtime-derived coverage, projection, pricing inputs, deadlines, component and matched-mean gates remain exclusive. Pricing arithmetic is portable. Treat live functional checks as timeout-exposed, including the 600-second cutoff. Trace K's worker_seconds_used and input_hash and any propagation into P. Sharing requires separately bounded checks with identical decision-effective inputs, outputs, eligibility and failure dispositions across baseline and admitted contention, including asymmetric delays and boundary races. Preserve symmetric timing invalidation. The unsplit jobs remain exclusive at 34,870 GPU-s before overhead. No saving established.

## Rationale

The proposed early exits can bypass both deadline tests, and the recorder cannot establish every proposed signal or clock criterion. CPU survival cannot establish aged CUDA teardown or eliminate path-specific lifetime effects. The reconciled proof balance is 63,318.746 GPU-s against 63,228 reserved at R, leaving 90.746. A fully billed 3,220-second W1 window plus both long proofs requires 64,428 GPU-s, a shortfall of 1,109.254 before long-proof overhead. Coordinator must resolve billing or funding before that window is eligible.

## Limits

Design assessment only, confined to the four supplied pins. Reported tests, deployment, clock behaviour, billing and administrative enforcement were not independently verified. TASL-7 remains unqualified for exclusive GPU work. No transfer to TOpAS. Preserve the owner pause, existing STOPs, consumed attempts, zero retries, §4A protection and all unchanged holds. No contact, execution, protocol amendment, spending, protected access or release authorized.
