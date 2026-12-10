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
