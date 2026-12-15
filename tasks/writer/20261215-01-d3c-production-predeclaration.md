# writer/20261215-01 — D.3c production pre-declaration: rebind draft (after Compute's binding table)
Smoke closed (PLAN §10 15 Dec (c) R1-D3C-SMOKE-RESULT; docs/r1/reports/d3c_smoke_20261215/). When Compute posts the production binding table (card
compute/20261213-10, 15 Dec ~06:50 item 2), revise the D.3c production pre-declaration on a branch so every pin points at the final commits and the
smoke-derived requirements (worker reserve ≥ 1,110 MiB; Breakout jax312; reporting line 150 GPU-h, projection 77.68 central; R1-D3C-FOREIGN-SHARE
admission/mid-run rule; bounded monitor retry; release watchdog). Keep the scientific claims, arms, roster and analysis unchanged — flag any place where
the smoke suggests a scientific change as a proposal for the author, not an edit. Report the diff; tier-E follows.

## 15 Dec ~07:55 — fresh Tier-E on R3: REVISE (coord/coordinator reports/20261215-d3c-production-r3-review.md) → R4
Pins verified (41 paper at both commits, 4 harness, watchdog). Mandatory (with Compute supplying values):
1. **Retry rule:** restore R2's affected-unit rerun after an infrastructure loss (consistent with the author's R1-CARD-SHARE: "the same run is attempted
   again in a new attempt directory"), NOT halt-and-rerun-all-144; make §6 (reissued calls) consistent with §8.4. Mark it "pending author confirmation".
2. **Pin the proposer:** model id, GGUF/file sha256, llama.cpp build/commit, server flags, decoding params, response schema (from the smoke attestation).
3. **State the controller sigma rule** (local = structural = per-node sigma; delta_n = 0 as in the smoke driver) so the production driver cannot change it.
4. **Production driver as a named gate before signing:** list what must change from the smoke driver (task roster, attestation age > 24 h for a multi-day run,
   the 600 s LLM transport timeout vs "no read timeout" — reconcile the text with the code or change the code).
5. **Projection incl. audit runs:** Compute recomputes; if the stress case exceeds 150 GPU-h, say so (reporting line stays max(150, projection)).
6. **Watchdog:** bind its final hash only after the matched suite passes; Compute fixes the heartbeat/liveness (no stale heartbeat outliving the wrapper),
   non-blocking server (threaded or per-request timeout ≤ 20 s), release within 60 s.
Three new wordings need the author (I have asked): per-task fallback prior; "cannot isolate the value of reading an edit"; analysis of campaigns that saw
another user's process. Keep them marked "pending author".

## 15 Dec ~10:45 — author rulings received (PLAN §10 15 Dec (d) R1-D3C-PRODUCTION-AUTHOR-RULINGS on main)
All four "pending author" items are decided: affected-unit rerun (R1-CARD-SHARE); keep the per-task fallback prior and the "cannot isolate the value of
reading an edit" wording as in R3; card_to_itself=false campaigns analysed with all others + a sensitivity analysis excluding them. Remove the "pending
author" markers, cite the row, make §6/§8.4 consistent; fold in the classification fix (b5b223c1) and the missing first-campaign STOP fields → R5. Report.

## 15 Dec ~13:55 — integrated Tier-E REVISE → R6
(a) Recovery wording: the unit is the interrupted campaign plus its audits; verified completed campaigns are kept as immutable inputs; remove "reissue a
single lost operation". (b) Pre-specify the sensitivity analysis excluding card_to_itself=false campaigns: estimator, interval, minimum pairs, and what is
reported if too few pairs remain. (c) Audits: shared-card audit timeout/OOM = infrastructure loss. Keep all else; report the diff.

## 15 Dec ~17:25 — integrated Tier-E REVISE (narrow): prepare R7 after Local's next tip — signal-handled STOP + operator reconciliation record; heartbeat
freeze-then-stop rule; coordinator-signed escalation for a second loss on one campaign; two-host binding (port equality, TASL-7 attestation, live /health);
max_tokens 4096; resolve §8.3/§8.5 as the reviewer's new section recommends (coord/coordinator reports/20261215-d3c-production-r3-review.md).

## 15 Dec ~21:30 — integrated Tier-E ACCEPT WITH CHANGES on the code; R8 after Local's next tip: name the allowlisted infrastructure loss types
(proposer health lost, monitor lost) and the coordinator-signed reclassification record; symlinked/malformed freeze marker → STOP; bind the Linux matched suite.
Include the 150 GPU-h reporting line and the audit-inclusive projection (central 111.54 both leases) in the text I report to the author before signing.

## 16 Dec ~00:45 — routing change (R1-SCIENTIFIC-AUTHORITY): the D.3c production stage needs a Science Review stage decision on the exact R8 + launch
commits, not a coordinator signature. Keep R8 as a draft; when Local's code and the Linux receipts are final, report commits; I submit one `stage` case.
