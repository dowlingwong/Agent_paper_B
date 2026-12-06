# Addendum — T1 train/dev rerun receipt (`compute/20261206-07`)

**Task ID.** `compute/20261206-07` addendum (m1–m3, n1–n2) — sanitized record additions only; no rerun,
no seal open, no new label or evaluation value.

**Base.** Parent `e0d49ad8ca029195780b23db644922c6f65b9ca5` (the reviewed receipt), whose parent is published
`main` `83803af7b8ffd3bf6954673251f4e695ccb39e85`. This addendum adds one file under the receipt directory; it
changes no receipt byte, no signed cell and no hash in `summary.json` / `RECEIPT.json`.

**Source of the new metadata.** Read-only access-log metadata and an inert preflight log on TASL-2 on
7 Dec 2026. No campaign, audit or label payload was opened for this addendum.

## m1 — absolute reader-log paths

The two logs fingerprinted in `readers-before.json` / `readers-after.json` are:

- `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl`
- `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_1/ACCESS_LOG.jsonl`

These are the sealed readers' `ACCESS_LOG.jsonl` files, not the job code's `_access_log.jsonl`. The REPORT.md
phrase "absolute-path fingerprints" referred to these two paths; they are named explicitly here. The JSON
fingerprints and the receipt bytes need no change.

## m2 — appended reader-log entries (label-free metadata)

Counted from the two `ACCESS_LOG.jsonl` files, using only `purpose`, `lock`, `utc` and `pid`. The raw entries
remain private on TASL-2.

| Log | Appended | `assembly traindev` | `release integrity traindev` | Lock row | UTC window |
|---|---|---|---|---|---|
| main (`c3_t1_labels_20261128`) | 86 | 43 | 43 | `R1-T1-LABELS-UNSEAL` (86/86) | `2026-12-06T14:52:14Z`–`2026-12-06T14:52:46Z` |
| `addendum_1` (`mlgym_titanic`) | 18 | 9 | 9 | `R1-T1-LABELS-UNSEAL` (18/18) | `2026-12-06T14:52:28Z`–`2026-12-06T14:52:49Z` |

Main-log nodes: `mlab_cifar10` 12, `mlab_imdb` 12, `mlab_ogbn_arxiv` 12, `mlgym_breakout_minatar` 14,
`mlgym_cifar10` 12, `mlgym_fmnist` 12, `mlgym_houseprice` 12. Addendum-1 node: `mlgym_titanic` 18. The two
pids are `32172` (assembly) and `37369` (integrity). The purpose prefixes and the lock row are exactly the
train/dev-only ones the sealed-reader code permits at this authority; no `test`, `evaluation` or `server log`
purpose appears. The five excluded-node STOPs and the node-8 exposure are ledger items under the coordinator's
release ledger (review n3), not fields of this receipt.

## m3 — inert step-1 preflight evidence

| Field | Value |
|---|---|
| Checkout | `/home/dowling/r1_tracks/t1_tasl/release-checkout-20261206-neg-inf-a1` at `83803af7b8ffd3bf6954673251f4e695ccb39e85` |
| Inert output | `/home/dowling/r1_tracks/t1_tasl/preflight-20261206-neg-inf.log` |
| Output size / sha256 | 4,510 bytes / `76b75bc16a32868b6c1e06fa2a603f767a53d60d21974d7317e38e8e29354b8d` |
| Output mtime (UTC) | `2026-12-06T14:51:54.541540476Z` |
| Terminal verdict | `METADATA_PREFLIGHT=PASS` |

The a1 checkout was created for this attempt at 14:51Z, the inert log was written at 14:51:54Z, and the driver
directory and `status.txt` follow at 14:52Z. The same fresh a1 checkout was then used for `--run`; it had not
been used by any earlier attempt, and the production run's embedded preflight and clean-tree check passed. The
exact shell command that invoked the inert mode was not retained and the log carries no cwd marker, so this
record does not independently prove a second clone; the review's substantive risk is covered by the embedded
`--run` preflight, which is hashed as `preflight.log` (`4c0c53c9…`).

## n1 — success-condition count

The card lists three success conditions: `status.txt` exit 0, a non-empty `summary.json`, and an empty
`receipt.stderr`. REPORT.md's "all four card conditions" is a miscount; the fourth item ("verified release
receipt") is the receipt check implied by the empty `receipt.stderr`, not a separate card condition.

## n2 — assertions not checkable from the receipt alone

REPORT.md's post-run clean-tree and manifest-verification statements are host/dispatch assertions. The manifest
for this receipt is re-verified in a fresh clone of the pushed branch tip after this addendum is committed; the
result and the addendum's own hash are recorded in the dispatch report and in `MANIFEST.sha256`.

## Tests

No repository code changed. `shasum -a 256 -c MANIFEST.sha256` verifies every listed file in a fresh clone of
the pushed tip, including this addendum; no `r1/tests` suite applies to a docs-only record addition.
