# T1 node-spec digest fix — candidate package and release delta

**Task** `compute/20261205-01` (R1-T1-FIX-ROUTE, `main` `96c50f3c`; re-routed from `local/20261205-01`).
**Candidate code commit** `d0692aa06445a437ef8333f227cf1fa5204f9d7c`, base `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`.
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
  STOPs on a mismatch, a missing spec or invalid YAML.
- `node_spec_preflight(spec, nodes)` checks a whole node set and returns the metric records.
- `derive()` runs the preflight **before** `sealed_run_checks()` and before any `sealed_node()` call.
- `_derive_runs()` runs the preflight for the complete roster (base nodes plus every addendum node) before the first
  `derive()` call, so the eight-node release checks all eight specs before the first seal read or archive hash.

No new hashing convention is introduced; the rule is copied verbatim from the pinned harness helper. The node's
`metric_direction`/`suite` are still read from the same blob, and the mismatch message is unchanged.

## 2. Tests run (this worktree, `origin/main` base `96c50f3c`)

| Check | Result |
|---|---|
| `r1/tests/test_t1_node_spec_canonical.py` (new) | **8 passed** |
| `r1/tests/test_t1_g5_seal.py`, `test_t1_g5_tasl.py`, `test_t1_g5_p11.py` | **256 passed, 2 skipped, 24 failed** — the same 24 failure IDs as the unmodified base, **zero new failures** (macOS `tar`/`/home/dowling` environment failures) |
| `r1/tests/test_c3_release.py` | **64 passed, 1 failed** — the same `test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan` failure as the base (real PLAN has `R1-T1-LABELS-UNSEAL`), not caused here |
| `py_compile` of the changed module and the new test | PASS |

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
| Executable-diff base in the release preflight | `a70c8872ead621696b8f8f14134319009f0fa3e6` | `d0692aa06445a437ef8333f227cf1fa5204f9d7c` (this candidate; re-pin to the corrected tip if review changes it, and verify it is a published ancestor) |
| `sweep2/t1_tasl/g5_assemble.py` | `fca6b80d4f8f2b24a57fde0f06ebe45b5534ccc78c9811d11f21f0d989cfa4f3` | `602eda8ad18258d007efcea8d1e11f27a5e4a1c4d383610c8c5e725334c2ccd7` |
| C15 candidate-code manifest | `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6` | `636359788e34f538ef1b996aaca8a9a0227a24950f1d1e8c5e5f8704544be36a` (`candidate-code.sha256` here; the other six entries are unchanged) |
| `r1/c3/release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` @ `8af98215` | unchanged |
| Published specs, notes, split v2, preregistration, tail amendment | as listed in `T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` | unchanged |

**Signed T1 cells and pins.** No signed cell changes. `R1-T1-LABELS-UNSEAL`'s decision cell binds
`r1/c3/release.py` @ `8af98215` and the published specs/notes, not `g5_assemble.py`; `release.py` is unchanged.
`R1-G5-T1-TRAINDEV-SEALED-READER` names the reviewed assembly path but binds no hash of it; the changed assembly is
covered by the independent review of this candidate and by re-accepted C15 coverage, not by a new signature. The
coordinator should still record the new executable base and C15 manifest in the release package before the attempt.

**Ledger addition.** One row belongs in the release ledger/checklist: task `compute/20261205-01`; code commit
`d0692aa`; `g5_assemble.py` `602eda8a…`; tests 8 new PASS, zero new suite failures; independent review pending; C15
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
   convention, record the new executable-diff base and candidate manifest, and issue the rerun of the authorised
   train/dev release. No author re-signature is indicated; if the coordinator concludes otherwise, the delta is the
   cell/pin text above.
3. Do not resume the 4 Dec attempt or edit the signed package.
