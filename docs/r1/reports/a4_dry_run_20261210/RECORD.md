# A4 train/dev-only engineering dry-run record — 10 December 2026

**Scope.** Synthetic, label-free-fixture engineering dry-run for `local/20261210-01`. No real proposal, train/dev label,
test label, evaluation value, credential, host or sealed outcome was opened. This record is not a scientific result and
does not authorize a run or release.

**Candidate.** `local-20261210-01-a4-gate-release-path-v2` at `1060dc253d9f38c23f99b51dc2a5ffe580fa4c0b`
(before the final secondary-reader/host-admission delta recorded below).

**Command.**

```text
TMPDIR=<fresh> PYTHONDONTWRITEBYTECODE=1 /Users/wongdowling/anaconda3/bin/python \
  -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_c3_a4_freeze.py r1/tests/test_c3_a4_run.py r1/tests/test_c3_release.py
```

**Result.** 102 passed in 155.93 s. LightGBM was absent from the path. The synthetic end-to-end path exercised
`build-inputs -> predict -> fresh-process/fresh-server replay -> score -> committed PRE-SELECT ->
a4_freeze.assemble_record -> a4_freeze.check_record` against a synthetic signed git authority. It used only generated
feature rows, generated train/dev soft labels and fake transports/commands.

**Coverage.** Exact 6,658-ID roster and digests; malformed release-row refusal before labels; rule-inert zero-call
behavior; parse/truncation/reasoning charged fallbacks; transport STOP; 1% fallback boundary with replay excluded;
PRE-SELECT before fitting; weighted conditional-positive isotonic target and near-zero skip; replay raw/vector checks;
write-once outputs; attempt-2-only-after-infrastructure; late release-state recheck; supplemental/omission release
routes; code-pin supersession; and synthetic host-admission refusals.

**Production development dry-run still required.** After the signed amendment, code-pin supersession and run
authorization are published, Compute must run the same CLI on the bound released train/dev inputs and the leased Ada
GPU, preserve the prediction/replay/completion receipts, and submit them for host check and independent review. That
production dry-run is a `for: compute` step; it has not been submitted by Local.
