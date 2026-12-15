# Independent review: G.5 test tmp_path-hash flake fix (local/20261215-01)

**Date.** 15 December 2026.

**Reviewer.** Independent reviewer for local/20261215-01, working in a fresh detached checkout of the review
branch at code tip `596c357a9`; I did not write the change. Static review plus the focused test and small
synthetic probes only; no full-suite run and no production code was modified.

**Base.** `origin/main` = `97417f5e7436b289a743199613d123ae86e6408b`.
**Reviewed code tip.** `596c357a9fa897a591b7e7c2a6fb98be30f4a7cb` (`test(r1): check G.5 refusal names not
digest/path digits (local/20261215-01)`).

**Files changed (base..tip).** Only `r1/tests/test_t1_g5_job.py` (10 insertions, 4 deletions). Test-only, no
production change.

## What the test protects (m3)

`docs/r1/reports/g5_code_20261123/G5_FOLLOWUPS_20261123.md` round 2 **m3** (with m2): the start-of-job orphan
refusal may name sibling units only when systemd named them (`SAFE_UNIT`, e.g. `run-u77.scope`); any other
unit is reported as `<other unit>`. It must never carry an `ar_*` cgroup name, an odd unit name, or a seed
into `_refusals/`. The test also re-checks the refusal leaves no job directory.

## Why the old assertion flaked

The `jspec` fixture embeds `tmp_path` in the spec, and the refusal record legitimately contains paths
(`cgroup.cgroup_parent`, lease paths) and hex digests (`spec_sha256` and other hashes). The old assertion
searched the entire concatenated refusal JSON for the bare substrings `"7006"`, `"7007"`, `"7008"` and
`"ar_u00"`; a 4-digit token can coincide with digits inside a 64-hex digest or a tmp_path in about 2% of runs.
That is a false positive on metadata, not a leak of the refusal message.

## What the new assertions check

The test parses every refusal JSON, requires at least one refusal, and joins the `"stop"` messages. It
asserts the seed tokens (`7006`, `7007`, `7008`) and `ar_u00` are absent from the `stop` messages, and the
exact full leaked names (`ar_u003_s7006_a0_1_2`, `ar_u004_s7008_a0_1_2`, `train-7007.scope`) are absent from
the whole refusal text (all clear fields). It still requires `run-u77.scope` and `<other unit>` in the
message and no job directory. Thus it ignores coincidental digits in hashes/paths/metadata while catching a
real seed in the refusal message or a full `ar_*` / odd unit name anywhere in the refusal.

## Independent checks run

- `git diff --name-only 97417f5e..HEAD` -> `r1/tests/test_t1_g5_job.py` only; `git status --short` clean.
- Focused test with Python 3.11.5 (pytest 7.4.0), clean harness
  `frozen18h` at `9bb416805175149eb87b71f28d77530572aa4bce`:
  `AR_HARNESS_ROOT=$H PYTHONPATH=$H/src $PY -m pytest -q -p no:cacheprovider r1/tests/test_t1_g5_job.py::test_review_m2_start_of_job_and_before_tar_checks`
  -> **1 passed in 0.23s**.
- Collision simulation: re-ran the same focused test with `--basetemp` / `TMPDIR` containing
  `7006_7007_7008`; the real refusal file contained `7006`, `7007`, `7008` in `cgroup.cgroup_parent`
  (`cgroup` path) and the test passed. On that same file the old assertion would have flagged all three
  tokens (metadata only); the new assertions passed and the `stop` message was clean.
- Synthetic probe against production `g5_job.orphan_units` / `SAFE_UNIT`: `orphan_units` returned
  `2 populated ar_* run cgroup(s) in unit(s) <other unit>, run-u77.scope` (no seed/name). With digits and a
  hex digest containing `7006`/`7007`/`7008` in refusal metadata, the new checks passed; they caught a seed
  (`7006`, `7008`, `ar_u00`) in the `stop` message and caught each full `ar_*` name and
  `train-7007.scope` in both the `stop` message and non-message metadata.
- Temporary directories were created outside the worktree and removed; only the review file is added to the
  checkout. No full suite was run, per instruction.

## Note (non-blocking)

Seed tokens are now checked in the `stop` message only (exact full `ar_*` and odd unit names are checked
across the whole refusal). This matches m3's clear-message requirement and avoids digest/path collisions; the
refusal record has no seed-bearing field, though a hypothetical future regression writing a bare seed into
another record field would not be caught by the digit check.

VERDICT: ACCEPTED

Reviewer identity: independent reviewer for local/20261215-01; not the author of code tip `596c357a9`.

Code-Commit: 596c357a9
