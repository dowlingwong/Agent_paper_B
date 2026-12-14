# Independent Tier-E Review — Paper B compute/20261213-10 (D.3c route 1, data-link fix)

Reviewer statement: I am an independent tier-E reviewer for this change. I did not write any code under
review and made no edits to the code under review. I worked only in the prepared local checkouts and
throwaway scratch directories; I used no remote hosts, leases, GPUs, model calls, or protected/sealed data.

## Targets

- Coordinator ruling: `origin/coord/coordinator` `tasks/compute/20261213-10-d3c-launch.md`
  ("14 Dec ~13:00 — route ruling ... ROUTE 1 — harness accepts the declared external data link").
- Harness branch `compute-20261214-d3c-data-link`:
  - final tip `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` (tree
    `932aabe52a243091b8e284d0622c6fb8e632e849`), which fixes B-1 on top of the previously reviewed
    tip `fe04114254b839a9160ea8b80d9803b6cad10814`
  - base `100dd560a3819853aebe2d366eca581e0bd3014a`
- Paper branch `compute-20261214-10-data-link`:
  - tip `6cfa88bf8e66f50972851a72717f9cf3fb72c59f`
  - base `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`

## Verdict

**CHANGES REQUIRED** — **B-1 is CLOSED; B-2 remains open as a launch-integration blocker requiring
coordinator disposition / follow-up tooling + note supersession.**

The harness B-1 fail-open was fixed in `51c4a16` and verified below. The driver prior-attempt/allowlist
change is correct and fail-closed, and the harness threading/positive/negative behavior is otherwise
correct. However, the route-1 launch still cannot pass the driver bindings with the new harness commit
because the signed-note equality check, final-fixture tooling/test, and focused-fixture lane contract
still hardcode the old harness commit `100dd560` (B-2). If the coordinator separately dispositions B-2
as out-of-scope launch-preparation work and accepts the reviewed code delta against the recorded note
supersession/follow-up plan, the two code changes themselves are acceptable; as delivered for launch-06
they are not yet launchable.

## Blocking issues

### B-1 (Harness fail-open): CLOSED in `51c4a16`

Previously, when `data_manifest_sha256` was supplied, a tree with a missing `data` entry or a real
non-symlink `data/` directory was accepted without validating the declared manifest. Commit `51c4a16`
adds the post-walk check in `_tree_manifest`: when a data manifest pin is present, `manifest["data"]`
must exist and have `kind == "symlink"`, otherwise `D3CContractError("... must have exactly one
top-level data symlink")` is raised. It also adds tests for missing/non-symlink `data` and for a `data`
symlink resolving into the tree.

Re-verification against `51c4a16` (scratch archive, no worktree edits):
- Harness focused `tests/trackg/test_trackg_d3c_c1.py`: **68 passed** (previously 66 passed at
  `fe04114`; the two new tests are included).
- Scratch probes with a manifest pin: missing `data` refused; non-symlink `data/` directory refused;
  `data` symlink into the tree refused (existing outside-tree check).
- No other harness code changed in the two-file delta (`src/autoresearch/trackg/controller_v2_diff.py`,
  `tests/trackg/test_trackg_d3c_c1.py`). B-1 is closed.

### B-2 (Route-1 launch integration): remains open / unchanged

The route ruling and the driver diff only update `_validate_prior_attempts`. To launch with the new
harness, `spec.harness_commit` must be `51c4a16...` (or the new launch harness commit). Existing
unchanged driver/tooling code still requires `100dd560...`:

1. `r1/c3/d3c_smoke.py:1022` (`validate_bindings`) still has
   `if spec.harness_commit != note["harness_commit"]: raise SmokeStop(...)`.
   The signed note `D3C_SMOKE_AUTHORIZATION_20261213.md` (sha256 `519ff57e...`) binds
   `harness_commit: 100dd560a3819853aebe2d366eca581e0bd3014a` and is hash-bound. Unless the author
   re-signs a note with the new harness commit (not part of these commits and not mentioned in the
   route ruling), launch-06 STOPs at `validate_bindings`.
2. `_validate_final_fixture_receipt` requires `receipt.harness_commit == spec.harness_commit`, but
   `tools/d3c_final_fixture_receipt.py` hardcodes `LAUNCH_HARNESS = "100dd560..."` and refuses any
   other harness; `r1/tests/test_d3c_final_fixture_receipt.py` module-skips unless HEAD is
   `100dd560...` (so the receipt tool fails on "skipped"). A final-fixture receipt for the new harness
   cannot be generated without updating these pinned files/tests.
3. `_validate_matched_suite_receipt` (`d3c_smoke.py` around lines 634/649 and 681-682) hardcodes the
   fixture lanes to `static=0af0a49c...` and `launch=100dd560...`, and requires
   `outputs.launch_harness_commit == 100dd560...`. `r1/tests/test_d3c_smoke_harness.py` also hardcodes
   `LAUNCH_HARNESS = 100dd560...` and module-skips on other commits. Focused evidence regenerated at
   the new harness commit would be refused unless these contracts are updated or explicitly re-scoped.

The prior-attempt supersession works, but without resolving the above the route-1 change set cannot
complete launch-06 preparation (final-fixture receipt, focused/matched-suite receipt, binding
validation). Needs coordinator disposition / a reviewed follow-up commit or author re-sign + re-pinned
files before launch.

## Detailed checklist

### Harness (`100dd560..51c4a16`)

- [x] `pin_tree(path, *, data_manifest_sha256=...)` accepts the optional pin and validates lowercase
  sha256; `TreeSnapshot` carries it and `verify()` re-runs `_tree_manifest` with it.
- [x] Declared target must resolve outside the pinned tree (`resolved == root` or under `root` refused),
  be a directory, have a regular (not symlink) `data_manifest.json`, and match the expected sha256.
- [x] Manifest structure validated: `files` mapping; relative paths only; rejects `""`, `.`, `..`,
  backslashes, absolute paths, malformed `sha256`/`bytes`; refuses manifest listing itself.
- [x] Target walk rejects nested symlinks, special files, and compares exact file set to manifest plus
  `data_manifest.json`; verifies each declared file's size and sha256.
- [x] Second external top-level link and nested escaping link in the tree are refused; symlink to
  inside tree is refused when a data-manifest pin is supplied.
- [x] **B-1 CLOSED:** with a data-manifest pin, a missing `data` entry or a non-symlink `data/`
  directory is now refused by the post-walk `manifest["data"]["kind"] == "symlink"` check; added tests
  cover missing/non-symlink data and symlink-into-tree.
- [x] Tampered target file, missing/extra target files, manifest pin mismatch, unresolvable link,
  path-traversal manifest entries are refused; retarget/tamper after pin is caught by `verify()`
  (raw link target is in the tree manifest and target is revalidated).
- [x] Data link is preserved as a symlink by `copytree(..., symlinks=True)` in `prepare_e1` and
  `execute_runner`; no target contents are copied into pinned snapshots/execution copies.
- [x] Dataset manifest pin is threaded through every controller-path pin point in `campaign_v2_diff.py`
  (`kit_dir`, baseline `code_dir`, promoted `code_dir`, private execution copy) and `prepare_e1`
  (`live`, `incumbent`, `candidate`). A0 has `controller is None`, takes no `pin_tree` path, and its
  execution path is unchanged; E1 snapshots and promoted candidates use the same pin; the driver's C5
  code-only snapshot copier still omits `data`.
- [ ] Tests: new tests cover positive acceptance, missing/non-symlink data, symlink into tree, second
  external link, nested external link, nested link inside target, manifest mismatch, tampered file,
  missing/extra files, and match the expected error classes. They all fail against base (`pin_tree()`
  has no `data_manifest_sha256` kwarg; 7/7 of the earlier subset failed, and the two added tests use
  the same kwarg and were not separately rerun on base). Still no test for malformed
  manifest/path traversal or post-pin target tamper; positive test does not explicitly assert the
  copied execution/snapshot keeps `data` as a symlink.
- [x] Extra empty dirs in target and hardlinks in target are not rejected (minor; pinned-tree hardlinks
  are still refused by the pre-existing check).

### Driver (`c2bdf9aa..6cfa88bf8`)

- [x] `PIN_SUPERSESSION_KEYS == {"sidecar", "worker_runtime", "harness_commit"}` exact allowlist;
  unknown keys refused in `_pin_supersessions` (thus also in `load_launch_binding` and
  `validate_bindings`).
- [x] `plan_row` must be a string matching `R1-[A-Za-z0-9][A-Za-z0-9._-]*`; empty/malformed/non-`R1-`
  rejected.
- [x] `harness_commit` uses 40-hex commit format for `from_sha256`/`to_sha256`; other pin keys use
  64-hex sha256.
- [x] `_check_pin_supersessions` verifies `harness_commit.to_sha256 == spec.harness_commit`, and
  sidecar/worker_runtime against `spec.pins`; `_validate_prior_attempts` additionally verifies
  `git -C harness_root merge-base --is-ancestor from_sha256 spec.harness_commit`.
- [x] Missing `harness_root` with a harness supersession is refused; non-descendant/stray commit is
  refused; missing git checkout/tool errors are refused.
- [x] Prior STOP (`STOP.json`), prior smoke summary (`launch.harness_commit`), and every prior completed
  campaign `run.json` harness_commit must equal `spec.harness_commit` or the recorded supersession
  `from_sha256`; any other commit is refused. `pin_supersessions` is verified against prior pins and
  `spec.pins`; all other prior pins/hardware/launch_id/attempt/ordering/paper-commit-ancestor rules are
  unchanged.
- [x] `d3c_runner.py` passes `data_manifest_sha256 = launch.pins["dataset"]` only when the staged
  node's top-level `data` is a symlink; otherwise omits it, preserving A0 and non-data trees.
- [x] New driver tests (5) pass on tip and fail on base (`5 failed`: unexpected `harness_root` kwarg /
  missing `PIN_SUPERSESSION_KEYS`), covering recorded ancestor acceptance, unlisted difference refusal,
  ancestry/checkout refusal, completed-run binding, allowlist/plan-row shape, and to mismatch.
- Minor test gaps: no explicit test where a prior harness commit is a third commit (neither `from` nor
  `spec`) while a valid supersession is present; no `smoke-summary.json` harness_commit supersession
  test (both are enforced by code); no explicit `from_sha256` mismatch test for `harness_commit`.
- **FAIL (B-2):** signed-note harness equality and hardcoded `100dd560` fixture/tooling checks remain
  incompatible with a launch spec carrying the new harness commit.

## Tests run (local, macOS, Python 3.12.8 venv, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`)

1. Harness final tip `51c4a16` `tests/trackg/test_trackg_d3c_c1.py` (scratch archive):
   **68 passed**, exit 0.
2. Earlier harness tip `fe04114` same focused file: **66 passed**, exit 0.
3. Paper tip `r1/tests/test_d3c_runner.py r1/tests/test_d3c_smoke.py` with `AR_HARNESS_ROOT=<harness>`:
   **75 passed, 1 skipped** (skip: `r1/tests/test_d3c_smoke.py:1318 Linux process metadata only`), exit 0.
4. Harness new tests against base harness source in scratch (earlier subset): **7 failed** (all
   `TypeError` on the new `data_manifest_sha256` keyword), confirming the new tests fail on base.
5. Driver new tests against base paper source in scratch: **5 failed** (`TypeError` unexpected
   `harness_root` kwarg / `AttributeError` missing `PIN_SUPERSESSION_KEYS`), confirming the new tests
   fail on base.
6. Scratch edge probes against `51c4a16`: missing `data`, non-symlink `data/`, and inside-tree data
   symlink all refused; earlier probes also confirmed refusals for manifest path traversal, post-pin
   target tamper, and link retarget; observed extra empty target directory accepted; internal nested
   symlink inside the tree accepted (pre-existing base behavior; non-escaping).

Not run locally: matched full suites on both repos (author receipts are out of scope for this desk
review), Linux-only live/isolated paths, and any lease/GPU/model work. No files under review were
modified by this review.

## Minor issues

- Harness target validation ignores extra empty directories in the data target and does not reject
  hardlinked files inside the target (pinned-tree hardlinks are still refused; target files are content
  hashed and only the link is copied, so this is not an integrity bypass, but mismatch is weaker than
  "no unexpected entries").
- `TreeSnapshot.sha256` covers the symlink manifest entry but not the stored `data_manifest_sha256`
  field; every campaign snapshot is created with the same pin and `verify()` re-checks it, so this is
  not a fail-open in the campaign path, but the digest alone does not encode the manifest pin.
- Harness tests do not assert that the `data` entry remains a symlink (not materialized) in E1/execution
  copies; tests lack malformed-manifest/traversal and post-pin tamper cases.
- Driver tests could add explicit prior-third-commit refusal and summary-path coverage (code already
  enforces both).

## Scope and diff confirmation

- Harness diff `100dd560..51c4a16` touches exactly:
  `src/autoresearch/trackg/campaign_v2_diff.py`,
  `src/autoresearch/trackg/controller_v2_diff.py`,
  `tests/trackg/test_trackg_d3c_c1.py` (the delta `fe04114..51c4a16` touches only
  `controller_v2_diff.py` and the C1 test). No unrelated changes.
- Paper diff `c2bdf9aa..6cfa88bf8` touches exactly:
  `r1/c3/d3c_runner.py`, `r1/c3/d3c_smoke.py`,
  `r1/tests/test_d3c_runner.py`, `r1/tests/test_d3c_smoke.py`. No unrelated changes.
  Pinned paper files changed: `r1/c3/d3c_smoke.py` and `r1/c3/d3c_runner.py` (`r1/c3/d3c_control.py`
  unchanged). Pinned harness files changed: `campaign_v2_diff.py` and `controller_v2_diff.py`.
- The change is minimal in the driver for the prior-attempt requirement. B-1 is fixed in the harness
  delta. B-2 still requires coordinator disposition / reviewed follow-up tooling + note supersession
  before launch-06.
