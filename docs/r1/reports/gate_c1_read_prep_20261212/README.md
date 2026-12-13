# Gate/C1 read-preparation evidence

All checks in this directory are synthetic or values-free. No real table, label, evaluation,
receipt partition, gate statistic or C1 rate was opened.

## Focused guard tests

```bash
TMPDIR=<fresh> AR_HARNESS_ROOT=<pinned-harness> COPYFILE_DISABLE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  <python-with-numpy-2.4.4> -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_gate_c1_read_prep.py \
  r1/tests/test_d3_gate_output.py::test_capture_retains_exact_stdout_and_excludes_a_second_launch \
  r1/tests/test_d3_gate_output.py::test_capture_checks_releases_before_opening_the_input \
  r1/tests/test_d3_gate_output.py::test_capture_refuses_valid_full_input_substituted_for_primary \
  r1/tests/test_d8_committed_gate_binding.py \
  r1/tests/test_c3_release_prerequisites.py::test_execution_head_dependency_code_is_bound
```

Result: **36 passed, 0 skipped, 0 failed**. See `synthetic_guard_tests.txt`.

## Coordinator gate-wrapper fix lane

```bash
TMPDIR=<fresh> AR_HARNESS_ROOT=<pinned-harness> COPYFILE_DISABLE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  <python-with-numpy-2.4.4> -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_d3_gate_output.py r1/tests/test_gate_c1_read_prep.py
```

Result: **44 passed, 0 skipped, 0 failed**. See `gate_wrapper_fix_tests.txt`.

The production release-parser refusal matrix is run separately:

```bash
TMPDIR=<fresh> AR_HARNESS_ROOT=<pinned-harness> COPYFILE_DISABLE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  <python-with-numpy-2.4.4> -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_c3_release.py \
  -k 'release_row_and_freeze_refusals or test_row_text_round_trips or test_test_release_row_matches_the_review_clause_literally'
```

Result: **29 passed, 31 deselected**. See `release_parser_refusals.txt`.

`release_record_real_main.json` records a values-free `_release_record()` run of the fixed wrapper
against published main `9e44891c`; T0 P3 v1 and the arms-frozen P3 v2 binding passed. Reproduce from
this candidate checkout after `git fetch origin` by calling `d3_gate_output._release_record()` and
recording only the returned public pins plus `git rev-parse refs/remotes/origin/main`. No partition
or value is opened.

`migration_failure_id_disposition.md` lists all 27 failure IDs that appeared only in the preserved
broken-worktree migration log and the Git-error artefact in each detailed failure block. The fresh
matched base/tip suites under `recovery_full_suite/` are the acceptance evidence.

## C1 code-map probe

```bash
<python-with-numpy-2.4.4> - <<'PY'
import json
from pathlib import Path
from r1.c3 import c1_rates as C
path = Path("docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json")
receipt = json.loads(path.read_text())
current = C._code_bindings()
signed = receipt["code_bindings"]
print(json.dumps({
    "label_values_read": False,
    "evaluation_values_read": False,
    "chain_receipt_sha256": C._sha_file(path),
    "current_c1_rates_sha256": current["c1_rates"],
    "signed_c1_rates_sha256": signed["c1_rates"],
    "all_dependency_bindings_match": current == signed,
    "differing_dependencies": {
        k: {"current": current[k], "signed_chain": signed[k]}
        for k in sorted(current) if current[k] != signed[k]
    },
}, indent=2, sort_keys=True))
PY
```

Result: `c1_code_map_probe.json`. Only public code and the committed values-free chain receipt are read.

## Sweep-2 builder-guard probe

```bash
<python-with-numpy-2.4.4> - <<'PY'
import hashlib, json, subprocess
from pathlib import Path
from r1.c3 import c1_rates as C
chain = json.loads(Path("docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json").read_text())
receipt_raw = Path("docs/r1/reports/release_20261122/RECEIPT_sweep2_traindev_v2.json").read_bytes()
traindev = json.loads(receipt_raw)
commit = traindev["release_commit"]
def builder_sha(name):
    raw = subprocess.run(
        ["git", "show", f"{commit}:r1/c3/{name}"], check=True, capture_output=True
    ).stdout
    return hashlib.sha256(raw).hexdigest()
current = C._code_bindings()
assert builder_sha("dataset.py") == chain["code_bindings"]["dataset"]
assert builder_sha("features.py") == chain["code_bindings"]["features"]
print(json.dumps({
    "label_values_read": False,
    "evaluation_values_read": False,
    "current_dataset_sha256": current["dataset"],
    "current_features_sha256": current["features"],
    "signed_chain_dataset_sha256": chain["code_bindings"]["dataset"],
    "signed_chain_features_sha256": chain["code_bindings"]["features"],
    "sweep2_traindev_receipt_sha256": hashlib.sha256(receipt_raw).hexdigest(),
    "sweep2_traindev_release_commit": commit,
}, indent=2, sort_keys=True))
PY
```

Result: `c1_builder_guard_probe.json`. The production regression in
`r1/tests/test_gate_c1_read_prep.py` creates a temporary git repository and proves both the matching
builder acceptance and the drifted-builder refusal without reading real data.

## Historical release-grammar probe

```bash
git show origin/c1-chain-checkout-20261210:r1/c3/release.py > <scratch>/c1_chain_release_5b5f.py
<python-with-numpy-2.4.4> - <<'PY'
import importlib.util, json, re
from pathlib import Path
from r1.c3 import release as current
path = Path("<scratch>/c1_chain_release_5b5f.py")
spec = importlib.util.spec_from_file_location("r1.c3._c1_chain_release_5b5f", path)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
rows = dict(current.author_rows((current.REPO / "docs/r1/PLAN.md").read_text()))
out = {}
for tier, row_id in [("T0", current.ROWS[("T0", "test")]),
                     ("T1", current.ROWS[("T1", "test")])]:
    text = rows[row_id]
    out[tier] = {
        "row_id": row_id,
        "current_pattern_matches": re.fullmatch(current.row_pattern(tier, "test"), text) is not None,
        "signed_chain_release_pattern_matches": re.fullmatch(old.row_pattern(tier, "test"), text) is not None,
    }
print(json.dumps(out, indent=2, sort_keys=True))
PY
```

Result: `c1_chain_release_grammar_probe.json`. Only public PLAN text and code are read.
