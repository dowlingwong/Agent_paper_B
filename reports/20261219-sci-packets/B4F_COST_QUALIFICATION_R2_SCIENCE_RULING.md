# Science ruling · 20261219-4f-cost-qualification-r2 · REVISE · 19 Dec 2026

Request digest `bda6e95a351035b1113ec666247fbde54798f0a0d5a3d126eea3d2d403f1cd90`.

## Handoff

§4F cost-qualification design draft, revision 2

1. Retain the proposed three starts and orders as a candidate. Before compression, independently verify component coverage for every omitted task, including OpenML training and verification, audit-fit CPU, inference workload and I/O. Establish coverage at the selected starts or supply conservative allowances for missing workloads. Otherwise expand to the smallest verified covering set, defaulting to all seven tasks, or stop.

2. Retain serial A100 production execution, all four arms, matched cleared starts, disjoint audit blocks, resets and 50 audit fits per start. Verify complete deployment and loaded-weight identities, seed exclusions and timing-only access. Specify conservative per-component allowances for unexercised runs, token workloads, forecasts, loading and unobserved arm positions, including zero-observation cases.

3. Reconcile disjoint component totals to billed card time. Include occupied waiting and cold, partial and shared costs exactly once. Compute c in GPU-hours as the sum of four arm-specific component maxima and shared overhead, divided by four. Failed or truncated qualification cannot establish c. Verify the exact audit-fit ceiling and cumulative CPU allowance, including qualification, production, overhead and recovery.

4. Coordinator must reconcile the 3,660-second charge bound with the 1.0 GPU-hour reservation, demonstrate bounded termination and provide a serial admission ledger showing settled spend, outstanding liability and required headroom at every admission. Reprice the verified covering set before requesting an owner-approved increase. Preserve separate caps and zero retries.

5. Freeze c and m = min(52, floor(260/(30.8c))) before scientific exposure. Retain 364 starts at m = 52, exactly 7m with deterministic balanced allocation for 2–51, and stop below 2. Rebind roster, exposure, cost, prediction and analysis digests. Preserve the paired descriptive estimator, interval, both interpretation thresholds and divergence rules. Never resize after exposure.

## Rationale

The inventory establishes three distinct historical maxima, but does not establish independent workload coverage. Climate has lower observed worker demand than credit approval and fewer features than sonar. Equal fit counts do not bound audit CPU. The selected tabular start is not shown to exercise the inference maxima. Three orders leave arm positions uncovered. The displayed seed ranges are disjoint, and the R3 versus r4 workload reconciliation is coherent.

The 0.159131 estimate excludes shared overhead. Adding that alone gives 0.181996 GPU-hours per campaign under the stated all-arm envelope, implying illustrative m = 46 and N = 322. Restricting forecast charges to K/P gives approximately 0.178665 and m = 47 before further allowances. Neither establishes the frozen N. At 364 starts, 18,200 audit fits at the proposed ceiling consume 46.58 CPU-hours before overhead.

The proposed 1.959 GPU-hour increase follows its stated accounting convention, but is not a verified minimum. A 3,660-second charge is 1.016667 GPU-hours. Under the same additive convention, correcting that reservation alone raises the projected shortfall to approximately 1.976 GPU-hours rounded upward. Only the owner may increase the cap.

## Limits

Design only. No execution, release, protected access, budget increase or change to pause, priority or STOPs. Retain exact stage ACCEPT, PLAN and applicable technical checks. Outstanding R3 pin and allowance conflicts, threshold and divergence definitions, blind checkpoint separation, durable single-use controls, stalled-callback termination and hash-verified partial recovery remain prerequisites for affected operations. Invalid endpoints block complete-pair interpretation. Zero actionable disagreements precludes a switching claim. Reduced N has no confirmatory power guarantee.
