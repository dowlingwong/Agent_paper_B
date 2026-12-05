# T1 node-spec fix — release-package delta (kept outside the signed package)

**Task** `compute/20261205-01` (R1-T1-FIX-ROUTE), round 2.
**Code commit** `a481d13c239b778ece63e638fc24a8195c9aaca2` on published `main`
`96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`.
**Status** candidate for independent tier-E re-review; not self-reviewed.

The signed release package
`docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` stays **byte-identical** to the signed bytes
`sha256 13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` (PLAN §10 "4 December 2026 (a)"). The
correction, the corrected command and the pin delta below live here instead, so the package's cited hash keeps
verifying.

## 1. Why the executable changed

`g5_assemble.node_metric()` compared the raw Git-blob SHA-256 with the signed canonical node-spec digest; the 4 Dec
train/dev release stopped on the first node. The fix compares the harness's canonical digest
(`node_template._canonical_sha256`) at the pinned G.5 commits and runs the whole-roster metadata preflight before any
seal read or archive hash. The code and tests are in the candidate; `RECORD.md` gives the root cause and the C15 gap.

## 2. Pins that change (author confirmation needed)

Two pins the signed release batch relies on change. The signed cells' **text** does not change, but R1-T1-FIX-ROUTE
says any change to the signed T1 cells or pins returns to the author, so these go to the author in one short
confirmation before the rerun:

| Pin | Signed / accepted value | Corrected value |
|---|---|---|
| Executable-diff base | `a70c8872ead621696b8f8f14134319009f0fa3e6` | `a481d13c239b778ece63e638fc24a8195c9aaca2` |
| C15 candidate-code manifest | `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6` | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` (`candidate-code.sha256` here) |

The C15 re-coverage also needs a revised synthetic-lane SPEC/companion set, because the accepted SPEC
(`b18c552b…` with companions at `fa155bef`) cannot be executed unchanged: its preflight diffs `g5_assemble.py`, its
author-row guard predates `R1-T1-LABELS-UNSEAL`, and its fixture uses the raw-blob digest. That is a narrow
re-authorization of the same synthetic, label-free rehearsal (revised SPEC sha256 + companion commit), not a new
policy; the independent re-coverage review comes first.

`r1/c3/release.py` stays `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` @ `8af98215`; the
published specs, notes, split v2, preregistration and tail amendment are unchanged.

## 3. Corrected executable-diff preflight

Use the corrected code commit as the diff base (replacing `a70c8872` in the package's command sequence):

```bash
git diff --exit-code a481d13c239b778ece63e638fc24a8195c9aaca2 HEAD -- \
  sweep2/t1_tasl sweep2/g1b sweep2/g4 sweep2/s2_c2_lib.py \
  ':(exclude)sweep2/t1_tasl/g5_tasl_spec.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_etth1_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_metamaze_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json'
```

The accepted C15 manifest `8f36c16d…` still pins the old executable, so the package's existing coverage check must
keep **refusing** this candidate until the re-coverage record is accepted. After that acceptance, replace the
`coverage=` path and the `printf` digest in the package's command sequence with the newly accepted manifest. Do not
point the preflight at the unaccepted candidate manifest.

## 4. Metadata-only preflight before the attempt

`assemble` performs this check internally before it opens the sealed tree. To print the eight verdicts before the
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

A refusal here is a STOP before any sealed byte is touched. `RECORD.md` §5 also carries this snippet.

## 5. What next

1. Independent tier-E re-review of the candidate tip; the coordinator runs the full suite base vs merge.
2. On acceptance: publish; run the revised C15 synthetic-lane coverage and get its independent review; record the
   accepted manifest; obtain the author's one short confirmation of the two pins and the revised C15 SPEC; then
   rerun the authorised train/dev release in a fresh private directory.
3. Do not resume `t1-traindev-release-20261204-3b6abfb0` and do not edit the signed package.
