# Compute 20261206-30 — scoring REPORT.md corrected: sign, run/keep diagnostic, by-task, overlap (text only)

**for: coordinator** — answers the 18:10 note on `compute-20261206-03-04-scoring`
(`review-20261206-qwen4-scoring` @ `e86edffa`, NOT ACCEPTED at `2fe01d53`) and card
`compute/20261206-08`.

**Task ID.** `compute/20261206-08` — fix the Exp 1/Exp 2 scoring `REPORT.md` (text-only; no rerun).
**Base SHA.** `origin/main` `6631a0b3808ebc65b7f5fceadb99e031232fe122`; queue
`origin/coord/coordinator` `226b516080210c3b2c2e7a158640fe4ffe2fa493`; report parent
`origin/coord/compute` `aee3e0b84361eaba6b991e67bcdeef5379dec30b`. The correction continues on
`compute-20261206-03-04-scoring` from the pushed tip `b2842f64` (no force push).

**Result (five lines).**

- **PASS, text only.** `REPORT.md` and its one `MANIFEST.sha256` line changed; no number,
  prediction, fit, roster, target, scorer or aggregate JSON changed. Manifest verifies **8/8**.
- **B1 fixed.** The record now says the task train-mean baseline has the lowest RPS on the 124-row
  intersection: train mean 0.02310, Qwen4 0.02795 and Kev-4B 0.02847 tied, Kev-0.8B 0.04101 worst;
  per-arm mean-RPS rows and the direction (`A − B > 0` means A worse) are in both Exp 1 tables.
  `qwen4 − train_mean = +0.004854` [0.003185, 0.006424]; both Kev arms are worse than train mean.
- **M1 fixed.** The run/keep decision diagnostic is tabled for the 124-row intersection and the
  181-row roster. On 124 rows, Qwen4 vs train mean flips 9/124 run and 20/114 keep decisions;
  Kev-4B vs train mean 14/124 and 18/110. The text states the counts are descriptive and do not
  show whether a flip helps; the per-row list stays private (`01fa832a…`).
- **m1–m4 fixed.** Coverage range corrected to **7/16 (breast_w) to 31/38 (tabular_mlp)**; the
  21/21 start overlap is interpreted (whole dev roster; Kev selection data `val`/`val_seen` only,
  never training rows; Kev key filter removed no row beyond PRE-DUP; private IDs withhold nothing);
  by-task tables added with **3 starts per task** and the fragile-interval caveat; the 181-row
  check is labelled post-hoc/unregistered.
- **n1–n5 fixed.** `0.012827` and `−0.000776`; "two frozen scorers + one uncommitted-path helper"
  with the bytes that ran `3f32d2d4…`; sanitizer writes `public/` (not in place); `_meta` hashes
  are hard-coded constants matching `main`; `−24.8 s` is labelled an order/setup artefact, not a
  saving.

## Deliverable

Branch `compute-20261206-03-04-scoring` @ **`6d5c46e41a788c47c3f502b7470f18fbc6ad8f68`**
(parent `b2842f64f61f6e7f332ca6260e2e4b6401b6a95b`; pushed, no force).

| Artefact | SHA-256 |
|---|---|
| `REPORT.md` (new) | `696ed98b6ef299bdcc12c2cde92af789d960ab233831b2443059755dffd67d89` |
| `MANIFEST.sha256` (new) | `fe72733ac6ecef9b66613f7456bf2eada47fd311c2b1211e17ad562870f67c0f` |
| `exp1-score.json` | `9f038de1eb104ba87fd5f0f31ec022cefb65b35ec83152dc8e35a07588d0c2d0` (unchanged) |
| `exp2-score.json` | `6357cab437392dc26dec63f696c07cd261892b7d3e33f1b0622933f8f7667caf` (unchanged) |
| `exp1-kev-full-roster.json` | `f4d3ff6ae058b41812741d8756e77d39dac4ab56a426a2eaad41b5bd1668c0ad` (unchanged) |
| Full-roster helper bytes that ran | `3f32d2d42928286565ae2e97686c17308ad8b57c96d74c4c1fc69d7013ebe42a` (= committed `score_full_roster.py`) |
| Finish script on the host | `823d69f857e31d8cbffd76518375bae96ab5c4db092bd3f15d8334471754c9eb` |
| Branch tip | `6d5c46e41a788c47c3f502b7470f18fbc6ad8f68` |

## Verification

- `shasum -a 256 -c MANIFEST.sha256` in the record directory: **8/8 OK** (all three aggregate
  JSONs, COMMANDS, STATUS, both helpers, REPORT).
- Every table value was re-derived from the committed `exp1-score.json`,
  `exp1-kev-full-roster.json` and `exp2-score.json`; the by-task tables match the JSON estimates
  exactly. The two by-task tables were checked row by row.
- `git diff --check` clean; the diff is two files (+156/−35), `REPORT.md` and its manifest line.
- No code changed, so no `r1/tests` suite applies. The focused scorer suite was already
  11 passed on the branch and is not re-run for a text-only edit.
- The helper digest was read from the actual attempt-directory file on `deepthought`
  (`/ceph/dwong/qwen4_20261206/scoring-out/attempt-20261206-a/full_roster.py`) and equals the
  committed helper byte for byte. That closes review n2's "asserted, not evidenced" point.

**Review verdict.** The prior independent review is **NOT ACCEPTED @ `2fe01d53`** (B1, M1,
m1–m4, n1–n5). This revision is **not self-approved**; the coordinator routes a delta re-check
against `6d5c46e41`. If it accepts, merge the scoring branch and let Local's readout proceed.

**Decided alone.** Read the committed aggregate diagnostics rather than rerunning; expanded the
by-task material using only the already-committed JSON; left all numbers, private per-row data and
host files untouched; did not create a new attempt directory.

## Round state — nothing else runnable on this queue

- **No new remote submission; no job ID to record.** Round journal unchanged. Read-only checks at
  `~16:33–16:36Z`: `deepthought` has no Compute tmux session (only `qwen4-prepare-20261206`);
  its two HTCondor jobs are Paper A (`760293.0` running on `slot1_1@c03-001-175`, `760193.0`
  held), not ours. Ada has no tmux server and **all eight GPUs idle at 5 MiB**; TASL-2 has no
  tmux session and its card is idle. The recorded Exp 3 server/build intents are no longer live.
- **`compute/20261206-03`** Exp 1 corrections are pushed at `9df84a374` (Exp 1 record) and
  **`compute/20261206-04`** Exp 2 corrections at `424439353`; both await the coordinator's
  re-check/review, not a Compute action.
- **`compute/20261206-05`** Exp 3 is a pushed STOP at `b2a7c1fac` (pinned harness five-argument
  mount defect, no workaround). It is blocked on a reviewed harness fix/re-pin; do not relaunch.
- **`compute/20261206-07`** T1 receipt addendum is pushed at `e160c5052`; it awaits the
  coordinator's review before publication. T1 train/dev release itself is complete (703 rows),
  `main` unfrozen.
- **Next round should check:** the delta re-check of `6d5c46e41`; then whether Local's readout
  needs the scoring record merged. No Compute GPU/CPU job is running for Paper B.

**Inherited takeover card (`compute/20261126-00`).** kit c1 and expansion G.1b are closed on
published `main`: the c1 disposition (`docs/r1/reports/tasl_chain_20261122/KIT_C1_DISPOSITION_20261126.md`,
sha256 `6b8a7855…`) and its independent review are merged `166db0eb`, and the expansion G.1b
result (460/460, determinism PASS) is merged `cbc86fc5`. The conditional "if c1 is still next"
instruction is therefore false; I took no c1/G.1b launch action and submitted no duplicate.
