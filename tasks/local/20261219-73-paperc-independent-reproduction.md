# local/20261219-73 — P0 (Paper C) · independent reproduction of -67/-69: implement now, run only after stage ACCEPT + PLAN (tier 2)

for: local · written 01:35 CET 19 Dec · after -72, before -70. Mac CPU only; no B resource; -63 untouched.

Science chose an independent reproduction (case 20261219-c-decomposition-reliability-stage, REVISE). The frozen specification is `reports/20261219-c-repro-stage/SPEC.md` on `coord/coordinator` (v1, sha256 cb5d85fd06651cebe914357242e01254d7e206ba35e8f44ba6ff088b241a4e36). You wrote neither -67 nor -69.

**Part 1 (now):** implement the calculation of SPEC §2–4 in your own code, **without importing or opening** Compute's -67/-69 scripts, results or tables (SPEC §1). Test it only on toy instances you build and derive by hand yourself (e.g. two worlds, one cue) and on the input checks (hashes, 314,500 cells, unit mass, group masses, 128 fits, 272,000 recommendations) — those checks touch released inputs only, not reference answers. **Do not run the full calculation of the §4 quantities on the mixture.** Deliver: code path, SHA-256, exact command, environment, toy test results, and any ambiguity in SPEC §2 (budget/margin weights) as a question. Commit on a task branch as usual.

**Part 2 (only after I add the stage ACCEPT and PLAN row here):** run once, commit outputs and their SHA-256 before any comparison, report; I run the comparison of SPEC §5.

## Addendum 1 · 01:48 CET 19 Dec · answers; SPEC v2 (sha 6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f)

Part 1 (`coord/local` e7e757f1d, branch tip a6274a9fa) accepted on reading. SPEC v2 §7 answers your five questions: weights as you read them; disclosure as you implemented it (Bayes rule gets the profile, learner keeps ρ = 1 cues); outputs must include, for the fitted rule, **per-seed (32) values for every group** (G, B, H, M and integer counts) besides the means, and immediate ties, terminal ties and cancellation cells at every level; H3 check values only; keep your 18 categories. **Now:** adjust the code to SPEC v2 (toy tests only), and publish your **output schema** (every key and its meaning, no values) as `reports/20261219-73-output-schema.json` with the new code digest. Still no run on the mixture.

## Addendum 2 · 03:01 CET 19 Dec · enforceable CPU limit for Part 2 (Science REVISE r2 item 3) — prepare only, do not run

For Part 2 (after stage ACCEPT + PLAN only), write and test on a toy command the launcher you will use:
- **Step 1, input check:** `( ulimit -t 900; /usr/bin/time -p python -B -m r1.c3.paperc_repro input-check --root . )`. Record u₁, the process CPU-s.
- **Step 2, run:** `( ulimit -t $((900 - ceil(u₁))); /usr/bin/time -p python -B -m r1.c3.paperc_repro run --root . --out <fresh>/paperc_repro_outputs.json )`.
- **Retry:** only for an infrastructure death before any output is written. Reconcile the used total (u₁ plus the failed run's CPU) first, then retry in fresh storage under `ulimit -t ⌊900 − used⌋`.
- **STOP** if any CPU measurement is missing or uncertain, or the remainder is below 199 CPU-s. A kill by the limit (SIGXCPU/SIGKILL) is a cap STOP, never an infrastructure retry.
- Record the `ulimit -t` value, the measured CPU-s of each step and the cumulative total in the receipt.

Show a toy demonstration that `ulimit -t 1` kills a CPU-bound Python loop on this Mac. Report it with the launcher script's SHA-256.

## Addendum 3 · 03:06 CET 19 Dec · RELEASED: Part 2 may run (Science ACCEPT + PLAN R1-C-REPRO-P0 on research main 542ccbe21)

Science ACCEPT for `20261219-c-repro-stage-r3` is filed at `reports/20261219-sci-packets/C_REPRO_STAGE_R3_SCIENCE_RULING.md`; the PLAN row is `R1-C-REPRO-P0`. In this round, do the following:
1. **Launcher first.** Build and test the launcher of addendum 2 (`ulimit -t` toy demonstration, then record the launcher's SHA-256). Then run Part 2 with it in a clean detached checkout of **`2e916b4eb`** with a fresh TMPDIR, using the pinned venv Python 3.14.5:
   - **Step 1:** `input-check` under `ulimit -t 900`; commit its output.
   - **Step 2:** `run` under `ulimit -t ⌊900 − u₁⌋`, with `--out` pointing to a fresh directory.
2. **Commit before any comparison.** Commit the outputs, their SHA-256, the command, the environment, the CPU-s of each step, the cumulative total and the log to `coord/local`.
3. **Stay isolated.** Do **not** open the reference (`coord/compute` reports/20261219-69-*), KEY_MAP or any pilot table before your outputs and hashes are committed. You do not compare anything yourself.
4. **STOP conditions.** STOP on any input hash mismatch, an ambiguity in SPEC §2, a cap kill, an uncertain CPU measurement, or any need to read outside SPEC §1.
5. **Retry.** At most the single pre-output infrastructure retry, in fresh storage, after reconciling the CPU used.
6. **Report.** Give the outputs' SHA-256 and the CPU totals. The Coordinator then runs the 2,623-entry comparison.

Do this **concurrently with -78 addenda 8 and 9**. -78 is still pending; report on both in this round.
