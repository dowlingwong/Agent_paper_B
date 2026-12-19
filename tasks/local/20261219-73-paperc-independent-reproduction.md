# local/20261219-73 — P0 (Paper C) · independent reproduction of -67/-69: implement now, run only after stage ACCEPT + PLAN (tier 2)

for: local · written 01:35 CET 19 Dec · after -72, before -70. Mac CPU only; no B resource; -63 untouched.

Science chose an independent reproduction (case 20261219-c-decomposition-reliability-stage, REVISE). The frozen specification is `reports/20261219-c-repro-stage/SPEC.md` on `coord/coordinator` (v1, sha256 cb5d85fd06651cebe914357242e01254d7e206ba35e8f44ba6ff088b241a4e36). You wrote neither -67 nor -69.

**Part 1 (now):** implement the calculation of SPEC §2–4 in your own code, **without importing or opening** Compute's -67/-69 scripts, results or tables (SPEC §1). Test it only on toy instances you build and derive by hand yourself (e.g. two worlds, one cue) and on the input checks (hashes, 314,500 cells, unit mass, group masses, 128 fits, 272,000 recommendations) — those checks touch released inputs only, not reference answers. **Do not run the full calculation of the §4 quantities on the mixture.** Deliver: code path, SHA-256, exact command, environment, toy test results, and any ambiguity in SPEC §2 (budget/margin weights) as a question. Commit on a task branch as usual.

**Part 2 (only after I add the stage ACCEPT and PLAN row here):** run once, commit outputs and their SHA-256 before any comparison, report; I run the comparison of SPEC §5.

## Addendum 1 · 01:48 CET 19 Dec · answers; SPEC v2 (sha 6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f)

Part 1 (`coord/local` e7e757f1d, branch tip a6274a9fa) accepted on reading. SPEC v2 §7 answers your five questions: weights as you read them; disclosure as you implemented it (Bayes rule gets the profile, learner keeps ρ = 1 cues); outputs must include, for the fitted rule, **per-seed (32) values for every group** (G, B, H, M and integer counts) besides the means, and immediate ties, terminal ties and cancellation cells at every level; H3 check values only; keep your 18 categories. **Now:** adjust the code to SPEC v2 (toy tests only), and publish your **output schema** (every key and its meaning, no values) as `reports/20261219-73-output-schema.json` with the new code digest. Still no run on the mixture.
