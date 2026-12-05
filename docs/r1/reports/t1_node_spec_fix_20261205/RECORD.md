# T1 node-spec digest fix — candidate package and release delta

**Task** `compute/20261205-01` (R1-T1-FIX-ROUTE, `main` `96c50f3c`; re-routed from `local/20261205-01`).
**Candidate code commit** `a481d13c239b778ece63e638fc24a8195c9aaca2` (round 2), base
`96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`.
**Scope** desk work only: no sealed read, no TASL-2 job, no scheduler request, no attempt resumed.
**Status** candidate for independent tier-E review; not self-reviewed.

## 1. Root cause and fix

`g5_assemble.node_metric()` read `git -C <harness> show <g5_commit>:<spec_path>` and compared
`sha256(raw Git blob)` with the signed `node_spec_sha256`. The signed values are the harness's **canonical**
node-spec digest, `node_template._canonical_sha256(yaml.safe_load(blob))`, i.e.

```text
sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str))
```

at the pinned `cbf7a003` / `d2ce4701` commits. The raw and canonical values differ for every published node; the
4 Dec STOP reproduced all eight release nodes and the excluded AR control under the canonical rule
(`docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md`, accepted r4).

The fix:

- `canonical_node_spec_sha256(raw)` restates that exact rule; `node_metric()` compares the canonical digest and still
  STOPs on a mismatch, a missing spec or invalid YAML. It keeps the `git show` return code (`raw`/`rc`) so a failed
  fetch is not re-read as an empty blob (review m1).
- `node_spec_preflight(spec, nodes)` checks a whole node set and returns the metric records.
- `derive()` runs the preflight **before** `sealed_run_checks()` and before any `sealed_node()` call.
- `_derive_runs()` runs the preflight for the complete roster (base nodes plus every addendum node) before the first
  `derive()` call, so the eight-node release checks all eight specs before the first seal read or archive hash.

No new hashing convention is introduced; the rule is copied verbatim from the pinned harness helper. The node's
`metric_direction`/`suite` are still read from the same blob, and the mismatch message is unchanged.

## 2. Tests run (this worktree, `origin/main` base `96c50f3c`)

| Check | Result |
|---|---|
| `r1/tests/test_t1_node_spec_canonical.py` (new) | **9 passed** at the candidate; 8 of the 9 fail at the unmodified base (the two STOP-preservation tests pass at both) |
| `r1/tests/test_t1_g5_addendum.py` | **36 passed** at the candidate; its `test_release_routes_mlgym_to_primary_and_1gc_to_own_output` fails at the base because the preflight behavior it records did not exist there (review B1 fixed) |
| `r1/tests/test_t1_g5_seal.py`, `test_t1_g5_tasl.py`, `test_t1_g5_p11.py` | **255 passed, 2 skipped, 25 failed** — the same 25 failure IDs at the base (**zero new failures**; macOS `tar`/`/home/dowling` environment failures) |
| `r1/tests/test_c3_release.py` | **56 passed, 1 failed** — the same `test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan` failure as the base (real PLAN has `R1-T1-LABELS-UNSEAL`), not caused here |
| `r1/tests/test_t1_features.py` | **21 passed, 1 skipped, 9 failed** — the same 9 failure IDs at the base |
| `py_compile` of the changed module and the new tests | PASS |

The base-vs-candidate failure-ID comparison over the four failure-bearing files (`test_t1_g5_seal`,
`test_t1_g5_tasl`, `test_c3_release`, `test_t1_features`) is **35 common IDs, 0 only at the candidate, 0 only at the
base**. Every test file that imports `g5_assemble` was run.

The new tests cover: canonical digest passes; raw-blob digest STOPs (the exact old behaviour); reordered YAML keeps
the canonical digest; altered YAML STOPs; missing spec STOPs; invalid YAML STOPs; and a later node's mismatch stops
before `sealed_run_checks`/`sealed_node` (the ordering assertion). The seal fixture
`r1/tests/test_t1_g5_seal.py` now sets its synthetic `node_spec_sha256` with the canonical rule, which is the
minimal re-coverage of the changed fixtures.

## 3. Why C15's synthetic lane missed it

`docs/r1/proposals/g5_p11_c15_20261203/synthetic.py` (lines 121–130) writes the fixture node YAML and then sets
`entry["node_spec_sha256"] = sha(metric)`, i.e. the **raw-blob** convention. The candidate `node_metric()` compared
the same raw value, so the synthetic lane agreed with the defect by construction. The production nodes use the
canonical convention; no C15 fixture exercised the difference.

Minimal re-coverage: the new `test_t1_node_spec_canonical.py` provides the canonical-vs-raw case that fails on the old
code and passes on the fix. Re-running the accepted C15 synthetic lane for the changed executable needs the fixture's
digest convention changed to the canonical rule and a new accepted coverage record; the published C15 SPEC/rehearsal
bytes are not edited here (their hashes are bound by `R1-G5-P11-C15-REHEARSAL`).

## 4. Release-package delta

| Item | Before | After |
|---|---|---|
| Executable-diff base in the release preflight | `a70c8872ead621696b8f8f14134319009f0fa3e6` | `a481d13c239b778ece63e638fc24a8195c9aaca2` (this round-2 code commit) |
| `sweep2/t1_tasl/g5_assemble.py` | `fca6b80d4f8f2b24a57fde0f06ebe45b5534ccc78c9811d11f21f0d989cfa4f3` | `79fc97d48ea8e67cd77052a94e0a64cd0a51a1d79f6cb70489a798b23d0f3ff7` |
| C15 candidate-code manifest | `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6` | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` (`candidate-code.sha256` here; the other six entries are unchanged) |
| `r1/c3/release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` @ `8af98215` | unchanged |
| Published specs, notes, split v2, preregistration, tail amendment | as listed in `T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` | unchanged |

**Signed T1 cells and pins (review M1/M2).** The signed package
`docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` stays byte-identical at
`sha256 13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96`; the correction and the corrected
command sequence are in `RELEASE_DELTA.md` beside this record. No signed cell text changes, and `release.py` @
`8af98215` is unchanged. **Two pins change**: the executable-diff base (`a70c8872…` → `a481d13c…`) and the C15
candidate-code manifest (`8f36c16d…` → `ba44d787…`). Under R1-T1-FIX-ROUTE these go to the author in one short
confirmation, together with the revised C15 synthetic-lane SPEC re-authorization; the changed assembly is also
covered by the independent review of this candidate and by the re-accepted C15 coverage.

**Ledger addition.** One row belongs in the release ledger/checklist: task `compute/20261205-01`; code commit
`a481d13c`; `g5_assemble.py` `79fc97d4…`; tests 9 new PASS, zero new suite failure IDs; independent review pending; C15
re-coverage pending; then the same authorised attempt is rerun in a fresh private directory. The 4 Dec attempt
`t1-traindev-release-20261204-3b6abfb0` remains consumed and is not resumed.

## 5. Metadata-only preflight for the release procedure

`assemble` now performs this check internally before it opens the sealed tree. To show the eight verdicts before the
attempt, run the same helper against the eight pinned blobs on the release checkout (TASL-2, no seal open):

```python
import sys
from pathlib import Path
sys.path.insert(0, "sweep2/t1_tasl")
import g5_assemble as A
import g5_tasl as S
from r1.c3 import release

spec = S.load_spec(S.REPO_ROOT / A.SPEC_REL)
row = release.release_row("T1", "traindev")
main = {n["node"] for n in spec["nodes"]}
metrics = A.node_spec_preflight(spec, sorted(set(row["g1b_summaries"]) & main))
add = S.load_spec(Path("sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json"))
metrics.update(A.node_spec_preflight(add, ["mlgym_titanic"]))
assert set(metrics) == set(row["g1b_summaries"]), "roster mismatch"
for node in sorted(metrics):
    print("node-spec preflight PASS", node, metrics[node]["metric_direction"], metrics[node]["suite"])
```

A refusal here is a STOP before any sealed byte is touched.

## 6. What next

1. Coordinator: route the independent tier-E review of branch `compute-20261205-01-t1-node-spec-fix` at the reported
   tip and run the full `r1/tests` suite base vs merge.
2. If accepted: publish the fix, re-run C15 coverage for the changed executable with the canonical fixture
   convention and get that coverage independently reviewed; record the new executable-diff base and candidate
   manifest; then obtain the author's one short confirmation of the two pins (and of the revised C15 SPEC) before
   the rerun. R1-T1-FIX-ROUTE puts a pin change with the author; the signed cell text itself is unchanged.
3. Do not resume the 4 Dec attempt and do not edit the signed package. `RELEASE_DELTA.md` is where the release
   runner gets the corrected command and the pin delta.
