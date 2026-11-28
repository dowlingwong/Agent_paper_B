# compute/20261129-04 — E-INT: stage the pinned inputs on Ada and return the binding receipt (R1-PAPERC-EINT-CENSUS)

Local's desk binding is on `main` `2afd8b21` (`paperC/docs/PAPERC_EINT_ADA_BINDING_20261129.md`, smoke and development binding drafts under `paperC/census/`,
review ACCEPTED for desk preparation). On Ada as `zli538`, after checking for prior receipts: run the staging block exactly as written to emit **only the
binding metadata** — the interpreter/environment receipt, the three seed-specific initial-parameter digests and the common development validation-target
digest — sealed, and return the receipt (branch + report). No GPU training, no census run. Use an empty card from 3–7 under the per-card lease only if
the staging block needs a device; P.4 (when it relaunches) and D.3 have priority on Ada. Local then fills and reviews the exact smoke spec.
Priority: after `compute/20261129-01` (D.3a production records) and alongside `compute/20261129-03` when that becomes ready.
