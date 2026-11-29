# Independent review — Paper C E-INT Ada smoke (`compute/20261129-10`)

Fresh independent reviewer; did not write the record.

- **Task:** `compute/20261129-10`, under R1-PAPERC-EINT-CENSUS.
- **Base:** `origin/main` `29d28e77ff89752407b24fe7071442316915545b`.
- **Reviewed tip:** `compute-eint-smoke-20261129` `30dc9cf6b6edf23d32e9df832d9168e6daf135b3`.
- **Review branch:** `compute-eint-smoke-review-20261129`, created in its own worktree from
  `origin/main` after `git fetch origin`. The record branch was not modified or pushed.
- **Method:** read-only. The committed bytes were the primary object. The live Ada receipts were
  inspected with `ssh ada_server` only to establish whether the committed defect was a data defect.
  No GPU job was started and no sealed, test or evaluation data was read.

## Verdict: NOT ACCEPTED

The substantive runtime result is plausible and the live receipts verify, but the committed record
is incomplete: both committed repeat directories omit the `attempt/updates.jsonl` file that their
own `SHA256SUMS` lists, so `sha256sum -c SHA256SUMS` exits 1 in both. The committed record also omits
the `attempts.jsonl` attempt ledger and the wrapper log that `RECORD.md` says accompany the receipts.
The live Ada copies contain those missing files and hash-verify, so the fix is to commit the missing
bytes; no GPU work needs repeating.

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

## Committed receipt directories

`docs/r1/reports/paperc_eint_smoke_20261129/smoke-20261129-a/repeat-{1,2}/` at tip `30dc9cf6`.

| Check | Repeat 1 | Repeat 2 | Outcome |
|---|---|---|---|
| `sha256sum -c SHA256SUMS` | 16 OK, 1 FAILED, exit 1 | 16 OK, 1 FAILED, exit 1 | **FAIL** |
| Missing file listed by `SHA256SUMS` | `./attempt/updates.jsonl` | `./attempt/updates.jsonl` | **FAIL** |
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

The missing `attempt/updates.jsonl` is the per-update ledger the binding says to keep with the
receipt; each `SHA256SUMS` carries its expected hash `3575c7c6…d8205`, but the file is absent from
the commit. `.gitignore:49` (`*.jsonl`) explains the omission; the file was never force-added.

## Record claims

- The two results agree with `RECORD.md`'s token counts, loss, target digests, peak reserved memory,
  result hashes and timing values. PASS.
- The published staging receipt (`8979a730…f6dc`) matches `RECORD.md`; on the host the fresh
  `stage-20261129-b` receipt and `env-freeze.txt` are `cmp`-identical to `stage-20261129-a`. PASS.
- The lease claim is consistent with the wrapper log and ledger: `06:03:48Z`–`06:04:49Z` = 61 s,
  two attempts with `rc=0`. PASS.
- RECORD says the receipt carries `attempt/{result.json,spec.json,updates.jsonl}` and that
  `attempts.jsonl` and the wrapper log are beside the receipts. **False as committed:** none of
  `attempt/updates.jsonl`, `attempts.jsonl` or the wrapper log is in the record branch.
- Minor: the attempts table's start/finish values (`06:03:49`/`06:04:17` and `06:04:17`/`06:04:49`)
  are the wrapper/ledger start and end; the receipt `started-utc.txt` values are `06:03:51Z` and
  `06:04:19Z` (sensor setup happens between). The table matches the ledger; not blocking.

## Live Ada cross-check (read-only)

- Every receipt file that exists in the commit is byte-identical to the live file under
  `/data1/zli538/paperc_eint_20261129/smoke-20261129-a/`; the only extra live file is
  `attempt/updates.jsonl`.
- Live `sha256sum -c SHA256SUMS` exits 0 in both repeat directories, including
  `attempt/updates.jsonl` (sha256 `3575c7c6…d8205`), confirming the committed checksum lines are
  correct and only the bytes are missing.
- Live `/data1/zli538/paperc_eint_20261129/attempts.jsonl` has four records for the two repeats
  (`started`, then `finished` with `exit_code: 0`); live
  `logs/eint-smoke-20261129-a.log` shows the lease and `rc=0` for both.
- The live staging `stage-20261129-a` and `stage-20261129-b` binding receipts are identical.

## Scope

The tip diff against base is 35 files, all under
`docs/r1/reports/paperc_eint_smoke_20261129/`; there are no code changes, and `git diff --check`
is clean.

## Blocking items

1. **Missing committed `attempt/updates.jsonl` in both repeat directories.** Both `SHA256SUMS`
   list it, so `sha256sum -c SHA256SUMS` fails in each (16 OK / 1 FAILED, exit 1). This violates the
   binding's requirement to keep per-update counts with the receipts and the record's own claim of a
   complete receipt.
2. **The committed record omits `attempts.jsonl` and the wrapper log** that `RECORD.md` says
   accompany the receipts. The only copies are on the Ada work root, outside the record, so the
   committed record is not self-contained or auditable on its own.

Remediation: force-add the two `attempt/updates.jsonl` files (live sha256 `3575c7c6…d8205`, already
listed in `SHA256SUMS`) and the `attempts.jsonl` ledger plus wrapper log (or add a `.gitignore`
negation), re-commit, and re-run `sha256sum -c SHA256SUMS`. No GPU work needs to be repeated; the
live bytes hash-verify.

## Minors

- Receipt `started-utc.txt` is 2 s later than the wrapper/lease start used in the RECORD table
  (sensor setup); the ledger supports the table, and this does not affect any PASS condition.
- `RECORD.md` reports repeat 2's runner observation as "runner observed" rather than the numeric PID;
  `runner-pid.txt` (PID `2032969`) and the `runner` samples supply the value.
