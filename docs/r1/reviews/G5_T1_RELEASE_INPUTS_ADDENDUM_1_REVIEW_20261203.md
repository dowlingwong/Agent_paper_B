# Independent review — T1 release inputs, sealed G.5 addendum-1 `mlgym_titanic`

**Reviewed tip:** `a673313d4f58edc209ecc59a3981ac93722ac423`
(branch `compute-20261203-01-addendum1-seal-receipts-review`).
**Package:** `docs/r1/reports/g5_t1_release_inputs_addendum_1_20261203/`:
`RECORD.md`, `collect_seals.py`, `seals_addendum_1.json`.
**Review mode:** read-only over SSH to TASL-2; the only file written is this review.

## What was checked and how

Commands are summarised; no secret, no label value and no test/evaluation value is
reproduced here.

- **Node receipt.** Ran `sha256sum _node/SEAL_RECEIPT.json` and parsed the receipt
  fields directly.
- **Attempts.** Independently enumerated every `SEAL_RECEIPT.json` below the node
  (excluding `_node`), recomputed each receipt's SHA-256, read the metadata in
  `job_record.json` and `diagnostics.json`, and ran `sha256sum -c SHA256SUMS` in each
  attempt directory, recording the exit code. `SHA256SUMS` covers `out.tar`,
  `job_record.json` and `diagnostics.json`; the check necessarily reads the bytes of
  those files, but nothing was extracted or parsed from `out.tar`, and no campaign
  ledger, audit row or label value was read.
- **Wave checks.** Hashed and parsed `_node/wave_checks_wave1.json` and
  `_node/wave_checks_wave2.json`.
- **S13 leases.** Compared `lease.pid`, `cpu_leases[].pid`, lease paths and
  `affinity` in all seven job records with the RECORD table.
- **Reproduction.** Piped the committed `collect_seals.py` to
  `ssh -o ConnectTimeout=20 tasl2 'python3 -'`, captured its stdout, and compared it
  with the committed `seals_addendum_1.json` using `cmp`.
- **Totals and correction.** Summed the seven `gpu_seconds` values, recomputed the
  GPU-hour and percentage conversions, and re-derived the main-run correction from
  the sealed main tree `c3_t1_labels_20261128` (the seven non-STOP nodes plus node-8
  `autoresearch_fixedtokens`).
- **Scope claims.** Read `What follows the four addenda`, `What this does not
  establish` and `Decided alone` against the checklist row and the sealed tree; also
  checked the live TASL-7 process state at review time as a corroboration (not as a
  substitute for sealed evidence).

## Attempt ledger, independently recomputed

All seven are in the node receipt's own attempt order, which is also the RECORD
table's order. `stop` and `stop_class` were `null` in every job record;
`diag_stop` and `diag_stop_class` were `null` in every diagnostics file.

| Attempt | Recomputed `SEAL_RECEIPT.json` sha256 | `engine_rc` | `stop` | K | `sha256sum -c` rc | GPU-s |
|---|---|---|---|---|---|---|
| `campaigns-wave1/attempt-1` | `4b3bd583cf3aeb4c6ceed44c901a5a0be7754e81001f3e6395dddb33c3dc9e4a` | 0 | `null` | 10 | 0 | 4,184.0 |
| `audits-wave1/chunk-0/attempt-1` | `792025adafc877c65b31ae542f404e2ff5086f6f783fd695044fc84b602c10c4` | 0 | `null` | 10 | 0 | 22,555.9 |
| `audits-wave1/chunk-1/attempt-1` | `0ec910b93f14ed4033727f310e1c5d9b1cdc3e451d0815d7aec84c3298a45666` | 0 | `null` | 10 | 0 | 5,249.3 |
| `campaigns-wave2/attempt-1` | `c73e4bd2d6ebbaf2fa6fcfa85f9e97957d3fe140766af0baf40415e8b4d5d08b` | 0 | `null` | 10 | 0 | 8,940.8 |
| `audits-wave2/chunk-0/attempt-1` | `f6982c882219577017a59f859b803eff753e2d9aa8995a79b67203ab16c3c0c8` | 0 | `null` | 10 | 0 | 21,551.9 |
| `audits-wave2/chunk-1/attempt-1` | `749980f351991d2344a26bb44d44741cad9bac228ddbe2030ca2d1d4bea45256` | 0 | `null` | 10 | 0 | 21,692.3 |
| `audits-wave2/chunk-2/attempt-1` | `6e0c40c8a92a36020d9adec7891a1f83793fffcda018a1ddd64ed2f0685c68c5` | 0 | `null` | 10 | 0 | 12,755.5 |

`seal_receipt.files` hashes for `out.tar`, `job_record.json`, `diagnostics.json`,
`node.log` and `SHA256SUMS` also matched the actual files in all seven attempts, and
each seal receipt's recorded `job_record_sha256` matched the recomputed value.

## Recomputed totals

- Addendum 1: `4,184.0 + 22,555.9 + 5,249.3 + 8,940.8 + 21,551.9 + 21,692.3 + 12,755.5
  = 96,929.7 GPU-s`. `96,929.7 / 3600 = 26.924916… → 26.9249 GPU-h`.
  `26.9249 / 425 × 100 = 6.33527… → 6.335 %`. Matches RECORD.
- Cumulative: `229,966.6 + 96,929.7 = 326,896.3 GPU-s`.
  `326,896.3 / 3600 = 90.804527… → 90.8045 GPU-h`.
  `90.8045 / 425 × 100 = 21.36576… → 21.37 %`. Matches RECORD.
- Main-run correction: summing the sealed non-STOP main nodes 1–7 gives
  `213,265.9 GPU-s`; node-8 `autoresearch_fixedtokens` has
  `campaigns-wave1 = 3,462.7` and `audits-wave1/chunk-0 = 13,238.0`.
  `213,265.9 + 3,462.7 + 13,238.0 = 229,966.6 GPU-s`. The prior figure satisfies
  `233,429.3 - 3,462.7 = 229,966.6`.
- The double count is confirmed by round `20261202-09`, which computed
  `216,728.6 + 3,462.7 + 13,238.0 = 233,429.3`, where
  `216,728.6 = 213,265.9 + 3,462.7` already included node-8 `campaigns-wave1`.
  `3,462.7` is a unique `gpu_seconds` value in the sealed main tree. The RECORD's
  arithmetic and correction are correct.

## Node receipt and wave checks

- `_node/SEAL_RECEIPT.json` recomputed:
  `ba43c0084aba6ec2528f08f173f99cc66b233c21d14d3f15682cf699186c2080`, exactly the
  RECORD value. Fields match RECORD: `sealed_utc 2026-12-03T02:48:11Z`,
  `ended wave 2 checked`, `kind node`, `run_id c3_t1_labels_20261128_addendum_1`,
  `seal_mode procedural`, `addendum_note_sha256 c30dc657…`,
  `spec_sha256 2b68a4f4…`, seven attempts.
- The receipt's six `files` hashes (both plan tars, both plan indexes, both wave
  checks) match the actual files. The receipt's attempt list resolves to exactly the
  seven sealed attempt directories, in the RECORD's order.
- `wave_checks_wave1.json`: sha256
  `369c8be44bf19bcf9ba0c394fc41dc55c73dec9eb34410b54dcfba681d532830`,
  `stops: []`, `warnings: []`, wave 1, UTC `2026-12-02T08:15:29Z`.
- `wave_checks_wave2.json`: sha256
  `242d5f66580220f4e638bb9cc106208e138adad3314cb3afce6a06c1f010e468`,
  `stops: []`, `warnings: []`, wave 2, UTC `2026-12-03T02:41:20Z`.
  Both are also the hashes in the node receipt.

## S13 leases

All seven job records name a `gpu0.lock` lease and `cpus-0-3.lock`,
`cpus-4-7.lock`, `cpus-12-15.lock` leases, all with the same PID within an attempt.
`affinity` is `[12, 13, 14, 15]` in all seven. No attempt has a missing lease. The
PIDs match the RECORD table exactly: `255281`, `291389`, `1129436`, `1183550`,
`1262993`, `1443191`, `1624310` in table order. This satisfies the addendum note's
main worker-slot lease, two S13 CPU-set leases and the node census set.

## Reproduction of the committed collector output

The committed `collect_seals.py` was run unmodified against the live tree. Its stdout
was byte-identical to `seals_addendum_1.json` (`cmp`, 17,201 bytes), with no error
entries and `attempt_order` equal to the node-receipt/table order. The committed JSON
hashes to
`d166b1fb13014ee349b9dba94d9603c76e594fab2833645222c883bae3c713af`, the expected
value.

## Specific claims checked

- **K parenthetical.** The statement "K = 10 in every job record (the five audit
  diagnostics also carry K = 10; the two campaign diagnostics have no K field)" is
  exact: all seven `job_record.json` files have `K: 10`; the five audit
  `diagnostics.json` files have `K: 10`; the two campaign `diagnostics.json` files
  have no `K` key at all.
- **Node receipt fields and attempt count.** All match; there are exactly seven
  sealed attempts, not six or eight.
- **No TASL-7 audit chunk.** The sealed addendum tree contains no `remote*` or
  TASL-7 chunk artifact, and the node receipt's `copied`/`files` lists contain none.
  The claim is a true statement about this sealed tree.
- **No launches / no seals / no label evaluation.** `collect_seals.py` only reads
  and runs `sha256sum -c`; it writes nothing, starts no job, and takes no lease. The
  review read no label, test or evaluation value. The RECORD's `What this does not
  establish` correctly leaves the four addendum run receipts, closed server spans,
  settled remote claims and the final K = 10 lock to the run-final step; no addendum
  `_run` seal exists in the live tree.
- **Live observation, as a corroboration.** I did not reproduce the historical
  03:05Z instant. At review time (about 03:36Z) TASL-7 had exactly one
  `llama-server`, PID `3687147` with model `gemma4_31b`, and `/health` returned
  `{"status":"ok"}`; addendum-1 server PIDs `3511764` and `3589077` were gone. This
  is consistent with the RECORD's sentence.

## Findings

**M1 (minor, wording).** The Method says "No sealed payload (`out.tar`, campaign
ledger, audit rows) was opened." The `sha256sum -c` check necessarily reads the bytes
of `out.tar` (and the seal-receipt file hashes cover it), so "opened" is imprecise if
read literally. The intended and actual behaviour is "not extracted or parsed; hashed
in place only." Suggested fix: say that explicitly. No digest, count or verdict
depends on this sentence.

**M2 (minor, provenance).** The proposer-record paths in the Totals table are
relative (`records/c3_t1_labels_20261128_addendum_1/...`) with no stated root. They
are under `/home/dowling/r1_tracks/t1_tasl/`, not under the sealed root named in the
Method. Suggested fix: state the root or give absolute paths. I verified both hashes
at the actual location; they match the RECORD.

**M3 (minor, companion-JSON clarity).** The RECORD correctly says the two campaign
diagnostics have no `K` field. In `seals_addendum_1.json`, however, the collector
emits `"K_diag": null` for those same two attempts, because it uses `.get("K")`.
That conflates "field absent" with "field present and null" for a reader of the JSON.
Suggested fix: add a `K_diag_present` boolean or omit `K_diag` when absent. The
RECORD's parenthetical itself remains exact; this is a presentation issue in the
companion artifact.

**M4 (minor, provenance).** The meter-correction paragraph says the `233,429.3`
figure was "carried in round `20261203-04`". It was indeed carried there, but the
double count is already visible in round `20261202-09`
(`216,728.6 + 3,462.7 + 13,238.0`). Suggested fix: cite the originating round as
well, or say "carried in `20261203-04` (originating in `20261202-09`)". The arithmetic
correction is correct.

**M5 (minor, wording).** The cumulative row ends "`21.37 % of 425`" without the unit;
the preceding value is GPU-h and the threshold is 425 GPU-h. Suggested fix:
"21.37 % of the 425 GPU-h threshold." No numerical change.

No arithmetic error, missing attempt, digest mismatch, STOP, lease omission, label
read or scope overclaim was found. The findings above are presentational/provenance
nits; they do not change any evidence value or the PASS conclusion.

## What I did not verify

- I did not extract or parse `out.tar`, any campaign ledger, any audit row, or any
  label/test/evaluation value.
- I did not reproduce the exact historical 03:05Z live process state; I checked the
  current state as corroboration.
- I did not verify addenda 2–4 or the run-final addendum receipt/closed server spans;
  those are explicitly left to the run-final step and are outside this node package.
- I did not re-run the addendum's jobs or re-seal anything.

VERDICT: ACCEPTED WITH MINORS
