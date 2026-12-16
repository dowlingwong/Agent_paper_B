# local/20261216-08 — fix: LeadingOnes B scorer returned items corrected (tier 1)

for: coordinator / science

## Stated before the work

- **Task ID.** `local/20261216-08` fix (returned by the Coordinator at `d7477a55c`; first item of the updated `local/20261216-09` card). Base SHAs at start: `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`, `origin/coord/coordinator` `d7477a55c6ccecbd277be3818b9c132c3d5d26e4`, `origin/coord/local` `d34ba5b7e46dc26470b0aa8ebc774b8676dd581a`; prior scorer branch tip `be5e70eb7c0d0cf57684108e9a031bf7167ae391`.
- **Next action stated before the work.** Correct all five returned items on the scorer branch, add the planted gap and artifact/intent tests, run affected tests, push fast-forward; no evaluation lengths 16/32 and no stored prediction file read.

## Result (five lines)

- **Fixed on remote branch** `local-20261216-08-leadingones-scorer` @
  `1212d71f23b483937def40c8380ec95b2eab30a6` (tree
  `84cd52973125551b706ee117df3e2b2d11ca4d9c`), fast-forward from `be5e70eb7`; pushed and
  advertised SHA verified. `r1/c3/leadingones_b_scoring.py` sha256
  `106ba9d43282aa8fca3b9ffbf82da17fdd599e92ad2b5580b6223e11a3d99879`;
  `r1/tests/test_leadingones_b_scoring.py` sha256
  `9af61957055b84217cfd81142e077e1b87a3cb7cccf668599cba7240d84defcc`.
- **1 — exact inferred gap.** `exact_rule_metrics_for_cell` no longer hard-codes any gap: all
  three are computed from the exact rule nets (`exact_inf - exact_ctx` for
  `context_gap_to_exact_informed`); planted fit-length cell `(10,(1,4),4)` at the exact mean
  price on its strict straddle verifies the context-to-exact-informed gap equals exactly one
  quarter of the gain spread and equals exact informed net minus exact context net.
- **2 — four published files and SHA256SUMS.** `PREDICTION_FILES` now binds
  `screen.jsonl`, `prediction-receipt.json`, `SHA256SUMS`, `attempt-01.terminal.json`; the scorer
  parses SHA256SUMS (exact entries `fits.jsonl`, `prediction-receipt.json`, `screen.jsonl`,
  `training.jsonl`), verifies SHA256SUMS against the clearance digests and against the
  `prediction-receipt.json` file-digest map, and records the private `training.jsonl`/`fits.jsonl`
  digests from that same file; malformed/missing/mismatched entries refuse.
- **3–5 — frozen command, start time, intent/terminal.** Removed `--bootstrap-draws` and
  `--replay-roots` from the CLI (added `--sums-sha256`); `score_cleared` refuses any non-frozen
  grid/draws/roots before creating output. Clearance no longer requires a pre-known
  `first_computation_utc`: `publication_utc` is validated; the scorer records its own start time
  after publication and refuses if not later. It writes `intent.json` exclusively before the
  first validation number, writes `terminal.json` on success and failure, preserves partial
  output and refuses any existing output directory (one attempt, no retry).
- **Tests.** Focused synthetic lane
  `PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_leadingones_b_scoring.py`
  → **10 passed, 0 failed** (3.02 s, Python 3.14.5 venv). The cleared-entry tests monkeypatch
  `evaluate_predictions` in-process so no lengths 16/32 are evaluated and no stored prediction
  file is read; synthetic temp published artifacts are used only to test digest/SHA256SUMS and
  intent/terminal ordering. Tests cover planted gap, SHA256SUMS/receipt/private-digest refusal,
  intent before validation, terminal success/failure, partial preservation, no-retry, frozen
  config refusal, removed CLI flags and future-publication refusal.

## State

- No Local job active; no remote job/submission/billing ID created. Task slot carries this
  scorer branch at `1212d71f2`; report slot carries this report plus pending `-03A`/`-05` reports;
  final card 09 matched full suite runs separately on the card 09 branch.
