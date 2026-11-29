# compute/20261130-01 — E-INT bounded cap check (R1-PAPERC-EINT-CAP-CHECK, `main` `287204154`)

On one separately verified empty Ada card (not card 7, which D.3a a02 holds), same model, ordered targets, native allocator and staging receipt as the
shape record: context 1536; caps 2176 and 2208 MiB; two fresh two-update processes per layout (B alone, A+B) at each cap, seed 61005 (8 attempts). A cap
qualifies if both B attempts OOM and both A+B finish. Confirm the highest qualifying cap, if any, with all four cells at seeds 61006 and 61007 (≤ 8 more);
a replicated boundary needs baseline, A and A+B to finish and B to OOM on both seeds. Infrastructure failures → inconclusive. Record + review; report the
verdict (replicated split / cap-sensitive unreplicated / no split) and the GPU-h. Yield to D.3a and any P.4 run.
