# P.4 phase-1 label-free preflight on Ada — PASS, fixed published-PLAN guard

**Result: the P.4 phase-1 production path runs from the fixed code on Ada up to, not including, any
label read, and the fixed published-authority guard accepts the signed old `PLAN.md` under the
additions-only rule while still refusing a mutated classification sidecar. No SFT step, no label
read, no GPU training. The card was empty and leased for the whole preflight.**

- Task: `compute/20261129-03` (R1-P4-GUARD-FIX (3)).
- Base: `origin/main` `67292ac46a7d21a0bcd5a9434b344c5d27ea2531` (the guard-fix merge).
- Fixed code checkout: `67292ac46a7d21a0bcd5a9434b344c5d27ea2531`; spec at the signed bytes
  `d9ab62698828adc459c8084c17e2ffd4ae000df71957a155d9e0cb83bf6d5ca6`.
- Evidence clone for the data path: the signed pin `0b46595418bb21dc0e8e5b234b30f2a84ac5082c`,
  full clone with `origin/main` fetched.
- Deliverable branch: `compute-p4-labelfree-20261129` (this record's tip is the branch head).
- Host: Ada `ucrtasl`, user `zli538`, RTX 6000 Ada card 4
  `GPU-379470db-a02e-893a-57a0-71b119173890`, driver `545.23.08`, compute capability 8.9.

## What ran, in order

| Step | Result |
|---|---|
| Empty-card check + per-card lease | card 4 had no compute processes; exclusive `flock` on `/data1/zli538/r1_locks/gpu4.lock` |
| Identity | `ucrtasl`, uid 1008 (`zli538`), one RTX 6000 Ada by UUID, 49,140 MiB, driver `545.23.08` |
| Clone | full clone at `0b465954`, `origin/main` fetched to `67292ac4`, clean, not shallow |
| Ada venv | `/data1/zli538/paperb_p4_20261127/venv/bin/python`, Python 3.12.10, the pinned host-config venv |
| env3 freeze | `identical`; 121 lines; sorted freeze `e607c1d8…`, venv freeze `50238e5a…` |
| Configs | host config `bb0c7251…` and SFT config `093fffd7…` at the spec pins; no `TODO_VERIFY_ON_HOST` left |
| Harness | clean checkout of `897d83c8efa364ec2fdd37288241cc42e01d7274` |
| Table | `proposals.jsonl d0048567…`, `configs.json b585b727…`, `build.json 7f56619c…`, at the `sweep1_v3` pins |
| Release metadata | `label_block.traindev.jsonl 6a6327a3…` = `labels.partition_sha256`; `RECEIPT.json f06e37a9…` = `labels.receipt_sha256`; receipt source block `cdae9c3f…` = the frozen block; signed freeze `approved: true`. A post-run read of the same pinned receipt also records `inputs.proposals_sha256 b713c423…` and `integrity.pass true` (`captures/receipt_metadata.txt`). Only hashes and receipt metadata were read; the label block was never parsed. |
| Staging | 24 registry weight files checked by size and sha256; 6 pool tokenizers staged; `HF_HOME` under the job |
| Published authority | **PASS** on attempt 1 with `main = 67292ac4`: `docs/r1/PLAN.md` accepted additions-only; `docs/r1/authorizations/c3_sweep1_20261027.md`, the sweep index and the classification sidecar still byte-identical |
| Mutated-authority refusal | scratch copy with one byte changed in `results/r1/evidence/C3_sweep_classification_20261028.json` → **REFUSED** (`published origin/main differs from evidence authority`) |

The driver is `preflight.py` (sha256 `5b07b2e03b18dc91845e041d83bfcda32bbc54d5b9d6fdf0dfa2235dd1513b6c`).
It deliberately replaces `p4_lib.inputs` (which parses the label block and joins labels) with a
metadata-only release check, and never calls `data_build`, `sft-dev`, `test_path` or any SFT or
evaluation step. The record's `label_read`, `sft_step` and `gpu_training` fields are all `false`.

## Evidence hashes

| Object | sha256 |
|---|---|
| `preflight_record.json` | `7e1798210b3092f23d256c62136745985850ac8e76821aee51de711f7cf605ae` |
| `preflight.log` | `ec7feb6b7e9dadffffd85bdef853c17f86d92190a215631bdc32dc0cd28e5c45` |
| `captures/job_SHA256SUMS.txt` | `8984c19c73a15af063f18a2eaa4f47b1fb5e45028ce6648e6d23a3382536a731` |
| `captures/host.txt` | `105cd371aef720eb62c1d48b01bfbfd7e070184f6b0658ab47d6e26229e403be` |
| `captures/receipt_metadata.txt` | `fb6cfb0897a7a4fae854d1eb033ba1e329db525c7fe28647f577a503cbfbe403` |
| Fixed code / main | `67292ac46a7d21a0bcd5a9434b344c5d27ea2531` |
| Signed data pin / clone | `0b46595418bb21dc0e8e5b234b30f2a84ac5082c` |
| Spec | `d9ab62698828adc459c8084c17e2ffd4ae000df71957a155d9e0cb83bf6d5ca6` |
| Host config | `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` |
| env3 pinned freeze | `50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08` |
| Table proposals | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` |
| Label block | `6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a` |
| Receipt | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` |
| Source block | `cdae9c3f16d08d7db6309590384db9c390598947a58fea80f5c5c2e250cf9aca` |

`preflight_record.json` carries the full step list, config hashes, staging map, authority attempt,
refusal error, GPU identity, lease and card processes at start and end. The card had no other
compute process at start or end; the GPU-hours of this preflight are a lease-only engineering span,
not training, and do not count against the 40 GPU-h training figure.

## What this unblocks

Local now re-pins the phase-1 spec to the fixed code commit (`67292ac4` or the published commit that
carries it) and amends the note's `paper.commit`; compute signs the one-file spec with the project
key (`~/.config/r1-signing/`, R1-P4-SIGNING-KEY) and Local re-checks; the coordinator publishes the
spec and note once. The three sealed P.4 attempts from 28 Nov remain records and are not resumed.
No P.4 training or label read was started here.

## Review minors applied

The independent review accepted the record with minors. This commit force-adds the ignored
`captures/preflight.log`, removes a local `__pycache__` by-product from the seal, corrects the uid
to 1008, and adds the pinned receipt metadata capture above. The executed driver is unchanged. One
limitation is recorded for a future preflight: `nvidia_compute_apps()` returns an empty list on a
failed `nvidia-smi` query, so the empty-card gate is not fail-closed by itself; here the empty card
is independently corroborated by `gpu_identity`, `check_venv_gpu` and `captures/host.txt`. The
driver also does not assert the receipt's `inputs.proposals_sha256` or `integrity.pass`; the
post-run metadata capture records both values from the sealed receipt, but a future run should
assert them.

## Decided alone

To run the preflight with the fixed `dataset._verify_published` imported from the fixed checkout
before the clone's `_phase1` adds the old tree to `sys.path`; to keep the standard identity, clone,
venv, env3, configs, harness and staging functions; to replace only the label-parsing `inputs` with
a hash/metadata check; to take card 4 because it was empty; and to retry the authority check only on
a stale-main race, never on a mismatch.

## Rows (g) acknowledged

Placement is free within the rows; no request was edited for a slot; no wall-clock limit decided
anything; no sealed, test or label value was read; the label block was hashed but not parsed; no
other user's process was touched. The G.5 `mlab_cifar10` audit continues on TASL-2.
