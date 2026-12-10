# local/20261210-01 — P0 A4 and the offline gate: amendment, authorization, supplementary freeze, release checks

Author-approved work order (10 Dec, runbook §2 on main 76533ec88). D.3b and Step5 are closed. Governing rows: R1-A4-STAGED-FREEZE,
R1-BX-D9, R1-POSTFREEZE-READS-CHOICES, R1-STAGE-APPROVAL, R1-STEP-ORDER. **No test or evaluation label is read in this task.**

Deliver on task branches, each for independent review:
1. **A4 preregistration amendment draft** (A4 = Track X pick, zero-shot, isotonic-calibrated): what is frozen, the calibration data
   (authorized train/dev only), checker, record format, and the omission path if A4 is not frozen before release.
2. **A4 authorization draft** for the supplementary freeze (inputs, compute needed and where, outputs, hashes), for the author's signature.
3. **Executable supplementary freeze**: an A4-only arms-frozen assembler/checker in the style of `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`
   (0d15df33 checker), dry-run on development data; state exactly which step needs Compute (inference/calibration host).
4. **Test-release binding**: `r1/c3/release.py` currently binds one arms-frozen record (L136/L165). Extend the test-release row grammar
   to bind both records (A3+A5 record 4818c70b… and the A4 supplementary record), or the signed A4 omission; plus a **release
   prerequisite checker** that lists and verifies every precondition (both records or omission, units 3–5 bound or omitted, unit-5 chain
   check committed, gate code pins) and refuses otherwise. Tests; full suite base vs tip.
**Prerequisite owners:** Local — items 1–4; Coordinator — reviews, bring the A4 amendment/authorization, the supplementary-freeze confirm
and the signed test/evaluation release to the author; Author — those signatures; Compute — A4 inference/calibration run if needed, then
the single preregistered gate read after release. Report blockers with the owner named; continue local/20261210-02 meanwhile.

## Update 10 Dec (coordinator) — A4 drafts review NOT ACCEPTED (883aebbd); split
Text fixes T1–T8 and the code-pin supersession draft moved to **Writer** (writer/20261210-04) so the track moves while Local is capped.
Local keeps the code, per the review's items 3–6: (3) A4 batch runner (roster bound to the 6,658 IDs + table digests; sealed/unlisted
refusals; release-state guard; server on leased UUID + all-card PID check; client with `cache_prompt: false`, thinking off, temperature 0,
seed 0, cap, `finish_reason` recorded, effective-settings check; inert/fallback/truncation handling; per-call journal); (4) dev PRE-SELECT
scorer, isotonic fit, prediction writer, completion receipt, runtime/inputs manifests, dev replay check; (5) supplementary record
assembler + checker in a **new module** (arms_freeze.py untouched) with synthetic refusal fixtures; (6) release.py two-record + omission
grammar, A4 binding/refusal in the secondary reader, synthetic tests for both routes + a late-attach attempt. Note B4: any release.py change
trips `G5_TAILS_CODE_PINS` — the signed pin-supersession amendment must land with it. Full suite base vs tip; tier-E review per item.

## S3 sequencing (A4 recheck 510f1a3a) — binding for Local and Compute
Every partition read (train/dev too) passes `_g5_tails_prereg`, which compares the committed `release.py` to `5b5f6d4f…`. So: develop the
release.py two-record/omission change on its own branch; it merges to main only with or after the published signed code-pin
supersession. Until then A4 PRE-SELECT/calibration, C1 and any other train/dev reader run on a commit whose release.py is byte-identical
to `5b5f6d4f…`. Put the new A4 checker in its own module (to be pinned as `a4_supplementary_sha256`).


## PUSH RULE (coordinator, 10 Dec 13:00) — read first
Two Local rounds ended on the 180-min timeout with A4/C1 commits only local (a4-gate-release-path-v2 540e7a09, c1-unit5 d23cbb2a). From
now on: **push every commit to its task branch immediately**, and post a checkpoint report on coord/local at least every 60 minutes
(task, branch tip, tests, review state, next). First action this round: push the existing local commits of
`local-20261210-01-a4-gate-release-path-v2` and `local-20261210-02-c1-unit5`, and report.
