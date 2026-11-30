# compute/20261130-13 — D.3a terminal audit: confirm the deepthought CPU window ahead of time

D.3a's audits run on deepthought CPUs (d3a note: 16 workers, at least 10 of 40 cores free, `cotenancy.log`, the four R1-SWEEP2-B2-GO conditions).
(1) State exactly what remains to audit and when: per-chunk audits already done vs the terminal audit after chunk 49; the projected start (chunks 24/49
at ~10:27 → about 25 remaining at the observed rate) and duration. (2) Check now that the window will be free: deepthought load, co-tenants, and any
Paper C use — C(a) is moved to deepthought2 (R1-PAPERC-A-DT2); C(b)'s workers would run on deepthought and **must not overlap** the D.3a audit window.
(3) Record the reserved window in your report so the coordinator can publish it as C(b)'s exclusion. Keep the standing G.5 and D.3a monitoring.
Priority: with the next monitoring round.
