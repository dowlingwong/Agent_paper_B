# E-INT Ada development census — `compute/20261129-14`

**Task:** `compute/20261129-14` item 2, under the published development note
`docs/r1/authorizations/paperc_eint_census_dev_20261129.md` (R1-PAPERC-EINT-CENSUS).
**Base:** `origin/main` `8757d8e11a74f8afdc06ce4f0b9bba84504a4377` (the card's freeze base).
**Deliverable branch:** `compute-eint-dev-census-20261129`.

**Result: PASS as a development record — 12 of 12 planned attempts complete, no OOM and no failure.**
All four cells (`baseline`, `A`, `B`, `A+B`) completed at seeds 61005, 61006 and 61007 on one empty
RTX 6000 Ada card under the 18 GiB (`19,327,352,832`-byte) native-caching-allocator cap. The measured
quality interaction `Y(A+B) − Y(A) − Y(B) + Y(baseline)` with `Y` = negative held-out cross-entropy is
`+4.271666e-07` on average (sample SE `2.504748e-04`, n = 3): indistinguishable from zero at this development
resolution and **descriptive only**. The batching edit `A` does not make the longer-context cell `B`
infeasible: both `B` and `A+B` complete at every seed, and the largest peak reserved memory is
`3296722944` B (17.1% of the cap). No claim, gate value or Paper B evidence is touched.

## Authority and bindings

| Item | Value |
|---|---|
| Note | `docs/r1/authorizations/paperc_eint_census_dev_20261129.md`, sha256 `c558dfd7d5f6017683c2cc10bd09aa01043f953b1f0786483d781a576d5ca34d` |
| Spec | `paperC/census/eint_ada_development_rebound_20261129.json`, sha256 `7f334422e1c2664caa602003116337c14059fd1b6d129ee03c2336b98f58f871` |
| Code checkout | `18cd410597822759d8e029eb9eec6be353d35549` (clean; `git status --porcelain` empty) |
| Staging receipt | public `docs/r1/reports/paperc_eint_staging_20261129/binding-receipt.json`, sha256 `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |
| Runtime | `/data1/zli538/paperc_eint_20261129/venv/bin/python`; torch `2.6.0+cu124`, CUDA `12.4` |
| Data | manifest `ab7186d2b6fba9037283a59de9f071c317a98e4f43806368663d6d9e398faf51` (ClimbMix revision `915333b4f8b8684f39aeaafea600fea6f43fb703`) |
| GPU | card 7, `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, RTX 6000 Ada 48 GB, driver `545.23.08` |
| Cap and budget | 18 GiB allocator cap; 128 updates × 8,192 = 1,048,576 training targets; 65,536 held-out validation targets at context 512 |
| Lease | `gpu7.lock` held from `2026-11-29T10:00:33Z` to `2026-11-29T10:09:52Z`, 559 s (0.1553 GPU-h) |

The launch binding `PASS`ed before staging: `phase == "development"`, the spec and note name the
same `paper_commit`, and the spec's `model.source_sha256` equals the source used by the run. The CPU
staging receipt was recomputed in a fresh `stage-20261129-c` and matched the published staging receipt
byte for byte.

## Attempts

| Attempt | Seed | Cell | Start / finish (UTC) | Exit | Wall (s) | Train (s) | `validation_loss` | Tok/s | Peak alloc / reserved (B) | Result sha256 |
|---|---:|---|---|---:|---:|---:|---:|---:|---|---|
| `eint-dev-20261129-c-baseline-61005-r1` | 61005 | `baseline` | 2026-11-29T10:00:33Z / 2026-11-29T10:02:13Z | 0 | 92.909 | 91.166 | 20.387093707919 | 11501.9 | 587908096 / 648019968 | `9e3f964cfae75090ec1c27f642774b55ba1e4553e68656df168a152351342a98` |
| `eint-dev-20261129-c-A-61005-r1` | 61005 | `A` | 2026-11-29T10:02:13Z / 2026-11-29T10:02:37Z | 0 | 18.864 | 14.772 | 20.386493667960 | 70984.3 | 587908096 / 648019968 | `669d27a48b7b258f67a335567f1fc1bf58ad3d8b7db5bb398f02496d443c3f2a` |
| `eint-dev-20261129-c-B-61005-r1` | 61005 | `B` | 2026-11-29T10:02:37Z / 2026-11-29T10:03:15Z | 0 | 32.662 | 29.988 | 20.396133124828 | 34966.1 | 3106407424 / 3296722944 | `4d821d33c51d478a4e4e022666ee49f357ec16f02404000ce154303ddcee39ad` |
| `eint-dev-20261129-c-A+B-61005-r1` | 61005 | `A+B` | 2026-11-29T10:03:15Z / 2026-11-29T10:03:49Z | 0 | 28.485 | 22.378 | 20.395161122084 | 46858.4 | 3076965376 / 3296722944 | `9d7c17007048673e85704cce2b8ef3b1e0b1566b14643e24fac600520b72f0c0` |
| `eint-dev-20261129-c-baseline-61006-r1` | 61006 | `baseline` | 2026-11-29T10:03:49Z / 2026-11-29T10:04:25Z | 0 | 31.126 | 26.365 | 19.740714013577 | 39771.5 | 587908096 / 648019968 | `97af74b4621b1511994936267321820cc48de75c0f98bc930ff348912ba24e62` |
| `eint-dev-20261129-c-A-61006-r1` | 61006 | `A` | 2026-11-29T10:04:25Z / 2026-11-29T10:04:56Z | 0 | 25.477 | 21.970 | 19.740402802825 | 47728.7 | 587908096 / 648019968 | `3487769c2fb8bd09679cb4ac9bf4cc279e96a992333908359ae39caa0676cca5` |
| `eint-dev-20261129-c-B-61006-r1` | 61006 | `B` | 2026-11-29T10:04:56Z / 2026-11-29T10:05:39Z | 0 | 37.802 | 36.793 | 19.745890349150 | 28499.0 | 3106407424 / 3296722944 | `c4368e9ad280f8bdd6e526689638965bd1befbaada7766e6f5fce63724a96226` |
| `eint-dev-20261129-c-A+B-61006-r1` | 61006 | `A+B` | 2026-11-29T10:05:39Z / 2026-11-29T10:07:04Z | 0 | 78.784 | 77.160 | 19.745473474264 | 13589.6 | 3076965376 / 3296722944 | `7998f47f159d952155f492da31b9c170715648fb09011c482b783e03d0dcf997` |
| `eint-dev-20261129-c-baseline-61007-r1` | 61007 | `baseline` | 2026-11-29T10:07:04Z / 2026-11-29T10:07:25Z | 0 | 15.862 | 14.749 | 20.666641801596 | 71093.6 | 587908096 / 648019968 | `fd4ac49ac7411380cfa92c75f1771628e6ec4e38f41ade08ee234aae5b3e84c8` |
| `eint-dev-20261129-c-A-61007-r1` | 61007 | `A` | 2026-11-29T10:07:25Z / 2026-11-29T10:07:52Z | 0 | 20.795 | 16.275 | 20.665682315826 | 64427.5 | 587908096 / 648019968 | `a4450f17bd0186ec78615c2bb53e085eb9a7551ab637aa1b69e0326efbb6f393` |
| `eint-dev-20261129-c-B-61007-r1` | 61007 | `B` | 2026-11-29T10:07:52Z / 2026-11-29T10:08:35Z | 0 | 37.550 | 35.879 | 20.655119299889 | 29224.9 | 3106407424 / 3296722944 | `cd2232a90cbdec31f71e9cd1385d0b77fb67922cbc35aececd7ad6a65641d89f` |
| `eint-dev-20261129-c-A+B-61007-r1` | 61007 | `A+B` | 2026-11-29T10:08:35Z / 2026-11-29T10:09:52Z | 0 | 71.239 | 69.689 | 20.654636159539 | 15046.5 | 3076965376 / 3296722944 | `07b82fbd55594710a90b3ab22229a44497fefb81412fef40eedd1351951e4a66` |

Each attempt has 128 `updates.jsonl` rows of `loss_tokens: 8192`, ending at `trained_tokens: 1048576`;
the actual target digests and validation-target digest are the same for the four cells of a seed and
differ across seeds as bound by the per-seed training stream. Every attempt directory carries
`exit-code.txt`, `after-exit-code.txt`, `gpu.txt`, `before.txt`, `after.txt`, `process-memory.txt`,
`process-memory-errors.txt`, `runner-pid.txt`, `env-freeze.txt`, `started-utc.txt`, `finished-utc.txt`,
`stdout.txt`, `stderr.txt`, `SHA256SUMS` and `attempt/{result.json,spec.json,updates.jsonl}`.

## Feasibility (all planned cells and seeds)

| Seed | `baseline` | `A` | `B` | `A+B` | B completes without A | A+B completes with A |
|---:|---|---|---|---|---|---|
| 61005 | complete | complete | complete | complete | PASS | PASS |
| 61006 | complete | complete | complete | complete | PASS | PASS |
| 61007 | complete | complete | complete | complete | PASS | PASS |

Completion: **12/12 complete**, 0 out-of-memory, 0 other failures, 0 missing attempts. Peak reserved
memory across all cells is `3296722944` B (17.1% of the cap; `16030629888` B headroom); peak
allocated is `3106407424` B. `B` (context 2,048, one padded segment per row) and `A+B` (context 2,048,
packed segments) both finish well inside the cap at every seed, so the batching edit `A` does not change
the longer-context cell's legal feasibility here.

Infrastructure losses are kept separate and do not enter the tables above. An earlier directory
`development-20261129-a` completed four seed-61005 cells and then could not start the seed-61006
cells (exit 1 with no receipt directory; no training started) and was abandoned; `-b` was refused
before starting because card 6 held another process (`pid 3349036`, 13,750 MiB); `-c` is the fresh
complete 12/12 directory recorded here. Neither loss contributes a cell outcome or a charge beyond
the cells it actually ran.

## Quality readout (descriptive)

`Y = -held-out cross-entropy`; interaction `Y(A+B) - Y(A) - Y(B) + Y(baseline)`. All four cells of a
seed are matched on `phase`, `spec_sha256`, `target_sha256`, `validation_target_sha256`,
`trained_tokens`, `validation_tokens`, `allocator_cap_bytes`, `paper_commit`, `gpu_model`,
`data_manifest_sha256`, `torch_version` and `cuda_version`.

| Seed | `baseline` | `A` | `B` | `A+B` | Interaction (negative-CE units) |
|---:|---:|---:|---:|---:|---:|
| 61005 | 20.387093707919 | 20.386493667960 | 20.396133124828 | 20.395161122084 | +3.719628e-04 |
| 61006 | 19.740714013577 | 19.740402802825 | 19.745890349150 | 19.745473474264 | +1.056641e-04 |
| 61007 | 20.666641801596 | 20.665682315826 | 20.655119299889 | 20.654636159539 | -4.763454e-04 |

Mean interaction `+4.271666e-07` with sample standard error `2.504748e-04` over n = 3 covered seeds
(two-sided 95% t interval roughly `[-1.077e-03, +1.078e-03]`). The interaction is
not distinguishable from zero at this resolution; this is a development readout, not an effect
estimate, gate value or verdict. No seed was dropped: all three appear in the feasibility table.

**Readout checks the note asks for before any sequential run.** Baseline repeatability rests on the
signed smoke, whose two fresh baseline repeats at seed 61005 agreed exactly on validation loss and
target digests (record `e992c1e9…`, review ACCEPTED WITH MINORS `95905717…`). The census itself ran one
baseline per seed, so it adds no repeatability test. Measurable headroom exists: the largest peak
reserved value is 17.1% of the cap. The first edit `A` changes neither `B`'s
completion nor, measurably, its quality; it changes throughput (systems only).

## Systems observations (not outcomes)

Total wall time in the twelve attempts is 491.6 s and total training time
457.2 s. Training throughput ranges from
11502 to 71094 tokens/s.
Packed `A` is faster than `baseline` at every seed, as expected for the batching edit. `A+B` versus
`B` is mixed (faster at 61005, slower at 61006 and 61007), so the wall-clock comparison is reported as
systems headroom only and is not used as a result. No wall-clock limit decided any check.

## Receipts and checks

- `sha256sum -c SHA256SUMS` passed in all 12 attempt directories (12/12).
- The spec, published note, clean code checkout, data manifest, environment freeze and staging receipt
  were checked before the card was used; the checkout was not modified.
- No repository test suite applies to this record: it is a runtime receipt with no code change.
- No sealed, test or evaluation value was read. No Paper B value, row or gate was touched.
- The card lease was taken on `gpu7.lock` only; the card had no foreign compute process at start and
  end. No other user's process or file was touched.
- No `main` push, no force push, no deletion. All raw files are reproduced on this branch.

## Decided alone

- Use the first empty card at the time of the run (card 7) rather than wait; card 6 was occupied by
  another process and card 4 had become unavailable after the `-a` infrastructure loss.
- Run all twelve planned cells in one fresh directory `development-20261129-c` after the earlier
  infrastructure loss, rather than splice partial results from `-a`; the note requires a fresh
  directory for a repeated attempt.
- Keep the interaction readout descriptive and unestimated beyond the sample SE; no sequential run is
  proposed here.

## What happens next

Local/Design review this record (tier E) and decide whether the descriptive readout supports a
follow-up; the coordinator publishes the reviewed record on `main`. The card's other items remain:
`kev-4b` relaunch is running as a new attempt, and the `qwen3.5-4b-base` output transfer and seal are
in progress; both are reported in the round report. The `gpu7` lease is released.

