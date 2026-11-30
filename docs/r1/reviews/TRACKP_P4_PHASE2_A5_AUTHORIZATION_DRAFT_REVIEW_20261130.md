# Independent Tier-E review of the P.4 phase-2 / A5 SFT draft

Task `local/20261130-05`. Base `7bfa1c902d9a6054e45117faa1e98e24a88551ed`.
Reviewed draft commit `1a7b6cee5c7f1f9478c2de1f5842ac187d78e7a7`.
Draft SHA-256 `231d2438ab12805fbe03ed0bd6436fa902f82c951f04e2776712d1bc4c621752`.

**Verdict: ACCEPTED** for the unsigned authorization draft. The final runtime
binding and evidence launch require their own checks and approval.

The first review requested precise PRE-SELECT eligibility and tie rules,
explicit T0 release and T1 prompt authority, and binding of the successful
phase-1 seals and Ada runtime basis. The revised draft contains those exact
rules and bindings. The review checked the following against published
authority and Compute receipt metadata.

| Check | Result |
|---|---|
| Four successful phase-1 attempts | Both Kev and both Qwen receipt digests, charges and attempt numbers match the four Compute reports. Independently summed successful charge is 6.4976 GPU-h. Compute's 10.4173 GPU-h total covers all 12 phase-1 seals before probes. The carry-forward establishes operational eligibility. PRE-SELECT decides the evidence checkpoint. |
| Evidence scope and exact selection | Both T0 sources use R1-S2-LABELS-TRAINDEV-RELEASE. G.5 train/dev is fixed across the two variants after completion, S9 split, authorized T1 release and effective tail amendment. The revision names `trackp_prompt_t1/1`, fixed T1 history and diff truncation, S9 1GC separation, common eligible dev rows, source-specific node base rates, identical exclusions, 1e-9 tie handling and lowest-seed checkpoint selection. Dev-only calibration follows selection. Test data and evaluation values require their later explicit releases. |
| Grid, folds and budget | Recomputed 72 full-population fits and 360 proposed Kev fold fits for seven T0 nodes and three eligible T1 suites. Fold data exclude the held-out nodes from training, selection and calibration. Three learning rates by three seeds and the per-arm seconds-per-step match the cited protocol and planning receipts. The final fold roster, step counts, extra learning-curve work and reviewed projected total are prerequisites to signature. |
| Ada and P4 logging | The draft carries the signed prompt-replay harness, phase-1 P5 kernel and E0 basis, checkpointing policy and timing forward. It requires per-card runtime checks and reviewed per-suite Train/Dev logs before evidence execution. |
| Phase-2 guard | Live fetch and the scoped additions-only PLAN rule with byte-identical bound authority preserve R1-P4-GUARD-FIX-2. The accepted-with-minors preflight and official check establish the phase-1 path. The draft requires the reviewed phase-2 data caller, full-suite base comparison, its own label-free exact-path preflight, and the project-signed spec plus author-signed note. |
| Static verification | Checked `git diff --check`, exact draft SHA-256, four receipt references and local links. Only documentation changed. No code suite, host query, protected partition read or job launch was part of this review. |
