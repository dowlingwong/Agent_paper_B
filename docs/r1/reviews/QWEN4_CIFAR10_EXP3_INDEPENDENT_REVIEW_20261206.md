# Exp 3 rerun (Qwen4-35B-A3B vs Gemma 4 31B, paired CIFAR-10 proposer pilot): independent tier-E review

Candidate: branch `compute-20261206-05-exp3-r2`, tip
`eb7ee4921c6013d2152ffd9f911b918efc53bd64` (base `origin/main` `e4bce8410`), record
`docs/r1/reports/qwen4_cifar10_exp3_r2_20261206/`. Spec on main:
`docs/r1/proposals/qwen4_cifar10_pilot_20261206/SPEC.json` (sha256 `d5837910…0016`, identical at
the spec merge `282b8574` and at the candidate tip), `PROTOCOL.md` (`08b168dd…`),
`validation_only.patch` (`a3bbecfe…`), runner `r1/scripts/qwen4_cifar_pilot.py`, runbook §2
"Qwen4 and Kev priority experiments", item 3.

The reviewer did not produce the run or the record and did not take part in Compute's own
review (`REVIEW.md`). The review used committed bytes only, in a fresh scratch clone, with no
host access. No credential was opened.

## What the result shows

Both models drove the same frozen code-editing loop on the same CIFAR-10 training script. Each
search ran until it had 20 trial runs or 80 model calls, whichever came first. For each of
eight fresh seeds, the original script and the best script each model found were re-scored on
ten held-out training seeds outside the search. The gain is the best script's mean accuracy
minus the original script's mean accuracy.

Both models improved the script a lot, from about 0.51 to about 0.65–0.86 validation accuracy.
Gemma 4 gained more on six of the eight seeds. Its average gain was about 5.3 accuracy points
higher (Qwen4 − Gemma = −0.0529). The committed numbers reproduce exactly.

The evidence is weak. There are only eight pairs, and the per-seed differences range from
−0.163 to +0.071. The bootstrap interval only just excludes zero (upper end −0.0015). A t-test
gives p ≈ 0.10, a Wilcoxon test p ≈ 0.15 and a sign test p ≈ 0.29. A percentile bootstrap over
eight values is known to produce intervals that are too narrow. The eight "starts" are eight
seed replicates of one baseline script. They are not eight different starting configurations.
The result is development evidence that Gemma 4 was not worse in this setting. It does not
establish that Gemma is the better proposer in general.

The two models failed in different ways:

- **Qwen4** almost always produced patches that applied (88 % valid). However, 60 of its 160
  executed runs (37.5 %) crashed, which left 100 successful runs. Its lowest gains come from the
  seeds with the most crashes (12/20 on `33110107`, 11/20 on `33110101`).
- **Gemma 4** produced many patches that did not apply (43 % valid). Of its 204 refused patches,
  188 repeat one copying error: the closing triple quote of a docstring that Gemma had itself
  edited earlier comes out as two quotes. In three campaigns this became a loop, and those
  campaigns hit the 80-call cap with 18, 18 and 10 runs. Only 14 of its 146 executed runs
  crashed (132 successful).

Both arms worked under the same rule ("first cap wins"), so the budget was matched as the SPEC
defines it. Gemma ran fewer trials (146 vs 160), so the run-count difference works against the
observed Gemma advantage and cannot explain it. It does affect where Qwen4 won. Both Qwen4 wins
are on the three seeds where Gemma ran out of calls early. On the five seeds where both models
got their full 20 runs, Gemma was higher on all five. This split is a description, not a
pre-registered estimand.

## Checks performed (all reproduce unless stated)

1. **SPEC conformance.**
   - All 16 attempts are `attempt=1` with `prior_attempt_sha256=null` and `stop=null`, and carry
     one `spec_sha256` (`d5837910…`), one data manifest (`ac954e82…`) and one runtime block
     (preflight `0f8a4d37…`, worker environment `888dfcff…`, binary `4abcf320…`).
   - `check-seeds` at the tip prints `729 distinct, unassigned seeds`, which is
     1 + 8 × (1 + 10 + 80). The starts `33110101`–`33110108`, the audit seeds
     `33120001`–`33120080` and all derived request seeds clear the registries, the Paper C fork
     manifest and the reserved blocks.
   - Every attempt satisfies `calls ≤ 80`, `executed ≤ 20` and (`calls = 80` or
     `executed = 20`). There are no retries, and the runner uses zero in-place retries.
   - Controller, prompt and scope are the same in both arms. The first manager prompt has the
     same `prompt_sha256` (`7cc756…`, `trackg_v2_diff_prompt/v1`, schema
     `manager_proposal/v2-diff`) in all 16 campaigns. The only edit scope is `train.py`.
   - Decoding and serving are matched. Apart from `model`, all 554 request payloads are the same
     in both arms: `temperature 0.2`, `max_tokens 4096`, `cache_prompt false` and the same
     strict JSON schema.
   - Request seeds are the same per call index across arms (`sha256("start:i")[:8]`, 0
     mismatches over 554 calls).
   - Both servers are the same `llama-server` build (`4abcf320…`) with the same flags
     (`-c 32768 -ngl 999 -np 1 --jinja --reasoning off --cache-type-k/v q8_0`). Both models are
     Q4_K_M. Each server ran on its own RTX 6000 Ada card, and both shared worker GPU 7.
   - There was no truncation and no hidden reasoning. All 554 calls have `truncated=false`, and
     both server logs report `truncated = 0` for every task. The largest prompt was 2,115
     tokens, well under the 32,768 context. No reply contains `<think>`. Reply characters per
     completion token are 3.13 (Qwen4) and 3.00 (Gemma), so no unseen reasoning tokens were
     billed.
   - Server task counts equal calls plus one smoke each (195 and 361). Each log shows a single
     server start.
   - I found no setting that differs between the arms in a way that could favour one of them.
     The model differences (dense 31B vs 3B-active MoE, about 37 vs 135 tok/s) are the treatment
     under test. They affect wall time, not the call or run budget.
2. **Readout.**
   - Running `python -m r1.scripts.qwen4_cifar_pilot readout` over the 16 committed
     `attempt.json` files (hash-pinned) reproduces `readout.json` byte for byte (sha256
     `7a4d81d5…`).
   - An independent NumPy recomputation gives the same per-start gains, mean −0.0528625, CI
     [−0.1030152, −0.0014775] (10,000 draws, seed `33130001`), and Qwen4 higher on 2/8.
   - The gain is defined the same way in both arms: the mean over the ten audit seeds of
     (final − start).
   - All 320 audit run records are `executed`, `ok`, use `AR_TRAIN_SEED = AR_SPLIT_SEED =` the
     SPEC audit seed, match the incumbent code-state hash, and equal the `attempt.json` values.
   - The audited final code is the last `kept` incumbent in each ledger.
   - The start configuration is the same baseline (`55ec5c27…`) in all 16 attempts. Each arm
     runs its own start audits, and they are bit-identical across arms on all 80 seeds. The
     search baselines (`s000`) are also identical per start. So the start audits are in effect
     shared, and the worker is deterministic.
3. **Proposal asymmetry.** See "What the result shows" and MINOR-1.
   - Qwen4: 160 applied, 23 refused (19 `context_mismatch`, 3 `malformed_hunk`,
     1 `malformed_diff`), 11 duplicate. Executed outcomes: 100 ok, 59 nonzero-exit, 1 timeout.
     Decisions: 39 kept.
   - Gemma 4: 146 applied, 204 refused (202 `context_mismatch`, 2 `malformed_hunk`), 10
     duplicate. Executed outcomes: 132 ok, 14 nonzero-exit. Decisions: 75 kept.
   - Duplicates over valid proposals: 11/171 = 6.4 % for Qwen4 and 10/156 = 6.4 % for Gemma.
4. **Costs and tokens.**
   - Calls and tokens reconcile three ways (attempt.json = manager_charges.jsonl = ledger usage):
     Qwen4 194 / 273,026 / 125,379; Gemma 360 / 483,569 / 153,950.
   - Worker charge rows equal executed run records (328 + 314 = 642; 16 setup + 306 candidate
     + 320 audit).
   - Active time is 5,089.77 + 4,708.52 = 9,798.29 s (2.722 GPU-h). Campaign held time is
     15,701.05 s (4.361 GPU-h). That agrees with the `PILOT_START`→`PILOT_DONE` window of
     15,721 s, which leaves about 20 s between campaigns.
   - Proposer cards: 17:45:13Z–22:13:39Z × 2 = 8.948 GPU-h. The a1 STOP adds 0.327 GPU-h
     (matching the STOP record). The total of 13.64 GPU-h is correct.
5. **Manifest and files.**
   - `shasum -a 256 -c MANIFEST.sha256` gives 2,263/2,263 OK.
   - The manifest list equals `git ls-files` for the directory, minus the manifest itself.
   - The branch adds files only under the report directory.
   - Server receipt hashes match the committed receipts and both attempt bindings.
   - Each receipt's `server_log_sha256` is an exact byte prefix of the committed full log
     (Qwen4 at 2,249 B, Gemma at 2,559 B), so the logs run continuously from admission.
   - There are no `.npy`, GGUF or test-array files. `test_x`/`test_y` appear only in the
     absence check in `preflight.py`.
   - `pytest -q r1/tests/test_qwen4_cifar_pilot.py` without a harness root: 6 passed,
     1 skipped (the harness-dependent case). Compute's 7/7 with the harness was not re-run here.
6. **Claims.** The record calls the result development evidence, descriptive, "not a gate or an
   arm-freeze input", with no p-value and no production switch. I found no claim beyond 8
   starts on the dev harness. MINOR-2 asks for one added sentence on how to read the interval.

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

- **MINOR-1: the diagnostics leave out the mechanism behind the valid-rate asymmetry.**
  REPORT gives valid, executed and duplicate counts and correctly says that Qwen4 has the higher
  valid rate but the lower gain. It does not show why. REPORT should add:
  - executed outcomes per arm: Qwen4 60/160 crashed vs Gemma 14/146, with 100 vs 132 successful
    runs and 39 vs 75 kept;
  - that 188 of Gemma's 204 refusals are one repeated triple-quote context error, ending in
    refusal loops (for example, 69 consecutive refusals after run 10 on `33110108`);
  - that both Qwen4 wins fall on the three Gemma call-capped starts, while on the five starts
    where both arms reached 20 runs the difference is negative on all five (mean −0.0932),
    labelled descriptive and not an estimand.

  It should also say plainly that the budget is matched by the SPEC's first-cap rule, not by
  realised runs. The runbook's "each search gets 20 experiment runs" was not realised for three
  Gemma campaigns. Because that shortfall works against Gemma, it does not undermine the
  direction of the readout.
- **MINOR-2: interval and scope need one cautionary sentence.**
  - The percentile bootstrap over n = 8 is anti-conservative.
  - The upper bound of −0.0015 should not be read as a significant difference: t-test
    p ≈ 0.098, Wilcoxon p ≈ 0.148, sign test 2/8, and leave-one-out means from −0.037 to
    −0.071.
  - The eight starts are seed replicates of one baseline `train.py` (`55ec5c27…`), not distinct
    start configurations. Any conclusion therefore covers this task, baseline and controller
    only.
- **MINOR-3: two resource bindings are declared rather than measured.** Neither affects the
  comparison, because both apply equally to the two arms. Both should be disclosed in REPORT or
  backed by a measured record.
  - The preflight `cgroup_memory_limit` check verified 16 GiB on
    `…/qwen4-exp3-r2-worker-cg-20261206.service`. All 642 runs used the cgroup parent
    `…/qwen4-exp3-r2-pilot-20261206.scope`, with `memory_method: external` and a declared
    `external_limit: 16G`. No committed record shows `memory.max` on that scope, so the "16 GiB
    cgroup" claim is not substantiated for the runs that were executed.
  - The model GGUF SHA-256 values in both server receipts and in `WORKER_ENVIRONMENT.json` are
    copied from the SPEC (`make_server_receipts.py` sets `"model": spec["arms"][arm]`, and
    `preflight.py` sets `"models": spec["arms"]`). They were not hashed from the loaded files,
    although PROTOCOL asks to record each model SHA-256. The settings field is also copied, but
    the server command lines and request payloads corroborate it. The REPORT wording "model file
    hashes from the SPEC" is accurate but should say explicitly that the hashes were not
    measured.

### NIT

- **NIT-1:** Proposer active time is not reported. From the server logs, Qwen4 used 1,005 s
  (0.279 GPU-h, 5.2 s/call, about 135 tok/s) and Gemma 4,622 s (1.284 GPU-h, 12.8 s/call,
  about 37 tok/s), against 8.948 GPU-h held.
- **NIT-2:** Some references are stale or need mapping.
  - REPORT says the a1 STOP is preserved at `b2a7c1fa` "untouched". The branch tip is now
    `c2b74286` (log attachment, merged in `282b8574`). `b2a7c1fa` is its parent.
  - COMMANDS.txt names host paths (`servers/qwen4_35b_a3b-b/`, `logs/`) without mapping them to
    the committed `servers/qwen4/` and the report root.
  - The 22:13:39Z server stop is a session note, with no committed `nvidia-smi` output.
- **NIT-3:** `run_pilot_pub.sh` computes the receipt SHA at runtime from the same file it
  pins. This has no consequence here, because attempts bind the committed receipt hashes and the
  log-prefix check passes.
- **NIT-4:** Arm order is fixed (Qwen4 first within each start). This is harmless given the
  deterministic worker shown by the identical start audits. REPORT does not state the
  duplicates-over-valid ratio (6.4 % in both arms). The mean active run time (15.3 s) is above
  the 13.347 s census figure used in the projection but within the 40.04 s timeout.
- **NIT-5:** The Qwen4 server log warns that its chat template preserves reasoning by default.
  With `--reasoning off`, no reasoning output was produced (see check 1), so no action is
  needed.

## Verdict

The run followed the re-pinned SPEC. The serving, decoding and budget rules match across arms.
The readout reproduces byte for byte. Costs and tokens reconcile, and the manifest verifies.
The findings concern interpretation and disclosure, not correctness. MINOR-1 to MINOR-3
should be added to REPORT before the coordinator carries the result forward as development
evidence. No rerun or reseal is needed.

FINAL VERDICT: ACCEPTED WITH MINORS @ eb7ee4921c6013d2152ffd9f911b918efc53bd64
