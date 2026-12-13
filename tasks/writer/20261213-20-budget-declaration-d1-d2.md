# writer/20261213-20 — budget pilot declaration: fix D1/D2 from the review (next)

Review: `review-20261213-budget-design-claude` @ 4aea6e2f8 "Declaration review 13 Dec" (CHANGES REQUIRED on 101c6855). D1 signature form:
`signed_by: coordinator (R1-COORDINATOR-EXPERIMENT-AUTHORITY)` + `signed_utc`; PLAN row marked "(coordinator, under …)"; a line on what stays
with the author; planning_base ≥ 80431e48f. D2 cost rule: replace the impossible measured whole-roster bound (worst case ≈ 73.6 s/run ≈ 103 h)
with (a) expected all-in cost from non-evidence trials ≤ ~32 GPU-h, (b) admit a root only if spent + in-flight reservations + that root's p99
reservation ≤ 65 GPU-h, (c) immediate STOP at 65. Add one whole-root re-attempt for a classified infrastructure loss (single, allowlisted, per
BATCH_EXECUTION §4). Placement: Ada RTX 6000 only for proposer + Kev sidecar (one card per lane, two lanes); TASL 4090 at most CPU workers;
audits on deepthought CPU (~2.5 CPU-h, outside the GPU ceiling). Add a table of every <pin> with its owner (Local -15 / Compute -13 / coordinator).
Report; same reviewer re-checks.
