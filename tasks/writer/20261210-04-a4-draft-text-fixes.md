# writer/20261210-04 — P0 A4: revise the staged amendment + authorization drafts (text fixes T1–T8)

Unblocks the P0 A4 track while Local is at its step-5 cap. Review `review-20261210-a4-drafts-claude` @ 883aebbd
(docs/r1/reviews/A4_STAGED_DRAFTS_CLAUDE_REVIEW_20261210.md): NOT ACCEPTED @ 3d5822c6 — structure right, text fixes + author decisions
needed. On a new branch from `local-20261208-03-a4-staged-drafts` @ 3d5822c6, apply the review's exact wording for **T1–T8** to both drafts
(`…A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261208.md`, `…P2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261208.md`; rename to 20261210 versions):
T1 stale D.3b-priority text (D.3b complete) / amendment §1.1 past tense; T2 truncation, retry, fallback rules (`finish_reason` on every call;
cap from preflight, proposed 256; truncated reply or reasoning content = counted fallback; STOP if fallbacks > 1 % of calls; attempt 2 only
after an infrastructure STOP, no third); T3 bind feature/label table digests and the A5 roster ID-set digest by name; T4 define
"uncalibrated"; T5 CUDA_VISIBLE_DEVICES=<UUID>, all-card PID check, fresh-process dev replay at 0.0001 same build/GPU class; T6
`calibration_mode: "isotonic"`, artefact root, PRE-SELECT block as `{path, sha256}`; T7 define "test or evaluation release" (first
R1-S2-LABELS-TEST-RELEASE / R1-T1-LABELS-TEST-RELEASE row), extend the prereg §6 "record changed" STOP, explicit G.5 code-pin supersession +
new checker module; T8 information-isolation clause (no D.3a/D.3b, Step5, decision-value or diagnostic output informs any A4 choice).
Leave **B1 (p_positive target), the reporting threshold, fallback limit/retry, card policy and the release-definition confirmation** as
clearly marked `<author decision>` slots with the review's recommended values noted — the coordinator brings them to the author.
Also draft item 7: the G.5 code-pin supersession amendment text (re-pin `release.py`/`arms_freeze.py` per `G5_TAILS_CODE_PINS`). Report tips.

## Recheck ACCEPTED WITH MINORS @ 68178325 (`review-20261210-a4-drafts-claude` @ 510f1a3a, A4_STAGED_DRAFTS_CLAUDE_RECHECK_20261210.md) — next edits
Amendment: §1.2 "including the pending calibration target" → "including the calibration target"; §2 → "a separately signed code-pin
supersession amendment (draft: `docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md`)". Authorization: rewrite
the D2–D5 slots in the recheck's exact filled wording, keeping each as `<author decision: …>` until the author replies (D5 card floor:
max(34 GiB, preflight peak + 4 GiB)). Supersession draft: S1 full signed key set (base prereg digest, original amendment digest,
implementation + review commits, all eight pins, new module pins, signer, timestamp); S2 add `a4_supplementary_sha256` (and
`release_prerequisites_sha256` if separate); S3 sequencing — the release.py change merges to main only with/after the published signed
supersession; until then A4 and every train/dev reader (incl. C1) run on a commit whose release.py is byte-identical to `5b5f6d4f…`; scope
"all prospective partition access and release execution". Report tips.

## Author decided (10 Dec; PLAN §10 "10 December 2026 (a)" R1-A4-DECISIONS, main f09d73f1) — fill the slots now
Fill every `<author decision>` slot with the recheck's filled wording as decided in R1-A4-DECISIONS (cite the row), make the amendment's two
wording edits (§1.2, §2), and keep S1–S3 work on the supersession draft. Deliver the final amendment (and authorization, still unsigned) on
a new tip; the coordinator routes a short recheck and then brings the **amendment** to the author for signature. The run authorization
completes later with the roster digest, the preflight cap and Local's code (items 3–11).
