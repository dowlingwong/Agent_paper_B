# D.3c engineering-units bundle — independent tier-E review (Claude)

Code-Commit: 318fb9a74c67c69839b6626584f20d7ec8440eac
Verdict: ACCEPTED WITH CONDITIONS (may merge to main; the conditions apply to later use of the fixture and the draft, not to the merge)

**Under review.** `coord-20261211-d3c-units` at `318fb9a74c67c69839b6626584f20d7ec8440eac`. It is based on
`origin/main` `dfe9668299392abab03a6e05b081f450bf3e6dce` (the merge base equals main) and merges the seven
worker-accepted D.3c units: C4 featurizer, the fixed fixture, A5 sidecar digests, seed namespaces, C7
outcome/analysis, C5/C6/C8, and the pre-declaration pins.

**Reviewer workspace.** A fresh clone of `github.com/dowlingwong/Agent_paper_B` in my own scratch directory,
plus a base worktree at `origin/main`. I also made a fresh bare clone of `dowlingwong/autoresearch_harness`
and a detached checkout of the pinned D.3c harness `0af0a49c4bee598231ab6f2193d3e25a93838a9b`. I read no
credential file and no sealed, label, test or evaluation data. I ran only the repository's synthetic tests
and my own synthetic probes. I changed no code; this file is the only one added.

**Scope.** The four focus items in the coordinator's card. I spot-checked C5 and C6 but did not re-review them
in full.

---

## 1. Blast radius on frozen and production code

### 1.1 Files changed

`git diff --name-status origin/main 318fb9a7`: 41 files. All are additions under `r1/c3/d3c_*.py`,
`r1/tests/test_d3c_*.py`, `r1/tests/fixtures/d3c_fixed_smoke/` and `docs/r1/{authorizations,proposals,reports,reviews}/`,
**except one modified production file: `sweep2/t1_tasl/g5_features.py` (+135/−10).**

`git diff --quiet origin/main HEAD` reports no change in any of these: `r1/c3/release.py`, `release_checks.py`,
`dataset.py`, `a4_run.py`, `a4_freeze.py`, `c1_rates.py`, `arms_freeze.py`, `arms_constants.py`, `gate.py`,
`gate_input_builder.py`, `labels.py`, `fold_analysis.py`, `audit.py`, `r1/c3/train/` (including `serialize_t1.py`
and `sft_data.py`), `r1/c3/d3/`, `r1/c3/d3_*.py`, `sweep2/t1_tasl/g5_assemble.py`, or `docs/r1/arms_frozen/`.

### 1.2 Pins on `g5_features.py`

- I took the sha256 of every historical version of `g5_features.py` on main (`fe6c613c…`, `d95f3625…`,
  `a5ac12d0…`, `70e9f6a1…`) and searched the whole tree for each with `git grep`. None of them appears anywhere.
  The new hash `2f0b609b…` appears only in the D.3c draft and the C4 worker review, which is expected.
- `release.G5_TAILS_CODE_PINS` (`r1/c3/release.py:88-97`) pins gate, builder, labels, arms_freeze,
  arms_constants, sft_data, fold_analysis and release. It does not pin `g5_features.py`, and none of those
  pinned files changed.
- `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` is unchanged. It still hashes to
  `4818c70b…d178`, the value in `DEPLOYMENT_PINS.json` and the draft. No authorization note under
  `docs/r1/authorizations/` names `g5_features` apart from the new D.3c draft. The `c3_t1_labels_*` notes and
  their addenda pin the spec (`g5_tasl_spec.json`) and harness commits, not this module.
- `check_a5.py`'s `g5_features` argument is a features *table* path, not the module.
- **There is one live binding, and it is to git, not to a hash.** `release_checks._g5_unpublished`
  (`r1/c3/release_checks.py:110-114`) requires `sweep2/t1_tasl` to equal `origin/main`. `g5_integrity` then
  re-derives the sealed G.5 table through `g5_assemble`, which calls `F.featurize_ledger`, and compares the
  bytes. After the merge the paths equal main again. Byte-identity (§1.3) is therefore what keeps that
  re-derivation passing.

### 1.3 Proof that G.5, A3 and A5 outputs are byte-identical

**Who uses the module.** Production code reaches `g5_features` in two ways:

- `g5_assemble` calls `featurize_ledger`, `FeatureError`, `gate_suite`, `EXTRA_TASK_SUITES` and `describe`
  (`g5_assemble.py:600-603,745,765,828`).
- `serialize_t1` (A5 prompts and SFT data) uses only constants: `T1_NODE_INFO`, `T1_NODE_CODES`, `FEATURIZER`,
  `FEATURES_V3`, `CAT_FEATURES_V3`, `MISSING_CATEGORICAL`, `NO_T1_SOURCE`, `EXTRA_TASK_SUITES` and
  `SUITE_NAMES`.

A3 and A5 consume the already-assembled G.5 table. The only new name is `TABLED`, and only the new
`validate_prefix` uses it.

**The old code path did change.** The diff is not purely additive:

| Line (tip) | Old | New |
|---|---|---|
| `g5_features.py:177-195` `proposal_side` | no runs → `None` | no runs **and** a top-level `diff_application` dict → reads its provenance hashes |
| `:207-208` baseline | `not norm` | `not isinstance(norm, str) or not norm`; the STOP text gains "text" |
| `:211` `raw_complete` | `raw is not None` | `isinstance(raw, str) and bool(raw)` |
| `:227-233` `observe` | `not norm` / `if raw` | string-typed equivalents; the STOP text gains "text" |
| `:246-247` `raw_ok` | `is not None` on both | non-empty `str` on both |

I wrote a boundary probe (`boundary.py`, scratch only) against the base and tip modules. It shows three inputs
where the outputs differ:

- **An empty-string raw state.** The old code gives `cfg_equals_incumbent=1.0` and `raw_state_missing=0`; the
  new code gives NaN and 1.
- **A non-tabled no-run row carrying `diff_application`.** The old code returns no features; the new code
  returns a features row, and `raw_state_missing` becomes 1. That count is the build.json D9 count.
- **An integer baseline state.** The old code accepts it; the new code raises `FeatureError`.

**None of these inputs can come from G.5:**

1. **Hash types.** The G.5 harness's `diff_support.code_state_hashes` (checked at `c025f89a`,
   `src/autoresearch/trackg/diff_support.py:315-336`) always returns two 64-hex `hexdigest` strings.
   `_states` uses `prov.get(..) or run.get(..)`, so it returns either such a string or `None`. On
   `{None, non-empty str}` every old and new predicate in the table is equivalent.
2. **No `diff_application` in G.5.** In a fresh clone of the harness, `git log --all -S diff_application`
   finds only the D.3c harness commits (`562a1a4` "add D.3c C1 controller hooks" and its descendants). Every
   harness commit named in `c3_t1_labels_20261128*.md` is not a descendant of `562a1a4`, and `git grep` finds
   the string in none of them: `c025f89a…`, `2d09f9a9…`, `3a06d867…`, `3f7b09fe…`, `3f92d3c3…`, `6fc553df…`,
   `cbf7a003…`, `ccdb3774…`, `d2ce4701…`. In this repository the field occurs only in `g5_features.py` and
   D.3c files.
3. **Differential fuzz.** `diff_g5f.py` (scratch only) loads both module versions by path. It checks that all
   15 upper-case constants are equal, that `TABLED` is the only new constant, and that `describe()` is equal
   for the signed eight nodes and for all twelve. It then runs 30,000 random G.5-shaped ledgers through both
   versions. The ledgers cover every decision class, runs present, absent or empty, states in either location,
   `None` raw states, step gaps, non-finite `best_after` and W overflow. Of these, 24,356 featurized and 5,644
   raised `FeatureError` in both versions. `featurize_ledger` output (including NaN), `info` and the error
   class were identical in every case, as were 98,060 `proposal_side` calls. Result: **IDENTICAL**.
4. **Existing tests, matched base and tip.** I ran 20 production test files on both worktrees with
   `COPYFILE_DISABLE=1`:

   `test_t1_features`, `test_trackp_t1_prompt`, `test_t1_g5_seal`, `test_t1_g5_addendum`, `test_t1_g5_p11`,
   `test_c3_release`, `test_c3_a4_freeze`, `test_c3_a4_run`, `test_c3_arms_freeze`, `test_c3_c1_rates`,
   `test_p3_split`, `test_s9_split_v2_supply`, `test_trackp_p4_predict_only`, `test_trackp_p4_a5_replay_probe`,
   `test_d8_gate_synthetic`, `test_d8_gate_v31`, `test_d8_committed_gate_binding`, `test_gate_input_builder`,
   `test_d3_hpo_ref`, `test_d3_audit_g6`.

   Both worktrees gave **764 passed, 9 failed, 3 errors, 13 skipped**, and the sets of failing and erroring
   test IDs are identical. The 12 failing or erroring IDs come from this host:
   - `lightgbm` is not installed (`test_c3_arms_freeze` ×6).
   - Two hash-pinned T0 prompt tests in `test_trackp_t1_prompt` fail.
   - `test_t1_g5_seal` reports a missing `mlgym_titanic` addendum, a reader lock and a seal server.
   - One `test_c3_release` real-plan test did not raise.

   None of these involves the diff. **All 31 tests in `test_t1_features.py` pass on the tip**, including
   `test_assembly_rows_carry_features_and_re_derive_byte_identically` and `test_assembly_on_realistic_records`.

   Without `COPYFILE_DISABLE=1`, macOS bsdtar adds AppleDouble members, and the G.5 seal tar check fails 42
   further tests on both sides. That is an environment artefact.

**Conclusion for item 1.** For every input the G.5 engine can write, `featurize_ledger`, `proposal_side`,
`describe` and every constant are byte-identical before and after this bundle. So are the G.5 table and
build.json, and therefore the A3 and A5 inputs. Only error text on refused inputs changes. No frozen record,
manifest or signed note pins any changed file. The frozen and production modules listed above are unchanged.

---

## 2. Isolation

- `git grep` for `d3c_{audit,features,namespaces,outcome,placement,runner,sidecar,tree}`, `import d3c` and
  `from r1.c3 import … d3c` over `*.py`, `*.sh`, `*.toml` and the Makefile finds no importer outside
  `r1/c3/d3c_*.py` and `r1/tests/test_d3c_*.py`.
- A case-insensitive search for `d3c` in production Python finds only hex substrings inside sha256 constants
  (`audit.py:108`, `d3_hpo_ref.py:110`, `dataset.py:351`).
- The gate, release, arms_freeze, A4, C1, D.3a/b audit (`r1/c3/d3/`) and HPO-REF paths therefore cannot load
  D.3c code.
- The dependency runs one way only. D.3c imports `serialize`, `serialize_t1`, `train.types`, `d3_sidecar`,
  `serve`, `d3.learned`, `d3.launch.memory_fit`, `arms_freeze` and `analysis_guard`. It modifies none of them,
  and their hashes match `DEPLOYMENT_PINS.json` `code` (5/5 OK).

---

## 3. No hidden run authority

- **No runnable entry point that launches.** `d3c_runner`, `d3c_audit`, `d3c_placement`, `d3c_sidecar`,
  `d3c_features` and `d3c_tree` have no `__main__`.
  - The engine call is injected: `run_campaign(..., campaign: Callable, ...)` at `d3c_runner.py:680-684`, and
    `audit_campaign(..., runner=...)` at `d3c_audit.py:243-246`.
  - Nothing in the bundle imports or launches the harness, takes a lease or starts a server.
  - `d3c_placement` only evaluates an observation payload that the caller supplies. `lease_held` is a boolean
    input; the module opens no lease (worker minor C8-F2r).
  - `d3c_sidecar` makes HTTP calls only to an exact loopback endpoint (`d3c_sidecar.py:203-212`).
  - The two CLIs are `d3c_namespaces` (checks the committed seed registries) and `d3c_outcome build|analyse`
    (works on files the caller supplies, accounting and descriptive bootstrap only).
- **Label and test data.** The modules call `analysis_guard.refuse_sealed` on their inputs and outputs. No
  module reads any G.5 label or evaluation block, test split, or `r1_sealed` path. The fixture is synthetic
  (`r1/tests/fixtures/d3c_fixed_smoke/README.md`; `SHA256SUMS` verifies OK).
- **Policy slots stay open in the draft.**
  - `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261211.md:20-21` reads `approved: false` and
    `frozen: false`.
  - `:32-34` reads `baseline_policy: <author decision …>`, `verify_seed_policy: <author decision …>` and
    `fixed_verify_call_index: <author decision …>`.
  - `:49-50` reads `smoke_receipt_sha256` and `signed_by: <pending …>`.
  - The status paragraph (`:6-8`) says the draft is not an authorization or launch note.
  - No code parses this draft (`git grep PREDECLARATION` over `r1/c3/d3c_*.py` finds nothing).
- **Policy in code.** The code makes no silent choice. `LaunchSpec.from_launch` requires both `baseline_policy`
  and `verify_seed_policy` as launch-payload fields and has no default (`d3c_runner.py:264-276`). `none` is
  refused for a four-arm launch. `fixed_pair` requires an index from 1 to 80, and `per_call` must not declare
  one. The `RECOMMENDED_*` and `RUNNABLE_*` constants (`:59-61`) are informational and are used only in an
  error message. `d3c_outcome build` takes `--baseline-policy` as a required choice (`d3c_outcome.py:1003`).
- **Draft pins.** All 27 paper-file sha256 pins in the draft match the integration tip. The three harness-path
  pins refer to the other repository. `DEPLOYMENT_PINS.json` code hashes and the arms-frozen hash also match.

---

## 4. Spot-check of the C5/C6 worker review claims

- **The C6 audit fails closed. Confirmed** (`d3c_audit.py:243-321`). Before any run it:
  - verifies the campaign seal;
  - checks the campaign arm and node against the declared sets;
  - verifies the snapshot tree digest and the `pre_run_code` role;
  - checks that snapshot code-state hashes equal the campaign start and final hashes;
  - re-hashes both trees with the injected hasher;
  - compares the GPU model, which is an assertion supplied by the caller (worker minor C6-F5);
  - refuses an existing output directory.

  The runner must return exactly the requested seeds with finite metrics and 64-hex run hashes. Any exception
  writes a sealed `STOP.json` and re-raises, so the code never writes a partial row. C5 refuses a production
  campaign without a hasher before the scene exists (`d3c_runner.py:691-692,764-765`), as the worker review
  states.
- **"The Y method is identical to D.3 Y." Confirmed for the estimator**, with three implementation differences,
  none of them material:
  - Both compute `y_raw = (1/K) Σ_k [m(final|incumbent, a_k) − m(start, a_k)]` over the same K = 10 joint
    audit seeds, with `Y = y_raw / σ_node`. The D.3 version is `r1/c3/d3/audit.py:9,257-258`. The D.3c version
    is `d3c_outcome.py:655-656`, with σ applied at `:855`.
  - D.3c's final tree is the last kept state, which is the incumbent (`d3c_runner.py:561-569`; C7 re-derives
    it at `d3c_outcome.py:566-568`). Zero worker runs gives Y = 0 with no audit, matching D.3's `w=0` rule.
  - The three differences:
    - (a) `np.mean` replaces `math.fsum(...)/K`, which can differ by a few ulp.
    - (b) a sign flip for `minimize` metrics, an extension for T1 nodes.
    - (c) when start equals final, C6 still runs K start audits and reuses them for final
      (`d3c_audit.py:285-288`). D.3 runs none and sets Y = 0 by rule. Y = 0 is still enforced
      (`d3c_outcome.py:657,716`); only the audit worker-seconds and cost differ.

  None of these is a blocker. Item (c) should be stated in the pre-declaration so that the cost accounting does
  not look like a departure from D.3.
- **Worker test claims.** On the tip, all nine `r1/tests/test_d3c_*.py` files give **156 passed, 2 failed**.
  The C5/C6 worker review reports the same two failures at its base and tip (see D3C-B2).

---

## Findings

| ID | Severity | Where | Finding |
|---|---|---|---|
| D3C-B1 | minor (non-blocking) | `sweep2/t1_tasl/g5_features.py:177-195,207-211,227-233,246-247` | The old G.5 path is not literally unchanged. It now accepts top-level `diff_application` on no-run rows and treats empty or non-string hashes differently, which can change `featurize_ledger` rows and the D9 `raw_state_missing` count for such inputs. §1.3 shows these inputs cannot occur in G.5 ledgers (harness hash types; no `diff_application` in any G.5 harness commit; 30,000-ledger differential fuzz identical; `test_t1_features` 31/31 pass). Recommendation for the next touch: fence the G.5 path structurally, for example have `featurize_ledger` refuse any entry carrying `diff_application`, so the invariant does not rest on harness history alone. The STOP texts at `:208,:228` changed wording. |
| D3C-B2 | minor (test-only; condition on later use) | `r1/tests/test_d3c_fixed_smoke_fixture.py:145-157`; `r1/tests/test_d3c_outcome.py` (`test_accepted_harness_fixture_accounting_matches_c7`) | Two D.3c fixture tests fail on a fresh clone against a pristine checkout of the exact pinned harness `0af0a49c…`. One reports an `e1_candidate_tree_sha256` mismatch (`209849c2…` vs expected `2a4d32a7…`). The other raises `D3COutcomeError: … start configuration hash differs from the baseline ledger state`. They also fail on the fixture's own accepted branch (`review-20261211-d3c-fixed-fixture` `2fc387b06`). The fixed-fixture review's "2 passed" was evidence supplied to that reviewer, not a rerun. The C5/C6 reviewer saw the same two failures at base and tip. Hashed trees contain no stray files, and test-time umask and group-write modes made no difference; I did not find the root cause. This affects no production path. |
| D3C-B3 | informational | `d3c_audit.py:285-288` vs `r1/c3/d3/audit.py:238-241`; `d3c_outcome.py:655-656` | Y estimator equal to D.3 with the three noted implementation differences (fsum vs mean; minimize sign; start = final still audited, Y forced 0). State (c) in the pre-declaration's cost section. |
| D3C-B4 | informational | `D3C_PREDECLARATION_DRAFT_20261211.md` `paper_code_candidate: 717f54500…` | The draft binds the C5/C6/C8 unit commit, not the merged main commit. The draft already treats this as pending; it must be re-bound to the merged main SHA and tree before signature. |
| — | minor (carried) | per `D3C_C5_C6_C8_INDEPENDENT_REVIEW_20261211.md:327-336` | Worker minors C5-N1, C5-F10, C5-F11, C5-F12, C6-N2, C6-F5, C6-F7, C6-F8, C8-F2r and X-F2t remain open. I checked C5-N1, C6-F5 and C8-F2r against the code and agree; none is a fail-open on a supported path. |

No blocker or major finding.

## Conditions

These do not block the merge.

1. **Before the fixed fixture is cited as smoke acceptance evidence** (the draft pins it in §3–§4 and the §8 preconditions), D3C-B2
   must be root-caused and fixed, or the environment it needs must be pinned. Then both tests must pass from a
   fresh clone against the pinned harness, observed by a reviewer.
2. **Before the draft is signed**, re-bind `paper_code_candidate` and `paper_code_tree` to the merged main
   commit, and recheck the 27 file pins (D3C-B4).

## Does the bundle sit safely on main?

Yes.
- The single production file changed produces byte-identical G.5, A3 and A5 inputs for every input the G.5
  engine can write.
- No frozen record or code pin is affected.
- The `release_checks` G.5 path check is satisfied once the change is on main.
- All D.3c modules are isolated from production import paths.
- Nothing in the bundle grants run, lease, label or test authority.
- The draft stays unsigned, with both author policy slots open.

FINAL VERDICT: ACCEPTED WITH CONDITIONS @ 318fb9a74c67c69839b6626584f20d7ec8440eac
