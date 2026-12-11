# Recheck: A4 code after the split (tier E, independent)

## Targets and method

**Prior review.** `A4_CODE_CLAUDE_REVIEW_20261210.md`, NOT ACCEPTED @ `ab439328` (this branch, `e05e0ab6`).

**Coordinator choice.** Split option (b).

**Targets.**

| Branch | Tip | Contents | Base |
|---|---|---|---|
| Runner | `c33271d9aa2427ee7c9da63a1f93387adae398bd` | `a4_contract.py`, `a4_freeze.py`, `a4_run.py`, tests, authorization draft, dry-run record | main `13697601` |
| Release | `e2575bb277600efef8889fb06495bf4962a3f6d2` | the runner tip plus `release.py`, `release_prerequisites.py` and tests | the runner tip |

**Method.** I used committed bytes only, in separate worktrees, and read no label or host file.

## (2) The runner keeps every train/dev reader on the original pins: pass

- Every `G5_TAILS_CODE_PINS` file at `c33271d9a` is byte-identical to main (`0b303864`):

  | File | SHA-256 prefix |
  |---|---|
  | `gate.py` | `a3f7d002` |
  | `gate_input_builder.py` | `0feed789` |
  | `labels.py` | `8f2d5569` |
  | `arms_freeze.py` | `2676cff8` |
  | `arms_constants.py` | `ec0c8aa5` |
  | `sft_data.py` | `148d4ab3` |
  | `fold_analysis.py` | `95479910` |
  | **`release.py`** | **`5b5f6d4f`** |

- At the runner tip, `release.prereg_frozen()` **passes** (prereg `aa1a961b`, tail amendment `edcd696a`), so the A4
  `build-inputs`/`score` label path and C1 stay runnable.
- `check_amendment()` accepts the signed amendment `139339a6…`, and `test_release_rows()` is empty.
- The runner merges cleanly into current main.

## (3) The release branch is a clean superset: pass, for staging only

- The runner tip is an ancestor of `e2575bb27`.
- Relative to the runner, the release branch touches only `release.py` (+269/−32), `release_prerequisites.py`
  (+1036) and tests. The `a4_*` modules are unchanged, and the branch merges cleanly into main.
- **Its `release.py` is substantially reworked beyond my earlier review.** Historical receipts now bind authority
  to the receipt's release commit (`_committed_at`, `expected=`). `prereg_frozen(expected_builder_sha256=…)` returns
  early, skipping the current-checkout builder and amendment checks. A new `for_lock` path runs the prerequisite
  checks.
- These changes alter the partition-read lock for **every** reader once merged. They need a full independent
  tier-E review at the supersession implementation tip, together with its pins, before that branch lands.
- I checked structure and tests only. I did not read the 1,036-line prerequisite checker in depth.

## (1) Fixes on the runner

| Finding | Fix at `c33271d9a` | Result |
|---|---|---|
| **B1** | New `admit` step runs before llama-server loads. It is the only free-floor check: `max(signed floor, 34 GiB, measured peak + 4 GiB rounded up)`. It refuses a card that already holds a `llama-server` and records co-tenants. Post-load `preflight` and pre-seal checks are isolation-only: the server's `/proc/<pid>/environ` has `CUDA_VISIBLE_DEVICES` equal to the leased UUID; the PID appears exactly once, on the leased UUID; a loopback listener is bound. Fixtures use 49,140 MiB with a 20,000 MiB peak (`test_c3_a4_run.py:289–316, 469–470`) | Closed |
| **B2** | The `/props` settings comparison is gone. `preflight` checks the full argv (now with `-m`, `--host 127.0.0.1`, `--port` equal to the endpoint, `--no-webui`), GGUF, server executable and template digests, `n_ctx` = 32768 and `total_slots` = 1, and stores `/props` verbatim. Requests carry the signed settings. Per-reply `finish_reason`, `reasoning_content` and usage are validated, and malformed envelopes are protocol STOPs. The fixture loads the committed real capture (`d3a_driverfix_20261129/captures/success/props.json`) | Closed |
| **B3** | `predict` and `replay` load admission and run `preflight` **before** `storage.mkdir(attempt-NN)`. Tests assert that a refused admission or preflight leaves `attempt-01` absent (`test_c3_a4_run.py:486–497, 537, 609, 629`). The replay needs its own distinct admission receipt | Closed |
| **B4** | `is_noop` is used in the runner (`a4_run.py`) and checker (`a4_freeze.py:927–928`). Duplicates get model calls and replay. The authorization draft records that duplicates stay outside the label-gated populations because the signed train/dev reader carries no audit labels for them, as for A3/A5 | Closed |
| **B5** | `_builder_primary_dev` calls `gate_input_builder.primary_dev_population` (sweep2, g5 with the signed split SHA, sweep1; no node filter). PRE-SELECT `dev_rows` are all labelled rows of `loaded.primary_dev`, inert included. The isotonic fit stays on non-inert valid-answer rows | Closed |
| m1 | The replay `comparison` text now relies on raw-reply identity | Closed |
| m2 | `_check_runtime_authorization` cross-checks the signed model, server and template fields, admission floor, code commits, A1 digest, `run_id` and measurement pin against the manifest and lease before host or label work. Model and server are pinned to `2959c1b0…` / `1d01aca7…` (`a4_contract.DECIDED_*`) | Closed |
| m3 | The contract requires exactly one `-ctk`/`--cache-type-k` and `-ctv`/`--cache-type-v` `q8_0` | Closed |
| m4 | The peak is a pinned values-free `r1_c3_a4_preflight_measurement/v1` receipt bound in the lease and in the signed note (`preflight_measurement_path`/`_sha256`). `--preflight-peak-mib` must equal it | Closed (see n1) |
| m5 | Realistic fixtures as above | Closed |

## (4) Test claims

**Runner focused suite (my run at `c33271d9a`).** `test_c3_a4_freeze.py`, `test_c3_a4_run.py` and
`test_c3_release.py` give **136 passed, 7 skipped (release-branch tests), 1 failed**.

- The failure is `test_c3_release.py::test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan`.
- It also fails on base `13697601`, where the test file is unchanged. That makes it a **pre-existing** real-PLAN
  failure, not a regression.
- The runner's own record reports 78 to 80 passed and 7 skipped for its narrower selection. That is consistent.

**Release branch (my run at `e2575bb27`).** `test_c3_a4_freeze.py`, `test_c3_release.py` and
`test_c3_release_prerequisites.py`: **118 passed**.

**Full suite.** No matched full-suite comparison for either split tip is committed. `coord/local` @ `a19c7200` still
reports the superseded combined tree, and both worker reviews defer to it. The claim of zero new failures is
**unverified** for `c33271d9a` and `e2575bb27` and must be committed before the merge and the run authorization
(n2).

## New minors

- **n1. No tool or procedure produces the measured-peak receipt.** `validate_measurement` requires a
  `r1_c3_a4_preflight_measurement/v1` receipt with `peak_mib`, the derived floor, the model, server and template
  digests and `checked_utc`, but nothing in `a4_run` writes one. Before the Ada preflight, add a reviewed
  `measure` subcommand, or a Compute-card procedure, that defines how the peak is sampled. It should take the
  server PID's maximum `used_memory` over the load and a fixed set of synthetic or train/dev prompts at the signed
  cap, with no labels, then emit the receipt.
- **n2.** Matched full-suite comparisons against main for both split tips are missing, as described in (4).
- **n3.** The runner's `a4_freeze.secondary_predictions` imports `release_prerequisites`, which exists only on the
  release branch. That fails closed (`ImportError`) and is unreachable before a test release. Note it, or guard it
  with an explicit `A4FreezeError`.
- **n4.** `_builder_primary_dev` gives the sweep2 source no `split_sha256`, so it uses the builder default, while
  `arms_freeze` passes per-source split digests. T0 assignments are the same under v1 and v2, but passing the
  record's split digest for both gate sources would make the identity with A3/A5 explicit.

## (5) What is left before the Ada preflight and the run authorization

| # | Item | Owner |
|---|---|---|
| 1 | Merge the runner branch `c33271d9a` to main after a committed matched full-suite comparison with zero new failure IDs (n2). Fix n1 (measure step) and optionally n3/n4 first; a re-check of only those deltas is enough | Local; coordinator |
| 2 | Values-free Ada preflight at the merged commit: `admit` before load; server start with the pinned argv (fixes the `--port` and absolute `-m` values); the measured-peak receipt (n1); maximum reply length on synthetic or train/dev prompts, which sets `max_tokens` at ≥ 2× (proposed 256); template path and digest (embedded or separate); verbatim `/props` | Compute (coordinator admission) |
| 3 | 6,658-ID roster digest. Compute the A5 roster digest and pass it as `--roster-sha256`; `build-inputs` then verifies it and writes the inputs manifest, whose SHA goes into the note | Compute (host) / Local |
| 4 | Production train/dev dry-run (R2-M2, open) | Compute |
| 5 | Signed run note. `run_id`; `code_commit` (the merged runner); `code_review_commit` (a later review-only commit); `inputs_manifest_sha256`; `template_path`/`_sha256`; `admission_min_free_mib` and `preflight_measurement_path`/`_sha256` from item 2; `signed_utc` | Author; coordinator publishes |
| 6 | Release branch: a full tier-E review at the supersession implementation tip (see §3), the signed supersession with final digests, then merge, all before any test release. This is **not** needed for the A4 run | Reviewer; author; coordinator |

FINAL VERDICT: ACCEPTED WITH MINORS @ c33271d9aa2427ee7c9da63a1f93387adae398bd

Release branch: ACCEPTED WITH MINORS @ e2575bb277600efef8889fb06495bf4962a3f6d2 — accepted only as the staged clean
superset. It is not accepted for merge until a full tier-E review of its reworked reader lock and prerequisite
checker at the supersession implementation tip.

---

# Addendum: n1 and n2 on the runner, @ `0c945b3a2d73e02381900cda3b90648885104472`

**Scope.** The delta `c33271d9a..0c945b3a2` contains two commits, `ff4bdf7e` and `0c945b3a`. It changes only:

- `r1/c3/a4_run.py` (+173, the `measure` step);
- `r1/tests/test_c3_a4_run.py` (+55);
- one paragraph of the authorization draft;
- the dry-run record.

## (2) Nothing else changed: pass

- `release.py` is still `5b5f6d4f`.
- Every `G5_TAILS_CODE_PINS` file is byte-identical to main `6a0936e6`.
- The tip merges cleanly into main.
- `a4_run` is imported only by its own test. `a4_contract.py` mentions it only in text.

## (1) The `measure` step: pass

`a4_run measure --runtime --lease --endpoint --server-pid` produces the measurement receipt in four steps:

1. It starts a sampler thread that polls the all-card `nvidia-smi --query-compute-apps` every 50 ms and keeps the
   maximum `used_memory` for the server PID **on the leased UUID**. It STOPs on malformed samples and STOPs if no
   sample was ever observed.
2. It waits for `/health` to report `ok`. The sampler is already running, so it covers model load.
3. It checks the server's identity before sending any prompt:
   - `CUDA_VISIBLE_DEVICES` (the runner's and the server's `/proc/<pid>/environ`) equals the leased UUID;
   - the endpoint port equals the signed `--port`;
   - the server executable, GGUF and template digests equal the pins;
   - the full argv is exact;
   - the card is an RTX 6000 Ada;
   - `/props` reports `n_ctx` 32768 and `total_slots` 1, and the model path and digest match;
   - all-card isolation holds: the PID appears once, on the leased UUID;
   - the loopback listener PID equals the server PID.
4. It sends three fixed **synthetic** prompts, with no proposal, feature or label, using the signed request
   (`cache_prompt: false`, temperature 0, seed 0, the signed `max_tokens` cap). It then emits
   `r1_c3_a4_preflight_measurement/v1` with `gpu_uuid`, `peak_mib`, `admission_min_free_mib` =
   `max(34 GiB, ceil(peak + 4 GiB))`, the three digests and `checked_utc`, and validates the receipt with the shared
   `validate_measurement`.

The step is values-free. The binding to the rest of the run was already in place at `c33271d9a` and is unchanged:

- the lease's `preflight_measurement` pin;
- the signed note's `preflight_measurement_path`/`_sha256` and `admission_min_free_mib` (at least the measured
  floor);
- `admit`, which re-validates the receipt and requires `--preflight-peak-mib` to equal it.

The draft and the dry-run record now give the order: start the measurement server, run `measure`, bind the result
in the note, stop that server, then `admit` before the prediction server loads.

## (3) Tests and whether a full-suite re-run is needed

- **My run at `0c945b3a2`.** `test_c3_a4_run.py` and `test_c3_a4_freeze.py`: **81 passed, 7 skipped** (the skips
  are release-branch tests). New tests: `test_measure_tracks_load_and_fixed_capped_prompts` and
  `test_authorization_runtime_and_measured_peak_mismatches_refuse_before_attempt`.
- **Local's report** (`coord/local` @ `23b3593a`, `reports/20261210-01-a4-runner-release-final.md`). It gives a
  matched full suite at `c33271d9`: 0 new failures, 0 missing. It also gives one at `0c945b3a2`: **134 failed, 3888
  passed, 203 skipped, 185 errors; 319 IDs, 0 new, 0 missing** against base `13697601`.
- **No further full-suite run is needed.** The delta touches only `a4_run.py` and its test, nothing else imports
  `a4_run`, and Local has already reported the full suite at this exact tip.

## Remaining minors (non-blocking)

- The `/health` wait loop retries with no pause. It would spin if the server never comes up. Add a short sleep.
  There is deliberately no timeout, per R1-NO-TIMEOUT.
- The synthetic prompts are short. llama.cpp allocates the K/V cache and compute buffers at load for `-c 32768`,
  so the peak is dominated by load and the 4 GiB margin covers prompt-length effects. One synthetic prompt near the
  real A4 prompt length (about 800 tokens) would make that explicit.
- The `measure` help text says "RSS" but the step measures GPU `used_memory`.
- The dead `ps`/`rss_kib` fixture branch was disclosed by the worker review.

**Conclusion.** n1 and n2 are closed. The runner may be merged to main, and Compute may run the values-free Ada
preflight (`measure`, then `admit`, then `preflight`) at the merged commit.

FINAL VERDICT: ACCEPTED WITH MINORS @ 0c945b3a2d73e02381900cda3b90648885104472

---

# Addendum: the NaN feature-table reader, @ `0d89bf898059453559a3341282c77e7d3ae8703f`

## Scope

**Target.** Branch `local-20261211-a4-nan-reader`, two commits on main `969c9ba0`: `9db8011f` and `0d89bf89`. The
delta changes only:

- `r1/c3/a4_run.py` (+90/−3);
- `r1/tests/test_c3_a4_run.py` (+72);
- one paragraph of the authorization draft.

**Trigger.** Compute's `build-inputs` STOP (`reports/20261210-197-a4-preflight-build-stop.md`): the signed Sweep 2
table `379b17ca…` carries `NaN` literals.

## (4) Nothing else changed: pass

- `release.py` is still `5b5f6d4f`.
- Every `G5_TAILS_CODE_PINS` file is byte-identical to main `cddfdf26`.
- The tip merges cleanly into main.
- The draft now requires `code_commit` to contain this reader fix, keeps `code_review_commit` as a later
  review-only descendant, and leaves the table pins unchanged.

## (1) Scope of NaN acceptance: correct for Sweep 2 and G.5

`_feature_table_jsonl` accepts the `NaN` token only as a top-level value of `row.features[k]`, and only for
`k ∈ NAN_FEATURE_FIELDS[source]`. It refuses `Infinity`, `-Infinity`, `1e999` overflow, nested non-finite values,
duplicate keys and any non-finite value outside `features` (IDs, hashes, nodes and so on).

I checked both nullable lists against the featurizers:

- **Sweep 2.** `{old_num, new_num, log_ratio, direction, last_key_delta_z, last_key_kept, recorded_gain_z}` is
  exactly the set of `c3_features/v3` fields that `features.py` can set to `nan`: `_num`, `log_ratio`, `direction`
  (`:176–181, 408–409`); `last_key_*` and `recorded_gain_z` (`:428–432`).
- **G.5.** The G.5 set equals `g5_features.NO_T1_SOURCE` minus its three categorical fields
  (`sweep2/t1_tasl/g5_features.py:66–68`). The raw-state flags `cfg_equals_incumbent` and `full_seen_before` stay
  finite, per D2 A and D9 B.

A3/A5 read these tables with plain `json.loads`, which accepts NaN anywhere. A4 is stricter but admits the same
legitimate encodings. Manifests, receipts, outputs and HTTP metadata keep `_strict_json` and `_strict_jsonl`
(`test_non_table_json_readers_remain_strict`).

## B1 (blocking): the Sweep 1 repeat-key table is still read strictly

`build_inputs` (`a4_run.py`, the `_strict_jsonl(raw_sweep1, "Sweep 1 repeat keys")` read) and `load_signed_manifest`
(`:1387`) still parse the Sweep 1 table with the strict reader.

That table is pinned as `feature_tables.sweep1.arms_proposals_sha256` `d0048567…`. It is the re-derived Sweep 1
**arms** table written by the same `c3_features/v3` featurizer, and the record's FEAT-ONE identity check describes
its comparison as "NaN-aware". It will almost certainly contain the same `NaN` literals. `build-inputs` would then
STOP again, now on the Sweep 1 table, after the Sweep 2 table passes.

**Fix.**

- Read the Sweep 1 table with `_feature_table_jsonl`, using a `sweep1` schema equal to the Sweep 2 v3 nullable set,
  in both places. Keep `proposal_id`, `node`, `incumbent_hash` and `candidate_hash` strict.
- Add a regression with a NaN-bearing Sweep 1 row.

Also confirm against the host table, values-free, that every Sweep 1 row's `node` is in `t0_nodes`. The existing
"out of scope" check would refuse, for example, an `openml_wdbc` Sweep 1 row, and the builder does not need that
filter for repeat keys. I could not confirm the Sweep 1 node set from committed bytes.

## (2) Hash before parse: minor

`load_signed_manifest` checks the SHA-256 before parsing. `build_inputs` parses the raw bytes and then compares the
raw-byte SHA-256 with the record before accepting any row. That is the same order as before. It is still
fail-closed and the hash is over the raw bytes, but hashing first would avoid interpreting unsigned bytes at all.
Swap the two lines.

## (3) Prompt rendering: no change introduced

A4 prompts come only from the unchanged `prior_model.ManagerQuestionPrior.prompt`, which renders the features with
`json.dumps(..., default=str)`. A missing numeric feature appears as the JSON token `NaN`. That is the existing A4
template the signed amendment fixes. Before this fix no prompt could be built, so nothing earlier is altered.

It is not the A5 text, by design:

- A5's Kev serializers print `nan` (T0, `serialize.py:90`) and `n/a` for fields without a T1 source
  (`serialize_t1.py`);
- A4 shows `NaN` for the same fields.

In both cases no T0 value is shown for a T1 field without a source. The HTTP body is built with `allow_nan=False`,
but the prompt is a string, so this is safe. No runner output serializes feature rows.

## (5) Tests

- **My run at `0d89bf898`.** `test_c3_a4_run.py` and `test_c3_a4_freeze.py`: **101 passed, 7 skipped**. The new
  regressions cover:
  - preserved NaN bytes for each source and field;
  - refusals outside `features` and outside each source's nullable set;
  - refusals of Infinity, overflow and duplicate keys;
  - strict non-table readers.
- **Local's report** (`local-report-20261211-a4-nan-reader` @ `a12cf2d8`) gives a matched full suite of 336/336
  failure IDs, 0 new and 0 missing.

## Verdict

The Sweep 2 and G.5 reader is correct and properly scoped. The same fix must also cover the Sweep 1 repeat-key
table, or the next `build-inputs` will STOP. That is a one-line reader change in two places plus a test, and a
re-check of that delta is enough. After that, `build-inputs` can proceed.

FINAL VERDICT: NOT ACCEPTED @ 0d89bf898059453559a3341282c77e7d3ae8703f

---

# Addendum: the Sweep 1 reader and the WDBC rule, @ `b41e16ed6e7b027d392910749e757119ba7432e5`

## Scope

**Target.** Branch `local-20261211-a4-sweep1-reader`. It is rebased onto main `394e6102`, and `a4947ea8` is
byte-identical in the A4 files to the reviewed `0d89bf89`. The A4 delta `a4947ea8..b41e16ed` changes `a4_run.py`
(+36/−?), `a4_freeze.py` (+19/−?), two test files and one draft paragraph.

**Checks.**

- `release.py` is still `5b5f6d4f`.
- Every `G5_TAILS_CODE_PINS` file equals main `394e6102`, and the branch merges cleanly.
- Focused tests (`test_c3_a4_run.py`, `test_c3_a4_freeze.py`) at `b41e16ed`: **108 passed, 7 skipped**.

## What the delta does correctly

**(1) Sweep 1 reader.**

- `build_inputs`, `load_signed_manifest` and the record checker (`a4_freeze._check_sources`, for both the source
  tables and Sweep 1) now parse with `_feature_table_jsonl`, using a `sweep1` nullable set identical to Sweep 2's.
- Kept rows still pass the strict loop: unique string `proposal_id`, `node ∈ t0_nodes`, non-empty
  `incumbent_hash` and `candidate_hash`, no label fields.
- A row whose `node` is missing or not a string is not skipped; it fails the strict loop.

**(2) Hash before parse.** The raw-byte SHA-256 is now checked **before** parsing in `build_inputs`. That fixes the
minor from my previous addendum. `load_signed_manifest` and the checker already worked this way.

**(4) Draft.** The authorization draft states the Sweep 1 rule and the hash-first order.

**(3) The skip is implemented exactly as decided.**

- `_sweep1_primary_rows` drops rows whose `node` is a non-empty string outside `primary["t0_nodes"]`, and only
  those.
- It records `{n_rows, nodes}` in the manifest as `sweep1_excluded_nodes`.
- The manifest load and the checker re-derive that value and compare it.

## B2 (blocking): the coordinator rule conflicts with the signed population and ARMS-WDBC A

The rule assumes the 6,658 IDs are seven-node T0 plus T1. They are not:

- **The roster includes WDBC.** The A5 predict-only protocol, which supplies the 6,658-ID roster that A4 binds,
  says: "Full arms cover the eight T0 nodes (including the WDBC sensitivity row) and the eight admitted G.5 nodes"
  (`proposals/trackp_p4_predict_only_20261208/PROTOCOL.md:12–13`). So the Sweep 2 table, and the 6,658, contain
  `openml_wdbc` rows.
- **The gate needs them.** The gate builds a `wdbc_sensitivity` run on all eight T0 nodes
  (`gate_input_builder.py:80–81, 547–557`). The confirmed record carries A1 and A2 vectors for `openml_wdbc`.
- **ARMS-WDBC A says A3 trains and selects on all eight.** R1-ARMS-DECISIONS: "A3 trains and selects on all eight T0
  nodes plus T1; the T0 node set governs evaluation only." `t0_nodes` (seven) is the **evaluation** set, not the arm
  population or the PRE-SELECT set.

Three consequences at `b41e16ed`, none exercised yet on the host (Compute's runs stopped earlier):

1. **The Sweep 2 table will refuse.** `_validate_table_rows("sweep2")` requires `node ∈ t0_nodes`. The
   `openml_wdbc` rows in the signed Sweep 2 table make `build-inputs` STOP with "proposal node is outside the signed
   A4 node set", right after the Sweep 1 table passes.
2. **The WDBC population will diverge from A3/A5.** Skipping the 653 Sweep 1 WDBC rows removes WDBC train repeat
   keys. Repeat keys are node-scoped (`repeat_key = node|incumbent|candidate`), so this changes only WDBC Sweep 2 dev
   rows. Those rows would enter A4's PRE-DUP primary dev population although A3/A5's
   `B.primary_dev_population`, built over the full Sweep 1 table, excludes them.
3. **PRE-SELECT will refuse or drop WDBC.** `validate_preselect` requires the per-node keys to equal `t0_nodes ∪ t1`
   (seven T0 nodes). Labelled WDBC dev rows would add an `openml_wdbc` per-node score, which STOPs. Filtering them
   instead would contradict ARMS-WDBC A.

**Required change (coordinator rule, then Local).** For the arm population, Sweep 1 repeat keys and PRE-SELECT, A4
should use the **eight** T0 nodes (`p3_split.T0_NODES` / `gate_input_builder.ALL_T0`), exactly as A3/A5 do under
ARMS-WDBC A:

- accept `openml_wdbc` rows in Sweep 2 and Sweep 1, so there is no Sweep 1 skip (`sweep1_excluded_nodes` would be
  `{n_rows: 0, nodes: []}` or can be dropped);
- set the PRE-SELECT expected nodes to all eight T0 nodes plus the T1 nodes;
- keep `t0_nodes` (seven) only where evaluation uses it.

**Pre-run check for Compute (values-free).** On Ada, read only `proposal_id` and `node` from the signed Sweep 2
table and report the node counts, as was done for Sweep 1 in 201. This confirms the WDBC rows and that
8 + 8 nodes give exactly 6,658.

## Infinity tokens (condition)

Compute 201 counted 494 Sweep 1 lines with "`NaN`/`Infinity`" without separating the two. The reader refuses
`Infinity`; the A3/A5 readers (`json.loads`) would accept it. The v3 featurizer has no path that writes ±inf for
the nullable fields under finite `sigma_node`, so these are probably all `NaN`. Before the next `build-inputs`, have
Compute report, values-free, the counts of `NaN`, `Infinity` and `-Infinity` tokens and the feature key names they
occur under, for all three tables. If an `Infinity` occurs in a declared nullable field, admitting it needs an
explicit coordinator or author decision.

## Verdict

The reader mechanics are correct: the Sweep 1 NaN reader in all three places, hash before parse, explicit counted
exclusion. The decided WDBC rule, however, is inconsistent with the 6,658 roster and with ARMS-WDBC A. As built,
`build-inputs` will STOP on the Sweep 2 WDBC rows, and even if it passed, A4's WDBC population and PRE-SELECT set
would diverge from A3/A5. Revise the rule to the eight-node T0 arm population, apply it in Local's code, and
re-check that delta.

FINAL VERDICT: NOT ACCEPTED @ b41e16ed6e7b027d392910749e757119ba7432e5

---

# Addendum: the eight-node T0 arm population, @ `33861bf905f93c1ef0375faf8a2797a91c2cc74f`

## Scope

**Target.** One commit, `33861bf9`, on the reviewed `b41e16ed`. It changes `a4_run.py` (+?/−?, net −22),
`a4_freeze.py`, two test files and one draft paragraph. The rule follows the corrected card.

## (4) Nothing else changed: pass

- `release.py` is still `5b5f6d4f`.
- Every `G5_TAILS_CODE_PINS` file equals main `8df52bf7`.
- The branch merges cleanly into main.

## (1) The eight-node set is used in all three places, with nothing skipped: pass

- `_validate_table_rows("sweep2")`, the Sweep 1 loops in `build_inputs` and `load_signed_manifest`, and the
  checker's `_check_sources` all use `p3_split.T0_NODES`. That is the eight T0 nodes including `openml_wdbc`, the
  same set as `gate_input_builder.ALL_T0`.
- `_sweep1_primary_rows` is removed. No Sweep 1 or Sweep 2 row is skipped by node.
- A node outside the eight T0 or the T1 suites is still a STOP ("out of scope"; tested).
- `sweep1_excluded_nodes` is removed consistently from `a4_run.MANIFEST_KEYS`, `a4_freeze.MANIFEST_KEYS`, the
  builder, the manifest load and the checker, and a test asserts it is absent.
- The Sweep 1 NaN reader, hash-before-parse, and strict IDs, nodes and hashes are unchanged.
- No `primary["t0_nodes"]` use remains in `a4_run.py` or `a4_freeze.py`. A4 has no evaluation step, so nothing
  needs the seven-node set.

## (2) PRE-SELECT keys: pass

The expected PRE-SELECT nodes are now `T0_NODES ∪ t1_nodes`, in the scorer (`a4_run.py:1971–1972`) and in the
record checker (`a4_freeze.py:1474–1476`). Nodes without a labelled dev row are listed in `left_out` as "no labelled
dev row", so the score is the node-equal mean over eight T0 plus T1 nodes, as ARMS-WDBC A prescribes for A3.

## (3) Population identity with A3/A5: pass by construction, with one minor

- The population comes from the same function, `gate_input_builder.primary_dev_population`. It is called over the
  full Sweep 2, G.5 and Sweep 1 tables, WDBC included, with node-scoped repeat keys.
- WDBC dev rows are therefore treated exactly as in A3/A5.
- The checker's end-to-end fixture now uses a real WDBC train instance.
- The synthetic 6,658-row roster test passes (`test_c3_a4_run.py:178, 416–418`), and Sweep 2 WDBC rows are accepted
  (`test_sweep2_wdbc_is_in_the_arm_population_not_just_evaluation`).

**Minor (carried over, n4).** `_builder_primary_dev` passes `split_sha256` only for G.5, while the A3 builder passes
each source's digest. T0 assignments are the same in v1 and v2, so the result does not change. Even so, passing the
record's split digest for Sweep 2 and Sweep 1, plus one test asserting equality with the `arms_freeze` call on a
fixture with a WDBC train/dev repeat-key pair, would make the identity explicit.

## (5) Tests and full-suite status

- **My run at `33861bf9`.** `test_c3_a4_run.py` and `test_c3_a4_freeze.py`: **109 passed, 7 skipped**. This matches
  Local's checkpoint.
- **Matched full suite: not yet reported.** Local's checkpoint (`local-report-20261211-a4-sweep1-reader` @
  `2dca3d39`, `reports/20261211-a4-eight-node-correction-checkpoint.md`) says it "is running".
- **Condition.** Before the merge, Local must commit the matched full-suite comparison at `33861bf9` with 0 new
  FAILED/ERROR IDs. The delta is confined to the A4 modules and their tests, so a clean focused suite plus that
  matched comparison is enough.

## Before Compute reruns `build-inputs`

Two values-free checks are still recommended:

- the Sweep 2 node counts, which should be 8 T0 plus 8 T1 nodes giving 6,658;
- separate counts of `NaN`, `Infinity` and `-Infinity` tokens per feature key, for all three tables. The reader
  admits only `NaN`, in the declared nullable fields.

FINAL VERDICT: ACCEPTED WITH MINORS @ 33861bf905f93c1ef0375faf8a2797a91c2cc74f

---

# Addendum: forbidden-field projection, @ `0a050c22a8a84b2f5babab483354a71f6e0a4bee`

## Scope

**Target.** One commit on main `e2fceb08`, which already carries the eight-node fix. It changes `a4_run.py`
(+58/−?), `a4_freeze.py` (+16/−?), two test files and the draft paragraph.

**Trigger.** Compute report 206: `metric` appears in every Sweep 1 and Sweep 2 row, and G.5 has 61 **string**
`"-Infinity"` values in `delta_hat`.

## Nothing else changed: pass

- `release.py` is still `5b5f6d4f`.
- Every `G5_TAILS_CODE_PINS` file equals main `e2fceb08`.
- The branch merges cleanly.

## Projection, as decided: pass

- `_project_table_rows` removes every top-level field in `FORBIDDEN_TABLE_FIELDS` from the in-memory rows of all
  three tables. It runs after the strict reader and the raw-byte SHA-256 check, and before row validation, in three
  places:
  - `build_inputs`;
  - `load_signed_manifest`;
  - the checker's `_check_sources`, for the source tables and for Sweep 1.
- The raw bytes are stored unchanged and still pinned. The test asserts byte equality and the source digests.
- Per-source drop counts are bound in the manifest as `dropped_forbidden_fields`, with exactly the keys `sweep1`,
  `sweep2` and `g5`, field names restricted to the forbidden set, and positive integer counts. The manifest load and
  the checker re-derive the counts and STOP on a mismatch.
- The strict reader still runs first over the whole row, so a non-finite number in a dropped field would still
  STOP.
- The forbidden-field checks after projection remain as backstops.

**Nothing dropped reaches A4.** A4 consumes only:

- `proposal_id`, `node`, `incumbent_hash`, `candidate_hash` and the `noop` flag;
- `features` restricted to `FEATURES` (`prior_model.ManagerQuestionPrior.prompt`);
- `edit`;
- the receipted train/dev labels, through `AF.training_rows`.

The new test asserts that no forbidden field remains in any loaded row, and that the calibration contract,
`primary_dev` and `inert_ids` are identical to a baseline without `metric`.

## G.5 `delta_hat` `"-Infinity"` strings: not an A4 input

- `delta_hat` is not read by any A4 feature, prompt, PRE-SELECT or calibration path (`git grep`: no use in
  `a4_run.py`).
- It is a string, so the NaN reader leaves it alone, and it stays in the row as provenance. The test asserts it
  survives unchanged.
- The A3/A5 handling is untouched.

## Tests and full suite

- **My run at `0a050c22`.** `test_c3_a4_run.py` and `test_c3_a4_freeze.py`: **111 passed, 7 skipped**.
- **Local's report** (`local-20261211-a4-metric-report` @ `7b5d96bb`). The matched full suite has 257 FAILED/ERROR
  IDs on both base `e2fceb08` and tip, **0 new and 0 missing**. The two extra passes are the new projection tests.

## Minor and Compute check

- The projection drops **any** forbidden field, which is the decided rule. The forbidden set includes label-like
  names (`delta_true`, `soft`, `evaluation`, …), and in a signed table their presence would be a provenance
  anomaly worth seeing. When Compute runs `build-inputs`, it should confirm that `dropped_forbidden_fields` is
  exactly `{"sweep1": {"metric": 4999}, "sweep2": {"metric": 5012}, "g5": {}}`, as Local predicts. Any other field
  name should be a STOP for coordinator review before the run authorization.
- Run the Compute handoff from a fresh full checkout after both `0a050c22` and the review-only commit are on main,
  as Local's report states.

FINAL VERDICT: ACCEPTED WITH MINORS @ 0a050c22a8a84b2f5babab483354a71f6e0a4bee

---

# Addendum: P3 split admissibility, @ `c04ffc2aeba790d4dd75382d16e298504229363d`

## Scope

**Target.** One commit on main `1aa8a6a7`, which already carries the projection fix. It changes `a4_run.py`
(+49/−?), `a4_freeze.py` (+20/−?) and two test files.

**Trigger.** Compute reports 210 and 211: the signed Sweep 2 receipt `de95b218` cites P3 **v1** (`b5967dd7`), while
the record pins **v2** (`4dd46796`).

## (4) Nothing else changed: pass

- `release.py` is still `5b5f6d4f`.
- Every `G5_TAILS_CODE_PINS` file equals main `1aa8a6a7`.
- The branch merges cleanly.

## (1) Both sites accept exactly v1 and v2, with assignment identity checked: pass

The two equality gates are replaced by `_receipt_split_assignment`:

- `a4_run._validate_receipt`;
- `a4_freeze._check_sources`, with its exceptions converted to `A4FreezeError`.

`_receipt_split_assignment` does five things:

1. It refuses a missing, non-string or unpinned `split_sha256` unless the digest is in `p3_split.VERSION_OF_SHA`,
   which is exactly {v1, v2}.
2. It loads the receipt's split and the primary record's split through `load_pinned`, which checks the bytes.
3. It requires the complete assignment rows (instance, node, tier, split) of **every instance of the source's
   nodes** to be identical. That is all eight `T0_NODES` for Sweep 2, or the record's T1 suites for G.5.
4. Any missing node or differing row STOPs.
5. Otherwise it returns the receipt's assignment.

I checked independently that the v1 and v2 T0 assignments are identical (144 instances).

**G.5.** Its release row R1-T1-LABELS-UNSEAL cites v2, so the G.5 receipt equals the primary split, and the path
behaves as before. A v1 G.5 receipt would fail the T1 coverage check, because v1 lacks the joining nodes. That is
correct and fail-closed.

**Other receipt checks are unchanged:** source, stage `traindev`, tier, `evaluation_rows == 0`, forbidden outcome
fields, and the receipt hash against the record pin.

## (2) n4: done, identical to A3

The runner and the checker share `_primary_dev_sources`, which passes split digests `[v1, record G.5 pin, v1]` for
`[sweep2, g5, sweep1]`.

- This is exactly what `arms_freeze` passes for A3: `source_splits[src] = receipt["split_sha256"]`
  (`arms_freeze.py:~1263, 1270`).
- The committed Sweep 1 receipt `f06e37a9` and Sweep 2 receipt both cite v1
  (`docs/r1/reports/release_20261122/RECEIPT_sweep{1,2}_traindev.json`).
- The new test pins that digest vector and keeps a WDBC repeat-key row.

## (3) Sweep for other over-strict checks: done

Compute 211's AST sweep and the worker review (`review-20261211-a4-split-admissibility` @ `35e29160`, item 7) both
found only these two gates. My grep agrees.

- The one remaining `manifest["split_file"] != primary["split_file"]` (`a4_run.py:1425`) is a self-consistency check
  on a manifest written from the same primary value. It is not a receipt gate.
- The other primary comparisons are strict pins: tables, receipts, record, A1, and the repeat-key table.

Nothing else in this delta's scope would STOP `build-inputs` on the reported host inputs. The remaining unexercised
host paths are the standard A3 ones:

- `release.traindev_labels` partition locks;
- G.5 tail-law binding (`release.g5_tail_laws`, which needs the G.5 table directory's `build.json`);
- `AF.training_rows`.

The `measure`, `admit` and `preflight` steps were reviewed earlier and are unaffected.

## (5) Tests and full suite

- **My run at `c04ffc2a`.** `test_c3_a4_run.py` and `test_c3_a4_freeze.py`: **116 passed, 7 skipped**.
- **Local's report** (`local-report-20261211-a4-split` @ `5ff439d7`) and the worker review give a matched full
  suite of 199/199 FAILED/ERROR IDs, **0 new and 0 missing**. The five extra passes are the new tests.

**Minor.** `_primary_dev_sources` hard-codes v1 for Sweep 1 and Sweep 2. Reading the digest from each loaded receipt,
as `arms_freeze` does, would remove the assumption, though the result is identical today.

**Compute next.** After the merge and its review-only commit, run a fresh-checkout `build-inputs`. Confirm
`dropped_forbidden_fields` = `{"sweep1":{"metric":4999},"sweep2":{"metric":5012},"g5":{}}`. Then run `measure`,
`admit`, `preflight` and the train/dev dry-run.

FINAL VERDICT: ACCEPTED WITH MINORS @ c04ffc2aeba790d4dd75382d16e298504229363d

---

# Addendum: reading /proc fields directly, @ `faaf7cc4da6b86451a91990bc2e87c572451a408`

## Scope

**Target.** One commit on main `673d5ff6`, which already carries the split fix. It changes `a4_run.py` (+?/−?, 28
lines) and `test_c3_a4_run.py`.

**Trigger.** Compute report 215: `build-inputs` passed, then `measure` STOPped because GNU `tr` refuses a file
operand.

## Nothing else changed: pass

- `release.py` is still `5b5f6d4f`.
- Every `G5_TAILS_CODE_PINS` file equals main.
- The branch merges cleanly.

## All four call sites are converted, with identical comparisons: pass

The four sites are:

- `_measurement_identity`: the server's `cmdline` and its `environ`;
- `_recheck_isolation`: the server's `environ`;
- `preflight`: the server's `cmdline`.

Each now calls `_read_proc_text`, which:

- reads `/proc/<pid>/<name>` as bytes, accepting only `cmdline` or `environ` and a positive integer PID;
- replaces NUL with newline and decodes the result as UTF-8. That is the same wire form the old `tr` pipe produced.

The callers keep their comparisons unchanged:

- `splitlines()` and dropping empty lines;
- argv `[0]` must be named `llama-server`, and `args[1:] == runtime["flags"]` must hold exactly;
- exactly one `CUDA_VISIBLE_DEVICES=<leased UUID>` line.

No `tr` invocation remains in `r1/c3`. The remaining subprocesses take plain arguments:

- `nvidia-smi` with query flags;
- `sha256sum` with file operands;
- `ss -ltnp` with one filter argument, `"sport = :<port>"`, which is the documented quoted-filter form.

None of them passes a file operand to a filter-only tool.

## Failure handling: pass

An unreadable, missing or invalid field raises `InfrastructureStop`: `OSError` covers permission denied and ENOENT,
and `UnicodeError` covers bad bytes. An invalid request raises `ProtocolStop`. These reads happen in `measure` and in
the pre-attempt `preflight`, or in a pre-seal isolation check. That matches the previous fail-closed behaviour, and
an admission or preflight refusal still leaves the attempt unused.

**Minor.** A non-UTF-8 byte anywhere in the server's environment would now STOP the run. The old path could also
fail, at decode. Decoding with `errors="surrogateescape"` and comparing only the ASCII `CUDA_VISIBLE_DEVICES` line
would avoid a spurious STOP. This does not block.

## Tests

- **My run at `faaf7cc4`** on macOS: `test_c3_a4_run.py` and `test_c3_a4_freeze.py` give **118 passed, 8
  skipped**. The extra skip is the live-Linux test.
- **New tests:**
  - a process-generated NUL fixture, and a check that the legacy `tr` operand form is no longer issued;
  - refusal of missing or invalid fields;
  - a live Linux `/proc` read. On macOS it is skipped, so it needs Compute's Linux run (report 217) to pass.

**Condition.** Compute's Linux focused run (report 217) must pass, including the live `/proc` test, and the usual
matched full-suite comparison must show 0 new failures before the merge. After that, `measure` can rerun on Ada.

FINAL VERDICT: ACCEPTED WITH MINORS @ faaf7cc4da6b86451a91990bc2e87c572451a408

---

# Addendum: the A4 run authorization package, @ `60a52a35ef23657cd903a46653f4aea601ba747d`

## Scope

**Target.** Branch `writer-20261211-02-a4-run-authorization` @ `60a52a35`, on main `8ca9f302`. It changes only
`docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md`, sha256 **`cdc99d43…`** (verified).

**Evidence.** Compute 218 (measurement, admission, preflight), 219 (inputs rebuild) and 220 (launch-package check,
`coord/compute` @ `56d69726`).

## (1)–(2) Fields and pending items: pass

Each key-block field matches its source:

| Field | Value | Source |
|---|---|---|
| `code_commit` | `faaf7cc4…` | the accepted execution commit |
| `code_review_commit` | `e5d17740…` | my binding, on main `8ca9f302`; the verifier accepts the pair |
| `inputs_manifest_sha256` | `aad9bb17…` | Compute 219: 6,658 IDs, roster `9ebc6139…`, dropped `metric` counts 4,999 and 5,012, G.5 none |
| `a4_amendment_sha256` | `139339a6…` | the signed amendment |
| `primary_arms_record_sha256` | `4818c70b…` | the confirmed record |
| `model_sha256` / `server_sha256` | `2959c1b0…` / `1d01aca7…` | the decided pins |
| `template_path` / `template_sha256` | GGUF path / `2959c1b0…` | the embedded template, as the runtime contract requires. The host check found the embedded 18,683-byte template equal to the registry's `ae53464b…` |
| `admission_min_free_mib` | `34816` | `max(34×1024, 21,676 + 4,096)`, from the measured peak |
| `preflight_measurement_path` / `_sha256` | attempt-i path / `99afd702…` | Compute 218 |
| `a1_constants_sha256` | `6cb2199b…` | the confirmed record |

The remaining values match R1-A4-DECISIONS and the signed amendment:

- `calibration_target` `soft0_weighted_conditional_positive_v1`;
- fallback limit 1 % with the three signed reasons;
- `max_attempts` 2 and the retry policy;
- reporting threshold 8.

The server argv digest `6963c435…` and the run ID and root `a4-predict-20261211a` are stated. The explicit
`max_tokens = 256` is approved by the signature; it is not a note key and is bound through the manifest runtime.
Only `approved`, `signed_utc` and `signed_by` are pending. The draft has no `**Unsigned.**` marker, so flipping
those three lines is enough for the parser.

## (3) Parser check: the note parses, but the runner cannot consume it (B1, blocking)

I simulated publication at the faaf7cc4 code:

- a signed copy at `docs/r1/authorizations/c3_a4_predict_only_20261211.md`, changing only the three lines;
- a dated `(author)` §10 row with `a4_freeze.auth_row_text`;
- `origin/main` set to that commit.

**Result.** `a4_freeze.check_run_authorization(path, sha, root=<main + note>, inputs_sha256=aad9bb17…,
n_predictions=6658)` **passes**. It accepts every field, including the measurement pin and the floor 34816, and
`verify_code_review_commits(faaf7cc4, e5d17740)` passes.

**The blocker: no single `--repo-root` satisfies both checks.** `predict`, `replay` and `score` (and therefore the
R2-M2 dry-run) take one `--repo-root`. `load_authorized_inputs` runs two checks against it:

1. `check_run_authorization`. It reads the signed note through `release._committed`, which requires the note to be
   committed at `repo_root`'s **HEAD** and published on main. So HEAD must be a main commit **after** the note is
   published.
2. `load_signed_manifest`, which calls `_verify_code_commits(repo_root, code_commit, …)` with **`head=code_commit`**
   (`a4_run.py:1067–1072, 1435`). That requires `repo_root` HEAD **== `faaf7cc4`**.

No checkout satisfies both. The simulation reproduces it:

- with `repo_root` at main plus the note, step 2 raises `ProtocolStop: running HEAD differs from the signed A4
  code_commit`;
- with `repo_root` at `faaf7cc4`, step 1 raises `ReleaseStop: …c3_a4_predict_only_20261211.md is absent`.

`build-inputs` passed only because it checks the amendment, which predates `faaf7cc4`, and not the run note.
Compute 220 validated the note's schema in memory only, so it could not hit this.

**Fix (Local; no change to the note's substance).** Separate the two roots:

- Read authority (PLAN, the note, the amendment, the record) from `repo_root`, which is a published main checkout.
- Verify the *executing* code by its own checkout: the repository of `Path(__file__)` must have HEAD equal to
  `code_commit`, or, equivalently, the A4 module blobs must equal `code_commit`'s.
- Call `verify_code_review_commits` without `head` against `repo_root` for ancestry and review-only.
- Add a test that publishes a synthetic note after the execution commit and runs the
  `load_authorized_inputs` → `predict` admission path end to end.

**Consequences of the fix.**

- It creates a new execution commit. That needs a review-only binding commit, as for `e5d17740`.
- The inputs manifest embeds `code_commit`, so `build-inputs` must be rebuilt (values-free, minutes). The note's
  `code_commit`, `code_review_commit` and `inputs_manifest_sha256` then change.
- The measurement receipt, floor, template, argv and every other field stay valid.

Signing now would bind a note that `faaf7cc4` can never execute.

## (4) Run and attempt rules: pass

- The run root `/data1/zli538/a4-predict-20261211a` is fresh (Compute 220).
- Outputs go only to write-once attempt directories, and admission refusal leaves the attempt unused.
- There are at most two attempts, and attempt 2 needs a preserved infrastructure STOP.
- The release guard refuses once any T0 or T1 test-release row exists, and nothing in the package reads test or
  evaluation partitions.
- R2-M2 precedes prediction, and a failed dry-run blocks it.

## (5) Publication text, for use after the B1 fix

- **Signed copy.** `docs/r1/authorizations/c3_a4_predict_only_20261211.md`: byte-identical to the accepted draft
  except `approved: true`, `signed_utc: <UTC>` and `signed_by: <author>`.
- **PLAN row.** It goes under a dated `### … (author)` heading in §10. Its exact text, required by `_auth_pattern`,
  is:
  `| R1-A4-PREDICT-ONLY | Use the signed A4 predict-only and dev-calibration authorization `docs/r1/authorizations/c3_a4_predict_only_20261211.md` sha256 `<signed sha256>`. |`
- **Signature sentence (Chinese; fill the post-fix commits and manifest).**
  签 A4 运行授权：按审阅包批准草案 `<draft sha256>`（执行 code `<new code_commit>`、审阅 `<new review commit>`、输入清单 `<new manifest sha256>`，准入空闲显存 34816 MiB，max_tokens 256，报告线 8 卡时，最多两次尝试）+ 推 main

FINAL VERDICT: NOT ACCEPTED @ 60a52a35ef23657cd903a46653f4aea601ba747d

---

# Addendum: separate authority and execution roots, @ `265d16162c1e1738d5677dcf0b1894fb7d18cb64`

## Scope

**Target.** One commit on main `8ca9f302`. It changes `a4_run.py` (+38/−12) and `test_c3_a4_run.py`. It fixes
my B1 at `60a52a35`.

## (4) Nothing else changed: pass

- `release.py` is still `5b5f6d4f`.
- Every `G5_TAILS_CODE_PINS` file equals main `8ca9f302`.
- The branch merges cleanly.

## (1) Roots: pass

**`predict`, `replay` and `score`.** `load_authorized_inputs` keeps `_check_authorization(repo_root)` first. That
reads PLAN, the signed note, the amendment and the publication check from the authority `--repo-root`. Then
`load_signed_manifest(root=repo_root)` reads the confirmed record from the same authority root. Its
`_verify_code_commits` now does two separate things:

- `verify_code_review_commits(repo_root, code, review)` **without `head`**. That covers both commits being
  ancestors of `origin/main`, the review descending from the code, a review-only diff, and exactly one accepted
  binding.
- A separate `git rev-parse HEAD` on the **executing** checkout (`_execution_root()`, the repository of
  `a4_run.py`), which must equal `code_commit`. Any git error is a `ProtocolStop`.

**Per-call checks.** `predict`, `replay` and `score` still re-run `_check_authorization(repo_root)` and
`_check_runtime_authorization`. The release guard reads `--repo-root`.

**`build-inputs`.** It keeps its HEAD check. It passes `execution_root=repo_root`, so the run root must be the
execution checkout at `code_commit`, as before (`test_build_inputs_keeps_execution_root_head_check`).

## (2) End-to-end test: pass

The extended `test_end_to_end_artifacts_pass_assemble_and_check_record` does the following:

1. It clones the synthetic paper repository and checks out the A4 code commit detached as the execution root.
2. It asserts that the signed note is **absent** from the execution checkout, and that the authority HEAD is
   **not** the code commit. So the note is published after the execution commit.
3. It runs `load_authorized_inputs(repo_root=<authority>)` with `_execution_root` pointed at the clone. This passes.
4. It continues through `predict`, `replay` (including its refusal cases) and `score`, with `repo_root=<authority>`,
   then record assembly and the checker.
5. It asserts that `_verify_code_commits(..., execution_root=<authority root>)` STOPs with "running HEAD differs".

## (3) No weakening: pass

- The signed note and its PLAN row are still required and must be published on `origin/main`.
- The manifest's `code_commit` and `code_review_commit` must equal the note's.
- The review-only rule and the binding are unchanged.
- The release guard, write-once attempts and admission-before-attempt are unchanged.

**Minors (non-blocking).**

- The execution check compares HEAD only, as the old `head=` check did. Also require a clean execution checkout
  (`git status --porcelain --untracked-files=no` empty), or compare the A4 module blobs with `code_commit`, so that
  local edits at the right HEAD cannot run.
- The authority checkout must be current main for every step. The release guard and `_committed` read its HEAD,
  while the publication check uses `refs/remotes/origin/main`. The Compute command should `git fetch` and check out
  `origin/main` there before each of `predict`, `replay` and `score`.

## (5) Tests and status

- **My run at `265d1616`.** `test_c3_a4_run.py` and `test_c3_a4_freeze.py`: **119 passed, 8 skipped**.
- **Local's checkpoint** (`local-report-20261211-a4-authority-root` @ `c21f7a50`) says the matched full suite is
  **still running**, and the worker review is pending.
- **Condition.** The matched full suite must show 0 new FAILED/ERROR IDs before the merge.

## What the coordinator does next

1. When the suite is clean, merge `265d1616`.
2. Publish a **review-only** commit descending from `265d1616` that adds exactly one structured binding. The format
   is as for `e5d17740`: a fenced `json` block
   `{"schema": "r1_c3_independent_review_binding/v1", "verdict": "ACCEPTED WITH MINORS", "code_commit": "265d16162c1e1738d5677dcf0b1894fb7d18cb64"}`,
   with the file's last line `FINAL VERDICT: ACCEPTED WITH MINORS @ 265d1616…`. I can produce it on request.
3. Compute rebuilds the inputs values-free at the new execution commit: `build-inputs` from a clean checkout at
   `265d1616`, with `--code-commit 265d1616…`, `--code-review-commit <new review-only>` and a fresh artifact root.
   - Expect 6,658 IDs, roster `9ebc6139…`, and drops `{"sweep1":{"metric":4999},"sweep2":{"metric":5012},"g5":{}}`.
   - It yields a new `inputs_manifest_sha256`.
4. Writer updates the note's `code_commit`, `code_review_commit` and `inputs_manifest_sha256`. Everything else stays:
   measurement `99afd702…`, floor 34816, template, argv, run ID and root.
5. A short recheck, then the author's signature as in my 60a52a35 addendum.

FINAL VERDICT: ACCEPTED WITH MINORS @ 265d16162c1e1738d5677dcf0b1894fb7d18cb64

---

# Addendum: the refreshed A4 run authorization, @ `be937a725f37078882306e9d48f370b5a4793e92`

## Scope

**Target.** `writer-20261211-02-a4-run-authorization` @ `be937a72`, the file
`docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md`, sha256
**`c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648`** (verified).

**State of main.** Main `dfe96682` contains both `265d1616` and `0ea2bc48`.

## (1) Diff against the `60a52a35` draft: pass

| Change | Detail |
|---|---|
| Key block | `code_commit` → `265d1616…`; `code_review_commit` → `0ea2bc48…`; `inputs_manifest_sha256` → `5977d2ce…` (Compute 223) |
| New operator paragraph | A clean execution checkout detached at `code_commit`, with HEAD verified and `git status --porcelain` empty. A separate authority checkout as `--repo-root`, where `origin` is fetched and `origin/main` checked out before each of `predict`, `replay` and `score`. These are my two minors |
| Provenance refresh | Compute 219 → 223 and bundle `…20261211k` → `…20261211l` in the prose and links |

Every other field and every other sentence is unchanged:

- run ID and root;
- amendment, record, model, server and template pins;
- admission floor 34816 and measurement `99afd702…`;
- A1 constants;
- calibration target, fallback limit and reasons, attempts and retry policy, threshold 8;
- `max_tokens 256` and the server argv.

Only `approved`, `signed_utc` and `signed_by` are pending.

## (2) Publication simulation: pass, as far as committed bytes allow

**Setup.**

- **Authority clone.** At main `dfe96682`:
  - a signed copy at `docs/r1/authorizations/c3_a4_predict_only_20261211.md`. It differs from the draft only in
    the three signature lines (6 diff lines);
  - a dated `### … (author)` §10 row in the exact `auth_row_text` form;
  - `refs/remotes/origin/main` set to that commit.
- **Execution clone.** A clean, detached checkout of `265d1616`; `git status --porcelain` is empty. The A4 modules
  were imported from it.

**Results.**

- `a4_run._check_authorization(authorization=<signed copy>, repo_root=<authority>, inputs_sha256=5977d2ce…,
  authorization_sha256=<signed sha>)` **PASS**. That is `check_run_authorization`, with every field, the floor
  34816, the measurement pin and the amendment.
- `a4_run._verify_code_commits(<authority>, 265d1616…, 0ea2bc48…)` **PASS**. That is the `load_signed_manifest`
  code check: review-only and binding at the authority root, plus the executing checkout's HEAD equal to
  `265d1616`, resolved through `_execution_root()`.
- The release guard returns no test-release rows.

**Limit.** The rest of `load_authorized_inputs`, and the admission inside `predict`, read the host bundle
(manifest bytes `5977d2ce…`, tables, receipts), the measurement receipt and a lease. Those exist only on Ada.
Compute 223 built that bundle at these exact commits. The E2E test at `265d1616` exercises the same path
synthetically through `predict`, `replay` and `score`. The first real exercise is the R2-M2 train/dev dry-run
under the signed note, which the note requires before prediction.

## (3) Signature and publication

**Signed copy.** `docs/r1/authorizations/c3_a4_predict_only_20261211.md`. It is byte-identical to draft
`c8e65edc…` except:

- `approved: true`;
- `signed_utc: <YYYY-MM-DDTHH:MM:SSZ>`;
- `signed_by: <author>`.

Its sha256 is computed after those edits, and it is published on main in the same push as the PLAN row.

**PLAN row.** It goes under a dated `### 11 December 2026 (x) — A4 predict-only authorization (author)` heading in
§10. Its exact text, required by `_auth_pattern`, is:

```text
| R1-A4-PREDICT-ONLY | Use the signed A4 predict-only and dev-calibration authorization `docs/r1/authorizations/c3_a4_predict_only_20261211.md` sha256 `<signed-copy sha256>`. |
```

**Author signature sentence.**

> 签 A4 运行授权：按审阅包批准草案 c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648（执行 code 265d16162c1e1738d5677dcf0b1894fb7d18cb64、审阅 0ea2bc48317156956ac015093f90efaac908065d、输入清单 5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6，准入空闲显存 34816 MiB，max_tokens 256，报告线 8 卡时，最多两次尝试；发布时只改 approved/signed_utc/signed_by）+ 推 main

FINAL VERDICT: ACCEPTED @ be937a725f37078882306e9d48f370b5a4793e92
