# local/20261207-02 — Gemma diff-interface live check: exact development spec (runbook §2 follow-up item 3; behind Paper B)

Runbook §2 "Development follow-up on the three experiments" on `main` `c163f9c2` (author-directed, published 7 Dec; review `DEV_DECISIONS_DAC_BRANCH_REVIEW_20261207.md` ACCEPTED WITH MINORS @ 0d5ccfd6). Development only; Paper B mainline (P.4 phase 2 A5 grid on Ada) keeps priority on shared resources.
First the review minors on the patch/replay: m3 make `replay.py` assert it reconstructed the recorded incumbents (code-state hashes, 114/114); m4 add a
unit test for `correct_docstring_context` and log the SHA-256 of the corrected diff text; n5 avoid the private `_apply_patch` import or pin it, catch
`UnicodeDecodeError`; n6 document `patch -p1`. Then write the exact paired spec: Gemma 4 31B original vs corrected interface on the same eight fresh
paired starts from the same baseline script, existing validation-only harness with separate development specs/pins per arm, ten fresh audit seeds per
start, 20 worker runs / 80 calls, original decoding settings, collision-checked seeds; reporting = refusals, duplicates, actual calls/runs, crashes, keeps,
paired final audited accuracy incl. missing pairs; cost projection. Tier E; then the coordinator cards Compute (`compute` follow-up) for the live run.
