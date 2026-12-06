# compute/20261206-10 — P.4 phase 2 (A5): Ada label-free metadata preflight (Paper B; after the Exp 3 rerun has the Ada GPUs it needs)

Desk package merged on `main` `5f69f8fc` (`docs/r1/proposals/trackp_p4_phase2_20261206/` DATA_SPEC.json sha256 a978eb5e…, GRID_AND_PREFLIGHT.md;
unsigned stage note `docs/r1/authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261206.md`; tier E ACCEPTED @ 0eee591c). Run the bound final
Ada label-free preflight exactly as GRID_AND_PREFLIGHT.md specifies (intended code + data-spec hashes, the guard after `neg_inf` integration,
token/fit/memory capacity measurement), no training, no label read beyond what the preflight is authorized to open. Do not take Ada GPUs the Exp 3
rerun needs; Exp 3 goes first. Deliver the preflight record with all three receipts and the T1 publication flags; independent review; then the
coordinator brings the stage note (priced at 203.25 step GPU-h, 254.07 with the 25 % allowance) to the author.

**Follow-up (6 Dec 19:55, low priority):** review m1 — commit the bound job's own evidence (`final-preflight.stderr`, `status.txt`, the wrapper/command, the staged release-folder listing, Ada paths of the spec and receipt); m2 — give `evidence_unsigned_launch` its reason needle in the driver (record only; do not rerun unless cheap); m3 — cite `guard_driver.py` and its hash.
