set -euo pipefail
cd "${EINT_PAPER:?}"
test "$(git rev-parse HEAD)" = 18cd410597822759d8e029eb9eec6be353d35549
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
