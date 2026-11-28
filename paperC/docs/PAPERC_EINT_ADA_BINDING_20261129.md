# Paper C E-INT on Ada

Task `local/20261129-01`, R1-PAPERC-EINT-CENSUS. This staging plan and the two spec drafts
prepare the smoke and development census. A spec becomes executable after Compute returns the
host binding receipt and the reviewed spec SHA-256 is authorized on published main.

## Parameters

- Code checkout `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a`. The
  [reviewed census instructions](PAPERC_EINT_CENSUS_DRAFT_20261127.md) govern the model,
  AdamW, BF16 autocast and math SDPA. The model starts from seeded CPU initialization
  in the reviewed driver. The spec has no external model checkpoint.
- ClimbMix revision `915333b4f8b8684f39aeaafea600fea6f43fb703`. Ten training Parquets,
  validation shard `06542` and two tokenizer files are bound by the 13-file manifest
  SHA-256 in the specs. All cells use the first 65,536 eligible validation targets
  in canonical order, evaluated at context 512.
- Select one empty `NVIDIA RTX 6000 Ada Generation` under `zli538`. Keep the draft's
  18 GiB cap (19,327,352,832 bytes) on the native PyTorch caching allocator across both
  phases. Record the external GPU process-memory peak separately.
- [Smoke spec draft](../census/eint_ada_smoke_binding_20261129.json). Two fresh
  baseline attempts at seed `61005`, one update each, 8,192 training targets and
  the full common validation stream. The smoke seed comes from the matched seed set.
- [Development spec draft](../census/eint_ada_development_binding_20261129.json).
  Run all four cells for each of `61005`, `61006` and `61007`. Each of the 12 attempts
  has 128 updates of 8,192 real targets (1,048,576 total). A packs consecutive segments,
  B raises context from 512 to 2,048, and A+B applies both. The common validation
  stream and fixed-cap comparisons use the pinned code.

## Stage inputs and bind digests on Ada

The published Ada census capture records the original dataset directory as
`/home/dowling/r1_trackg_20261117/data/autoresearch_fixedtokens`. Check readability
under the authorized account and stage a verified read-only copy into the E-INT work root
if needed. Use the existing manifest and tokenizer bytes. The reviewed loader already
checks the source revision, allowed file list, sizes and file hashes. A failed check
holds the launch. Reuse the P.4 venv only when it already supplies Torch, PyArrow
and tiktoken. If it lacks a dependency, use a separate environment and seal its freeze.
[Published Ada input inventory](../../docs/r1/reports/trackg_g0_20261117/T1_DATA_MANIFEST_ERRATUM_20261122_captures/hosts/Ada_census.txt)

Run the following from the exact clean code checkout. Set `EINT_PAPER` to that
checkout, `EINT_DATA` to the verified data root, `EINT_PYTHON` to the absolute
chosen interpreter, and `EINT_STAGE` to a fresh directory outside the checkout.
The command runs on CPU and emits metadata only. It instantiates the model to hash
initial parameters and traverses the declared development validation stream to hash
its target IDs. It starts no training or evaluation.

```bash
set -euo pipefail
cd "${EINT_PAPER:?}"
test "$(git rev-parse HEAD)" = fc4a504d87ed6d6b5c5f0d04a510046e6a50251a
test -z "$(git status --porcelain)"
mkdir "${EINT_STAGE:?}"
export PYTHONPATH="$PWD/paperC/src"
"$EINT_PYTHON" -m pip freeze > "$EINT_STAGE/env-freeze.txt"
CUDA_VISIBLE_DEVICES="" "$EINT_PYTHON" -B - "$EINT_DATA" "$EINT_STAGE" <<'PY'
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import torch

from paperc import eint_batches as batches
from paperc import eint_census as census

data, stage = map(Path, sys.argv[1:])
segments, = batches.updates(
    batches.documents(data, split="validation", seed=census.SEEDS[0]),
    context=512,
    tokens_per_update=65536,
    steps=1,
)
assert sum(len(segment.targets) for segment in segments) == 65536
validation = hashlib.sha256()
batches.add_targets(validation, segments)

weights = {}
for seed in census.SEEDS:
    torch.manual_seed(seed)
    digest = hashlib.sha256()
    for name, tensor in sorted(census.Model().state_dict().items()):
        array = np.asarray(tensor.detach().cpu(), dtype="<f4", order="C")
        digest.update(json.dumps([name, list(array.shape)], separators=(",", ":")).encode())
        digest.update(b"\n")
        digest.update(array.tobytes())
    weights[str(seed)] = digest.hexdigest()

receipt = {
    "data_manifest_sha256": batches.MANIFEST_SHA256,
    "env_freeze_sha256": hashlib.sha256((stage / "env-freeze.txt").read_bytes()).hexdigest(),
    "initial_weights_sha256_by_seed": weights,
    "python_sha256": hashlib.sha256(Path(sys.executable).resolve().read_bytes()).hexdigest(),
    "validation_target_sha256": validation.hexdigest(),
    "torch": str(torch.__version__),
    "torch_cuda": torch.version.cuda,
}
(stage / "binding-receipt.json").write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
PY
(cd "$EINT_STAGE" && sha256sum binding-receipt.json env-freeze.txt > SHA256SUMS)
```

Send the sealed receipt to Local. Those values fill `initial_weights_sha256_by_seed`,
`validation_target_sha256` and `runtime_receipt_sha256` (the SHA-256 of
`binding-receipt.json`) in both specs. The source, data, hashes and environment used
for a launch must equal the reviewed bindings. Preserve the spec draft bytes as a
record. Review the complete smoke spec and route publication of the note at
`docs/r1/authorizations/paperc_eint_census_20261127.md`. The runner checks
`approved: true`, `paper_commit`, one `spec_sha256`, a review hash and the
original preparation task key `task: local/20261127-20`. It reads that note from
fetched, current `origin/main`.

The runner accepts one spec digest from one fixed note path. Before development,
the coordinator must arrange authority for the second reviewed digest at its
supported path under the signed plan. The smoke note and receipt stay in the record.

## Execute and seal an authorized attempt

Compute checks the job ledger and any live attempt IDs before submission. Under the
canonical GPU lease, confirm the card is empty, record its UUID and driver, and expose
only that GPU. Use that recorded UUID across the smoke and matched census attempts.
Before the GPU lease is taken, rerun the staging block above in the candidate launch
runtime with `EINT_STAGE` set to a new directory. Give that directory to the attempt
block as `EINT_VERIFY_STAGE`. The recomputed receipt must match the reviewed one.
Set `EINT_SPEC` to the exact authorized spec, `EINT_STAGE` to the verified host binding
receipt directory and `EINT_LOG` to a fresh receipt directory outside the code
checkout. Set `EINT_GPU_UUID`, `EINT_CELL` and
`EINT_SEED` to the recorded card and authorized cell/seed. Use a fresh `EINT_LOG`
for each of the two smoke attempts and each census attempt.

```bash
set -euo pipefail
cd "${EINT_PAPER:?}"
git fetch origin refs/heads/main:refs/remotes/origin/main
test "$(git rev-parse HEAD)" = fc4a504d87ed6d6b5c5f0d04a510046e6a50251a
test -z "$(git status --porcelain)"
mkdir "${EINT_LOG:?}"
cmp "$EINT_STAGE/binding-receipt.json" "${EINT_VERIFY_STAGE:?}/binding-receipt.json"
"$EINT_PYTHON" -m pip freeze > "$EINT_LOG/env-freeze.txt"
"$EINT_PYTHON" -B - "$EINT_SPEC" "$EINT_STAGE" "$EINT_LOG" "$EINT_CELL" "$EINT_SEED" <<'PY'
import hashlib
import json
from pathlib import Path
import re
import sys

spec_path, stage, log = map(Path, sys.argv[1:4])
cell, seed = sys.argv[4], int(sys.argv[5])
spec = json.loads(spec_path.read_bytes())
raw_receipt = (stage / "binding-receipt.json").read_bytes()
receipt = json.loads(raw_receipt)

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

require(spec["runtime_receipt_sha256"] == hashlib.sha256(raw_receipt).hexdigest(),
        "E-INT host binding receipt differs from the spec")
require(sha(log / "env-freeze.txt") == receipt["env_freeze_sha256"],
        "E-INT environment differs from the host binding receipt")
require(sha(Path(sys.executable).resolve()) == receipt["python_sha256"],
        "E-INT interpreter differs from the host binding receipt")
require(spec["data"]["validation_target_sha256"] == receipt["validation_target_sha256"]
        and re.fullmatch(r"[0-9a-f]{64}", receipt["validation_target_sha256"]),
        "E-INT validation targets are unbound")
require(spec["model"]["initial_weights_sha256_by_seed"] == receipt["initial_weights_sha256_by_seed"]
        and re.fullmatch(r"[0-9a-f]{64}", receipt["initial_weights_sha256_by_seed"][str(seed)]),
        "E-INT initial weights are unbound")
require([cell, seed] in spec["attempts"], "E-INT cell and seed are out of scope")
PY
nvidia-smi -i "${EINT_GPU_UUID:?}" --query-gpu=uuid,name,driver_version,memory.total \
  --format=csv,noheader > "$EINT_LOG/gpu.txt"
nvidia-smi -i "$EINT_GPU_UUID" --query-compute-apps=used_memory \
  --format=csv,noheader,nounits > "$EINT_LOG/before.txt"
test ! -s "$EINT_LOG/before.txt"
date -u +%FT%TZ > "$EINT_LOG/started-utc.txt"
rc=0
CUDA_VISIBLE_DEVICES="$EINT_GPU_UUID" PYTHONPATH="$PWD/paperC/src" \
  "${EINT_PYTHON:?}" -B -m paperc.eint_census --paper "$PWD" --data "${EINT_DATA:?}" \
  --spec "${EINT_SPEC:?}" --cell "${EINT_CELL:?}" --seed "${EINT_SEED:?}" \
  --out "$EINT_LOG/attempt" > "$EINT_LOG/stdout.txt" 2> "$EINT_LOG/stderr.txt" &
child=$!
printf '%s\n' "$child" > "$EINT_LOG/runner-pid.txt"
while kill -0 "$child" 2>/dev/null; do
  printf '%s\n' "$(date -u +%FT%TZ)" >> "$EINT_LOG/process-memory.txt"
  nvidia-smi -i "$EINT_GPU_UUID" --query-compute-apps=pid,used_memory \
    --format=csv,noheader,nounits 2>> "$EINT_LOG/process-memory-errors.txt" \
    | awk -F, -v pid="$child" '{ print ($1 == pid ? "runner" : "other") "," $2 }' \
    >> "$EINT_LOG/process-memory.txt" || true
  sleep 1
done
wait "$child" || rc=$?
printf '%s\n' "$rc" > "$EINT_LOG/exit-code.txt"
date -u +%FT%TZ > "$EINT_LOG/finished-utc.txt"
sensor_rc=0
nvidia-smi -i "$EINT_GPU_UUID" --query-compute-apps=used_memory \
  --format=csv,noheader,nounits > "$EINT_LOG/after.txt" 2> "$EINT_LOG/after-errors.txt" || sensor_rc=$?
printf '%s\n' "$sensor_rc" > "$EINT_LOG/after-exit-code.txt"
(cd "$EINT_LOG" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
if [ "$rc" -eq 0 ]; then rc=$sensor_rc; fi
exit "$rc"
```

Keep GPU-seconds from lease-held start to attempt end, charge OOM and other failed
attempts, and record process-memory samples with the runner PID, its peak and the
allocator counters. Smoke PASS requires two complete, finite baseline runs with the
same training and bound validation target digests, identical reported validation loss,
exact token counts, peak reserved memory at or below the cap, and an observed
runner PID in the device-process samples. Keep both attempt receipts, status,
per-update counts, sensor errors if any and checksums. A discrepancy is a smoke
STOP for review. A census OOM is a feasibility record under the signed rule.

Paper B has priority on Ada. Yield at the next safe point when a P.4 or D.3 job needs
the card. If the attempt must end unfinished, seal it as infrastructure and repeat
the full attempt with the same bindings in a fresh directory after a new lease check.
A yielded attempt contributes its cost. It never enters the four-cell outcome table.
