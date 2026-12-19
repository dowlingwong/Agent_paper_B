# Science ruling · 20261219-4f-cost-qualification · REVISE · 19 Dec 2026

Request digest `65d7bb7bf14f01be4f2e12425da1de746ffc0ef719b3ae02c0a044f15f4832be`.

## Handoff

§4F cost qualification design draft

1. Require real-path qualification before freezing c and N. One or two arbitrary development starts are insufficient. Before timing, inventory all seven T0 tasks by training, verification, audit, inference and I/O demand. Default to one high-demand cleared development start per task, all four arms per start (28 campaigns). Permit a compressed qualification of one or two starts only if independently checked workload bounds cover every omitted task and cost component. Select the smallest covering set prospectively, breaking ties by fixed task and start IDs. Otherwise retain all seven or stop.

2. Pin the qualified A100 configuration, production executor, model and refit loading path, concurrency, job packing and arm orders. Use matched development starts, disjoint from all 364 reserved starts and their audit seeds. Exercise all four arms, resets, verification, ten common audit seeds and 50 audit fits per start, staging, copies, persistence and retrieval. Cover the 20-run, 80-call and 80-forecast limits through actual workload or conservative bounds on unexercised work. Preserve seals and use cleared timing equivalents only where their cost equivalence is established. Expose timings alone to the sizing decision.

3. Measure summed billable card-hours in nonoverlapping components. For each arm sum component maxima across qualified workloads, including conservative allowances for uncovered work and order effects. Add shared overhead once per four-arm start using conservative production packing, including cold and partial jobs. Divide by four to obtain c. Count occupied waiting time and simultaneous cards correctly. Use maxima, no fitted quantile. Check audit CPU separately against 9.21 seconds per fit and 48 CPU-hours including applicable overhead. A failed or truncated qualification cannot establish c.

4. Freeze c and m = min(52, floor(260/(30.8c))) before exposure. For m = 52 retain 364 starts. For 2 ≤ m < 52 use exactly 7m starts, equally allocated with balanced arm order, under the original deterministic seed ranges. Rebind and verify roster, exposure, cost, prediction and analysis digests. Retain the descriptive paired estimator, interval and both interpretation thresholds. For m < 2 stop for redesign. Never resize after exposure.

5. Coordinator must verify remaining allowances and reserve worst-case charges before qualification. If coverage cannot fit, stop and redesign within cap or escalate a budget increase. No borrowing, discretionary retry or substitution of scientific starts.

## Rationale

The r4 fixture omitted material production costs. Its c cannot establish affordability. At that rate 28 campaigns alone project to 1.58 GPU-hours against the stated remaining 1.16, so full coverage is not yet demonstrated feasible. Reconcile R3's 207.52 GPU-hour projection with the 90.37 buffered GPU-hours implied by r4 at N = 364. Retaining 364 requires c ≤ 0.16233766 GPU-hours per campaign. Observed maxima provide a conservative planning estimate, not a guaranteed upper bound. Live admission and bounded termination remain essential.

## Limits

Design draft only. No execution, protected access, release or change to the owner pause. Keep §4A priority, separate engineering, refit, campaign and audit caps, and all existing STOPs. Before affected operations, resolve R3's effective pins and allowance conflicts, threshold and divergence rules, loaded-weight and blind checkpoint separation, durable single-use controls, scheduler termination under stalled callbacks and hash-verified partial evidence recovery. Retain exact stage ACCEPT, PLAN and technical prerequisites. Preserve failures, agreements and legitimate stops. Invalid endpoints block complete-pair interpretation. Zero actionable disagreements precludes a switching claim. Reduced N carries no confirmatory or power guarantee.
