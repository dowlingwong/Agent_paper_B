# M9 — final-fixture receipt and matched full suite at the launch commit

**Owner:** Compute. **When:** after the coordinator builds the launch commit
`L` (X3 tip `3388f747` merged onto the allowed additions of
`8d7b1a3e`/`100dd560`, including the S3 final-fixture unit `982a1779` and the
final smoke draft `62a9431d` on `3d008a85`, which binds the X3 driver pin
`d44cb10f`), and before any lease or campaign. **Host:** TASL-2.
**Scope:** CPU-only synthetic fixtures; no smoke, campaign, lease, server or
protected partition.

## 0. Create the launch checkouts

The verified readiness root `/home/dowling/r1_tracks/d3c_smoke_20261213a`
holds the base `paper`/`harness` checkouts; it has no `launch/` tree. Create it
from those clean checkouts once the coordinator publishes `L` and its branch
`<L-ref>`; then run §A–§D against it. Never run the launch-lane checks against
the staged base.

```bash
ROOT=/home/dowling/r1_tracks/d3c_smoke_20261213a
L_ROOT=$ROOT/launch
L="<L>"                     # launch commit sha bound in the addendum
mkdir -p "$L_ROOT"
git clone --no-hardlinks "$ROOT/paper" "$L_ROOT/paper"
PUB=$(git -C "$ROOT/paper" remote get-url origin)   # published GitHub remote
git -C "$L_ROOT/paper" fetch --no-tags "$PUB" "<L-ref>"
git -C "$L_ROOT/paper" checkout --detach "$L"
git clone --no-hardlinks "$ROOT/harness" "$L_ROOT/harness"
git -C "$L_ROOT/harness" checkout --detach 100dd560a3819853aebe2d366eca581e0bd3014a
git clone --no-hardlinks "$ROOT/paper" "$L_ROOT/base"
git -C "$L_ROOT/base" checkout --detach 8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
for d in paper harness base; do
  test -z "$(git -C "$L_ROOT/$d" status --porcelain)" || { echo "dirty $d" >&2; exit 1; }
done
PAPER=$L_ROOT/paper; HARNESS=$L_ROOT/harness; BASE=$L_ROOT/base
```

Record `git -C "$PAPER" rev-parse HEAD HEAD^{tree}`; the tree must equal the
`candidate_tree` the S3 receipt binds. A missing `<L-ref>`, a dirty clone or a
tree mismatch is a STOP before §A.

## Preconditions

| Item | Required |
|---|---|
| Launch paper commit `L` | clean detached checkout; `git status --porcelain` empty; tree `T` recorded |
| Launch harness | `100dd560a3819853aebe2d366eca581e0bd3014a`, tree `43d9078b2fa514efc3c1a982073d196cffd855aa`, clean |
| Static-fixture harness | `0af0a49c4bee598231ab6f2193d3e25a93838a9b`, clean |
| Python | `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` (3.12.16) |
| Env | `AR_HARNESS_ROOT`, `PYTHONPATH=$L`, `PYTHONDONTWRITEBYTECODE=1`, fresh `TMPDIR`, `COPYFILE_DISABLE=1` |
| Output | a fresh directory outside the paper and harness checkouts; never reuse an attempt root |

Use the exact `python` executable through a PATH entry so a receipt
`command` field can literally begin with `python`.

## A. Regenerate the final-fixture receipt (S3)

The S3 tool is `tools/d3c_final_fixture_receipt.py`; it refuses an unclean
candidate and an existing output directory, clones the candidate fresh, runs
the launch-lane test, and writes the values-free receipt.

```bash
L_ROOT=/home/dowling/r1_tracks/d3c_smoke_20261213a/launch
PAPER=$L_ROOT/paper          # created in §0
HARNESS=$L_ROOT/harness
OUT=/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/<launch_id>-attempt-<n>/prelaunch/final-fixture-receipt
mkdir -p "$(dirname "$OUT")"
cd "$PAPER"
PATH=/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin:$PATH \
PYTHONDONTWRITEBYTECODE=1 TMPDIR=$(mktemp -d /tmp/d3c-final-XXXXXX) \
python tools/d3c_final_fixture_receipt.py --harness "$HARNESS" --output "$OUT" \
  > "$OUT.stdout" 2>&1
```

Expected: exit 0 and a stdout JSON with

```text
pass: true
pytest_passed: 2
pytest_skipped: 0
protected_partition_reads: 0
static_verify_seeds: [201, 202]
per_call_verify_seeds: [[79203, 79204], [79205, 79206]]
static_worker_runs: 6
per_call_worker_runs: 11
per_call_provider_calls: [{"call_index": 2, "instance_seed": 79001}, {"call_index": 3, "instance_seed": 79001}]
candidate_commit: L
candidate_tree: T
harness_commit: 100dd560a3819853aebe2d366eca581e0bd3014a
```

Receipt/evidence land at:

```text
$OUT/receipt.json                 # schema d3c_final_fixture_receipt/v1
$OUT/artifacts/static.json
$OUT/artifacts/per-call.json
$OUT/pytest.log
$OUT/pytest.exit
```

Record `sha256sum "$OUT/receipt.json"` in the launch binding. A non-zero exit,
a skip, or any field above differing is a STOP: preserve `$OUT` and do not
launch or retry inside the same attempt.

## B. Matched full suite versus base `8d7b1a3e`

Run the base and tip sequentially, from two clean checkouts, with the same
harness and interpreter. The driver requires the literal command

```bash
python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests
```

### B1. Base capture (`B = 8d7b1a3e`)

```bash
L_ROOT=/home/dowling/r1_tracks/d3c_smoke_20261213a/launch
BASE=$L_ROOT/base           # created in §0
cd "$BASE"
PATH=/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin:$PATH \
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$BASE" \
PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
TMPDIR=$(mktemp -d /tmp/d3c-base-XXXXXX) \
python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$OUT/base-suite.log" 2>&1
```

### B2. Tip capture (`L`)

Repeat exactly with `cd "$PAPER"`, `PYTHONPATH="$PAPER"`, output
`$OUT/tip-suite.log`. Do not run base and tip concurrently.

### B3. Parse and compare

The receipt validator requires lists of FAILED/ERROR ids and counts that
reconcile with the lists.

```bash
python3 - "$OUT/base-suite.log" "$OUT/tip-suite.log" <<'PY'
import re, sys
def ids(path):
    rows = []
    for line in open(path, errors="replace"):
        m = re.match(r"^(FAILED|ERROR)\s+(\S+)", line)
        if m:
            rows.append(m.group(2))
    return sorted(set(rows))
base, tip = ids(sys.argv[1]), ids(sys.argv[2])
print("base_failure_error_ids", len(base))
print("tip_failure_error_ids", len(tip))
print("new", sorted(set(tip) - set(base)))
PY
```

Expected: `new` is empty. A non-empty `new` list is a STOP; preserve both
logs and report the new ids. Also record the pytest summary counts
(`passed/failed/skipped/warnings/errors`) for both runs.

## C. Focused readiness evidence bound into the matched-suite receipt

The launch validator requires five `d3c_focused_check/v1` JSON files, each
with `schema`, `check`, `pass: true`, the exact `command`, and `outputs`.
Run each on the launch tree; keep the logs and hashes.

| Check | Exact pytest target | Expected |
|---|---|---|
| `fixture` static lane | `r1/tests/test_d3c_fixed_smoke_fixture.py`, `AR_HARNESS_ROOT=0af0a49c` | `5 passed`, 0 skipped; log last line `5 passed in ...` |
| `fixture` launch lane | `r1/tests/test_d3c_per_call_integration.py`, `AR_HARNESS_ROOT=100dd560` | `1 passed`, 0 skipped; log last line `1 passed in ...` |
| `feature_bytes` | `r1/tests/test_d3c_c4_features.py` | pass; outputs `features_bytes_sha256`, `prompt_bytes_sha256`, `model_input_bytes_sha256`, `cache_key`, `call_indices [20, 21, 79, 80]`, `tokenizer_scope "host"` |
| `noise_floor_import_closure` | in `$HARNESS`: `tests/trackg/test_trackg_noise_floor.py::test_load_node_checks_the_pins` and `::test_data_link_is_left_out_of_the_pin_and_the_data_manifest_is_checked` | pass; `import_closure_files` non-empty, `noise_floor_bytes_sha256` |
| `t0_loop_identity` | in `$HARNESS`: `tests/trackg/test_trackg_t0_identity.py::test_no_base_file_differs_and_no_t0_module_imports_trackg` and `::test_normalisation_touches_only_the_documented_fields` | pass; `t0_identity_pass true`, `t0_files_checked > 0` |
| `audit_readiness` | `r1/tests/test_d3c_audit.py` | pass; `audit_readiness_pass true`, `protected_partition_reads 0` |

The `fixture` evidence uses `lanes` (static, launch) instead of a top-level
`command`. Each lane object carries `name` (`static` or `launch`), `command`,
`harness_commit`, `pass: true`, `passed`, `skipped`, `log_path`, `log_sha256`,
and a final log line that is exactly `<N> passed in <seconds>s`. The
`d3c_final_fixture_receipt/v1` validator reads `name` and `pass` as well as
`passed`; omit any of them and the receipt is invalid. All `command` fields
must use the exact pytest argv strings the driver expects.

## D. Matched-suite receipt

Assemble one `d3c_s2_matched_full_suite/v1` JSON at
`$OUT/matched-suite.json` with:

```text
schema, zero_new_failures: true, new_failure_error_ids: [],
base_commit: B, tip_commit: L,
command: "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
environment: {python, pytest, ...},
base: {failed, passed, skipped, warnings, errors},
tip:  {failed, passed, skipped, warnings, errors},
base_failure_error_ids, tip_failure_error_ids,
missing_failure_error_ids,
focused_checks: {fixture, feature_bytes, noise_floor_import_closure,
                 t0_loop_identity, audit_readiness}
```

Each `focused_checks[key]` carries `pass`, `evidence_path`,
`evidence_sha256`. Record `sha256sum "$OUT/matched-suite.json"` and put both
receipt paths and hashes in the coordinator's launch-binding addendum. Never
edit the signed note after signature.

## E. STOP conditions

- launch checkout not clean, wrong commit/tree, harness mismatch, or missing S3 tool;
- final-fixture receipt not PASS/no-skip or any expected field differs;
- new FAILED/ERROR id in the tip suite, counts that do not reconcile, or a
  focused check missing/failing;
- any attempt to read a protected partition, label, test or evaluation value.

Preserve the scene under `$OUT`, write no `smoke-summary.json`, and report the
exact failed check. A later attempt gets a new root; it never resumes this one.
