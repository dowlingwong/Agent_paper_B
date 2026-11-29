# Independent review — Paper C E-INT Ada smoke (`compute/20261129-10`)

Fresh independent reviewer; did not write the record.

- **Task:** `compute/20261129-10`, under R1-PAPERC-EINT-CENSUS.
- **Base:** `origin/main` `29d28e77ff89752407b24fe7071442316915545b`.
- **Reviewed tip:** `compute-eint-smoke-20261129` `bf3a3695492fef21b7050fd554a3df68ea74da5a`
  (re-review of the original tip `30dc9cf6b6edf23d32e9df832d9168e6daf135b3`).
- **Review branch:** `compute-eint-smoke-review-20261129`, created in its own worktree from
  `origin/main` after `git fetch origin`. The record branch was not modified or pushed by this
  reviewer.
- **Method:** read-only. The committed bytes were the primary object. The live Ada receipts were
  inspected with `ssh ada_server` only to establish whether committed gaps were data gaps. No GPU
  job was started and no sealed, test or evaluation data was read.

## Verdict: ACCEPTED WITH MINORS

Two fresh baseline repeats at seed 61005 on one empty RTX 6000 Ada card are complete, finite,
repeatable on validation loss, bound to the authorized spec and target digests, within token counts
and the 18 GiB cap, with empty pre/post process queries, zero exit codes and runner PIDs in the
samples. The published authority and spec hashes, including the review hash, match `origin/main` at
`29d28e77`.

The original tip `30dc9cf6` was **NOT ACCEPTED** because both committed receipt directories omitted
`attempt/updates.jsonl`, which their `SHA256SUMS` lists (so `sha256sum -c SHA256SUMS` exited 1), and
because the committed record omitted the `attempts.jsonl` ledger and wrapper log it cites. At
`bf3a3695` the four ignored files are force-added, both committed receipt directories now pass
`sha256sum -c SHA256SUMS`, and the two original blocking items are cleared. The only remaining item
is a non-blocking timestamp-table minor described below.

## Authority and spec (published `origin/main` at `29d28e77`)

| Check | Expected | Observed | Outcome |
|---|---|---|---|
| Authorization note sha256 | `fc7819c8…e2056` | `fc7819c88bba0fba9a1aad689023348406502825b1716e14017d455a863e2056` | PASS |
| `approved` | `true` | `approved: true` | PASS |
| `paper_commit` | `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a` | same; commit exists | PASS |
| `spec_sha256` | `7b984fe2…f0ea2` | `7b984fe2c28dde2dbfab1a6df9b86f19c92bd1393fa993e7b4438d5af12f0ea2` | PASS |
| `review` hash | sha256 of a review record | `2fe76523…95b9b` = sha256 of `docs/r1/reviews/PAPERC_EINT_ADA_BOUND_SPEC_REVIEW_20261129.md` | PASS |
| Spec sha256 | `7b984fe2…f0ea2` | same | PASS |
| `attempts` | includes `["baseline", 61005]` | `[["baseline", 61005]]` | PASS |
| `updates` / `training_targets` / `validation_targets` | `1` / `8192` / `65536` | same | PASS |
| `allocator_cap_bytes` | `19327352832` | same | PASS |
| Spec source / loader pins | match the pinned code | `eint_census.py` `ea55dae9…` and `eint_batches.py` `621fe4c3…` match the bytes at `fc4a504d` and on `main` | PASS |

## Committed receipt directories (tip `bf3a3695`)

`docs/r1/reports/paperc_eint_smoke_20261129/smoke-20261129-a/repeat-{1,2}/`.

| Check | Repeat 1 | Repeat 2 | Outcome |
|---|---|---|---|
| `sha256sum -c SHA256SUMS` | 17 OK, exit 0 | 17 OK, exit 0 | PASS |
| `status` / finite `validation_loss` | `complete`, `159.71804189682007` | `complete`, `159.71804189682007` | PASS |
| Identical validation loss across repeats | — | same value | PASS |
| `target_sha256` | `94fbf4a6…43ad8` | same | PASS |
| `validation_target_sha256` | `64dc14a0…fc379` (spec-bound) | same | PASS |
| Trained / validation tokens | `8192` / `65536` | `8192` / `65536` | PASS |
| `peak_reserved_bytes` ≤ `19327352832` | `612368384` | `612368384` | PASS |
| `before.txt` / `after.txt` | empty / empty | empty / empty | PASS |
| `exit-code.txt` / `after-exit-code.txt` | `0` / `0` | `0` / `0` | PASS |
| Runner PID in process-memory samples | PID `2028761` in `runner-pid.txt`, `runner` samples 464–1,100 MiB | PID `2032969` in `runner-pid.txt`, `runner` samples present | PASS |
| Embedded `attempt/spec.json` sha256 | `7b984fe2…f0ea2` | same | PASS |
| `env-freeze.txt` sha256 | `796189c0…d25f`; byte-identical to published staging freeze | same | PASS |
| `result.json` sha256 | `e2f14c9b…89768` (matches RECORD and `SHA256SUMS`) | `6a6a49c8…4906e` (matches RECORD and `SHA256SUMS`) | PASS |
| Results differ only in timing fields | `training_seconds`, `wall_seconds` only | — | PASS |
| `attempt/updates.jsonl` | present, `{"loss_tokens": 8192, "trained_tokens": 8192}`, sha256 `3575c7c6…d8205` | same sha256 and content | PASS |

## Re-review at `bf3a3695` (fix verification)

- The commit parent is `30dc9cf6`; the diff between the two tips is exactly four additions and no
  modification or deletion: `attempts.jsonl`, `eint-smoke-20261129-a.out`, and
  `smoke-20261129-a/repeat-{1,2}/attempt/updates.jsonl`.
- The merge base with `origin/main` is still `29d28e77`; 39 files differ from base, all under
  `docs/r1/reports/paperc_eint_smoke_20261129/`, with no code changes. `git diff --check` is clean.
- Both committed receipt directories now run `sha256sum -c SHA256SUMS` to completion with exit 0 and
  17/17 `OK`, including `attempt/updates.jsonl`.
- Each added `updates.jsonl` hashes to `3575c7c65abb00db4b404ff5ea506c946810c5fa65558936ff7902e6c94d8205`,
  exactly the value already listed in the committed `SHA256SUMS`.
- The added `attempts.jsonl` has four records matching the live ledger previously read from the Ada
  work root: both repeats `started` at `06:03:49Z`/`06:04:17Z` and `finished` at
  `06:04:17Z`/`06:04:49Z` with `exit_code: 0` (sha256 `670a6035…3a8bf17`).
- The added `eint-smoke-20261129-a.out` matches the live wrapper output previously read
  (`EINT_SMOKE_START 06:03:48Z`, lease `gpu7` acquired, both repeats `rc=0`,
  `EINT_SMOKE_END rc=0 06:04:49Z`; sha256 `a2db9894…c56580a`).
- All other record bytes, including `RECORD.md` and the 34 originally committed receipt files, are
  unchanged from `30dc9cf6`; the checks above still hold.

## Record claims

- The two results agree with `RECORD.md`'s token counts, loss, target digests, peak reserved memory,
  result hashes and timing values. PASS.
- The published staging receipt (`8979a730…f6dc`) matches `RECORD.md`; on the host the fresh
  `stage-20261129-b` receipt and `env-freeze.txt` are `cmp`-identical to `stage-20261129-a`. PASS.
- The lease claim is consistent with the wrapper output and ledger: `06:03:48Z`–`06:04:49Z` = 61 s,
  two attempts with `rc=0`. PASS.
- `RECORD.md` says the receipt carries `attempt/{result.json,spec.json,updates.jsonl}` and that
  `attempts.jsonl` and the wrapper log accompany it. This is now true of the committed record at
  `bf3a3695`.

## Live Ada cross-check (read-only)

- Before the fix, every receipt file then committed was byte-identical to the live file under
  `/data1/zli538/paperc_eint_20261129/smoke-20261129-a/`; the only extra live file was
  `attempt/updates.jsonl`. Live `sha256sum -c SHA256SUMS` already passed in both repeat
  directories, so the original failure was an omission in the commit, not altered data.
- Live `/data1/zli538/paperc_eint_20261129/attempts.jsonl` and
  `logs/eint-smoke-20261129-a.out` are the sources now committed at the record root.

## Minor (non-blocking)

- The attempts table in `RECORD.md` lists start/finish `06:03:49`/`06:04:17` and
  `06:04:17`/`06:04:49`, which are the wrapper/ledger start and end, while the receipt
  `started-utc.txt` values are `06:03:51Z` and `06:04:19Z` (sensor setup runs between). The table is
  consistent with the ledger, the 20.7476 s / 21.6627 s wall times match the result files, and no
  PASS condition depends on it.

## Scope and constraints

The record tip diff against base is 39 files, all under
`docs/r1/reports/paperc_eint_smoke_20261129/`; there are no code changes. No GPU job was started;
the review did not read sealed, test or evaluation data and did not modify the record branch.

## Review history

- `30dc9cf6` — **NOT ACCEPTED**: committed `attempt/updates.jsonl` missing from both repeat dirs
  (`sha256sum -c SHA256SUMS` failed), and `attempts.jsonl` / wrapper log absent from the record.
- `bf3a3695` — force-adds exactly those bytes; blockers cleared. **ACCEPTED WITH MINORS**.
