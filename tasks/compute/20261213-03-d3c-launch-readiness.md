# compute/20261213-03 — D.3c engineering smoke: launch readiness WITHOUT launch (engineering, read-mostly)

Context: combined coordinator review `review-20261213-d3c-combined-claude` (90b3197e, diff check e06a6d6f). X1/X2 closed; Local fixes X3
(local/20261213-09). The author signs the smoke after X3; nothing runs before that signature and a coordinator launch card.
Prepare so the launch can follow the signature without delay:
1. Host and card: choose the placement for 2 FashionMNIST starts × A0/A2/A3/A5 (8 campaigns) under Q6(a) with max_foreign_processes=0 and
   R1-CARD-SHARE; list candidate cards on Ada/TASL with current occupancy (inventory vs observed, separately). No lease taken.
2. Staging: harness checkout at 100dd560a3819853aebe2d366eca581e0bd3014a (tree 43d9078b) and paper_commit 8d7b1a3e (tree 671e3c26) present
   and verified on the chosen host; environment and model/sidecar digests from the draft's pins checked (read-only hash checks only).
3. M8: GPU-hour tracking for both cards (method + command); 6.2 GPU-h is a reporting threshold only.
4. M9: the exact procedure to regenerate the final-fixture receipt at the launch commit and to run the matched full suite vs base 8d7b1a3e
   (commands, expected outputs, where receipts land). Do not run the smoke or any campaign; CPU-only fixture rehearsals are fine.
5. A draft launch card for the coordinator: attempt root (fresh), output root outside any repo, launch commit rule (X3 tip merged onto the
   draft's allowed additions), stop rules from the draft, report contents (worker success counts per campaign, not just rc).
Report on coord/compute with the readiness table and any blocker with its owner.
