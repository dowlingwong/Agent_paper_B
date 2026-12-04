# compute/20261204-02 — Paper C A/A: Paper B-safe window check + inert preflight (behind the T1 release)

R1-PAPERC-AA-REFERENCE-A; adapter, exact unsigned runner and inert preflight merged on `main` `a8cda194` (tier E ACCEPTED at `7840e31c`,
Code-Commit `075af61f`, spec `docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json` sha256 `b6985e0d…d687`).

Priority: the T1 release (once the author signs) comes first; run this only when it cannot delay any Paper B work. Check a Paper B-safe window on
deepthought2, then run `paperC/src/paperc/e2_aa_run.py --preflight` exactly as the review's operator note says: from a clean detached checkout at
`075af61f` (bind() requires HEAD = paper_commit), with the `7840e31c` spec bytes supplied by path from outside that tree. Inert: no attempt roots, no
manager call, no collection. Record a preflight report with the `Code-Commit`, `Spec-SHA256` and `Attempt-ID: 20261204T0000Z-aa01` lines that
`authorize()` checks, on branch `compute-20261204-02-aa-preflight`, and ask the coordinator to route its review. Local then renders the exact launch
note for the author's signature.
