# Science ruling · 20261220-4f-clock-map-review · ACCEPT · 20 Dec 2026

The ruling on Compute's clock map (T1, W1) and on Local's clock-derived K input. Request digest `0d5beaa19396c33bbb17629d3c78e43064b4421b6e6434d3c8f92612887bc77b`.

## Handoff

Draft §4F clock-map ruling · 20261220-4f-clock-map-review

T1. Adopt the correction prospectively on the default path at the next authorized change. For clean confirmed release, charge max(telemetry-inclusive sample, cards × (confirmed release time − started_at)). Retain both measurements and release evidence. Verify exactly-once settlement, including service teardown, telemetry dominance and deadline crossings. Preserve conservative stopped, uncertain and unconfirmed charges. The 3,660-second default liability bound grants no extension of the 3,600-second watchdog. Carry cumulative charges and original ladder deadlines across segments. Unheld waiting consumes deadline slack. Leave every existing charge, receipt and engineering ledger entry unchanged. Identify the accounting version when comparing costs or establishing headroom.

W1. Preserve the outer 600-second per-call cutoff from before fork through result persistence, excluding proposer waits. A worker expiry is a charged arm STOP (limit_hit), without retry or failed-trial substitution. Preserve earlier and wider STOPs. Document the later inner timeout as a shadowed safeguard and leave it unchanged. Compute should check just-before, at and after expiry, including delayed parent handling and competing completion, to establish that an expired call cannot escape STOP classification.

K. Local must trace worker_seconds_used and input_hash through the real controller, including indirect effects on prompts, caching, randomness, selection and eligibility. Retain raw differences. Require repeated uninterrupted, zero-pause and fresh-process split comparisons under controlled timing perturbations. Exclude clock variation from scientific comparison only after demonstrating noninterference. A decision-effective value must match exactly at every corresponding decision. Otherwise block equivalence and require prospective Science review of any deterministic replacement on both paths. Keep physical accounting and deadlines live.

## Rationale

Omitting occupied teardown understates resource use. Earlier outer expiry establishes deadline priority, but timer ordering alone cannot prove every completion race. The observed K hash variation leaves a possible timing-dependent change to the paired K–P comparison unresolved. Scripted agreement cannot clear that risk.

## Limits

Design assessment only. The supplied criteria and map support preserving these semantics. The underlying code, separate frozen protocol, claimed 905-pass receipt and deployed behavior were not independently verified. CPU fixtures establish no GPU or real-controller equivalence. Retain the owner pause, existing STOPs, caps and required technical and Science checks. No execution change, spending, access or release authorized.
