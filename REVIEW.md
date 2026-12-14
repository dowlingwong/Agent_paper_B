# Independent Tier-E Review — Paper B compute/20261213-10 (D.3c route 1, B-2 effective-harness resolver)

Reviewer statement: I am a fresh independent tier-E reviewer. I did not write any code under review and
made no edits to the code under review. I worked only in throwaway scratch directories and a separate
clean review checkout; I pushed only the review branch `review-20261214-b2`. I used no remote hosts,
leases, GPUs, model calls, or protected/sealed data. The official TASL-2 focused/matched-suite job
(`d3c-route1-b2-suites-20261214a`) was not submitted to or accessed by me; all tests reported below are
my own local desk runs.

## Targets

- Authoritative requirement: `origin/coord/coordinator` @
  `1a0ad15cd53d0ddcf6aea4eafa8738e6a162af55`, `tasks/compute/20261213-10-d3c-launch.md`,
  section "14 Dec ~13:45 — B-2 disposition (coordinator): ONE effective-harness resolver; no other
  hard-coded harness commit".
- Previous review: `origin/review-20261214-route1` @
  `0f32d7fa3296f5343a0876cda93c63a761c9291b` (especially B-2 and its follow-up checklist).
- Paper branch `compute-20261214-10-data-link`:
  - final tip under review: `53a37b475a322cda08619902daa569cdec6a05b9`
    (tree `bcc9eba6636915c0f3d4fdb10bb4176584e5517a`)
  - parent: `ad40b2f542c442b4723bf16e2f74194857837997`
    (tree `776a26a45115fcddaebb843791180d54c9f3a172`, initial B-2 commit)
  - parent: `6cfa88bf8e66f50972851a72717f9cf3fb72c59f` (route-1 B-1 tip)
  - base: `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`
  - reviewed delta: `6cfa88bf8..53a37b475` (the follow-up `53a37b475` is exactly `ad40b2f54`
    plus one line in `tools/d3c_final_fixture_receipt.py`: setting `AR_HARNESS_ROOT` before
    importing `r1.c3.d3c_smoke`).
- Harness under review (unchanged from the previous route-1 review):
  `compute-20261214-d3c-data-link` @
  `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`
  (tree `932aabe52a243091b8e284d0622c6fb8e632e849`), base
  `100dd560a3819853aebe2d366eca581e0bd3014a`. I verified this tip/tree in a fresh local clone.

## Verdict

**ACCEPTED WITH MINORS.** B-2 is closed. The resolver, the three required callers, the final-fixture
tool, the non-skipping bound-harness tests, and the literal grep are all correct and fail closed.
No blocking issues found. The remaining items are minor hardening/cleanup and operational notes.

## Blocking issues

None.

## Checklist

1. **`effective_harness_commit(note, addendum, ...)` semantics — PASS.**
   - `r1/c3/d3c_smoke.py:419-446`: validates the note's 40-hex `harness_commit`; parses/validates
     `pin_supersessions` through `_pin_supersessions` (exact allowlist, exact row keys, 40-hex
     `from`/`to`, `R1-...` plan row); returns the note commit when no `harness_commit` row exists;
     otherwise requires `from_sha256 == note["harness_commit"]`, requires a harness root, and runs
     `git -C <harness_root> merge-base --is-ancestor from to` (fail closed on non-ancestor, missing
     checkout, or tool error), then returns `to_sha256`.
   - Fail-closed cases verified by unit tests and by direct probes: from mismatch, missing harness
     checkout, malformed `plan_row`, non-descendant/stray commit all raise `SmokeStop`.
   - Minor edge: a no-op supersession (`from == to`) is accepted because git's `--is-ancestor` treats
     a commit as its own ancestor; harmless (no harness movement), noted only as an edge case.

2. **Resolver used by all three validators; spec == effective enforced — PASS.**
   - `validate_bindings` (`r1/c3/d3c_smoke.py:1047-1052`): resolves with
     `runtime["harness_root"]`, rejects `spec.harness_commit != effective`, and passes
     `harness_root` to `_validate_matched_suite_receipt`. I also ran a scratch end-to-end probe of
     `validate_bindings` with a synthetic old->new supersession; it returned PASS for the superseded
     launch harness and STOPped when the supersession was removed.
   - `_validate_matched_suite_receipt` (`r1/c3/d3c_smoke.py:629-634,670-675,714-720`): resolves the
     launch harness and checks it against `spec.harness_commit`; the `launch` fixture lane and
     `outputs.launch_harness_commit` now use the resolved `launch_harness`. The `static` lane and
     `outputs.static_harness_commit` remain the reviewed `0af0a49c...` via
     `STATIC_FIXTURE_HARNESS_COMMIT` (`d3c_smoke.py:93`); it is not superseded by this change, as
     permitted by the ruling.
   - `_validate_prior_attempts` (`r1/c3/d3c_smoke.py:754-769`, caller at `2140-2141`): takes `note`,
     resolves, enforces spec == effective, checks supersessions, and `prior_harness_ok` accepts only
     the effective harness or the recorded supersession `from_sha256`.
   - New tests cover resolver PASS/STOP, superseded matched-suite launch lane PASS + stale-lane STOP,
     and prior-attempt acceptance of the recorded old commit.

3. **`tools/d3c_final_fixture_receipt.py` — PASS.**
   - `tools/d3c_final_fixture_receipt.py:27-60`: no hard-coded launch harness; reads the signed note,
     parses the addendum's `pin_supersessions`, calls `S.effective_harness_commit(...)` with the
     supplied harness root, optionally checks the launch spec's `harness_commit` against the resolver
     result and refuses a mismatch (`:53-59`), then requires harness HEAD == resolved value
     (`:82-83`).
   - The follow-up line `:30` sets `AR_HARNESS_ROOT` before importing `d3c_smoke`, fixing the reported
     import-time operational defect. I reproduced a full run from an environment with
     `AR_HARNESS_ROOT` and `D3C_LAUNCH_HARNESS` unset: exit 0, receipt PASS at harness
     `51c4a169...` / tree `932aabe5...`, `pytest_passed=2`, `pytest_skipped=0`,
     `distinct_verify_pairs=true`, seeds `[201,202]` and `[[79203,79204],[79205,79206]]`.
     A mismatched launch spec was refused with `RuntimeError` (exit 1) and no output directory created.
   - `r1/tests/test_d3c_final_fixture_receipt.py:45-50`: removes the old module-level skip on a
     different harness HEAD; with `D3C_LAUNCH_HARNESS` set to a wrong commit it raises
     `AssertionError` during collection (exit 2), not a skip. Same bound-harness behavior added in
     `r1/tests/test_d3c_smoke_harness.py:20-24`. The only remaining skips are for a missing
     `AR_HARNESS_ROOT` (not a wrong harness HEAD).

4. **Grep of both repos for `100dd560` / `0af0a49c` / 40-hex commit literals — PASS.**
   - Commands used are listed below. In the paper branch there is **no** `100dd560` literal in
     live launch code (`r1/c3/d3c*.py`, `tools/d3c_final_fixture_receipt.py`). The only 40-hex commit
     literal in those live paths is the intentional static-lane golden
     `STATIC_FIXTURE_HARNESS_COMMIT = "0af0a49c4bee598231ab6f2193d3e25a93838a9b"`.
   - In the harness repo `51c4a169`, there are zero `100dd560`/`0af0a49c` matches anywhere, and zero
     40-hex literals in `src/`.
   - Remaining literals and justifications are listed in the section below. None silently pins the old
     launch harness in the live launch path.

5. **Tests — PASS (local).** Full command outputs are in the Tests section:
   - resolver/prior/matched-suite unit tests: 7 passed;
   - focused smoke + runner files: 78 passed, 1 skipped (pre-existing Linux-only `/proc` test on macOS,
     unrelated to the launch lanes);
   - final-fixture receipt test + smoke-harness test on `51c4a169`: 8 passed, exit 0;
   - static fixture lane on `0af0a49c`: 5 passed; launch fixture lane on `51c4a169`: 1 passed;
   - final-fixture tool end-to-end PASS and mismatched-launch-spec STOP;
   - bound-harness env mismatch fails collection (no skip);
   - scratch `validate_bindings` supersession PASS/STOP probe passed.
   - Not run here: the official remote focused+matched suites (TASL-2 job), per the no-remote scope.
     Those receipts remain the lead/coordinator evidence.

6. **Regression risk for existing launch-05/06 bindings — PASS / no regression found.**
   - Addendum without `harness_commit` supersession: the resolver returns the note's committed
     harness (`100dd560...` for the existing signed note), so `validate_bindings` still enforces
     `spec.harness_commit == 100dd560...`; the matched-suite launch lane still requires `100dd560...`;
     the static lane still requires `0af0a49c...`; and prior attempts on `100dd560...` are accepted
     as the effective harness.
   - New launch (note `100dd560...`, addendum supersession `100dd560... -> 51c4a169...`): spec
     `51c4a169...`, launch lane `51c4a169...`, prior attempts accept either `51c4a169...` or the
     recorded `from` `100dd560...`; static lane remains `0af0a49c...`. Existing sidecar/worker-runtime
     supersession rows still pass the unchanged exact allowlist.
   - Minor/ops note: an old evidence-side script under `docs/r1/reports/...` still embeds
     `100dd560` (listed below). It is not imported by the reviewed driver. It must not be reused
     unchanged as a launch-06 runtime sidecar command; regenerate/re-bind it if launch-06 deploys
     that sidecar launcher.

## Commands and results actually run

Environment: macOS, venv Python `3.12.8`, pytest `9.2.0`, `PYTHONDONTWRITEBYTECODE=1`,
`-p no:cacheprovider`. Fresh harness clones:
`/private/tmp/pb-review-20261214-b2-harness` @ `51c4a169...` (tree `932aabe5...`) and
`/private/tmp/pb-review-20261214-b2-harness-0af` @ `0af0a49c...` (tree `2f978b93...`).
Fresh review checkout: `/private/tmp/pb-review-20261214-b2`, branch `review-20261214-b2`,
starting at `53a37b475...`.

1. Focused smoke + runner at final paper tip, `AR_HARNESS_ROOT=<51c4 clone>`:
   `pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py r1/tests/test_d3c_runner.py`
   -> **78 passed, 1 skipped in 31.41s**, exit 0. The single skip is
   `r1/tests/test_d3c_smoke.py:1394` (`skipif not Path("/proc").is_dir()`, "Linux process metadata
   only"), pre-existing and not one of the required D3C fixture lanes.

2. Focused harness-bound tests at final paper tip, `AR_HARNESS_ROOT=<51c4 clone>` and
   `D3C_LAUNCH_HARNESS=51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`:
   `pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_smoke_harness.py`
   -> **8 passed in 2.61s**, exit 0.

3. Resolver/matched-suite/prior tests:
   `pytest -q -p no:cacheprovider -rE -k "effective_harness or matched_suite_receipt_uses_superseded_harness or prior_harness" r1/tests/test_d3c_smoke.py`
   -> **7 passed, 52 deselected in 4.12s**, exit 0.

4. Bound-harness mismatch check (skip must be failure):
   `AR_HARNESS_ROOT=<51c4 clone> D3C_LAUNCH_HARNESS=000... pytest -q ... test_d3c_final_fixture_receipt.py test_d3c_smoke_harness.py`
   -> **2 errors in collection**, exit 2; both `AssertionError: bound launch harness is 000...; found 51c4...`.
   No skip occurred.

5. Static and launch fixture lanes:
   - `AR_HARNESS_ROOT=<0af clone> pytest -q ... r1/tests/test_d3c_fixed_smoke_fixture.py`
     -> **5 passed in 0.82s**, exit 0.
   - `AR_HARNESS_ROOT=<51c4 clone> pytest -q ... r1/tests/test_d3c_per_call_integration.py`
     -> **1 passed in 2.78s**, exit 0.

6. Final-fixture test/unbound checks:
   - `env -u D3C_LAUNCH_HARNESS AR_HARNESS_ROOT=<51c4 clone> pytest -q ... test_d3c_final_fixture_receipt.py`
     -> **2 passed in 1.98s**, exit 0.
   - `env -u D3C_LAUNCH_HARNESS AR_HARNESS_ROOT=<0af clone> pytest -q ... test_d3c_final_fixture_receipt.py`
     -> **2 failed** (`run_v2_diff_campaign() got an unexpected keyword argument 'verify_seed_provider'`).
     This is the expected consequence of removing the old 100dd560 module skip when the test is run
     unbound on the old static harness; the tool and official focused/full runs bind the launch
     harness `51c4a169`. Noted as a minor test-ergonomics issue, not a launch failure.

7. Final-fixture receipt tool, clean env (`env -u AR_HARNESS_ROOT -u D3C_LAUNCH_HARNESS`):
   synthetic fenced addendum with harness supersession `100dd560... -> 51c4a169...`
   (`plan_row R1-D3C-HARNESS-SUPERSESSION`) and launch spec `harness_commit=51c4a169...`:
   `python tools/d3c_final_fixture_receipt.py --harness <51c4 clone> --output <scratch> --note docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md --addendum <scratch addendum> --launch-spec <scratch launch spec>`
   -> **exit 0**, receipt PASS: `candidate_commit=53a37b475...`,
   `harness_commit=51c4a169...`, `harness_tree=932aabe5...`, `pytest_passed=2`,
   `pytest_skipped=0`, `distinct_verify_pairs=true`, `protected_partition_reads=0`;
   `receipt.json` SHA-256 `8da426f23b01eaf0e2c131bb431706c97e7f776f25f0e763f15c351de7f8dae7`.
   With the launch spec changed to `100dd560...`: -> **exit 1**,
   `RuntimeError: the launch spec harness_commit differs from the effective signed harness commit`,
   output directory not created.

8. Scratch `validate_bindings` end-to-end probe (no code edits; `/private/tmp/pb-b2-validate-probe.py`):
   synthetic old->new supersession -> PASS and returned launch harness commit; same binding with
   `pin_supersessions={}` -> `SmokeStop: the launch spec harness commit differs from the effective
   signed harness commit`.

9. `git diff --check 6cfa88bf8..53a37b475` -> clean. Diff touches exactly the five expected files:
   `r1/c3/d3c_smoke.py`, `r1/tests/test_d3c_smoke.py`, `r1/tests/test_d3c_smoke_harness.py`,
   `r1/tests/test_d3c_final_fixture_receipt.py`, `tools/d3c_final_fixture_receipt.py`.
   The follow-up commit `53a37b475` changes only line 30 of the tool (one added line) beyond
   `ad40b2f54`.

## Remaining literals and justification list

Paper branch `53a37b475`:

- **Live launch code**
  - `r1/c3/d3c_smoke.py:93` `STATIC_FIXTURE_HARNESS_COMMIT = "0af0a49c4bee598231ab6f2193d3e25a93838a9b"`:
    intentional static golden-fixture lane; the ruling keeps the static lane at `0af0a49c` unless it
    is separately superseded. Used only for the static lane and static outputs checks
    (`:671,718`). No `100dd560` literal exists in live launch code or `tools/d3c_final_fixture_receipt.py`.
- **Tests (synthetic/unit only; not the live launch path)**
  - `r1/tests/test_d3c_smoke.py:162,185` `0af0a49c...`: static fixture lane expectation in the
    synthetic `_world` evidence; launch lane now uses the variable `harness` (`:163,188`).
  - `r1/tests/test_d3c_smoke.py:49-51` path name `.scratch/harness-100dd560`: stale test-only optional
    HEAD probe; the directory is absent in the current checkout so tests use `"b"*40`. Not a 40-hex
    literal and not a live pin; cleanup recommended (minor).
  - `r1/tests/test_d3c_final_fixture_receipt.py:29-41`, `r1/tests/test_d3c_fixed_smoke_fixture.py:30-42`:
    64-hex Python-version-specific fixture code-state digests (goldens, not commits).
  - `r1/tests/test_d3c_final_fixture_receipt.py:51-53`, `r1/tests/test_d3c_fixed_smoke_fixture.py:20-22`:
    accepted C1/C2/C3 ancestor commits `c9d26a8d...`, `62288404...`, `3e257827...`; ancestor gates,
    not launch harness pins.
  - `r1/tests/test_d3c_per_call_integration.py:17`: `PER_CALL_HARNESS = dca9a396...`; minimum
    descendant gate for per-call support, not an exact launch-harness pin.
  - `r1/tests/fixtures/d3c_fixed_smoke/baseline_receipt.json:3`,
    `r1/tests/fixtures/d3c_fixed_smoke/expected.json:3`: static fixture golden harness `0af0a49c`.
  - `r1/tests/fixtures/d3c_smoke_note_d9adc780_signed.md:16` and body: historical signed-note fixture
    containing `100dd560`; only used by `test_d3c_smoke.py:501` (`test_real_draft_signature...`)
    with synthetic spec bound to the note's own harness and mocked receipt validators; not a live
    launch pin.
- **Docs / historical evidence**
  - `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md`: signed note itself binds
    `100dd560`; intentionally unchanged (the addendum supersession is the mechanism for new harness).
  - `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261212.md`,
    `D3C_PREDECLARATION_DRAFT_20261211.md`, `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md`,
    `docs/r1/reviews/*`, `docs/r1/reports/d3c_final_fixture_20261212/*`: historical docs/receipts.
  - `docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py:14`
    `HARNESS = "100dd560..."`: historical report evidence copy of a sidecar launcher; not imported
    or referenced by the reviewed driver. If launch-06 plans to reuse this file operationally, it
    must be regenerated/re-bound to the new harness; this is outside the B-2 code delta.
  - `docs/r1/reports/d3c_x3_fault_prior_20261213/README.md:16,26`: historical command-example paths
    containing `harness-100dd560`.
- **Harness repo `51c4a169`**
  - No `100dd560` or `0af0a49c` matches in the tree; no 40-hex commit literals in `src/`.

## Minor issues (non-blocking)

1. `tools/d3c_final_fixture_receipt.py:37-47` parses only `pin_supersessions` from the addendum and
   does not validate `note_sha256`, addendum schema/keys, or the addendum's `launch_spec_sha256`;
   `:53-59` checks launch-spec harness equality but not its hash binding. The live driver revalidates
   the addendum, launch spec, and receipt hash, so this is defense-in-depth only.
   `:114-136` also does not assert the evidence JSON `harness_commit` fields equal the expected
   harness (the bound-harness test env check covers the tool path).
2. `r1/tests/test_d3c_final_fixture_receipt.py:48-50` and
   `r1/tests/test_d3c_smoke_harness.py:22-24` enforce the bound harness only when
   `D3C_LAUNCH_HARNESS` is set. The tool sets it, but a standalone run without it on a wrong harness
   (e.g. `0af0a49c`) runs instead of issuing a clear bound-harness failure; the observed failure on
   `0af0a49c` is two fixture `TypeError`s. Requiring the env var or deriving it from the bound
   note/addendum would make the no-skip rule self-contained.
3. `r1/tests/test_d3c_smoke.py:49-51` retains the test-only `.scratch/harness-100dd560` path probe;
   it is dead in the current checkout and should be cleaned up.
4. No automated pytest test exercises the `tools/d3c_final_fixture_receipt.py` CLI itself (its
   mismatched-spec refusal is tested by my manual run only); adding one would guard the tool path
   against regressions like the follow-up import-time defect.
5. Operational note: confirm the historical evidence script
   `docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py` (hard-coded
   `100dd560` at line 14) is not reused unchanged as the launch-06 runtime sidecar.
