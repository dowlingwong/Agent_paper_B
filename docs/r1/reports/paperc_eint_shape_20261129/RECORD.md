# E-INT short shape measurements on Ada — `compute/20261129-19`

**Task:** `compute/20261129-19` under R1-PAPERC-EINT-DESIGN-CHECK (2), the design brief
`paperC/docs/PAPERC_EINT_DESIGN_CHECK_20261129.md` (sha256
`41e6b39f6151ee4133c7155d3a5fa07b87d0f2e4e53529d8446b2b9018672925`).
**Base:** `origin/main` `8e47fd68d4cb99807f778fd4cb8c2994b5107514` at the queue fetch.
**Deliverable branch:** `compute-20261129-19-eint-shape`.

**Result: PASS as a short shape measurement, with the brief's equal-feasibility limitation.**
Sixteen fresh two-update sweep attempts completed on empty Ada card 2 under the 18 GiB
(`19,327,352,832`-byte) native-allocator setting, all two repeats of all four contexts in packed and
unpacked form. The differential-first rule selected B context **1536** and a common cap of
**2,348,810,240 bytes (2240 MiB)**; the four confirmations (`baseline`, `A`, `B`, `A+B`) all
completed under that cap. Unpacked B peaked at `2,317,352,960` bytes, **below** the cap, so the
differential boundary did not separate: this is a non-separating cap / equal-feasibility result, not
a STOP and not evidence of a packing-dependent feasibility boundary. No near-cap census and no
validation loss or evaluation was run; the validation target digest was recomputed for the staging
check. The follow-up census draft remains pending the author's approval.

## Authority and bindings

| Item | Value |
|---|---|
| Design brief | `paperC/docs/PAPERC_EINT_DESIGN_CHECK_20261129.md`, sha256 `41e6b39f6151ee4133c7155d3a5fa07b87d0f2e4e53529d8446b2b9018672925`; a copy is `BRIEF.md` beside this record and in every attempt |
| Code checkout | `18cd410597822759d8e029eb9eec6be353d35549`, clean (`git status --porcelain` empty); `eint_census.py` sha256 `f244f690fa1908d00ef236fb19a4fe55418639a8fc75bb0538e774d45b2dd980`, `eint_batches.py` sha256 `621fe4c3d11acb30beae3c4827b3c1b96126bdb8dc03b73e9d100861fbaa82e1` |
| Measured sources | every `result.json` records `source_sha256` `eint_census.py` `f244f690…` and `eint_batches.py` `621fe4c3…`, the same values as the code checkout |
| Staging receipt | `stage-20261129-d/binding-receipt.json`, sha256 `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc`; byte-identical to the published `stage-20261129-a` (`cmp` PASS). Recomputed with `eint_stage_18cd4105.sh` from `18cd4105`, the same interpreter and native allocator |
| Runtime | `/data1/zli538/paperc_eint_20261129/venv/bin/python`; Python sha256 `8a652c48c5e74e4d635e9d8d37bb075dab25c336c6b14223b7eb2e3be52171e9`; torch `2.6.0+cu124`, CUDA `12.4`; environment freeze sha256 `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` |
| Data | manifest `ab7186d2b6fba9037283a59de9f071c317a98e4f43806368663d6d9e398faf51` (ClimbMix revision `915333b4f8b8684f39aeaafea600fea6f43fb703`), root `/data1/zli538/paperc_eint_20261129/data/autoresearch_fixedtokens` |
| Seed / budget | seed `61005`; two real updates of 8,192 targets each per process; AdamW `3e-4`; four rows per microbatch; BF16 autocast with `cache_enabled=False`; math SDPA; six blocks; 2,048-entry position table |
| Initial weights | seed 61005 `ba04806d41bfdb8b183d0de1a1b96596da04702214d082b1ffd327f527046cdb` (recomputed by every attempt, mismatch refused) |
| Validation targets | `64dc14a04b64760a7a1ae07e2b774bd32a2390381405af094953ae36295fc379` (recomputed by every attempt, mismatch refused) |
| Target digest | update 1 `94fbf4a67e26d0aab71cd89629506d866315455ae45a2f01ab1e4bac2df43ad8`; update 2 `8e39a9dcda9211de43a64086ed348b09e45a49a5cccedc320fdf5b3716120461`; identical in all 20 receipts (16 sweep + 4 confirmations) and matching the smoke's update-1 digest |
| GPU | card 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, RTX 6000 Ada 48 GB, driver `545.23.08`; `nvidia-smi` reports 49,140 MiB (51,539,558,400 bytes) and torch reports 50,786,009,088 bytes; empty at every attempt start and after the sweep/confirmations |
| Lease | `gpu2.lock` sweep `2026-11-29T19:36:28Z`–`19:38:24Z` (116 s); confirmations `19:43:17Z`–`19:43:45Z` (28 s); total 144 s = **0.0400 GPU-h** |

The checkout is the brief's `18cd4105`, not the staging block's older `fc4a504d`. The two model
sources are identical in `eint_census.Model` and `train_update`; `18cd4105` carries later development
wording and the spec's `model.source_sha256` (`ea55dae9…`) still names `fc4a504d`. The staging
receipt, initial weights, validation targets and loader hash are unchanged and match the published
receipt, so the measurement binds to `18cd4105` as the brief names.

## Sweep (16 fresh processes, 18 GiB cap)

Peaks are whole-process reserved bytes including model initialization; `update 1` excludes the
initialized optimizer state and `update 2` includes it. "Rows" are the number of rows in each
microbatch; every layout reached four rows.

| Attempt | Context | Packed | Status | Peak reserved (B) | Update 1 / 2 peak (B) | Microbatches (u1; u2) | Rows per microbatch (u1; u2) | Wall (s) | Result sha256 |
|---|---:|---|---|---:|---|---|---|---:|---|
| `shape-c512-p0-r1` | 512 | no | complete | 648,019,968 | 612,368,384 / 648,019,968 | 7; 7 | `[4,4,4,4,4,4,1]`; `[4,4,4,4,4,4,2]` | 6.119 | `9621a0943d08…` |
| `shape-c512-p0-r2` | 512 | no | complete | 648,019,968 | 612,368,384 / 648,019,968 | 7; 7 | same | 4.069 | `fe345a6b407e…` |
| `shape-c512-p1-r1` | 512 | yes | complete | 639,631,360 | 612,368,384 / 639,631,360 | 6; 6 | `[4,4,4,4,4,2]`; `[4,4,4,4,4,1]` | 4.154 | `cc8383a1d282…` |
| `shape-c512-p1-r2` | 512 | yes | complete | 639,631,360 | 612,368,384 / 639,631,360 | 6; 6 | same | 4.066 | `2e3d9307ecd3…` |
| `shape-c1024-p0-r1` | 1024 | no | complete | 1,451,229,184 | 1,306,525,696 / 1,451,229,184 | 5; 5 | `[4,4,4,4,1]`; `[4,4,4,4,2]` | 4.215 | `4afef07e35c1…` |
| `shape-c1024-p0-r2` | 1024 | no | complete | 1,451,229,184 | 1,306,525,696 / 1,451,229,184 | 5; 5 | same | 4.046 | `62a5fdd7383f…` |
| `shape-c1024-p1-r1` | 1024 | yes | complete | 1,440,743,424 | 1,306,525,696 / 1,440,743,424 | 3; 3 | `[4,4,4]`; `[4,4,3]` | 4.012 | `2ba02faf2add…` |
| `shape-c1024-p1-r2` | 1024 | yes | complete | 1,440,743,424 | 1,306,525,696 / 1,440,743,424 | 3; 3 | same | 4.431 | `09a342758ec8…` |
| `shape-c1536-p0-r1` | 1536 | no | complete | 2,468,347,904 | 2,260,729,856 / 2,468,347,904 | 5; 5 | `[4,4,4,4,1]`; `[4,4,4,4,1]` | 4.359 | `d63e6f17cacc…` |
| `shape-c1536-p0-r2` | 1536 | no | complete | 2,468,347,904 | 2,260,729,856 / 2,468,347,904 | 5; 5 | same | 4.984 | `62f247b8bc5b…` |
| `shape-c1536-p1-r1` | 1536 | yes | complete | 2,260,729,856 | 2,260,729,856 / 2,260,729,856 | 2; 2 | `[4,3]`; `[4,3]` | 4.909 | `0b72e0d562e8…` |
| `shape-c1536-p1-r2` | 1536 | yes | complete | 2,260,729,856 | 2,260,729,856 / 2,260,729,856 | 2; 2 | same | 4.252 | `43e33277195d…` |
| `shape-c2048-p0-r1` | 2048 | no | complete | 3,296,722,944 | 3,284,140,032 / 3,296,722,944 | 5; 5 | `[4,4,4,4,1]`; `[4,4,4,4,1]` | 4.924 | `6c90e281b201…` |
| `shape-c2048-p0-r2` | 2048 | no | complete | 3,296,722,944 | 3,284,140,032 / 3,296,722,944 | 5; 5 | same | 4.493 | `3d7bd4082f1c…` |
| `shape-c2048-p1-r1` | 2048 | yes | complete | 3,296,722,944 | 3,284,140,032 / 3,296,722,944 | 2; 2 | `[4,1]`; `[4,1]` | 4.107 | `87c4e41f8a8b…` |
| `shape-c2048-p1-r2` | 2048 | yes | complete | 3,296,722,944 | 3,284,140,032 / 3,296,722,944 | 2; 2 | same | 4.911 | `da58341e8803…` |

Both repeats of every shape agree exactly on the reserved peak, the update peaks and the target
digests. Total sweep wall is `72.0498` s. The 2048 packed and unpacked peaks are identical
(`3,296,722,944` B = 3144 MiB), matching the prior development census's largest peak; packing reduces
the number of microbatches (5 → 2) without changing the largest allocation.

## Selection (differential-first)

The selector reads the 16 receipts and checks the pin, seed, cap, two-update budget, per-update
target count, max four rows, target digests, GPU and the one brief/staging receipt.

| Context | Unpacked B peaks (B) | Packed B peaks (B) | Differential cap (B) | Separates? |
|---:|---|---:|---:|---|
| 2048 | 3,296,722,944; 3,296,722,944 | 3,296,722,944; 3,296,722,944 | 3,422,552,064 (3264 MiB) | no |
| 1536 | 2,468,347,904; 2,468,347,904 | 2,260,729,856; 2,260,729,856 | **2,348,810,240 (2240 MiB)** | **yes** |
| 1024 | 1,451,229,184; 1,451,229,184 | 1,440,743,424; 1,440,743,424 | 1,543,503,872 (1472 MiB) | no |

The selected B context is **1536** and the common cap is the differential cap **2,348,810,240 B**
(lowest 64 MiB multiple at least 64 MiB above max(both baselines, both packed-B) and at least 64 MiB
below the smaller unpacked-B peak). The near-cap fallback would be
`ceil64(1.05 × 2,468,347,904) = 2,617,245,696 B (2496 MiB)`; its fit and 90 % conditions hold on the
sweep, but it was **not** used because a context separated. `SELECTION.json` sha256
`527b298acfc760ea1d5e639e42172ccf064615f132ad09231403b44275c94694`.

## Confirmations (four fresh processes at the selected cap)

| Attempt | Context | Packed | Status | Peak reserved (B) | Cap (B) | Headroom (B) | Result sha256 |
|---|---:|---|---|---:|---:|---:|---|
| `confirm-baseline` | 512 | no | complete | 648,019,968 | 2,348,810,240 | 1,700,790,272 | `2a45f1d7000e…` |
| `confirm-A` | 512 | yes | complete | 639,631,360 | 2,348,810,240 | 1,709,178,880 | `cacc221b7623…` |
| `confirm-B` | 1536 | no | **complete** | **2,317,352,960** | 2,348,810,240 | **31,457,280** | `a3afe999ca71…` |
| `confirm-A+B` | 1536 | yes | complete | 2,260,729,856 | 2,348,810,240 | 88,080,384 | `f841c63e6498…` |

`CONFIRMATION_COMPLETE.txt` records `four confirmations attempted; oom=0`; `oom-cases.txt` is empty.
Total confirmation wall is `16.7480` s. `CONFIRMATION.json` sha256
`168a759177a44388ec0f52de27510f90b1805d7956dd40903c790ba3f40eb990`.

### Equal-feasibility finding

The differential rule predicted that unpacked B would exceed the 2240 MiB cap (its unbounded sweep
peak is 2,468,347,904 B) while packed A+B would fit. The fresh confirmation instead completed B at
`2,317,352,960` B, below the cap by 30 MiB. The allocator cap therefore changed the allocator's
reservation behaviour rather than exposing a hard feasibility boundary. All four cells are feasible
at the selected cap; B and A+B are both feasible; the differential criterion did **not** hold.
This is the brief's "short confirmation reproduces equal feasibility" case: report the limitation
before any next stage. It is a non-separating cap, with no demonstrated packing-dependent
feasibility boundary. No near-cap run was made; the near-cap fallback was not selected.

## Receipts, checks and seals

- `sweep-20261129-a/` holds the 16 attempt directories, the launcher, `lease.json`, `gpu.txt`,
  `cases-complete.txt`, `oom-cases.txt` and the top-level `SHA256SUMS`. Every attempt carries
  `result.json`, a copy of the driver, `BRIEF.md`, `env-freeze.txt`, `stdout.txt`, `stderr.txt`,
  `runner-pid.txt`, `foreign-before.txt`, `after.txt`, `process-memory.txt`, `device-memory.txt`,
  `exit-code.txt`, `finished-utc.txt` and its own `SHA256SUMS`; `sha256sum -c` PASS on the whole tree.
- `confirm-20261129-a/` holds the four confirmation attempts plus `CONFIRMATION_COMPLETE.txt`,
  `cases-complete.txt`, `oom-cases.txt`, `lease.json`, `gpu.txt` and `SHA256SUMS`; `sha256sum -c`
  PASS.
- `stage-20261129-d/` is the fresh staging receipt and freeze, `sha256sum -c` PASS; `cmp` against
  the published `stage-20261129-a` receipt PASS. `eint_stage_18cd4105.sh` is the exact staging block
  used at `18cd4105`.
- Every attempt's `result.json` records `paper_commit`, the driver sha256
  `2f99d33075edff3e78bdf1dcb56741dd85df5c00cdd69b35227e86b0ead40ad1`, the brief and staging
  receipt hashes, the environment and interpreter hashes, the data manifest, the seeded initial
  weights, the validation target digest, the GPU UUID/driver, the lease, per-update peaks, row
  metadata, target digests and the launch/exit status. No target IDs were written.
- The sweep and confirmation launchers held only the canonical `gpu2.lock`. The sealed receipts
  evidence the card-2 lease, UUID, driver and empty-card checks; the D.3a ledger separately records
  its card 7, and the P.4 ledger its idle state. Card 2 had no compute process before or after each attempt. Total
  charged time is 116 s (sweep) + 28 s (confirmation) = 144 s = 0.0400 GPU-h; the measurement has no
  GPU-hour cap in its card, and Paper B work kept priority.

## Tests and review

- `PYTHONPATH=paperC/src python -m pytest -q paperC/tests/test_eint_shape.py paperC/tests/test_eint_shape_launcher.py`
  → **14 passed**. The launcher test runs the real launcher in confirm mode with a fake
  `nvidia-smi`/`flock`/`python` and proves that a B OOM (rc 3) still runs A+B and records
  `oom-cases.txt`; it also covers the attempt-directory pre-files.
- `bash -n paperC/scripts/eint_shape_run.sh` PASS; `python3 -m py_compile` on the driver and selector
  PASS; `git diff --check` clean.
- Ada CPU self-checks (no GPU): the driver passes the paper/brief/binding/freeze/data/validation/
  initial-weights/cap checks and fails only at the expected "exactly one GPU must be visible"; the
  launcher's ten pre-files are accepted and unknown/own outputs are refused.
- Independent tier-E code review: **ACCEPTED WITH MINORS** at
  `517e1ebf9f8c270577cd9193ad52b7d4bb4289a0` after three rounds (import path, output directory,
  differential-first cap, provenance, failure peaks, attempt allowlist, confirm-OOM loop). The review
  file and the record re-check are `docs/r1/reviews/PAPERC_EINT_SHAPE_REVIEW_20261129.md`; its
  non-blocking minors are recorded there. After the review, the five record-wording minors
  (validation wording, wall rounding, GPU sensor, external-card claim, measured-source row) were
  applied without changing any measurement, peak, digest, `SELECTION.json` or `CONFIRMATION.json`
  byte. The review names `RECORD.md` `ccbd1417…` (the pre-minor version); the compute report records
  the committed version's hash, and the component hashes the review checked are unchanged. The code's `common_cap_bytes` is the differential cap when a
  context separates and the near-cap only when none does; the confirmation loop attempts all four
  cells even when B or A+B OOMs.

## Decided alone

- Use empty card 2 (cards 1/2/4/5/6 were empty; card 0 carried another user's process, card 3 had a
  foreign process, card 7 held D.3a) and hold the canonical `gpu2.lock` for each phase.
- Reproduce the staging receipt from `18cd4105` with a one-line commit check adapted from the
  published block; the receipt, target digests and weights are byte-identical, so no binding changed.
- Interpret the brief's differential-first cap rule as the reviewer confirmed and run the four
  confirmations at the differential cap; when they reproduced equal feasibility, stop and report the
  limitation rather than running a fifth/near-cap attempt (the brief allows at most four
  confirmations). No near-cap census and no validation loss or evaluation read.
- Keep the 16 sweep receipts and 4 confirmation receipts raw and commit their bytes rather than
  transcribe values; seal every attempt and the two phases.

## What happens next

Give Local the measurement receipt and its sha256, the selected context and cap, and the observed
equal feasibility of the four confirmations. The follow-up 12-attempt near-cap census draft remains
pending the author's approval; this record does not run it and does not enter a four-cell/census
outcome table. D.3a (`a02`, chunk 2 running) and the G.5 `mlab_ogbn_arxiv` wave are separate Compute
work. No `main` push: publication belongs to the coordinator.
