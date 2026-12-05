# Compute task `compute/20261205-01` — T1 node-spec canonical fix delivered; independent review pending

**Task ID.** `compute/20261205-01` (R1-T1-FIX-ROUTE, re-routed from `local/20261205-01`; FIRST priority).
**Base SHA.** `origin/main` `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`; queue `origin/coord/coordinator`
`6b26eff357272c5429d3542d9a054d106c8b694a`.
**Deliverable branch.** `compute-20261205-01-t1-node-spec-fix`, tip
`4694361e6cd15303406e857bb9048e88ef457a7a`; code commit `d0692aa06445a437ef8333f227cf1fa5204f9d7c` on
`96c50f3c`. Report base `origin/coord/compute` `a297ab9100e07503af53ac959098b04e47b11c40` (round 29).

**Next action stated before the work.** Take the first ready Compute card in `STATE.md` order: `compute/20261205-01`
(desk fix, no sealed read, no TASL-2 job), then `compute/20261205-02` (A/A launch) once 01 is delivered. The takeover
conditional is closed: kit c1 is published and the G.1b note reads `approved: true`, so `compute/20261126-04` and the
G.1b launch-wait are not restarted.

## Result

`g5_assemble.node_metric()` no longer compares the raw Git-blob SHA-256 with the signed `node_spec_sha256`. It now
compares the harness's canonical digest, `node_template._canonical_sha256(yaml.safe_load(blob))` =
`sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str))`, at the pinned
G.5 commits; a mismatch, missing spec or invalid YAML still STOPs. `derive()` runs the whole-roster preflight before
`sealed_run_checks()`/`sealed_node()`, and `_derive_runs()` checks the seven main nodes plus every addendum node (the
eight-node release) before the first sealed tree is opened.

Files on the deliverable branch:

- `sweep2/t1_tasl/g5_assemble.py` — canonical digest, `node_spec_preflight()`, before-open ordering.
- `r1/tests/test_t1_node_spec_canonical.py` — 8 new tests: canonical pass, raw-blob STOP, reordered YAML, altered YAML,
  missing spec, invalid YAML, and the before-open ordering.
- `r1/tests/test_t1_g5_seal.py` — the synthetic `node_spec_sha256` fixture now uses the canonical rule.
- `docs/r1/reports/t1_node_spec_fix_20261205/RECORD.md` + `candidate-code.sha256` — root cause, C15 gap, release delta.
- `docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` — corrected executable-diff base and the
  node-spec correction note.

## Tests (this worktree, base `96c50f3c`)

| Check | Result |
|---|---|
| `pytest -q r1/tests/test_t1_node_spec_canonical.py` | **8 passed** |
| `pytest -q r1/tests/test_t1_g5_seal.py r1/tests/test_t1_g5_tasl.py r1/tests/test_t1_g5_p11.py` | **256 passed, 2 skipped, 24 failed**; the **same 24 failure IDs** on unmodified `origin/main` → **zero new failures** (macOS `tar`/`/home/dowling` environment failures) |
| `pytest -q r1/tests/test_c3_release.py` | **64 passed, 1 failed**; same `test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan` failure on base (real PLAN contains `R1-T1-LABELS-UNSEAL`) |

The coordinator's full-suite base-vs-merge run and the independent tier-E review are still owed; this report is not a
self-review.

## Why C15 missed it, and the release-package delta

`docs/r1/proposals/g5_p11_c15_20261203/synthetic.py` sets `node_spec_sha256 = sha(fixture YAML)` — the raw-blob
convention — so the synthetic lane agreed with the defect by construction. Minimal re-coverage: the new
canonical-vs-raw tests; re-running the accepted C15 lane for the changed executable needs the fixture convention
changed to canonical and a new accepted coverage record (the published C15 SPEC bytes are not edited here).

| Pin | Before | After |
|---|---|---|
| Executable-diff base | `a70c8872ead621696b8f8f14134319009f0fa3e6` | `d0692aa06445a437ef8333f227cf1fa5204f9d7c` (this candidate) |
| `sweep2/t1_tasl/g5_assemble.py` | `fca6b80d…` | `602eda8ad18258d007efcea8d1e11f27a5e4a1c4d383610c8c5e725334c2ccd7` |
| C15 candidate-code manifest | `8f36c16d…` | `636359788e34f538ef1b996aaca8a9a0227a24950f1d1e8c5e5f8704544be36a` |
| `r1/c3/release.py` @ `8af98215` | `5b5f6d4f…` | unchanged |
| Specs, notes, split v2, preregistration, tail amendment | — | unchanged |

**Signed cells.** No signed cell changes. `R1-T1-LABELS-UNSEAL` binds `release.py` @ `8af98215` and the published
specs/notes, not `g5_assemble.py`; `R1-G5-T1-TRAINDEV-SEALED-READER` names the reviewed assembly path but binds no
hash. The changed assembly is covered by the independent review and re-accepted C15 coverage, not a new signature.
The accepted C15 manifest still pins the old executable, so the release preflight must keep refusing this candidate
until re-coverage is accepted; then replace the manifest path/digest.

## Hashes that matter

| Item | Value |
|---|---|
| Code commit | `d0692aa06445a437ef8333f227cf1fa5204f9d7c` |
| Branch tip | `4694361e6cd15303406e857bb9048e88ef457a7a` |
| `g5_assemble.py` | `602eda8ad18258d007efcea8d1e11f27a5e4a1c4d383610c8c5e725334c2ccd7` |
| New candidate manifest | `636359788e34f538ef1b996aaca8a9a0227a24950f1d1e8c5e5f8704544be36a` |
| `RECORD.md` | `0c088c429c5bce7d6d8188ae3c1dcc87c1ce62b8edc918bc75c935de45700ab2` |

## What happens next

1. Coordinator: route an independent Claude tier-E reviewer at branch tip `4694361e6` and run the full suite base vs
   merge. No sealed read, no TASL-2 job, no scheduler request, no attempt resumed in this task.
2. On acceptance: publish the fix, re-run C15 coverage for the changed executable, record the new base and manifest,
   then rerun the authorised train/dev release in a fresh private directory. Do not resume
   `t1-traindev-release-20261204-3b6abfb0`.
3. I started `compute/20261205-02` (Paper C A/A launch) next; its report follows separately.

**Decided alone.** To keep the harness's canonical rule as a local verbatim copy rather than importing a mutable
external harness checkout; to put the whole-roster preflight in `_derive_runs` as well as `derive`; to update the
seal-fixture digest convention; to leave the published C15 package bytes untouched and describe the re-coverage; and
to make the release-procedure draft's diff base the candidate commit. No assertion was relaxed, no sealed byte read,
no signed file changed, nothing deleted, no scheduler request created.

**Branch.** `coord-compute-report-20261205-30`; this report is its tip. `coord/compute` will be fast-forwarded.
