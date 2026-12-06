# compute/20261206-03 — Exp 1 (teacher comparison): Qwen4 serving + forecaster inference — owner Compute, PRIORITY 1 (start now)

Runbook §2 "Qwen4 and Kev priority experiments (6 Dec 2026)" on `main` `1171f19f` (author-directed, 6 Dec). Development data and independent resources only; this card approves no other pending item and changes no canonical plan. Resources: do NOT use deepthought2 GPUs (the signed Paper C fork holds card 0; card 1 is foreign) and keep TASL-2 free for the T1 train/dev rerun when the author signs it (that run is short and goes first on TASL-2 only).

**First runnable action (now):** provision Qwen4-35B-A3B on an independent GPU host (Ada or a NEMO2 slot; record checkpoint revision, quantization,
server build, context and thinking-mode settings) and smoke-test the 12-bin forecast contract once Local's frozen prompt arrives; locate and
hash the frozen Phase 1 Kev-0.8B and Kev-4B checkpoints. Pull no labels into inputs.
**Then (depends on local/20261206-04's frozen protocol + input hashes):** run all three model forecasters on the exact dev roster AND Qwen4 on the
training rows (Exp 2 teacher targets) — training predictions first if that unblocks Exp 2 sooner. Journal intent/submitted per Compute rules.
**Acceptance:** prediction files with hashes and settings, per-arm invalid counts, GPU-hours/tokens/wall time; an independent review of the run record;
hand the files to Local for scoring and to the Exp 2 card.

**Update 6 Dec 14:05:** the Paper C fork finished and is sealed (merged `90af5eba`); deepthought2 L40S card 0 is free and may now be used for Qwen4 (card 1 stays foreign — do not touch). Prefer the host that is ready first.

**Update 6 Dec 14:45:** Exp 1 protocol + scorer published (`main` `03f9b247`: `docs/r1/proposals/QWEN4_KEV_EXP1_PROTOCOL_20261206.md`, `r1/c3/train/qwen4_pilot.py`; ACCEPTED @ 5220e2bc). Run inference against exactly those frozen inputs and settings.

## Record corrections (6 Dec 15:50; independent review `review-20261206-qwen4-exp12-runs` @ 8369af3c: Exp1 ACCEPTED WITH MAJORS @ df506897)
- M1: token totals must include invalid and truncated rows (report both valid-only and all-row totals); the raw text of refused responses was not kept.
- M2: record the exact `llama-server` launch command and read the context size from the right server field; commit the smoke script.
- m7: add a GPU lease/occupancy record for the Qwen4 runs if one exists. m1: add response-handling tests to `qwen4_kev_infer.py`.
- **Optional diagnostic (dev only, small):** re-send ONLY the train-split invalid requests with identical settings and keep the raw texts, to diagnose the invalid rate (review P1 suspects the ±0.001 sum tolerance vs two-decimal outputs). Do NOT replace or rescore the frozen predictions with them.
Commit every manifest-listed file with `git add -f`.
