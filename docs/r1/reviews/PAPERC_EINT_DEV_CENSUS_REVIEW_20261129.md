# Independent review — Paper C E-INT Ada development census (`compute/20261129-14`)

Fresh independent reviewer; did not write the record.

- **Task:** `compute/20261129-14` item 2, under R1-PAPERC-EINT-CENSUS.
- **Base:** `origin/main` `8757d8e11a74f8afdc06ce4f0b9bba84504a4377`.
- **Reviewed tip:** `compute-eint-dev-census-20261129` `e90b268af0c85349dfdbd914a82f0203a217bc24`
  (re-review of `076ff00fe8fa0a958838caef8c5b7c7892b97645`, which was a re-review of
  `b959da3563f9786606cbd9f336017c2c799fb9c5`).
- **Review branch:** `compute-eint-dev-census-review-20261129`, created in its own worktree from
  `origin/main` after `git fetch origin`. The record branch and `main` were not modified or pushed
  by this reviewer.
- **Method:** read-only. The committed bytes of clean `git archive`s of the reviewed tips (`e90b268a`
  and, for the earlier review, `076ff00f`/`b959da35`) were the primary object. The live Ada receipts
  under `/data1/zli538/paperc_eint_20261129/` were inspected with `ssh ada_server` only to establish
  whether committed bytes matched the run that produced them. No GPU job was started and no sealed,
  test or evaluation value was read.

## Verdict: ACCEPTED WITH MINORS

*(Revised at `e90b268a`; the original review of `076ff00f` was NOT ACCEPTED. Both original majors
are fixed at `e90b268a`; the original findings are retained below as review history. One remaining
description minor is named in the Re-review section.)*

The core census is independently correct: 12/12 `-c` attempts are complete, finite, matched, within
the 18 GiB allocator cap and token budget, all receipt checksums pass, and the descriptive
interaction recomputes to mean `+4.271666e-07` with sample SE `2.504748e-04` (n = 3), i.e. zero at
this resolution. At `e90b268a` the clean-tip root `SHA256SUMS` passes 318/318, each of the twelve
`-c` attempt lists passes 17/17, the `-a`/`-b` ledgers and logs are on the branch, and the two
original majors are corrected: the systems section is per-seed and the infrastructure-loss charge is
present with `-c`-only and all-attempt totals separated.

The one remaining minor is a description error about the eight `-a` failure directories (they are not
empty; `before.txt` preserves the occupied-card cause). It does not change any charge, cell outcome or
interaction value. The twelve `-c` cells do not need to be rerun.

## Authority, spec and bindings (published `origin/main`)

| Check | Expected | Observed | Outcome |
|---|---|---|---|
| Note sha256 | `c558dfd7…5ca34d` | `c558dfd7d5f6017683c2cc10bd09aa01043f953b1f0786483d781a576d5ca34d` | PASS |
| Spec sha256 | `7f334422…8f871` | `7f334422e1c2664caa602003116337c14059fd1b6d129ee03c2336b98f58f871` | PASS |
| Staging receipt sha256 | `8979a730…7f6dc` | `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` | PASS |
| Code checkout | `18cd4105…d35549` | commit exists, ancestor of `origin/main`; live `paper` HEAD is the same and `git status --porcelain` is empty | PASS |
| `eint_census.py` source sha256 | spec `model.source_sha256` | `f244f690fa1908d00ef236fb19a4fe55418639a8fc75bb0538e774d45b2dd980` at `18cd4105` and on `main` | PASS |
| `eint_batches.py` sha256 | spec `data.loader_sha256` | `621fe4c3d11acb30beae3c4827b3c1b96126bdb8dc03b73e9d100861fbaa82e1` at `18cd4105` and on `main` | PASS |
| Data manifest sha256 | `ab7186d2…8faf51` | `ab7186d2b6fba9037283a59de9f071c317a98e4f43806368663d6d9e398faf51` (live data manifest recomputed on Ada) | PASS |
| GPU UUID | `GPU-3719bd35-06de-4674-7c7a-e56136fed589` | same in all 12 `gpu.txt`, all 12 `result.json`, the `-c` ledger and the live `-c` log | PASS |
| Allocator cap | `19,327,352,832` B | same in spec and all 12 `result.json` | PASS |
| Environment freeze | `796189c0…d25f` | `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` in all 12 attempts and the staging receipt | PASS |
| Smoke record / review cited by the note | `e992c1e9…b22d` / `95905717…f0aa` | both hashes match the files on `origin/main` | PASS |
| Live staging recompute | byte equality | live `stage-20261129-a`, `-b`, `-c` receipts are `cmp`-identical to each other and to the published receipt; `stage-20261129-c/env-freeze.txt` is byte-identical to the published freeze | PASS |

`stage-c` was recomputed in a fresh directory and matches the published staging receipt byte for
byte. The attempt wrapper's `cmp "$EINT_STAGE/..." "$EINT_VERIFY_STAGE/..."` compares `stage-c` to
itself (both variables point at `stage-c`), so the in-run check is vacuous; the substantive equality
is nevertheless true on the live host and was confirmed here by `cmp` against `stage-a`.

## Checksums and receipt completeness at `076ff00f`

Run against a clean `git archive 076ff00f` (not the old worktree, which had the `.jsonl` files as
untracked files and therefore masked the old tip's omission):

```
shasum -a 256 -c SHA256SUMS          # record root: 207/207 OK, exit 0
for d in development-20261129-c/*/; do (cd "$d" && shasum -a 256 -c SHA256SUMS); done
                                     # 12/12 directories: 17/17 OK, exit 0
```

- Root `SHA256SUMS`: 207 entries, all `OK`.
- Each of the 12 attempt directories: 17 entries, all `OK` (14 receipt files + the three `attempt/` files `result.json`, `spec.json`, `updates.jsonl`).
- Every attempt directory has the 17 required files named in `RECORD.md` plus `after-errors.txt`
  (18 files including its own `SHA256SUMS`); no required file is missing.
- `updates.jsonl`: 128 rows in all 12 attempts, every row `loss_tokens: 8192`, strictly increasing
  `trained_tokens`, final value `1048576`, sum `1048576`.
- `attempts.jsonl`: 24 rows (12 `started` / 12 `finished`), all `exit_code: 0`.

### Fixed finding from the previous tip (`b959da35`)

At `b959da35`, the record tree had 207 tracked files and **zero** `.jsonl` files. `.gitignore:49`
(`*.jsonl`) had silently excluded `development-20261129-c/attempts.jsonl` and the 12
`attempt/updates.jsonl` files even though the root `SHA256SUMS` listed them. A local `shasum -c`
against the old worktree passed only because those 13 files were present as untracked files. At
`076ff00f` the commit parent is `b959da35`; the diff is exactly 13 additions (1 ledger + 12
`updates.jsonl`, 1,560 insertions) and no modification/deletion. The 13 committed files match the
live Ada `-c` files: all 12 `updates.jsonl` are `17b15b9d9c7e71fbc41793688242ce34bdb69d050a8d367b1e2a19bec427a33c`
and `attempts.jsonl` is `fa6f7d6a3c911c92babdb7b2963838d42384266150e34bb957b9e5f82e1e410c`. This
finding is **fixed** at the reviewed tip.

## Recomputation from the 12 raw `attempt/result.json` files

No number below is taken from `RECORD.md` prose; all are recomputed from the committed raw JSON and
`updates.jsonl`.

| Seed | Cell | Status | Exit | Updates | End tokens | `validation_loss` | Wall (s) | Train (s) | Tok/s | Peak alloc / reserved (B) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 61005 | baseline | complete | 0 | 128 | 1048576 | 20.387093707919 | 92.909 | 91.166 | 11501.9 | 587908096 / 648019968 |
| 61005 | A | complete | 0 | 128 | 1048576 | 20.386493667960 | 18.864 | 14.772 | 70984.3 | 587908096 / 648019968 |
| 61005 | B | complete | 0 | 128 | 1048576 | 20.396133124828 | 32.662 | 29.988 | 34966.1 | 3106407424 / 3296722944 |
| 61005 | A+B | complete | 0 | 128 | 1048576 | 20.395161122084 | 28.485 | 22.378 | 46858.4 | 3076965376 / 3296722944 |
| 61006 | baseline | complete | 0 | 128 | 1048576 | 19.740714013577 | 31.126 | 26.365 | 39771.5 | 587908096 / 648019968 |
| 61006 | A | complete | 0 | 128 | 1048576 | 19.740402802825 | 25.477 | 21.970 | 47728.7 | 587908096 / 648019968 |
| 61006 | B | complete | 0 | 128 | 1048576 | 19.745890349150 | 37.802 | 36.793 | 28499.0 | 3106407424 / 3296722944 |
| 61006 | A+B | complete | 0 | 128 | 1048576 | 19.745473474264 | 78.784 | 77.160 | 13589.6 | 3076965376 / 3296722944 |
| 61007 | baseline | complete | 0 | 128 | 1048576 | 20.666641801596 | 15.862 | 14.749 | 71093.6 | 587908096 / 648019968 |
| 61007 | A | complete | 0 | 128 | 1048576 | 20.665682315826 | 20.795 | 16.275 | 64427.5 | 587908096 / 648019968 |
| 61007 | B | complete | 0 | 128 | 1048576 | 20.655119299889 | 37.550 | 35.879 | 29224.9 | 3106407424 / 3296722944 |
| 61007 | A+B | complete | 0 | 128 | 1048576 | 20.654636159539 | 71.239 | 69.689 | 15046.5 | 3076965376 / 3296722944 |

Completion counts: **12/12 complete; 0 OOM; 0 other failures; 0 missing** within
`development-20261129-c`. All 12 exit codes are 0, all `before.txt` / `after.txt` and
`process-memory-errors.txt` are empty, and no `other` process appears in any `process-memory.txt`.

Matched identities per seed are exact across the four cells on all of
`phase`, `spec_sha256`, `target_sha256`, `validation_target_sha256`, `trained_tokens`,
`validation_tokens`, `allocator_cap_bytes`, `paper_commit`, `gpu_model`,
`data_manifest_sha256`, `torch_version`, `cuda_version`. `target_sha256` is constant within a seed
and differs across seeds (`bd35b5d4…76e20`, `732151fd…eb2990`, `1174f69c…bf923b`);
`validation_target_sha256` is `64dc14a0…5fc379` for all 12, matching the spec.

## Interaction recomputation

`Y = -held-out cross-entropy`; the interaction is `Y(A+B) - Y(A) - Y(B) + Y(baseline)` =
`L_A + L_B - L_A+B - L_baseline`.

| Seed | `baseline` | `A` | `B` | `A+B` | Interaction |
|---:|---:|---:|---:|---:|---:|
| 61005 | 20.387093707919 | 20.386493667960 | 20.396133124828 | 20.395161122084 | `+3.719627857208e-04` |
| 61006 | 19.740714013577 | 19.740402802825 | 19.745890349150 | 19.745473474264 | `+1.056641340256e-04` |
| 61007 | 20.666641801596 | 20.665682315826 | 20.655119299889 | 20.654636159539 | `-4.763454198837e-04` |

Mean `+4.271666208903e-07`; sample SD `4.338350117330e-04`; sample SE `2.504747608080e-04`;
n = 3. Two-sided 95% t(2) interval `[-1.077279e-03, +1.078133e-03]`. The record's mean, SE, n and
rounded interval are correct. The record is descriptive here and makes no effect/gate claim.

## Feasibility and headroom

`B` and `A+B` complete at all three seeds; `B` completes without `A` and `A+B` completes with `A` at
every seed. Largest peak reserved is `3296722944` B = 17.06% of `19327352832` B; headroom is
`16030629888` B. Peak allocated is `3106407424` B. The 18 GiB cap was not approached; `max_memory_reserved`
is checked by the runner against the cap. The feasibility/headroom claims are correct.

## Independent cross-checks on Ada (read-only)

- All 12 committed `-c` receipt trees are byte-identical to the live
  `/data1/zli538/paperc_eint_20261129/development-20261129-c`: all 12 per-attempt `SHA256SUMS`
  files, all 12 `result.json`, all 12 `updates.jsonl` and `attempts.jsonl` hash identically live and
  in the record.
- The `-a` run's four completed seed-61005 cells on gpu4 (`GPU-379470db-a02e-893a-57a0-71b119173890`)
  reproduce the `-c` seed-61005 losses and `target_sha256` **exactly**:
  baseline `20.38709370791912`, A `20.386493667960167`, B `20.39613312482834`,
  A+B `20.395161122083664`, all with target `bd35b5d4…76e20`. This is a strong independent
  repeatability check across two cards and confirms the 61005 numbers and data pipeline.
- The live `-a` ledger shows **12** attempts, not the four the record describes: the four seed-61005
  cells completed, then **eight** attempts at seeds 61006 and 61007 (`baseline`, `A`, `B`, `A+B` at
  each) each exited 1 with an empty directory and no receipt. The `-a` log shows the gpu4 lease
  acquired at `09:49:40Z` and `EINT_DEV_END rc=1` at `09:51:51Z` (131 s). The four completed cells
  alone total 98.511 s of wall (`17.206 + 15.237 + 31.653 + 34.415`).
- The live `-b` log shows the gpu6 lease acquired at `09:57:30Z`, then `EINT_STOP card not empty:
  3349036, 13750`; no training started. The `-b` directory is empty and there is no `-b` ledger.
- The `-c` gpu7 lease is `10:00:33Z`–`10:09:52Z`, 559 s, as recorded.

## Findings by severity

*The two majors below were found at `076ff00f` and are fixed at `e90b268a` (see the Re-review
section). They are retained here as the original review record; the current tip has no major finding.
The minors below were the original `076ff00f` findings: `e90b268a` addresses Minors 2–6 and the
attempt count in Minor 1; the remaining corrected-form description error is named in the Re-review.*

### Major 1 (fixed at `e90b268a`) — false systems claim contradicted by the record's own table

`RECORD.md:111` says:

> Packed `A` is faster than `baseline` at every seed, as expected for the batching edit.

This is false. At seed 61007, `baseline` throughput is `71093.6` tok/s (wall `15.862` s, train
`14.749` s) while `A` is `64427.5` tok/s (wall `20.795` s, train `16.275` s); `A` is about 9% slower
in throughput and 31% slower in wall. The claim is only true at 61005 and 61006. The 61005 baseline
is itself an outlier (`91.166` s training vs `14.749` s at 61007 for the same cell), so the
"as expected for the batching edit" narrative is not a controlled comparison. The record must state
the per-seed result and the baseline variance, or drop the claim.

### Major 2 (fixed at `e90b268a`) — required infrastructure-loss charge is missing, and the `-a`/`-b` receipts are not in the record

`RECORD.md:74-79` says the `-a` loss "could not start the seed-61006 cells" and:

> Neither loss contributes a cell outcome or a charge beyond the cells it actually ran.

The authority requires: *"Charge actual consumed wall time and lease-held GPU-seconds for every
attempt, including OOM, other invalid attempts and infrastructure losses."* The record's charge
tables (`summary.json`, `RECORD.md`) cover only the twelve `-c` attempts: total wall 491.6 s,
training 457.2 s, lease 559 s. They omit:

- the `-a` gpu4 lease `09:49:40Z`–`09:51:51Z` = **131 s** (0.0364 GPU-h), 23% of the recorded 559 s;
- the four completed `-a` seed-61005 cells (98.511 s of wall; valid results);
- the eight `-a` exit-1 attempts at seeds 61006 and 61007 (empty directories, no receipt);
- the `-b` gpu6 lease at `09:57:30Z` and its `EINT_STOP` on foreign pid `3349036` (13,750 MiB).

The full lease time for the deliverable is therefore about **691 s** (131 + ~1 + 559), not 559 s.
The `-a`/`-b` ledgers and logs are also not on the record branch; the record's
`RECORD.md:124` claim "All raw files are reproduced on this branch" is false for them. This makes
the loss accounting unverifiable from the record alone (the reviewer had to read the live Ada
ledgers).

`RECORD.md:122` also says:

> The card lease was taken on `gpu7.lock` only

This is false as a statement about the deliverable: `-a` took `gpu4.lock` and `-b` took `gpu6.lock`.
The sentence can be made true only by explicitly scoping it to the twelve `-c` attempts.

### Minor 1 — `-a` failure description is incomplete

`RECORD.md:75` says the `-a` run "could not start the seed-61006 cells". The live ledger shows 12
attempts: the four completed seed-61005 cells the record describes, plus **eight** exit-1 attempts
at seeds 61006 **and** 61007 (`baseline`, `A`, `B`, `A+B` at each), all with an empty directory and
no receipt. The record should say so and give the cause if known (the wrapper log records only
`rc=1`; the attempt directories are empty, so the cause is not preserved).

### Minor 2 — per-attempt lease-held GPU-seconds are not reported

The authority says "wall time and lease-held GPU-seconds for every attempt". The table gives wall
per attempt but only a single aggregate 559 s lease for the `-c` session. Per-attempt lease values
(or an explicit statement that the 559 s is the aggregate for the contiguous `-c` lease) are needed.

### Minor 3 — table start times are ledger times, not receipt times

All twelve receipt `started-utc.txt` values are 1–2 s later than the ledger/table start (for example,
A+B 61007 table `10:08:35Z`, receipt `10:08:36Z`). This is the same non-blocking timestamp-table
minor found in the smoke review; it does not affect any PASS condition.

### Minor 4 — batching order and accumulation are not explicitly recorded

The authority asks to record "real targets per update, batching order and accumulation". The
`updates.jsonl` files record only `loss_tokens` and `trained_tokens` per update (128 rows of 8192);
they do not record the per-update segment/row structure, `max_rows`, or the gradient-accumulation
microbatch count. The `target_sha256` commits to the ordered target stream and the spec/code bind the
batching rule, but the batching/accumulation itself is only described qualitatively in prose. Add a
per-update batching summary or state explicitly that the spec + code + target digest define it.

### Minor 5 — `summary.json` failure counts are scoped to `-c` only

`summary.json` reports `failed_attempts: 0` and `ooms: 0`, true for the twelve `-c` cells but not a
complete picture of the deliverable's attempts (`-a` had eight exit-1 attempts). Add an
infrastructure-loss section/fields or scope the summary labels explicitly.

### Minor 6 — root `SHA256SUMS` does not checksum the 12 per-attempt `SHA256SUMS` files

The root list covers the 17 raw files of each attempt but not the per-attempt `SHA256SUMS` files
themselves. This is not required by the note and all per-attempt lists verify, but a root checksum of
each list would close the chain.

## Required fixes from the original review (applied at `e90b268a`)

*Items 1–5 are present at `e90b268a`; item 6 is substantially addressed. The one remaining minor
is the `-a` failure-directory description named in the Re-review section.*

1. Correct `RECORD.md:111` (and the surrounding systems narrative): state that `A` is faster than
   `baseline` at 61005 and 61006 but slower at 61007 (`64427.5` vs `71093.6` tok/s; `20.795` vs
   `15.862` s wall), and note the 61005 baseline outlier instead of generalizing "at every seed".
2. Add the `-a`/`-b` infrastructure-loss charge: gpu4 lease `09:49:40Z`–`09:51:51Z` = 131 s; four
   completed seed-61005 cells (98.511 s wall, results identical to `-c`); eight exit-1 attempts at
   seeds 61006 and 61007 whose directories carry only the three pre-run files; gpu6 lease at
   `09:57:30Z` with the `EINT_STOP` on pid 3349036. Update the record's/summary's total wall and
   lease (about 691 s, not 559 s) or clearly separate `-c` from all-attempt totals.
3. Include the `-a`/`-b` ledgers and wrapper logs (or a sealed excerpt) in the record, or correct
   `RECORD.md:124` "All raw files are reproduced on this branch" to say the `-c` raw files are
   reproduced and the `-a`/`-b` losses are charged from the live Ada ledgers.
4. Correct `RECORD.md:122` "The card lease was taken on `gpu7.lock` only" to scope it to the twelve
   `-c` attempts; the `-a`/`-b` attempts took `gpu4.lock` and `gpu6.lock`.
5. Correct the `-a` description at `RECORD.md:75` to the eight attempted cells at seeds 61006 and
   61007, with the cause if known.
6. (Non-blocking) Per-attempt lease values; timestamp-table note; batching/accumulation summary;
   scope the `summary.json` failure counts.

## What is not in dispute

The 12 `-c` attempts, their completion/OOM/missing status, token accounting, matched identities,
target and validation digests, `validation_loss` values, wall/training times, throughput, peak
memory, interaction signs, mean and sample SE are all independently correct. The `B`/`A+B` cells are
comfortably feasible at every seed and the 17.1% headroom claim is correct. The record is
descriptive and does not make an effect or gate claim. No sealed/test/evaluation value was read. The
new tip's `.jsonl` completeness fix is verified.

## Scope and constraints

The reviewed tip differs from base only by the record directory (319 files at `e90b268a`); there are
no code changes. No GPU job was started; the live Ada inspection was read-only; the record branch
and `main` were not modified or pushed.

## Re-review at `e90b268a`

Reviewed tip `e90b268af0c85349dfdbd914a82f0203a217bc24`, parent `076ff00f`. The diff is 102 files:
99 additions and 3 modifications, no deletion. The additions are the `-a` evidence (four complete
attempt directories with full receipts, eight failure directories with three pre-run files each,
`development-20261129-a/attempts.jsonl`, and the two wrapper logs under `logs/`); the modifications
are `RECORD.md`, `summary.json` and the root `SHA256SUMS`. All checks below were run against a clean
`git archive e90b268a`, not against any worktree that could contain untracked files.

### Checks at `e90b268a` (all PASS)

- `shasum -a 256 -c SHA256SUMS` at the record root: **318/318 OK, exit 0**. The root lists all 318
  raw files, including the 16 per-attempt `SHA256SUMS` that exist (12 `-c` + 4 `-a` complete).
- All 12 `-c` attempt directories: **17/17 OK** each. All four `-a` complete directories: **17/17
  OK** each. The eight `-a` failure directories have no `SHA256SUMS` (they contain only
  `before.txt`, `env-freeze.txt`, `gpu.txt`; their three files are individually listed in the root).
- `-c` recomputation is unchanged from the original review: 12/12 complete, 0 OOM/failure/missing,
  128 × 8,192 tokens each, matched identities, interaction mean `+4.271666e-07`, sample SE
  `2.504748e-04`, n = 3, peak reserved `3296722944` B (17.1% of cap). The `-c` table's per-attempt
  `Lease (s)` values are the ledger intervals and sum to **559 s**.
- `-a` recomputation: 12 attempts (4 complete, 8 exit 1), gpu4 lease `09:49:40Z`–`09:51:51Z` =
  **131 s**. The four complete seed-61005 cells have wall **98.511 s** and training **91.512 s**,
  and their `validation_loss` values and `target_sha256` reproduce `-c` **exactly** (baseline
  `20.38709370791912`, A `20.386493667960167`, B `20.39613312482834`, A+B `20.395161122083664`).
- All-attempt totals recompute exactly: **691 s lease** (559 + 131 + ~1), **623.5538 s wall**
  (491.5538 + 131 + 1), **548.6968 s training** (457.1844 + 91.5124). The `-c`-only totals remain
  separate at 559 s / 491.5538 s / 457.1844 s. `0.1919 GPU-h` is 691/3600.
- The `-b` row correctly records the gpu6 refusal at `09:57:30Z` with `EINT_STOP card not empty:
  3349036, 13750`.

### Original findings re-checked

- **Major 1 fixed.** `RECORD.md:133-139` now states per seed that `A` is faster at 61005 and 61006,
  **slower** at 61007 (`64,427.5` vs `71,093.6` tok/s; `20.795` vs `15.862` s wall), identifies the
  61005 `baseline` as an outlier (`91.166` s vs `14.749` s training), and explicitly makes no
  controlled speed claim. The false "at every seed" claim is gone.
- **Major 2 fixed.** `RECORD.md:85-100` now charges the `-a` gpu4 131 s lease, the four complete
  seed-61005 cells (98.511 s result wall), the eight exit-1 attempts at seeds 61006/61007, and the
  `-b` gpu6 ~1 s lease, and gives the all-attempt totals (691 s / 623.554 s / 548.697 s) separately
  from the `-c`-only totals (559 s / 491.554 s / 457.184 s). `RECORD.md:149-153` scopes the
  `gpu7.lock`-only sentence to the twelve `-c` attempts and scopes the reproduced-files sentence to
  what is actually on the branch. The `-a` ledger, its 12 attempt directories and both wrapper logs
  are on the branch.
- **Minor items addressed.** Per-attempt `Lease (s)` column (sums to 559 s); receipt-vs-ledger
  timestamp note; `max_rows=4` / gradient-accumulation / spec-cells / target-digest note;
  `summary.json` has `infrastructure_losses`, `all_attempt_totals` and a `scope` string that labels
  the `-c` cell counts; the root `SHA256SUMS` now includes the 16 per-attempt lists.

### Remaining minor (non-blocking)

- **`-a` failure directories are not empty, and the cause is partly preserved.** `RECORD.md:92` says
  the eight attempts each "exited 1 with an empty attempt directory and no receipt" and "the cause is
  not preserved"; `RECORD.md:152-153` repeats "the eight empty `-a` failure directories contain only
  the three pre-run files, and their cause was not preserved"; `summary.json`
  `infrastructure_losses.a.cause` repeats the same. The committed bytes show each directory
  contains `before.txt`, `env-freeze.txt`, `gpu.txt`, and `before.txt` is **non-empty** for all eight
  (used-memory values `14316`, `12068`, `3944`, `2328`, `11166` MiB). The `eint_attempt_dev.sh`
  guard `test ! -s "$EINT_LOG/before.txt"` therefore stopped each attempt because the card was
  **occupied**, which is the immediate cause; only the foreign PID is not preserved. The record's own
  line 100 correctly says the directories carry the three files, so line 92/152-153 are internally
  inconsistent with it.
  - **Fix:** say the eight directories contain the three pre-run files; `before.txt` shows the card
    was occupied (the five used-memory values above), so the pre-run emptiness guard stopped the
    attempts; the occupying PID is not preserved. This changes no charge or result.
- **`-b` ~1 s is an estimate.** The `-b` log is second-resolution and has no end timestamp for the
  refusal; `~1 s` (and therefore `691 s`) is an estimate within about a second. Optional: label it
  as such.

### Revised verdict

**ACCEPTED WITH MINORS.** The authority-required charge, the per-seed systems statement, the raw
`-a`/`-b` evidence, the scoped lease/reproduced-files sentences, the per-attempt lease column and the
root checksum chain are all present and verify from the committed bytes. The only remaining item is
the `-a` failure-directory description minor above; it does not affect any charge, cell outcome or
interaction value.

## Review history

- `b959da35` — incomplete: 13 `.jsonl` files listed in `SHA256SUMS` were absent because of
  `.gitignore:49`. A local check against the stale worktree masked this.
- `076ff00f` — force-adds exactly those 13 files; clean-tip `shasum -c` is 207/207 at root and
  17/17 in all 12 attempt directories. **Checksum blocker cleared.**
- `076ff00f` — **NOT ACCEPTED** on the remaining Major 1/Major 2 record-content issues above; core
  census data and interaction are correct and no rerun is required.
- `e90b268a` — fixes Major 1 (per-seed systems statement) and Major 2 (infrastructure-loss charge,
  `-a`/`-b` ledgers and logs, scoped gpu7/raw-files sentences); clean-tip `shasum -c` is 318/318 and
  the 16 per-attempt lists verify. **ACCEPTED WITH MINORS** (remaining `-a` failure-directory
  description).
