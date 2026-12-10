# Review: A4 runner, supplementary freeze and two-record release path (tier E, independent)

## Scope and method

**Target.** Branch `local-20261210-01-a4-gate-release-path-v2` @ `ab439328696d4e39866b0ff6b3100d741bfdbe2c`, the
same tip as `-r2`. The diff runs against main `13697601`, which is its merge base, and changes:

- `r1/c3/a4_contract.py` (new, 238 lines), `a4_freeze.py` (new, 1617), `a4_run.py` (new, 1745) and
  `release_prerequisites.py` (new, 412);
- `release.py` (+162/−27);
- three test files;
- the authorization and supersession drafts and the dry-run record.

`arms_freeze.py` is unchanged; I verified it byte-for-byte.

**File digests.** The tip files match the Local report (`coord/local` @ `ec2cc60e`):

| File | SHA-256 prefix |
|---|---|
| `a4_contract.py` | `b52cf9b0…` |
| `a4_freeze.py` | `9aaec5c4…` |
| `a4_run.py` | `ae742df3…` |
| `release.py` | `e3130d53…` |
| `release_prerequisites.py` | `769f6cfb…` |

**Tests.** `test_c3_a4_freeze.py`, `test_c3_a4_run.py` and `test_c3_release.py` give **137 passed** in 217 s, which
reproduces Local's focused result.

**Direct checks at the tip.**

- `a4_freeze.check_amendment()` accepts the signed amendment (`139339a6…`).
- `test_release_rows()` returns `{T0: [], T1: []}`.
- `release.prereg_frozen()` raises **`ReleaseStop: the G.5 tail-law amendment does not bind r1/c3/release.py`**
  (§2).

I used committed bytes only and read no label, test value or host file. The settings check in B2 was judged
against the committed real `/props` capture from the same server build:
`docs/r1/reports/d3a_driverfix_20261129/captures/success/props.json`, `b11669-620d2225c`.

## 1. Blocking findings

Each blocker fails closed. Each would nevertheless stop every real run, burn the two allowed attempts, or freeze A4
values computed on the wrong population.

### B1. The admission free-memory floor is checked with the A4 server already loaded

`_recheck_isolation` (`a4_run.py:439–495`) requires `memory.free ≥ max(signed floor, 34 GiB, peak + 4 GiB)` on the
leased card. It also requires `--server-pid` to already hold a context on that card. `preflight` (pre-predict and
pre-replay) and the two pre-seal checks call it while the 31B Q4_K_M server is resident.

- An RTX 6000 Ada has 49,140 MiB. With the A4 server loaded, about 19 GiB of weights plus K/V and compute buffers,
  free memory cannot reach 34 GiB.
- Every real preflight is therefore an `InfrastructureStop`.
- R1-A4-DECISIONS (4) sets the floor **at admission**, before the server starts. That is also how
  R1-D3B-SHARED-ADMISSION applies its 34 GiB.

The tests fake 80,000 MiB free with a 1,000 MiB server (`test_c3_a4_run.py:243–247`), so they cannot see this.

**Fix.**

- Measure free memory and co-tenants in an **admission** step with no A4 server on the card, and require the
  signed floor there.
- After load and at pre-seal, check isolation only: the server PID is on the leased UUID only, the listener PID
  matches, and co-tenants are recorded. Optionally require that co-tenant memory has not grown beyond the margin.
- Add a fixture for a 48 GiB card.

### B2. The "effective settings" check cannot pass on the pinned server

`preflight` compares `/props.default_generation_settings` top-level `cache_prompt`, `temperature`, `seed`,
`max_tokens`/`n_predict` and `chat_template_kwargs` with the signed request (`a4_run.py:552–565`).

On build `b11669-620d2225c`, the committed capture shows that `default_generation_settings` has only the keys
`params` and `n_ctx`. The top-level values are therefore all `None`. Even the nested `params` hold server
defaults: `temperature` 1.0, `seed` 4294967295, `n_predict` −1. The rev 7 flags do not change those defaults; the
settings travel in each request. So every real preflight is an `InfrastructureStop`.

**Fix.** Verify what can actually be verified:

- the exact argv, already done, including `--chat-template-kwargs {"enable_thinking":false}`;
- the per-request body built from the signed runtime, which the runner already sends;
- per-reply evidence: `finish_reason`, `reasoning_content` empty, `usage`;
- `n_ctx` and `total_slots` from `/props`, as `r1/c3/d3/endpoint_guard.py` does.

Record `/props` verbatim. Build the preflight fixture from the committed capture.

### B3. An admission failure consumes an attempt

`predict` and `replay` call `preflight` inside the attempt. Any failure, including B1 and B2, writes
`attempt-NN/STOP.json`:

- attempt 1 is then used up;
- attempt 2 is allowed only after an infrastructure STOP;
- there is no third attempt (R1-A4-DECISIONS (3)).

A host or admission problem can therefore burn both attempts and force the omission route. The A5 predict-only
note sets the precedent: "An admission refusal leaves the attempt unused."

**Fix.** Run admission and preflight before the attempt directory is created. Only a failure after the first model
call, or after the attempt is opened, should seal an attempt STOP. Test that an admission refusal leaves
`attempt-01` absent.

### B4. Duplicates are treated as rule-inert

`a4_run.py:833, 1032` and `a4_freeze.py:846` define the inert set as `arms.rule_skip` (no-op **or** duplicate). As a
result, duplicates get the point mass `[1, 0, …]` (Δ = 0) with zero model calls, and they are left out of
calibration, PRE-SELECT and the replay.

The signed rule layer sets only no-ops to the inert belief, because a duplicate "has Δ ≠ 0 in general":
`gate_input_builder._rule_layer:346–355` and `arms.is_duplicate`. The A5 path does the same (`AF.is_noop`). The
amendment's host check requires "inert rows fixed by the signed rule layer". A duplicate's inert belief would also
be scored against its non-inert test label in the per-node secondary read.

**Fix.** Use `is_noop` (the `_rule_layer` predicate) in the runner and the checker. Duplicates then get one model
call each and join the calibration and PRE-SELECT populations. If the coordinator reads "rule-inert" as including
duplicates, that needs an explicit author decision, because it departs from the rule layer and from A5.

### B5. PRE-SELECT is scored on non-inert dev rows only

`_score_impl` builds `dev_rows` from `loaded.primary_dev_non_inert` (`a4_run.py:~1492`). A3 and A5 score PRE-SELECT A
on every labelled row of the PRE-DUP primary dev population (`arms_freeze.py:413–415`), inert rows included. The
authorization says "Score the uncalibrated vectors first on the PRE-DUP primary dev population".

The recorded `dev_values.A4` would therefore not be comparable to the A3/A5 values in the primary record.

**Fix.**

- Score every labelled PRE-DUP primary dev row, using the uncalibrated predictions, which already carry inert
  point masses.
- Keep the isotonic fit on non-inert valid-answer rows, as signed.
- Prefer `gate_input_builder.primary_dev_population` over the local reimplementation `_primary_dev`
  (`a4_run.py:649–662`), which adds an `allowed_nodes` filter the builder does not have. Assert equality in a test.

## 2. Sequencing (S3): the branch does not keep train/dev readers runnable on `5b5f6d4f`

The runner and the modified `release.py` sit in one tree. Every train/dev label read goes through the same
resolver, `AF.load_traindev` → `release.traindev_labels` → `open_partition` → `release_row` → `prereg_frozen` →
`_g5_tails_prereg`:

- `a4_run build-inputs` and `score` read through that chain;
- so does C1;
- so does any other reader.

At this tip that resolver STOPs (verified above). It will keep stopping until a signed supersession that pins the
replacement `release.py` is published.

`check_run_authorization` also requires the authorization's `code_commit` to be an ancestor of `origin/main`. So,
as structured, the A4 run cannot happen before the code-pin supersession is signed and published **in the same
push** as the merge. If the branch is merged without it, every train/dev reader on main breaks, C1 included. Nothing
has reached main, so no harm is done, but the order must be chosen explicitly. One of two options:

- **(a) Supersession first.** Fix B1–B5, re-review, then sign the supersession with the final digests of
  `release.py`, `a4_freeze.py`, `release_prerequisites.py` and `a4_contract.py`, then merge in one push and
  authorize the A4 run on that main commit. A4 then waits on the supersession signature.
- **(b) Split.** Merge `a4_contract.py`, `a4_freeze.py` and `a4_run.py` with the original `release.py`
  (`5b5f6d4f…`). The runner needs nothing from the modified `release.py`, and `a4_freeze` uses only symbols the
  original already has. Run A4 on that commit. Land `release.py` and `release_prerequisites.py` later with the
  signed supersession, before any test release. This decouples A4 from the supersession signature.

## 3. Checks that pass

- **Inputs and refusals.** `build-inputs` checks the signed amendment before any table or label access:
  - both feature tables must hash to the record's `feature_tables` digests, and the Sweep 1 repeat keys to their
    digest;
  - the union must be exactly 6,658 unique IDs and equal `--roster-sha256`;
  - receipts must equal `label_tables`;
  - train/dev labels are read only through receipted partitions;
  - `refuse_sealed` and refusal of symlinked or non-file paths apply throughout, and outputs are write-once.
- **Release guard.** `test_release_rows` scans raw PLAN rows conservatively, so it also sees malformed rows. It is
  checked at build, at predict and replay, and again immediately before sealing.
- **Client and isolation.**
  - The client sends the signed request (`cache_prompt: false`, temperature 0, seed 0, cap,
    `chat_template_kwargs {"enable_thinking": false}`) and records `finish_reason`, token usage and
    `reasoning_content` per call.
  - The endpoint must be loopback, and its listener PID must equal the server PID.
  - `CUDA_VISIBLE_DEVICES` must equal the leased UUID; the all-card process query shows the server PID on that
    UUID only; and the GGUF, server `/proc/<pid>/exe`, template and argv are verified.
- **Fallback, retry, journal.**
  - `truncated`, `reasoning` and `parse_failed` are charged fallbacks to the frozen A1 node vector, and any other
    `finish_reason` is a protocol STOP.
  - The running guard uses the fixed prediction-pass denominator (`n_fallbacks·100 > N_calls·1`), with replay
    excluded, and is re-checked in `score`.
  - Attempts are limited to {1, 2}, and attempt 2 needs a complete preserved attempt-1 infrastructure STOP.
  - Every call and raw reply is journalled.
- **Replay.** It runs in a new runner process with a restarted server PID and re-queries every non-inert PRE-DUP
  primary dev ID. Raw replies must be identical, and the uncalibrated vectors must agree within ≤ 1e-4.
- **Scorer.**
  - Uncalibrated PRE-SELECT A is written before the fit, using the train base rate and the existing ARMS-LEFTOUT
    reasons.
  - The isotonic targets match R1-A4-DECISIONS (1) exactly: `p_no_effect` → `soft[0]` with unit weight;
    `p_positive` → `(soft[7:12].sum() + 0.5·soft[6]) / (1 − soft[0])` with weight `1 − soft[0]`; rows below 1e-12
    are skipped.
  - The fit uses non-inert primary dev rows with valid answers; fallbacks are excluded.
  - The populations are re-derived from receipted labels against the signed manifest.
  - The output is a 12-bin prediction file over all 6,658 IDs, followed by the completion receipt.
- **Supplementary record and checker (`a4_freeze.py`, a new module; `arms_freeze.py` untouched).**
  - The supplementary record (`r1_c3_a4_supplementary_freeze/v1`, with `calibration_mode` and a committed
    PRE-SELECT pin) and the omission record are both checked, with synthetic refusal fixtures.
  - Confirmation rows must predate the test-release row, which refuses a late attachment.
  - The secondary reader derives authority from the committed row, refuses omission, and requires publication
    and the prerequisites.
- **Release path.**
  - The test-row grammar binds the primary record, the A4 disposition, the amendment and the supersession, and an
    A4 disposition is required whenever R1-A4-STAGED-FREEZE is present.
  - Both tiers must carry identical tuples.
  - `_g5_tails_prereg` lets only `release_sha256` differ, and only through a signed supersession that names the
    original pin.
  - `test_released` and `open_partition('test')` fail closed on the prerequisites.
- **Information isolation.** The runner opens only the tables, Sweep 1 repeat keys, receipts, receipted train/dev
  partitions and the runtime file. There is no D.3, Step5, decision-value or diagnostic input, and no sealed path.

## 4. Minors

- **m1.** The replay receipt's `comparison` string claims the clipped isotonic maps are "1-Lipschitz, so this
  bounds final vectors". That is false in general. Raw-reply identity, which is required, already makes the final
  vectors identical. Correct the text, because it is sealed into the receipt.
- **m2.** The runner never cross-checks the authorization's `model_sha256`, `server_sha256`, `template_*` and
  `admission_min_free_mib` against the manifest runtime (`expected_runtime` is never passed). The checker does this
  only later, at record time. `check_run_authorization` accepts any hex for the model and server, not the decided
  `2959c1b0…` / `1d01aca7…`. Compare at predict, replay and score start, and pin the two digests.
- **m3.** `validate_runtime` does not require the decided q8_0 K/V flags. Argv is compared with the signed flags,
  so only the manifest guards this. Add `-ctk q8_0 -ctv q8_0`, or the exact rev 7 spelling, to the contract.
- **m4.** `--preflight-peak-mib` is operator-supplied. Bind it to a committed values-free preflight measurement,
  per the authorization ("preflight-measured peak").
- **m5.** The fixtures are unrealistic: 80,000 MiB free, and top-level `/props` settings. Add the committed real
  `/props` and a 48 GiB card. They would have caught B1 and B2.

## 5. What remains before the A4 run authorization can go to the author

| # | Item | Owner |
|---|---|---|
| 1 | Fix B1–B5 (and m1–m5), with tests from realistic host fixtures; fresh independent re-review at the new tip; full-suite comparison | Local; reviewer |
| 2 | Choose sequencing (a) or (b) from §2. Under (a), the supersession is signed with the final digests and published in the same push as the merge. Under (b), the A4 execution commit keeps `release.py` = `5b5f6d4f…` | Coordinator (author signs the supersession) |
| 3 | Values-free Compute Ada preflight with the fixed code. Measure the server peak (sets `admission_min_free_mib`), the maximum reply length on train/dev or synthetic prompts (sets `max_tokens`, at least 2×, proposed 256), and the template path and SHA (embedded or separate). Capture `/props` | Compute (coordinator admission) |
| 4 | 6,658-ID roster digest. The value of `--roster-sha256` is the A5 predict-only roster digest. Derive it from the A5 inputs package or the host tables and bind it; `build-inputs` then checks it. Running `build-inputs` itself needs a train/dev-readable commit (item 2) | Local/Compute |
| 5 | Production train/dev dry-run (R2-M2, still open) | Compute |
| 6 | Signed run note with the real `run_id`, `code_commit`, `code_review_commit`, `inputs_manifest_sha256`, `template_*`, `admission_min_free_mib` and `signed_utc` | Author; coordinator publishes |

FINAL VERDICT: NOT ACCEPTED @ ab439328696d4e39866b0ff6b3100d741bfdbe2c
