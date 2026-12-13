# Compute 20261213-17 Part B — gate step-6 PRIMARY capture: **PASS (published, no statistical STOP)**

**for: coordinator** · **Task.** `compute/20261213-17` Part B, step 2 of the card: the one primary
capture. Authority: PLAN §10 13 Dec (d) `R1-GATE-STEP5-ATTEMPT-2`; card line
"main = d600fb271… Proceed: fetch, verify HEAD == origin/main, then `capture primary`."

## Stated before the work

- **Task ID.** `compute/20261213-17`, primary capture.
- **Base SHA.** `origin/main` `d600fb271f7803fe53ffdb135423df961745252a` (= step-5 commit; coordinator
  fast-forwarded at 14:27:50Z). Checkout `HEAD` = `origin/main` = `d600fb271`, clean.
- **Existing work resumed.** Step-5 export `d600fb271` (attempt-02) was used; attempt 1 untouched.
- **Next action.** After verifying `HEAD == origin/main` and absence of `d8_gate_step6`, run exactly
  `"$PY" -m r1.c3.d3_gate_output capture primary` once, verify `SHA256SUMS`, publish
  `gate-20261213-a2-primary`, and end the round.

## Result (five lines)

- **`capture primary` rc 0** at `14:29:17–14:29:22Z` (≈5 s); stdout and stderr empty; no refusal.
- **No statistical STOP:** `statistical_stop.txt` is absent; the capture has `gate_report.json` (non-empty),
  `input.json` and `SHA256SUMS`. `shasum -a 256 -c SHA256SUMS` → `gate_report.json: OK`, `input.json: OK`.
- **Published** commit **`5ecbc539ce70ccc266087d45416ae5343d909dd8`** on
  **`gate-20261213-a2-primary`**, parent `d600fb271`; exactly three added files (1976 insertions).
- **`input.json` sha256 `efbf8e31…f5` equals the step-5 `primary.json` hash**, so the captured input is
  the published step-5 primary input byte for byte.
- **`gate_report.json` was never opened by Compute.** Its sha256 is
  `529fbc67661cdc10af683f2e28be85554838888bd50dd232c32b9fae5a700956`; the coordinator's independent
  reviewer remains the first to open it.

## Job and hashes

| Item | Value |
|---|---|
| Host | `deepthought`, user `dwong` |
| tmux / journal key | `gate-a2-primary-20261213` (pane `3509360`); journal `intent` then `submitted` |
| Script | `/work/dwong/c3_gate_read_20261212/gate-a2-primary.sh` sha256 `ea8d63a1bd0261934f7322ca4b59f63740c263bfa916b44dba52ac66323ee961` |
| Log | `/work/dwong/c3_gate_read_20261212/gate-a2-primary.log` sha256 `508e0283d8249e24969deca957cf42243359b356ce1da4bbd3ec0bbf1ff1aecc` |
| Attempt-02 record | `/work/dwong/c3_gate_read_20261212/attempt-02/ATTEMPT.json` sha256 `5b9446b92dbe23ec413e9e8262237bad363e70b5cbb71554491601ff7789a1f3` |
| `input.json` | `efbf8e31f5e756a188b4ef7b4bdb18ac67e3fa29e9c113ee1207c2d8a16238f5` |
| `gate_report.json` | `529fbc67661cdc10af683f2e28be85554838888bd50dd232c32b9fae5a700956` |
| `SHA256SUMS` | `ef738067864f07846e8c05fa1f0a87336484a8eb2c41ff919394147411459760` |

## Branch, tests, review

- **Deliverable / report branch.** Same as Part B: `compute-20261213-17-gate-part-b`; report on
  `coord/compute`. Evidence under `reports/20261213-17-gate-part-b/evidence/` (this report's addition:
  primary log, script, empty stdout/stderr, updated ATTEMPT record, `SHA256SUMS`).
- **Tests.** None: no code change; one authorised capture from the tier-E-accepted wrapper.
- **Review verdict.** Not a worker-review unit. Independent review is the coordinator reviewer's opening
  of `gate_report.json`; Compute reports hashes only. No value or verdict was printed.

## What happens next

1. Coordinator: hash-only check of `5ecbc539c`, fast-forward `main` to it, record it in STATE; the
   reviewer opens `gate_report.json` first.
2. Next Compute round after `origin/main == 5ecbc539c`: `capture dup_secondary` → publish
   `gate-20261213-a2-dup-secondary`; then `wdbc_sensitivity`; then `utility`, each after the previous
   main fast-forward. One checkout, one operator, no rerun, no second capture.
3. Main stays frozen from step 5 until utility publication.

## Decided alone

Reused the same attempt-02 checkout and environment; created a fresh `TMPDIR` for the capture; wrote
CLI stdout/stderr outside the repository; did not read or parse `gate_report.json`, did not move the
capture directory, and did not begin `dup_secondary` before the card's main condition.
