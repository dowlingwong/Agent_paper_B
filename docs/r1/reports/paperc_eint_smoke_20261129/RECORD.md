# E-INT Ada smoke — `compute/20261129-10`

**Task:** `compute/20261129-10`, under `docs/r1/authorizations/paperc_eint_census_20261127.md`
(R1-PAPERC-EINT-CENSUS), published `approved: true` on `main` `29d28e77`.

**Base:** `origin/main` `29d28e77ff89752407b24fe7071442316915545b`. **Deliverable branch:**
`compute-eint-smoke-20261129`.

**Result: PASS.** Two fresh baseline repeats at seed 61005 on one empty RTX 6000 Ada card (card 7,
`GPU-3719bd35-06de-4674-7c7a-e56136fed589`, driver 545.23.08) completed with finite results, identical
validation loss, the same training and validation target digests, exact token counts and a peak
reserved memory far below the 18 GiB allocator cap. The CPU-only staging receipt recomputed on the
launch runtime matched the reviewed receipt byte for byte. No training outcome, Paper B value or
evaluation value was read. Lease-held GPU time was 61 s (0.0169 GPU-h).

## Authority and bindings

| Item | Value |
|---|---|
| Note | `docs/r1/authorizations/paperc_eint_census_20261127.md`, sha256 `fc7819c88bba0fba9a1aad689023348406502825b1716e14017d455a863e2056` |
| Spec | `paperC/census/eint_ada_smoke_bound_20261129.json`, sha256 `7b984fe2c28dde2dbfab1a6df9b86f19c92bd1393fa993e7b4438d5af12f0ea2` |
| Code checkout | `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a` (clean; `git status --porcelain` empty) |
| Reviewed staging receipt | `stage-20261129-a/binding-receipt.json`, sha256 `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |
| Fresh verification receipt | `stage-20261129-b/binding-receipt.json`, same sha256; `cmp` against the reviewed receipt PASS |
| Runtime | `/data1/zli538/paperc_eint_20261129/venv/bin/python`; torch `2.6.0+cu124`, CUDA `12.4`; freeze `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` |
| Data | `ab7186d2b6fba9037283a59de9f071c317a98e4f43806368663d6d9e398faf51` (ClimbMix revision `915333b4f8b8684f39aeaafea600fea6f43fb703`) |

The launch command was the binding's attempt block, run after the binding's staging block in a fresh
CPU-only `stage-20261129-b`. The authorized spec and the receipt were kept outside the clean code
checkout; the checkout was not modified. The runner fetched `refs/heads/main` from `origin` and read
the note from the fetched `origin/main`.

## Attempts

Both repeats used cell `baseline`, seed `61005`, the GPU UUID above, an 18 GiB
(`19,327,352,832`-byte) allocator cap, one 8,192-target update and the common 65,536-target
development validation stream. A fresh log directory was used for each repeat. The canonical
per-card lease `/data1/zli538/r1_locks/gpu7.lock` was held from `06:03:48Z` to `06:04:49Z`; the card
had no compute process at the start (`before.txt` empty) or end (`after.txt` empty).

| Attempt | Start / finish (UTC) | Exit | Wall (s) | Training (s) | `validation_loss` | Result sha256 |
|---|---|---|---|---|---|---|
| `eint-smoke-20261129-a-repeat1` | 06:03:49 / 06:04:17 | 0 | 20.7476 | 3.0453 | 159.71804189682007 | `e2f14c9b28187418b5189d31f9aba003a141ac701d8eb82dd640885c78489768` |
| `eint-smoke-20261129-a-repeat2` | 06:04:17 / 06:04:49 | 0 | 21.6627 | 20.2879 | 159.71804189682007 | `6a6a49c8e47dc853e65a6c9b49358c98388ea1baa640d35cb47b126daee4906e` |

## Smoke PASS checks

| Check | Repeat 1 | Repeat 2 | Verdict |
|---|---|---|---|
| status complete, finite validation loss | complete, 159.71804189682007 | complete, 159.71804189682007 | PASS |
| identical reported validation loss | same | same | PASS |
| training target digest | `94fbf4a67e26d0aab71cd89629506d866315455ae45a2f01ab1e4bac2df43ad8` | same | PASS |
| bound validation target digest | `64dc14a04b64760a7a1ae07e2b774bd32a2390381405af094953ae36295fc379` | same | PASS |
| exact train / validation tokens | 8,192 / 65,536 | 8,192 / 65,536 | PASS |
| peak reserved bytes ≤ 18 GiB | 612,368,384 (584.0 MiB) | 612,368,384 (584.0 MiB) | PASS |
| runner PID observed in device-process samples | 2028761 (464–1,100 MiB sampled) | runner observed | PASS |
| `sha256sum -c SHA256SUMS` on the receipt directory | PASS | PASS | PASS |
| sensor exit code | 0 | 0 | PASS |

The observed `runner` samples are the child process the binding requires; the pre/post process
queries are empty. The two repeats differ only in timing (`training_seconds`, `wall_seconds`), which
the smoke pass rule does not compare.

## Receipts

`docs/r1/reports/paperc_eint_smoke_20261129/smoke-20261129-a/repeat-{1,2}/` carries the binding's
complete receipt: `gpu.txt`, `before.txt`, `after.txt`, `started-utc.txt`, `finished-utc.txt`,
`exit-code.txt`, `after-exit-code.txt`, `process-memory.txt`, `process-memory-errors.txt`,
`runner-pid.txt`, `env-freeze.txt`, `stdout.txt`, `stderr.txt`, `SHA256SUMS` and the
`attempt/{result.json,spec.json,updates.jsonl}`. `attempts.jsonl` and the wrapper log are beside them.
The files are the runtime outputs, not values transcribed by hand.

## Tests and checks

- The binding's staging block ran verbatim on the launch runtime in a fresh `stage-20261129-b`; the
  receipt equals the reviewed `stage-20261129-a` receipt (`cmp` PASS).
- The binding's attempt block ran verbatim for both repeats after a fresh `git fetch` and a clean-tree
  check at `fc4a504d`.
- The spec, receipt, environment, interpreter, validation targets and initial-weight digests were
  checked by the block before the card was used.
- `sha256sum -c SHA256SUMS` passed in both receipt directories.
- No repository test suite applies: this record is a runtime receipt with no code change.

## Decided alone

- Use empty card 7 (the task card named 7 or 4; card 4 had another user's process). Card 7 was free of
  compute processes; the E-INT lease was taken on the same per-card lock as the other Ada jobs.
- Keep the two receipt directories under the E-INT work root and reproduce them in this branch; no
  value was recomputed or edited.
- Stop after the smoke. The development census waits for its own reviewed binding, as the card says.

## What happens next

Local/Design review this smoke record. On a reviewed PASS, the development binding is published and
`compute/20261127-28` runs the four-cell census on the same recorded card UUID. D.3a may take card 7
after the revision-7 signature; the smoke lease is released.

**Rows kept:** no wall-clock limit decided anything; no request was edited; no sealed, test or
evaluation value was read; no other user's process was touched; no `main` push; nothing deleted.
