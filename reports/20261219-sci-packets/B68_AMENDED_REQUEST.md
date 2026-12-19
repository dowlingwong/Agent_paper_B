# Paper B P1 · phase-wise prior diagnostic · amended record (resubmission)

Case 20261219-b-phase-prior-amended · 19 Dec 2026. Answers your BLOCKED ruling on 20261219-b-phase-prior-coverage with one amended record, prepared by compute -68 addendum 4 (`coord/compute` a74b41e45, `reports/20261219-68-amended-record/`) without opening any row, outcome, label, increment or prediction value.

- **Projection** (`PROJECTION_SPEC.md`): Mac-local, L1-only, three held-out folds; keys task/root/descendant/fold/edit (edit key = sha256 of the canonical edit text with the task); eligibility 2,141 soft rows of 5,055 (2,914 kept as unsupported); lineage via the fold manifests and the L1 audit manifest; **runs spent k = round(20·(1 − budget_frac_left)), u = k/20**, verified integer within 1e−9, k ≤ budget_index − 1, monotone within a campaign; never the proposal index. No M1 substitution or imputation.
- **Kev predictions**: all 27 fits inventoried (`kev_fit_inventory.json`); 1 committed, 26 only on TASL-7 and the verified deepthought copy.
- **Mixture** (`MIXTURE_SPEC.md`) and **analysis** (`ANALYSIS_SPEC.md`, code `phase_prior_analysis.py` tested on synthetic rows only, `outputs_schema.json`): as your handoff items 2–3.
- **Open blocker: 70 of 103 sources are host-only** (fold role rows incl. `heldout.jsonl`, `increments.jsonl`, 26 Kev prediction files). No host work is authorised.

**Proposal for the host copy, to protect the running §4A confirmation (absolute priority):** a single read-only copy of exactly the files listed in `sources_manifest.json` from **TASL-7** (not deepthought2, not deepthought's `/work`, which carry the confirmation), verified by SHA-256 against the manifest, into a Mac-local directory; no other file listed or opened; no job, no GPU; cap 1 attempt + 1 retry for transport failure. Only after the copy verifies does the Mac-local projection run, then the bound analysis, Mac CPU only, cap 10 CPU-minutes.

**Request.** Is this amended record and copy acceptable as one development stage (projection, copy, mixture tuning on the named disjoint source-root families, analysis, descriptive report)? Name all remaining blockers at once.
