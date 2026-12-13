# Compute 20261213-06 — P0 gate host preparation, values-free (no staging of inputs, no gate step)

**for: coordinator**

## Stated before the work

- **Task ID.** `compute/20261213-06` (P0, values-free preparation; no staging of inputs, no gate step, no
  submission). **Base.** `origin/coord/compute` `b2922eab13a59bdab82810593b620a8cb18c77e1` (report 04),
  `origin/coord/coordinator` `37998202c14e3e7dbd701f58e5f73d307350d41e`, planning revision
  `codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, execution authority
  `origin/main` `bc28e7230b702b65a851fe38c546a7e01ad27e2e`.
- **Deliverable branch.** `compute-20261213-06-gate-host-prep`, based on `origin/coord/compute`
  `b2922eab1`; this report is its tip. Work was done in a fresh clean worktree; the assigned research
  worktree was not modified. The persistent gate checkout is on `deepthought`, not on the Mac.
- **Next action stated before the work.** Verify the gate host and a clean detached `main` checkout,
  the gate Python/NumPy pin, the G.5 staged-root layout and its source, run the values-free
  `_verify_receipts` preflight for `5cdc1989…` / `ac08fce0…` / `18f2fb90…`, and draft the exact
  command block. Copy no test-partition byte, open no partition, print no value, submit nothing.

No earlier report for this task existed on `origin/coord/compute`; this is the first delivery.

## Result (five lines)

- **Gate host: `deepthought`.** It sees the two T0 release roots under `/work` and the staged G.5 tree
  and table under `/ceph`; load was 1.20 at 07:10Z, 40 logical CPUs, `/work` 675 G free and `/ceph`
  333 T free. The gate is CPU-only.
- **Clean checkout ready at `/work/dwong/c3_gate_read_20261212/checkout`**, detached at
  `bc28e7230b702b65a851fe38c546a7e01ad27e2e`, `git status --porcelain` empty, `origin/main` equal,
  wrapper `d3_gate_output.py` sha256 `2973deb819d48171d31d6702e9eb90687c128587ea617b0932410119309c1eb9`.
  `$PY` is `/work/dwong/arms_t0_20261123/venv/bin/python` (symlink to CPython 3.13.15), NumPy 2.4.4,
  SciPy 1.17.1; all 11 supersession-pinned files match their signed hashes.
- **G.5 staged root identified** as `/ceph/dwong/paperb_t1_release_20261206/release`: its `g5/traindev`
  tree and receipt `aa65bceb…` are present and byte-identical, its `g5/test` subtree is **absent**; the
  table at `/ceph/dwong/paperb_t1_release_20261206/table` matches both pinned hashes. A guard-first copy
  plan for the three TASL-2 test files (648 K) and a hash record are in §3; **no byte was copied**.
- **Values-free receipt preflight PASS for all three pins.** `sweep1` and `sweep2` were checked on their
  deepthought host paths (hash, strict parse, source/stage, committed-copy equality); `g5` was checked
  on its TASL-2 source path (hash, strict parse, source/stage). The three committed copies on `main`
  hash to the same three pins. No receipt value was printed.
- **Nothing was submitted and no value was read.** No scheduler/tmux/HTCondor job, lease or GPU job; no
  test/evaluation partition, label, gate input or C1 statistic was opened. The only remote action was
  read-only host/path inspection plus the creation of the clean code checkout.

**Two execution-pin dependencies are open** (§7): `local/20261213-10` (M1–M5) is not yet on `origin`,
so the final `main` and the final wrapper sha256 must replace `<FINAL_MAIN>` / `<FINAL_WRAPPER_SHA256>`
in the draft block; the current wrapper `2973deb8…` must not be assumed after that merge.

## 1. Gate host and checkout (values-free facts)

Observed 2026-12-13 around 07:10Z, read-only:

| Item | Value |
|---|---|
| Host | `deepthought` (`deepthought.etp.kit.edu`), account `dwong` |
| Load / CPUs | load 1.20 1.13 1.06; 40 logical CPUs |
| Free space | `/work` 675 G; `/ceph` 333 T |
| Checkout | `/work/dwong/c3_gate_read_20261212/checkout` |
| `HEAD` | `bc28e7230b702b65a851fe38c546a7e01ad27e2e` |
| `origin/main` in checkout | `bc28e7230b702b65a851fe38c546a7e01ad27e2e` |
| `git status --porcelain` | empty (0 lines) |
| `r1/c3/d3_gate_output.py` | `2973deb819d48171d31d6702e9eb90687c128587ea617b0932410119309c1eb9` |
| `r1/c3/gate.py` | `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23` |
| `origin/c1-chain-checkout-20261210` | fetched in the checkout as plan §2 requires |
| Persistent gate root | `/work/dwong/c3_gate_read_20261212` |

All 11 files pinned by `R1-G5-TAILS-CODE-PIN-SUPERSESSION` were rehashed in this checkout and equal the
signed supersession values:

```
gate.py                          a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23
gate_input_builder.py            0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e
labels.py                        8f2d55696a92e3c0c0df3f192e134530bf48ee07b3f7c23dd8c5fa86d1398792
arms_freeze.py                   2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd
arms_constants.py                ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef
r1/c3/train/sft_data.py          148d4ab37f8d8c6aa688a59a4c02cce6f1ce37c1c7b4767a008f44965ff1816f
fold_analysis.py                 954799103727bfcf384ac7896f59808dbbf1a80d9a2875a8327c7eb124d0b995
release.py                       df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc
a4_contract.py                   8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287
a4_freeze.py                     c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8
release_prerequisites.py         0d80b93237700a993d331f6d52254132abfdcb6e0f603302f19f0541b7a403b7
```

The checkout was created with `git clone --no-tags`, a detached `git checkout bc28e7230…`, and an
explicit `git fetch origin c1-chain-checkout-20261210`. At execution the same path is reused only after
`git fetch origin` and `git checkout --detach <FINAL_MAIN>` with the `git rev-parse` checks below.

## 2. Python and environment

| Item | Value |
|---|---|
| `$PY` | `/work/dwong/arms_t0_20261123/venv/bin/python` |
| Resolved interpreter | `/ceph/dwong/r1_prepare_20261025/python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13` |
| `$PY -V` | `Python 3.13.15` |
| NumPy / SciPy | `2.4.4` / `1.17.1` |
| Gate NumPy pin | exactly `2.4.4` (gate v3.1 refuses 1.24.3) |
| Gate mode | CPU only; `CUDA_VISIBLE_DEVICES` empty; no `PYTHONPATH`; BLAS threads 1 |

The plan's accepted environment is `/work/dwong/arms_t0_20261123/venv/bin/python` (CPython 3.13.15,
NumPy 2.4.4, SciPy 1.17.1); this checkout uses it unchanged.

## 3. G.5 staged root, source and copy plan (no bytes copied)

**Proposed replacement for `<staged-g5-release-root>`:**
`/ceph/dwong/paperb_t1_release_20261206/release`.

Why this root: the plan already fixes the G.5 table at
`/ceph/dwong/paperb_t1_release_20261206/table`, and that directory's `proposals.jsonl`
(`e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88`) and `build.json`
(`9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4`) match the plan. Its sibling
`release/g5/traindev` tree is already byte-identical to the signed train/dev receipt. Only the test
subtree is missing.

Current state (read-only, metadata and receipt hash only):

| Path | State |
|---|---|
| `/ceph/dwong/paperb_t1_release_20261206/release/g5/traindev/label_block.traindev.jsonl` | present, 300,646 B |
| `/ceph/dwong/paperb_t1_release_20261206/release/g5/traindev/RECEIPT.json` | present, 6,532 B, sha256 `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| `/ceph/dwong/paperb_t1_release_20261206/release/g5/test/` | **absent** |
| `/ceph/dwong/paperb_t1_release_20261206/table/proposals.jsonl` | present, pin `e00dcaaa…` |
| `/ceph/dwong/paperb_t1_release_20261206/table/build.json` | present, pin `9ca92436…` |

Source on TASL-2 (the signed test partition):

`/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261206-neg-inf-a1/work/release/g5/test/`

with exactly three files: `RECEIPT.json` (9,617 B, sha256
`18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465`), `label_block.test.jsonl`
(270,116 B) and `evaluation_block.all.jsonl` (373,068 B); total 648 K. Only the receipt hash was
checked now; the two block hashes are recorded source-to-destination at staging, never printed.

**Copy plan (runner: from the Mac worker; TASL-2 and deepthought share no filesystem and a direct
TASL-2 → deepthought SSH is refused).** Run only after the gate execution card is issued, with a
guard that refuses an existing destination:

```bash
SRC=/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261206-neg-inf-a1/work/release/g5
DST=/ceph/dwong/paperb_t1_release_20261206/release/g5
set -o pipefail
ssh deepthought "test ! -e $DST/test" || { echo "STOP: $DST/test already exists"; exit 1; }
ssh tasl2 "tar -C $SRC -cf - test" | ssh deepthought "tar -C $DST -xpf -"
```

Hash record (values-free; no file content printed):

```bash
REC=/work/dwong/c3_gate_read_20261212
ssh tasl2 "cd $SRC/test && sha256sum RECEIPT.json label_block.test.jsonl evaluation_block.all.jsonl" \
  | sort -k2 > "$REC/G5_SOURCE.sha256"
ssh deepthought "cd $DST/test && sha256sum RECEIPT.json label_block.test.jsonl evaluation_block.all.jsonl" \
  | sort -k2 > "$REC/G5_DEST.sha256"
diff -u "$REC/G5_SOURCE.sha256" "$REC/G5_DEST.sha256"
test "$(awk '$2=="RECEIPT.json"{print $1}' "$REC/G5_DEST.sha256")" = \
  "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465"
```

A mismatch, an existing destination, or a fourth file is a STOP; preserve the scene and report. After
the copy, `d3_gate_output._verify_receipts` with the staged `g5` path is the final check (§4).

## 4. Values-free receipt preflight — PASS

Ran the exact checks of `d3_gate_output._verify_receipts` per available host path: pin equality, strict
`_json` parse, `source`/`stage`, host-file hash, and equality with the committed `RECEIPT_*_test.json`
copy. Only PASS/FAIL was printed.

| Source | Host path used | Pin | Result |
|---|---|---|---|
| `sweep1` | `/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json` | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` | **PASS** |
| `sweep2` | `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json` | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` | **PASS** |
| `g5` | TASL-2 source `…/work/release/g5/test/RECEIPT.json` | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` | **PASS** |

The three committed copies on `main` are byte-identical to these pins:
`docs/r1/reports/release_20261212/RECEIPT_{sweep1,sweep2,g5}_test.json`. The `g5` host path will be the
staged `/ceph/.../release/g5/test/RECEIPT.json` after §3; `_verify_receipts` then re-checks all three on
one host and is the authoritative pre-staging gate.

The plan's six receipt pins also include the train/dev receipts; their host hashes were confirmed
read-only: sweep1 `f06e37a9…`, sweep2 `de95b218…`, G.5 `aa65bceb…`.

## 5. Other preconditions checked

| Item | State |
|---|---|
| `results/r1/evidence/d8_gate_step5` in checkout | absent |
| `results/r1/evidence/d8_gate_step6` in checkout | absent |
| those paths on `origin/main` | absent |
| `/work/dwong/c3_gate_read_20261212/ATTEMPT.json` | absent |
| A3 prediction file | `/ceph/dwong/paperb_arms_frozen_20261208/artefacts/arms_t1_20261206/a3/A3/predictions.json`, sha256 `ba72b524af72835f7c1014b35c8ab0101959717ae59d24c2a1857b000258e14b` |
| A5 prediction file | `/ceph/dwong/paperb_arms_frozen_20261208/artefacts/a5-predict-only/A5/predictions.json`, sha256 `662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701` |
| Noise source in checkout | `results/r1/noise/D28_REPAIR_20261027/summary.json`, sha256 `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| Sweep 1 release root | `/work/dwong/s2_release_20261123/release_sweep1_traindev` present |
| Sweep 2 release root | `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2` present |
| G.5 table | `/ceph/dwong/paperb_t1_release_20261206/table` present, both pins match |
| Proof checks (precondition 8) | already met by `docs/r1/theory/author_packets_20261122/AI_PROOF_CHECK_20261123.md` + `SPOT_CHECK_COORDINATOR_20261123.md` (32/33 Nov; coordinator spot check) |

## 6. Draft exact command block for the execution card (not run)

**Status: draft v1.** It must be reconciled with `local/20261213-10` M1–M5 when that lands and with the
execution card's final `main` pin. `<FINAL_MAIN>` and `<FINAL_WRAPPER_SHA256>` are the two values the
coordinator must fill; everything else is ready. The block uses the existing staged G.5 root and the
single persistent checkout. It commits each artifact on the operator branch, waits for the coordinator's
publication, then returns the checkout to the published `origin/main` — it never moves or deletes a
capture directory and never pulls over an untracked capture.

```bash
set -euo pipefail
HOST=deepthought
ROOT=/work/dwong/c3_gate_read_20261212
CO="$ROOT/checkout"
PY=/work/dwong/arms_t0_20261123/venv/bin/python
MAIN=<FINAL_MAIN>                       # main after the local/20261213-10 merge, reviewed
WRAPPER_SHA=<FINAL_WRAPPER_SHA256>      # d3_gate_output.py at MAIN
S1=/work/dwong/s2_release_20261123/release_sweep1_traindev
S2=/work/dwong/s2_release_20261122/release_sweep2_traindev_v2
G5=/ceph/dwong/paperb_t1_release_20261206/release
G5T=/ceph/dwong/paperb_t1_release_20261206/table
BR=compute-20261213-06-gate-read

# 0. Preconditions: clean published checkout, exact pins, no active conflicting job.
cd "$CO"
git fetch origin
git checkout --detach "$MAIN"
test -z "$(git status --porcelain)"
test "$(git rev-parse HEAD)" = "$MAIN"
test "$(git rev-parse refs/remotes/origin/main)" = "$MAIN"
test "$(sha256sum r1/c3/d3_gate_output.py | cut -d' ' -f1)" = "$WRAPPER_SHA"
test ! -e results/r1/evidence/d8_gate_step5
test ! -e results/r1/evidence/d8_gate_step6
test ! -e "$ROOT/ATTEMPT.json"
test "$(sha256sum "$S1/sweep1/test/RECEIPT.json" | cut -d' ' -f1)" = 5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248
test "$(sha256sum "$S2/sweep2/test/RECEIPT.json" | cut -d' ' -f1)" = ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be
test "$(sha256sum "$G5/g5/test/RECEIPT.json" | cut -d' ' -f1)" = 18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465
test "$(sha256sum "$G5/g5/traindev/RECEIPT.json" | cut -d' ' -f1)" = aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604
test "$(sha256sum "$G5T/proposals.jsonl" | cut -d' ' -f1)" = e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88
test "$(sha256sum "$G5T/build.json" | cut -d' ' -f1)" = 9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4

# 1. One exclusive ATTEMPT.json (single operator; a second creator gets FileExistsError).
python3 - <<'PY'
import json, os, subprocess, datetime
root = "/work/dwong/c3_gate_read_20261212"
co = root + "/checkout"
rec = {
  "schema": "r1.c3.gate_read_attempt/v1",
  "operator": "dwong (Compute, DSH)",
  "host": "deepthought",
  "checkout": co,
  "head": subprocess.check_output(["git","-C",co,"rev-parse","HEAD"], text=True).strip(),
  "origin_main": subprocess.check_output(["git","-C",co,"rev-parse","refs/remotes/origin/main"], text=True).strip(),
  "release_receipts": {
    "sweep1_traindev": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
    "sweep1_test":     "5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248",
    "sweep2_traindev": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
    "sweep2_test":     "ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be",
    "g5_traindev":     "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
    "g5_test":         "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465",
  },
  "runs": ["primary", "dup_secondary", "wdbc_sensitivity"],
  "stage5": {"status": "pending"},
  "captures": {},
  "start_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
  "final_status": "in_progress",
}
p = root + "/ATTEMPT.json"
fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
with os.fdopen(fd, "w") as f:
    json.dump(rec, f, indent=2, sort_keys=True); f.write("\n")
print("ATTEMPT.json created")
PY

# 2. Step 5: stage the three declared inputs (plan §3.3; g5 root filled in).
"$PY" - <<'PY'
from pathlib import Path
import hashlib, json
from r1.c3 import arms_freeze, d3_constants, d3_gate_output, release
repo = Path.cwd()
artefacts = Path("/ceph/dwong/paperb_arms_frozen_20261208/artefacts")
record = arms_freeze.parse_record((repo / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md").read_text())
def predictions(name):
    pin = record["arms"][name]["predictions"]
    raw = (artefacts / pin["path"]).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != pin["sha256"]:
        raise SystemExit(f"prediction pin mismatch: {name}")
    return json.loads(raw)["predictions"], digest
prediction_pins = {name: predictions(name)[1] for name in ("A3", "A5")}
def verify_receipt(path, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise SystemExit(f"receipt pin mismatch: {path}")
    return raw
verify_receipt("/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json",
               "5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248")
verify_receipt("/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json",
               "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c")
verify_receipt("/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json",
               "ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be")
verify_receipt("/ceph/dwong/paperb_t1_release_20261206/release/g5/traindev/RECEIPT.json",
               "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604")
verify_receipt("/ceph/dwong/paperb_t1_release_20261206/release/g5/test/RECEIPT.json",
               "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465")
receipt_pins = {
  "sweep1": {"path": "/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json",
             "sha256": "5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248"},
  "sweep2": {"path": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json",
             "sha256": "ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be"},
  "g5":     {"path": "/ceph/dwong/paperb_t1_release_20261206/release/g5/test/RECEIPT.json",
             "sha256": "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465"},
}
d3_gate_output._verify_receipts(receipt_pins)
sources = [
  release.builder_source("/work/dwong/s2_release_20261123/release_sweep1_traindev", "sweep1",
                         "/work/dwong/htcondor_prep_20261114/w2_3_rebuild_20261115/tables/c3_features_v3_20261115T232007Z"),
  release.builder_source("/work/dwong/s2_release_20261122/release_sweep2_traindev_v2", "sweep2",
                         "/work/dwong/s2_audit_20261122/table"),
  release.builder_source("/ceph/dwong/paperb_t1_release_20261206/release", "g5",
                         "/ceph/dwong/paperb_t1_release_20261206/table"),
]
d3_gate_output.stage_inputs(
  sources, {"A3": predictions("A3")[0], "A5": predictions("A5")[0]}, d3_constants.load_noise(repo),
  receipt_pins=receipt_pins, prediction_pins=prediction_pins)
print("step5: staged")
PY

# 3. Step-5 hash-only inventory and record update; commit/push the artifact on the operator branch.
"$PY" - <<'PY'
import hashlib, json
from pathlib import Path
root = Path("/work/dwong/c3_gate_read_20261212"); d = Path("results/r1/evidence/d8_gate_step5")
b = json.loads((d / "build.json").read_text())
for run in ("primary", "dup_secondary", "wdbc_sensitivity"):
    assert hashlib.sha256((d / f"{run}.json").read_bytes()).hexdigest() == b["inputs"][run]
inv = {p.relative_to(d).as_posix(): {"size": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
       for p in sorted(d.rglob("*")) if p.is_file()}
p = root / "ATTEMPT.json"; rec = json.loads(p.read_text())
rec["stage5"] = {"status": "staged", "build_sha256": hashlib.sha256((d / "build.json").read_bytes()).hexdigest(),
                 "inventory": inv}
p.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
print("step5: PASS", rec["stage5"]["build_sha256"])
PY
git checkout -B "$BR"
git add results/r1/evidence/d8_gate_step5
git commit -m "gate read: step-5 export (hash-only record)"
git push origin HEAD:"$BR"

# 4. WAIT for the coordinator to publish step 5 on origin/main, then return to published main.
#    (Local's updated plan supplies the exact publication/pull commands; do not pull over an untracked capture.)
git fetch origin
git checkout --detach origin/main
test "$(sha256sum results/r1/evidence/d8_gate_step5/build.json | cut -d' ' -f1)" = \
  "$(python3 -c 'import json,sys; print(json.load(open("/work/dwong/c3_gate_read_20261212/ATTEMPT.json"))["stage5"]["build_sha256"])')"
"$PY" - <<'PY'
import hashlib, json
from pathlib import Path
d = Path("results/r1/evidence/d8_gate_step5"); b = json.loads((d / "build.json").read_text())
for run in ("primary", "dup_secondary", "wdbc_sensitivity"):
    assert hashlib.sha256((d / f"{run}.json").read_bytes()).hexdigest() == b["inputs"][run]
print("step5 published copy: PASS")
PY

# 5. Captures, one at a time, in this order. Publish each on origin/main before the next.
for RUN in primary dup_secondary wdbc_sensitivity; do
  test ! -e "results/r1/evidence/d8_gate_step6/$RUN"
  "$PY" -m r1.c3.d3_gate_output capture "$RUN"
  git checkout -B "$BR"
  git add "results/r1/evidence/d8_gate_step6/$RUN"
  git commit -m "gate read: $RUN capture (hash-only record)"
  git push origin HEAD:"$BR"
  # WAIT for coordinator publication of this capture on origin/main.
  while ! git fetch -q origin || ! git cat-file -e "origin/main:results/r1/evidence/d8_gate_step6/$RUN/SHA256SUMS"; do sleep 60; done
  git checkout --detach origin/main
  ( cd "results/r1/evidence/d8_gate_step6/$RUN" && shasum -a 256 -c SHA256SUMS )
done

# 6. Utility, after all three captures are published.
"$PY" -m r1.c3.d3_gate_output utility
git checkout -B "$BR"
git add results/r1/evidence/d3_offline_online_utility
git commit -m "gate read: utility (hash-only record)"
git push origin HEAD:"$BR"
```

**Single-read rules carried into the block.** One host, one checkout and one operator for all three
captures; `primary` first; never call `python -m r1.c3.gate`, `gate._point`, `gate.evaluate` or
`d3_gate_output._point_utilities` outside `capture`/`utility`; never move, rename or delete a capture
directory; publish each capture before the next; no step-5 value peek. Any refusal — including an
operator invocation error — is a STOP under `R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS`; preserve the scene
and report; no retry without a new coordinator/author line. `gate_report.json` is first opened by the
coordinator's reviewer after publication, **not by Compute**.

## 7. Dependencies and blockers

1. **`local/20261213-10` is not yet on `origin/main`.** The coordinator decided to enforce M1–M4 in code
   before the one-time read; the current wrapper (`2973deb8…`) does **not** contain them. The execution
   card must pin the `main` that contains Local's merge and its re-check, and the box's
   `<FINAL_WRAPPER_SHA256>` will differ from `2973deb8…`. Do not start the read against `bc28e7230`
   alone. Local's updated plan also supplies the M5 text and the exact commit/push commands; reconcile
   §6 with it before dispatch.
2. **G.5 test subtree is not staged.** The three test files must be copied from TASL-2 by the guarded
   plan in §3 after dispatch. This is the only missing host input; no test byte was copied now.
3. **Precondition 8 (proof checks) is met**; the remaining gate authority rows are already on published
   `main` (`R1-S2/T1-LABELS-TEST-RELEASE`, `R1-TEST-RELEASE-ATTEMPT-2`,
   `R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH`, `R1-G5-TAILS-CODE-PIN-SUPERSESSION`).
4. **No conflicting job exists.** The last reconciliation (compute 274) found no Paper B job; this round
   submitted none. The execution card should still re-check the queue and hosts immediately before the
   first invocation.
5. **All 11 supersession-pinned files match**; any change is a STOP until a new signed supersession.

## 8. What the next round should check

1. `origin/coord/coordinator` for the gate execution card after `local/20261213-10` lands; fill
   `<FINAL_MAIN>` and `<FINAL_WRAPPER_SHA256>`, reconcile §6 with Local's published plan, then stage the
   G.5 test subtree and run §6 in order.
2. Re-check the checkout `HEAD`/`origin/main`, the 11 pinned hashes, `$PY` NumPy 2.4.4, the six receipt
   hashes, and the absence of `d8_gate_step5`/`d8_gate_step6`/`ATTEMPT.json` at the start.
3. Do not run `r1.c3.gate`, C1 `analyze`, or any test/evaluation partition outside the wrapper; do not
   open `gate_report.json`.

## Decided alone

Kept the existing `/ceph/dwong/paperb_t1_release_20261206/release` root (its train/dev half is already
byte-identical and its sibling table is the plan's fixed table) instead of creating a second G.5
provenance path; used a persistent clone on `deepthought` for the clean detached checkout; ran the
receipt preflight per available host path rather than copying the G.5 receipt; and left the G.5 test
bytes, `ATTEMPT.json`, step-5 and every capture uncreated until the execution card is issued.
