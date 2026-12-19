# compute/20261219-69 — P1 · Paper C: signal reliability in five levels — a very small CPU design (tier 1, design)

for: compute · written 01:05 CET 19 Dec · after -67, same boundary.

Same rules as compute -67 (author decision relayed 19 Dec): -63 first and unchanged; Mac CPU (or an idle CPU outside deepthought2/deepthought) only; no B resource; released or permitted development records or theory only; no new collection; canonical, runbook §4I, PLAN and C outline/LaTeX are Codex's.

Design (and, if it fits in minutes of Mac CPU on the synthetic oracle_v3 setting, run) a minimal experiment where the signal's reliability takes five levels: **none, weak, current, strong, omniscient**. Define each level precisely (e.g. noise added to the visible features or to the label channel), the prediction to be checked (net gain rising monotonically from the frozen-policy level to the known-environment bound), number of instances, seeds, and CPU time measured on one pilot instance. Report the design; anything beyond theory/permitted development goes to Science through me.

## Addendum 1 · 01:11 CET 19 Dec · correct the prediction (now §4I on research main e07616cd1)

My wording "net gain rising monotonically from the frozen-policy level to the known-environment bound" is wrong. **Only the optimal observable policy (the Bayes action given the visible signal) is guaranteed to be monotone (non-decreasing) when the signal levels are nested** (each level a garbling of the next). A fixed learner, such as the frozen linear policy, has no such guarantee and may be non-monotone; report it as observed, not as a prediction. Level "strong" still has noisy cues; "omniscient" equals the known-environment bound. Disclosure is a separate matter. Make the five levels nested by construction and say how. Any new evidence goes to Science through me. Follow §4I and `canon/PAPER_C_PLAN.md` on main `e07616cd11f710403bf6e8a0af2c4969be973f6a`.

## Addendum 2 · 01:13 CET 19 Dec · follow §4I exactly (runbook at main e07616cd1, "P1 · C · Reliability")

Use the §4I grid: for each channel four independent signs with p_k = (1 + ρ t_k)/2, ρ ∈ {0, 3/8, 3/4, 1} (none, weak, current, strong), plus full information revealing t; weaker channels obtained by flipping stronger signs, so the levels are nested; only pre-action cues vary. Check the current level against the released benchmark (and against -67's G_obs); at ρ = 0 the observable rule must recover the immediate value. Frozen learner tested without retraining on its original input format; disclosure handled as §4I says and labelled. Group scores only with the same locked mixture action: a group's value under that action is **not** the group's upper bound (see -67). Mac CPU, exact where feasible; report every level with losses, missed gains and undefined ratios. The result goes to Science through me (as -67 does), then to Writer.

## Addendum 3 · 01:16 CET 19 Dec · Science bindings for -69 (same ruling); after -67 addendum 1

-69 may proceed independently. Bind the same mixture, continuation and frozen learner as -67. Reproduce the current law at **ρ = 3/4**; check **G_obs = 0 at ρ = 0**; check the mixture observable value is nondecreasing across 0, 3/8, 3/4, 1 and disclosure; full value stays fixed. Disclosure gives the oracle the profile while the learner keeps the strong noisy cues. Report every level with losses, misses and the learner's paired uncertainty from the same 32 training samples only. No retraining, no learner monotonicity assumption. **Deliver it as a design plus a measured small pilot only**: Science says the decomposition needs a prospective evidence stage; I will put -69 and an independent reproduction of -67 (by Local) into one C stage packet for Science.

## Addendum 4 · 01:35 CET 19 Dec · reference outputs for the reproduction stage (Science REVISE, case 20261219-c-decomposition-reliability-stage)

1. **Digest in your report text is wrong:** the report shows `e60b7d468b1b5a3d04f1b2418f8f0c2dfb6a7a3fe34a4b9c2a0a9d2d4a8a5f0c?` for `design_69_add3.py`; the file and `SHA256SUMS` give `e60b7d46dfe2c0bb4da0daeb91d00887cbd4c6cbd274dd1e5781e99c48de1144`. Correct the report with a one-line erratum; recompute and confirm every digest in both -67 add. 1 and -69 reports against the files.
2. Write `reference_outputs.json` in schema `paperc_repro_v1` of `reports/20261219-c-repro-stage/SPEC.md` on `coord/coordinator` (sha cb5d85fd…) **from your existing result files only** (no recomputation), every field of SPEC §4 for every level, rule and group; give its SHA-256 and the mapping from your fields. Where your results lack a SPEC field, say so (do not compute it now). Check that your observable rule is exactly SPEC §3 (E[q_t | x] > 0 over all 37 worlds with cue likelihoods, no hidden t) and say so explicitly, since Science found the notation ambiguous.
Do not send anything to Local. Mac CPU only, -63 first.

## Addendum 5 · 01:48 CET 19 Dec · complete the reference (SPEC v2, sha 6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f)

Addendum 4 accepted (10d9b4a3f; both stale digests recorded; reference v1 4f41ebd4…). Compute, with **your own code** (extend `design_69_add3.py` / `check_67_add1.py`; Mac CPU, a few minutes), the fields your results lack (your `missing_spec_fields`): immediate and terminal ties and cancellation cells (counts, masses, switches) for every level, rule and group; fitted per-seed (32) G, B, H, M and integer counts for every group; derived interval for the fitted mean on every group. Write **reference v2** (`paperc_repro_v1` schema, all SPEC v2 §7.3 fields) with its SHA-256, the script digest and run log, and say whether any previously published value changed (it must not). Do not look at Local's work. -63 first.

## Addendum 6 · 02:08 CET 19 Dec · PRIORITY: stop -69 at the next safe boundary

-69 addendum 5 is C P1 and must not hold up the parallel order. At the next safe boundary (finish or stop the current local process cleanly; no further rerun loop), commit what you have with a short status (done / not done), and go **at once to -75 (H200 submit) and -76 in parallel** (Codex fix e5f6413b9; on TASL-7 avoid GPU 0 and CPUs 4–7, held by Codex's -77 run `pbc-20261219-77-restore-01` since 02:07:43 CET, journal `coord/infra` 34da0a6a2 / c60206ff3). -69 addendum 5 resumes only after -75 is submitted and -76 is running. Report the -75 submit ID first.

## Addendum 7 · 02:31 CET 19 Dec · reference v3 (after -75 is submitted and -76 is handled; Mac CPU only)

Science REVISE on the C reproduction stage (`reports/20261219-sci-packets/C_REPRO_STAGE_SCIENCE_RULING.md`) needs a reference v3. Make it from v2 with **no change to any v2 value**:

1. **Per-seed cancellation counts.** For every level, every group (`all`, `single`, `opposing`, `null`) and every seed 0–31, add to `levels/<L>/fitted_per_seed/by_group/<g>/counts`:
   - `c_zero_cells`: the integer count of C_t = 0 cells;
   - `c_zero_switch`: the integer count of fitted-rule switches inside those cells.
   Their 32-seed means must equal v2's `rules/fitted/groups/<g>/cancellations/{raw_count, switch_count}`. Check this and record it.
2. **Inputs, fail closed.** At start, the script verifies the SHA-256 of all 14 pinned inputs in `pins/` against `pins_sha256.txt`, including `PREDICTION.md` and `predictions.jsonl`, and STOPs on any mismatch. Record the verified list in the output.
3. **Exact variance.** For every level and group, add `sd_squared_exact`: the exact rational sample variance (divisor 31) of the 32 ordered per-seed fitted G.
4. **CPU accounting.**
   - Report process CPU-s for the v3 run.
   - List every development or failed run for v2 and v3 with its CPU-s. The 192.4 s v2 run is separate from -67 add. 1 (52.09 s) and -69 add. 3 (146.97 s): state each.
   - Cap for v3: 10 CPU-minutes cumulative.
5. Publish `reference_outputs_v3.json` with its SHA-256, the script and SHA256SUMS, as for v2. Do not read Local's outputs; Local has none yet.
