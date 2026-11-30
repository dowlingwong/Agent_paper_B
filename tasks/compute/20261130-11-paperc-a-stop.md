# compute/20261130-11 — Paper C (a) STOP: seal check, cause and a fix proposal (no relaunch)

Facts (coordinator, deepthought, 10:22–10:42 CET): attempt `20261130T0925Z-a01` ran 16 workers; load average reached **133 on 40 CPUs**; each `train.py`
used 650–900 % CPU (the launch script sets no `OMP_NUM_THREADS`/BLAS thread limits); three digits_mlp runs ended `success=False` at 600 s; the runner raised
`invalid or incomplete audit for ('digits_mlp', (10900000…10900009), '16381fb97f80fbd5bf65')`, `RUN END rc=1 2026-11-30T09:40:14Z`, `SEALED 09:40:15Z`.
At about 09:40Z the coordinator, with the author's approval, sent SIGTERM to the run's remaining processes (user dwong only); the run had already raised.
(1) Verify the seal and scene are complete and unaffected by that SIGTERM (list what the seal covers; anything missing). (2) Record the STOP per the note
(scene preserved, nothing deleted). (3) Diagnose: thread oversubscription vs the 600 s worker limit (where it comes from; how it relates to R1-NO-TIMEOUT
and the note's 9.486 s-style budgets); co-tenant impact. (4) Propose the minimal fix (e.g. thread caps per worker, fewer workers, CPU affinity) and say
whether it changes anything the signed note binds (runtime sha, workers, plan) — if it does, a re-render and a new signature are needed. No relaunch.
Record + review; report on `coord/compute`. Priority: first.
