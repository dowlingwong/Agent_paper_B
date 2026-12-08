# local/20261208-03 — arms-frozen record: assemble everything now, leave only the A5-family prediction digests (Paper B FIRST PRIORITY path)

While the author's A5 predict-only signature is pending, prepare the complete arms-frozen record so that it can be finished within an hour of
Compute's predict-only run:
- A3 entries (fits `docs/r1/reports/arms_t1_20261206/`, entries 8c2ca995, predictions), A1/A2 constants (constants 6cb2199b, fitter ec0c8aa5),
  the 22 merged arm pins + PRE-SELECT records, the post-freeze amendment bindings (`constants_fitter_sha256` = ec0c8aa5 and its frozen block),
  `code_commit` on main, copies of each pin file under the artifact root with unchanged bytes, the kernel-pin scope statement (dev shapes only;
  test and fold forecasts are pinned-config outputs), the bin-token reporting scope + Qwen bin-logit files, the `suite:autoresearch` STOP
  (two computable T1 folds), learning curves as secondary diagnostic.
- Leave placeholders only for the 13 A5-family `predictions` file digests, the Qwen bin-logit digests and the predict-only receipts.
- Script the host-side `arms_freeze check` invocation for Compute (artifact root, rehash trees/temperatures/predictions/pins).
- Draft the one-line freeze confirmation for the author with every hash.
Independent review is routed by the coordinator. No test labels; no run.

## Coordinator dispositions (8 Dec 09:05)
- **A§13 block (Level 1):** R1-POSTFREEZE-READS-CHOICES says the amendment's A§13 code sha256 fields are filled as units are reviewed and it is frozen when the arms-frozen record pins it. Fill A§13 now with the reviewed values (`constants_fitter_sha256` ec0c8aa5…, `arms_freeze_sha256` 2676cff8…, and any other reviewed unit hashes it lists) on a branch; the coordinator routes review and merges. Do not edit the signed rules.
- **A4 missing:** this is a design question for the author (R1-ARMS-DECISIONS / R1-SUBMISSION-CUTS keep A4). The coordinator is assessing options; do not fabricate or stub an A4 entry. Keep the rest of the assembly ready.

## A§13 merged (8 Dec 10:30; review @ 622a081d ACCEPTED WITH MINORS)
m1: cite the acceptance chain (G5_TAILS_CONSUMERS_REVIEW @ 94b1decd, G5_S9_SPLIT_V2_REVIEW @ 27aa4470, ARMS_T1_FITS_REVIEW_20261206, a3_env_check review) in the record README / publication row. m2: the freeze publication must set `frozen: true` + `frozen_utc` (keep `signed_utc` 2026-11-23T23:36:56Z), which changes the amendment hash again — update `d3b_launch_prep_20261208/freeze_inputs.draft.json` (stale 4a005245) at that time. Note: any later change to `arms_freeze.py` would break both the A§13 and G.5 tails pins.

## Author decisions (8 Dec 11:50) — PLAN §10 "8 December 2026 (a)", main 483a6f42
- **R1-A4-STAGED-FREEZE:** the arms-frozen record freezes A3 + the full A5 family only; `secondary_arms` omits A4; ARMS-SECONDARY cites
  R1-A4-STAGED-FREEZE. Update the pre-assembly accordingly (strict check must pass without A4).
- When Compute publishes the 13 predict-only receipts: bind them, render the record (incl. the post-freeze amendment publication with
  `frozen: true` + `frozen_utc`, updating stale hashes such as `freeze_inputs.draft.json`), give Compute the host `arms_freeze check`
  command, and draft the one-line freeze confirmation with all hashes. The coordinator routes the independent check.
- **Next, after the freeze record (not on the D.3b path):** draft the A4 preregistration amendment + authorization (gemma4_31b thinking off,
  zero-shot, isotonic on PRE-DUP primary dev, predictions over all 6,658 gate-source proposals, features only; checkpoint pin = GGUF
  manifest; one-candidate PRE-SELECT; supplementary record format; the release row must bind both records).

## Freeze step (8 Dec 15:40) — critical path
Merged on main: -b result + launch record + your staged freeze chain + Claude review (`b322b6f9`; review 201d6ab5 ACCEPTED WITH MINORS for both).
The coordinator published the post-freeze amendment freeze (`c67cbd9d`): `frozen: true`, `frozen_utc: 2026-12-08T14:36:28Z`, status line updated; all
other lines unchanged; new sha256 **F = `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`**; `_check_amendment_files` passes on main.
Now, one branch: (1) set `freeze_inputs.draft.json` `postfreeze_amendment.current_sha256` and `frozen_sha256` to F, regenerate
`d3b_launch_prep_20261208/SHA256SUMS`, refresh the README's db62eb18 mention; (2) review M1 — add the scripted host check of the 13
completion receipts, 2 bin-logit files and dev-prompt equalities (hash list built from the record + `sha256sum -c` + receipt-content
checks) to the Run II wrapper, and cite the runbook II.2 coverage command; (3) M3 — extend the one-line confirmation draft (recovery manifest
01943d4a @ 9a56fd6a + review verdict, code/inputs eba246c2 / 1447c879, A3 entries 8c2ca995, fitter ec0c8aa5, checker 2676cff8, the M1
check receipt); (4) M4 — top-level `code_commit` = the published render commit (filled at render) or dropped; NITs as convenient. Then
hand Compute the exact Run II command list.
