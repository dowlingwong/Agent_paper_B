# Paper C E-INT Ada development census authorization draft

R1-PAPERC-EINT-CENSUS and `local/20261129-11` bind the
[development specification](../../../paperC/census/eint_ada_development_rebound_20261129.json)
to the four-cell comparison in the [next-phase runbook §5](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#5-fixed-memory-variable-length-sequence-census).
This is a development census of whether the batching edit changes the feasibility or held-out
quality of the longer context under a fixed allocator cap and effective-token budget.

## Reviewed smoke prerequisite

The smoke on `main` at `30c09003f3c918d3253f5b81ddbfed089b50d68e` passed both
fresh baseline repeats at seed `61005`. The repeats agreed on validation loss and target
digests, observed the expected token counts and the runner PID in the memory sensor, stayed
within the cap and passed the receipt checks. The launch runtime's fresh CPU staging receipt
matched the reviewed binding receipt byte for byte.

| Published artifact | SHA-256 |
|---|---|
| [Smoke record](../reports/paperc_eint_smoke_20261129/RECORD.md) | `e992c1e940b80f5fc9065891feef78df2024b63c093409322b58b05601e8b22d` |
| [Smoke review, ACCEPTED WITH MINORS](../reviews/PAPERC_EINT_SMOKE_REVIEW_20261129.md) | `95905717341065d79fa751bb9bd35df7e770656175331391921e570d9ec0f0aa` |
| [Repeat 1 checksum list](../reports/paperc_eint_smoke_20261129/smoke-20261129-a/repeat-1/SHA256SUMS) | `c4144f096836a95633ef76bc7e92216a9715de1742895cb07949d34e91f22265` |
| [Repeat 2 checksum list](../reports/paperc_eint_smoke_20261129/smoke-20261129-a/repeat-2/SHA256SUMS) | `8c11a33306cbfe8608c6231c57156ba2f598e63eb5aa9bcc97793ee95176a2f7` |
| [Ada staging receipt](../reports/paperc_eint_staging_20261129/binding-receipt.json) | `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |

## Fixed comparison and execution

| Cell | Batching | Training context |
|---|---|---:|
| `baseline` | One segment per padded row | 512 |
| `A` | Pack consecutive segments in order, with segment boundaries enforced | 512 |
| `B` | One segment per padded row | 2,048 |
| `A+B` | Pack consecutive segments in order, with segment boundaries enforced | 2,048 |

The spec orders all 12 cell and seed pairs by seed (`61005`, `61006`, `61007`),
with `baseline`, `A`, `B` and `A+B` within each seed. Each complete attempt uses
128 updates of 8,192 loss-bearing targets for 1,048,576 training targets. All cells
use the same held-out development target stream of 65,536 targets, context 512 and
scoring code. The spec binds the shared seed initialization, data manifest and stage
receipt. The PyTorch native caching allocator cap is 18 GiB (`19,327,352,832` bytes).

Under `compute/20261127-28`, use one empty RTX 6000 Ada card under `zli538` through
the [staging, attempt and receipt procedure](../../../paperC/docs/PAPERC_EINT_ADA_BINDING_20261129.md).
The smoke recorded card UUID `GPU-3719bd35-06de-4674-7c7a-e56136fed589`. Check Paper B
placement, the attempt ledger and the card's current occupancy and canonical lease before
submission. Recompute the CPU staging receipt in a fresh directory on the launch runtime and
require byte equality. Give each authorized attempt its own fresh receipt directory.

Paper B has priority on Ada. If P.4 or D.3 needs the card, yield at the next safe point.
Seal any unfinished attempt as infrastructure, charge its actual cost and repeat the same
cell and seed in a fresh directory after the next lease check, under the same bindings.

## Readout and records

- List completion, OOM, other failures by cause and missing attempts for every planned seed
  and cell. Compare `B` with `A+B` on matched seeds for completion within the cap. Keep
  infrastructure losses separate from cell outcomes.
- Charge wall time and lease-held GPU-seconds for every attempt. Record real targets per
  update, batching order and accumulation, target digests, throughput, peak allocated and
  reserved memory, sampled process memory, exit status and the receipt checksums.
- For each seed with four valid finite scores and matched receipt identities, calculate
  `Y(A+B) - Y(A) - Y(B) + Y(baseline)` with `Y` equal to negative held-out cross-entropy.
  Report the covered seeds, their paired interactions and the mean. Use the sample standard
  error across paired interactions with at least two covered seeds. With one covered seed,
  report uncertainty as unestimated. With zero, report the interaction as unestimated.
  Retain all seeds in the feasibility table and limit the quality reading to covered seeds.
- Before proposing a descriptive sequential run, check baseline repeatability, measurable
  headroom and whether the first edit changes a legal follow-up's feasibility or quality.
  Report speed as systems headroom and keep an inconclusive census descriptive.

## Development launch binding

Publish this authorization at `docs/r1/authorizations/paperc_eint_census_dev_20261129.md`
after the publication hold lifts and the reviewed binding is approved. The
[signed smoke authorization](../authorizations/paperc_eint_census_20261127.md)
remains the authority for the completed repeats. Use the checkout at `paper_commit`
below for development. Set `EINT_SPEC` to the exact rebound spec in a separate
published checkout or stage directory. In both shell blocks of the staging and
attempt procedure, use the development `paper_commit` in the `HEAD` check.
Use the same main-only fetch below in the attempt block.

Before staging or taking the lease, verify the published development note and
source pin from the exact development checkout. Use the approved Ada interpreter
as `EINT_PYTHON` and set `EINT_PAPER` to the clean checkout.

```bash
set -euo pipefail
cd "${EINT_PAPER:?}"
git fetch --no-recurse-submodules origin refs/heads/main:refs/remotes/origin/main
CUDA_VISIBLE_DEVICES="" PYTHONPATH="$PWD/paperC/src" "${EINT_PYTHON:?}" -B - "${EINT_SPEC:?}" <<'PYTHON'
import hashlib
from pathlib import Path
import sys

from paperc import eint_census as census

note, spec = census._launch_note(Path.cwd(), Path(sys.argv[1]).read_bytes())
source_sha = hashlib.sha256(Path(census.__file__).read_bytes()).hexdigest()
if (spec["phase"] != "development" or spec["paper_commit"] != note["paper_commit"]
        or spec["model"]["source_sha256"] != source_sha):
    raise SystemExit("E-INT development code or spec pin mismatch")
print("E-INT development launch binding PASS")
PYTHON
```

Run the CPU staging block next. Require the newly generated receipt and environment
freeze to match the published staging artifacts, then follow the existing lease,
attempt and seal procedure. A receipt mismatch holds the census for review.

```text
task: local/20261127-20
approved: false
paper_commit: 18cd410597822759d8e029eb9eec6be353d35549
spec_sha256: 7f334422e1c2664caa602003116337c14059fd1b6d129ee03c2336b98f58f871
review: 2f01ef157a4b1545d2cfb9f268533a833e967cac436eda652ae9c06ad2a8f320
```
