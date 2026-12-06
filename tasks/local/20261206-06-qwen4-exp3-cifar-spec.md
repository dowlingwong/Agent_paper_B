# local/20261206-06 — Exp 3 (proposer pilot, mlab_cifar10): exact pilot spec — owner Local, PRIORITY 2 (prepare in parallel now)

Runbook §2 "Qwen4 and Kev priority experiments (6 Dec 2026)" on `main` `1171f19f` (author-directed, 6 Dec). Development data and independent resources only; this card approves no other pending item and changes no canonical plan. Resources: do NOT use deepthought2 GPUs (the signed Paper C fork holds card 0; card 1 is foreign) and keep TASL-2 free for the T1 train/dev rerun when the author signs it (that run is short and goes first on TASL-2 only).

**First runnable action (now):** write the exact paired spec for Qwen4-35B-A3B vs the existing Gemma 4 31B proposer on the MLAgentBench CIFAR-10
development harness with one common frozen controller: number of fresh paired starts and their seeds (disjoint from all evidence campaigns;
collision-check registered seeds), controller, prompt, diff scope, retry policy, baseline configuration; 20 experiment runs and at most 80 manager
calls per search; start and final configs audited on the same 10 fresh seeds per arm outside the search budget; matched thinking mode, decoding limits
and resource class where supported; primary outcome = paired mean difference in audited final gain with an interval over starts (failed campaigns and
missing pairs reported); diagnostics = valid/executed/duplicate proposals with denominators, calls, runs, tokens, wall time per arm; a cost projection.
**Acceptance:** spec + runner bindings tier-E ACCEPTED before any collection; the coordinator then dispatches compute/20261206-05.
