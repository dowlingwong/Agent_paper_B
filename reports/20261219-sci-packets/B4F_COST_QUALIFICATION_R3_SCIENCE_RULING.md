# Science ruling · 20261219-4f-cost-qualification-r3 · REVISE · 19 Dec 2026

Request digest `bbc5bec912c1cad03f73d99bd46c6d1fed73544544f26171c2a7382977758915`.

## Handoff

§4F cost-qualification design draft v3

1. Retain Option A's four specified starts, Latin-square orders, matched resets, disjoint audit blocks and 50 fits/start. Accept compression for timing qualification subject to independent verification of the cited workload records, seed exclusions, deployment and loaded-weight identities, and enforced workload limits. Preserve the conservative component allowances as floors. Add the smallest necessary covering set if verification fails, defaulting to B if needed.

2. Keep one serial A100 job per four-arm start for qualification and production. Obtain explicit authority to raise the start limit. At minimum, 5,615 productive seconds plus the existing 60-second termination allowance requires 5,675 seconds reserved (1.576389 GPU-h). Demonstrate bounded termination even with stalled callbacks. Price any additional operating margin before approval. Splitting jobs requires amended start limits, repeated overhead accounting and matching qualification of the changed production path.

3. Coordinator must rebuild the serial ledger using exact settled charges and outstanding reservations. At the minimum revised bound, projected total engineering caps including 0.84 spent are 7.096 GPU-h for A and 11.775 for B, rounded upward. Reserving every job at its full bound gives 7.146 and 11.875 respectively. Obtain owner approval for the chosen increase. Preserve separate campaign and refit caps and zero retries.

4. Measure and bound all audit CPU overhead, including recovery. Require cumulative admission within 48 CPU-h at the prospective frozen N. At 364 starts, overhead including both reserve units must average at most 6.35 seconds/unit for A or 2.59 for B. Otherwise obtain an approved increase or stop.

5. Reconcile disjoint components against billed occupancy, including startup versus per-arm loading, waiting and partial charges. Failed or truncated qualification cannot establish c. Freeze the conservative measured c and m = min(52, floor(260/(30.8c))) before exposure. Use exactly 7m balanced starts, stopping below m = 2. Rebind roster, exposure, prediction, cost and analysis digests. Preserve the paired estimator, interval, both thresholds and divergence rules.

## Rationale

A balances arm positions and supplies explicit omitted-workload allowances. Cell scaling and equal run counts alone cannot guarantee runtime coverage. B does not resolve the global inference uncertainty. The conservative 0.389906 GPU-h estimate and illustrative N = 147 are coherent, but 5,615 seconds leaves no termination allowance. The quoted engineering caps consequently underreserve liability. The token-rate-only calculation gives approximately 0.276383 GPU-h, retaining N = 210. Neither full-roster CPU margin is established without overhead accounting. At the illustrative 147 starts, ceiling fits including qualification and two reserve units consume approximately 19.579 CPU-h for A or 19.963 for B before overhead. The smaller roster substantially relaxes that constraint.

## Limits

Design only. No execution, release, protected access, budget increase or change to existing priority, pause or STOPs. Retain exact stage ACCEPT, PLAN, technical checks, timing-only access, blind checkpoint separation, durable single-use controls and hash-verified partial recovery. Resolve outstanding R3 pins, allowances, thresholds and divergence definitions before affected operations. No post-exposure resizing or confirmatory power claim.
