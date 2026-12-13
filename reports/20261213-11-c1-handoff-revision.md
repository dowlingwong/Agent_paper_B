# local/20261213-11 — C1 label-free handoff revised for a clean read-only rerun

for: compute / coordinator

**Task ID.** `local/20261213-11`  
**Base SHA.** `08cec3b168afb93e0e3ceab651cde6465c77f58c`  
**Deliverable branch.** `local-20261213-11-c1-handoff-revision` @ `8ec46e23a790ad02f1298abe3339c2dbe602bb4b`  
**Immutable execution code pin.** `63824c96380b4771e7bde3bff45a56aa063539bb`  
**Review branch.** `review-20261213-11-c1-handoff-revision-record` @ `89939726fca1c580c5d2c4d5b57f42600a548be4`  
**Queue read.** `origin/coord/coordinator` `82e9005068c98d4963e57e9e8f62d7f061f98be1`; `origin/coord/compute` `452d1596c289f70234c7a799b06ef94eaeaa21f6`.

## Result (five lines)

- Replaced the dirty-data-root rerun with a new clean detached checkout at the immutable pin, exact read-only staging of the 576 ledgers and required metadata, and a private read-only mount namespace at the binding's original path.
- Fixed the review-found shell blocker by exporting `OLD`, `NEW` and `OUT` into the quoted heredoc; all four bash blocks and both Python blocks pass syntax checks, and a child-bash regression confirms variable inheritance.
- Recorded the full input inventory and consumed authority drift: original attempt-06 PLAN `4548bd06…` versus pin/current PLAN `99341e1b…`; the diff is additive-only, the consumed `R1-SWEEP1-CLASSIFY` row and sweep-1 authorization hash are identical, and `evidence_classification` passes against live `origin/main`.
- Corrected like-for-like acceptance: only `release.py`/`audit.py` code bindings and the sweep-1 ledger Git-binding HEAD may differ; every ledger blob SHA-1/SHA-256 and all other input bindings must match attempt-06.
- Fresh independent re-review: **FINAL VERDICT: ACCEPTED** for exact candidate `8ec46e23a`. No C1 rate, test/evaluation read, release, remote job or retry was performed.

## Deliverables and hashes

| Item | SHA-256 / commit |
|---|---|
| Final deliverable tip | `8ec46e23a790ad02f1298abe3339c2dbe602bb4b` |
| Immutable execution code pin | `63824c96380b4771e7bde3bff45a56aa063539bb` |
| Review tip | `89939726fca1c580c5d2c4d5b57f42600a548be4` |
| Independent review record | `f415471c87447e5a905c6895f127e0e0bdf67f773a0e2354398b0900efed4782` |
| `COMPUTE_HANDOFF.md` | `a3380d7f470debb4491ab63193399eb80d57994f53d4a5c0fff19a3e24a939c5` |
| `HANDOFF_SYNTAX_CHECK.txt` | `d637448d9255b409bf0719a4ae6237ee3bed3d6dc0fd556156138309d8efffcc` |
| Unsigned rebind draft | `1e3cc239a1a1237550bc18df35d0812a44e942661320503af3e32531909af13a` |
| Byte-identical binding | `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f` |
| Original attempt-06 receipt | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |

## Review trail

The first fresh review of `6f1ce213` returned CHANGES REQUIRED for the unexported heredoc variables and incomplete inventory. Re-review of `27d5975a` confirmed those fixes but found that sweep-1 replay consumes PLAN. Candidate `8ec46e23a` corrects that claim, names every replay input, compares the consumed classification row, runs `evidence_classification`, and pins the sweep-2 collection-count/authorization hashes. The final fresh review accepted the exact candidate.

## Exact next action for Compute

Follow `docs/r1/reports/c1_chain_rebind_20261213/COMPUTE_HANDOFF.md` on the deliverable branch. Use fresh `paper-attempt-02` and `attempt-02` paths; do not reset, clean, stash, fetch or write in `/work/dwong/s2_audit_20261122/paper`. Stage only the named inputs, verify the harness pin, run the single label-free chain command in the private read-only namespace, then run the embedded values-free comparison. Return the receipt and evidence with `for: local`; no scheduler/job ID currently exists for this task.

## What happens next

1. Coordinator reviews and merges the accepted deliverable/review branches; Compute may then take `for: compute`.
2. Compute attempts the label-free check once under the revised handoff; any failed precondition is a STOP.
3. Local fills the unsigned rebind row with the returned receipt and obtains final review; the author decides before any formal C1 read.

**Decided alone:** preserved the dirty tree, added fail-closed harness/authority checks, and made the expected ledger-HEAD difference explicit instead of claiming an impossible byte-identical `input_bindings` match.
