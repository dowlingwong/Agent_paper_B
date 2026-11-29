# Paper C E-INT — Ada host binding receipt (compute/20261129-09 item 3)

**Task:** `compute/20261129-09` item (3), the Ada staging of `compute/20261129-04` under
R1-PAPERC-EINT-CENSUS. **Result: PASS (staging only).** The exact staging block of
`paperC/docs/PAPERC_EINT_ADA_BINDING_20261129.md` ran on Ada on 2026-11-29T05:13:04Z–05:13:06Z,
CPU-only, and wrote `binding-receipt.json` and `env-freeze.txt`. No training, no census attempt,
no GPU lease and no evaluation value was read.

## Host and inputs

| Item | Value |
|---|---|
| Host | Ada `ucrtasl`, user `zli538`, CPU only (`CUDA_VISIBLE_DEVICES=""`) |
| Code | clean git worktree at `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a` (`git status --porcelain` empty), `/data1/zli538/paperc_eint_20261129/paper` |
| Data source | `/home/dowling/r1_trackg_20261117/data/autoresearch_fixedtokens` (readable as the Ada `dowling` account; `/home/dowling` is not traversable by `zli538`) |
| Data copy | `/data1/zli538/paperc_eint_20261129/data/autoresearch_fixedtokens`, 963 MB, 14 files, copied read-only on Ada as `dowling` into a fresh `zli538` staging directory; the copy root is `dowling`-owned and read-only, and `zli538` has read/traverse |
| Interpreter | `/data1/zli538/paperc_eint_20261129/venv/bin/python` (Python 3.12.10; torch 2.6.0+cu124, pyarrow 26.0.0, tiktoken 0.12.0, numpy 2.4.4) |
| Environment origin | a copy of the P.4 venv `paperb_p4_20261127/venv` with `pip 26.3` bootstrapped by `uv pip install`, because the P.4 venv has no `pip`; the copy is a separate sealed environment as the binding permits |
| Staging directory | `/data1/zli538/paperc_eint_20261129/stage-20261129-a` |

The interpreter resolves to
`/data1/zli538/paperb_p4_20261127/uvpython/cpython-3.12.10-linux-x86_64-gnu/bin/python3.12`
(byte-identical base interpreter shared with the P.4 venv; the E-INT site-packages are the copied
venv's own). The launch runtime must use this same venv path and freeze.

## Receipt

`binding-receipt.json` sha256 `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc`;
`env-freeze.txt` sha256 `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f`;
`SHA256SUMS` verifies both.

| Field | Value |
|---|---|
| `data_manifest_sha256` | `ab7186d2b6fba9037283a59de9f071c317a98e4f43806368663d6d9e398faf51` (the published ClimbMix pin) |
| `env_freeze_sha256` | `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` |
| `python_sha256` | `8a652c48c5e74e4d635e9d8d37bb075dab25c336c6b14223b7eb2e3be52171e9` |
| `initial_weights_sha256_by_seed` | `61005` `ba04806d41bfdb8b183d0de1a1b96596da04702214d082b1ffd327f527046cdb`; `61006` `429b4025f60e7c5148d186807609854565a21456767968b91038b7835c2754d3`; `61007` `e06914eec474f996f214c977234773f75b77072ff6dc2eb6ae8ba44652d316b8` |
| `validation_target_sha256` | `64dc14a04b64760a7a1ae07e2b774bd32a2390381405af094953ae36295fc379` |
| `torch` / `torch_cuda` | `2.6.0+cu124` / `12.4` |

## What happens next

Local fills `initial_weights_sha256_by_seed`, `validation_target_sha256` and
`runtime_receipt_sha256` (= the `binding-receipt.json` sha256 above) in the smoke and development
specs, then reviews the complete smoke spec. Before any authorized smoke attempt, Compute reruns the
same staging block in the launch runtime into a fresh directory and requires the recomputed receipt
to match this one; the smoke then takes one empty Ada card under the per-card lease and records the
card UUID and driver. The development census follows only under its own reviewed spec.

No separate review is asked for this mechanical receipt: Local's complete-smoke-spec review is the
consumer check, and the launch block's receipt equality check is the second gate. The staged files on
Ada are the sealed record; this branch carries the same bytes.
