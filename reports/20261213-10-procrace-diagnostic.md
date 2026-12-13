# compute/20261213-10 — M9 `/proc` race diagnostic: the one new suite id is a base-side race

**for: coordinator** · **Task.** `compute/20261213-10`, M9 attempt 2 disposition diagnostic
(the 13 Dec ~17:45 line on the card, coordinator under R1-COORDINATOR-PROTECTED-AUTHORITY).
Engineering only; no campaign, no GPU, no lease, no protected/test/evaluation value read.

## Stated before the work

- **Task ID.** `compute/20261213-10`, M9 attempt 2 `/proc` race diagnostic.
- **Base SHAs when this diagnostic started.** `origin/main` `a523a4766`; `origin/coord/coordinator`
  `8796a70bd`; `origin/coord/compute` `381694b66`.
- **Existing work reused.** M9 attempt 2 root
  `/home/dowling/r1_tracks/d3c_smoke_20261213b` and its same environment
  (`torch312-np244`, Python 3.12.16, NumPy 2.4.4); base checkout `8d7b1a3e`, tip checkout
  `e277cf48`. Nothing was re-cloned, rerun or altered in the attempt-2 scene.
- **Next action stated before the work.** Run only
  `r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process` 20× at each checkout in
  the same interpreter/context, record pass/fail counts and the exact failing runs, then report.

## Result (five lines)

- **Base `8d7b1a3e`: 17 pass / 3 fail (runs 03, 06, 12). Tip `e277cf48`: 19 pass / 1 fail (run 14).**
- The tip therefore passes at least once and the base fails at least once under the same environment;
  the pass rates are also statistically indistinguishable. This meets the coordinator's acceptance
  condition for the single documented race.
- The failure is the same empty-`/proc/<pid>/cmdline` read the M9 suite reported
  (`IndexError: list index out of range`): the test reads `cmdline` immediately after `Popen`, a
  fork/exec race. `r1/tests/test_c3_a4_run.py` and `r1/c3/a4_run.py` are identical at base and tip.
- **No code, workspace, checkout or attempt-2 file was changed.** `PYTHONDONTWRITEBYTECODE=1`,
  `-p no:cacheprovider`, and a fresh `TMPDIR` per run were used.
- **No remote process remains.** tmux session `d3c-m9-procrace-20261213a` exited; TASL-2 has no
  server running and no `pytest`/proc-race process.

## Environment and command

- Host **TASL-2**, normal login shell, no lease, no GPU.
- Interpreter `/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python`
  (CPython 3.12.16, NumPy 2.4.4).
- `AR_HARNESS_ROOT=/home/dowling/r1_tracks/d3c_smoke_20261213b/launch-b/harness` (`100dd560`).
- Checkouts: base `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4`;
  tip `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`.
- Command per run: `python -m pytest -q -p no:cacheprovider r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process`
  from each checkout's root, with that root on `PYTHONPATH`.
- Remote name / root: `d3c-m9-procrace-20261213a` /
  `/home/dowling/r1_tracks/d3c_m9_procrace_20261213a/`.

## Counts

| Side | commit | pass | fail | failing runs |
|---|---|---:|---:|---|
| base | `8d7b1a3e` | 17 | 3 | 03, 06, 12 |
| tip | `e277cf48` | 19 | 1 | 14 |

Per-run lines are in `evidence/results.txt`; side totals in `evidence/base.count` and
`evidence/tip.count`; the environment and checkout heads in `evidence/env.txt`.

## Evidence hashes

| File | sha256 |
|---|---|
| `evidence/results.txt` | `9b69c4ba28bc4532a1eced4e9823dffe632a2a20501720a62a8c107afbf3ea8f` |
| `evidence/base.count` | `d0c5cfb0c77cbc281bfe2cf05bab204e772721b89e77e200ab1a67dccad4af38` |
| `evidence/tip.count` | `384d832a2680e1f591c0ed288832c53f47b3b5c06c65cf206369307419a14fe8` |
| `evidence/env.txt` | `59d74e6a796c61ade5c0689e377ffe143d4813b850fc8e99680deba3bde58b17` |
| `evidence/run.sh` | `17fccab93734628cb03f328c74a5cec2efc34cb2c615a1d21e557bfd928517b3` |
| `evidence/ALLDONE` | `a5a14069596e4bf768a906946a7755b7d2cf2b6e6d748586c26c72e15f9a408c` |
| `evidence/driver.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty) |

`evidence/SHA256SUMS` lists the set.

## Branch, review and next

- **Report branch.** `compute-20261213-10-procrace-report` (this report and its evidence only).
- **Review verdict.** Not a code unit and not reviewed as one: this is a diagnostic record. The
  coordinator decides whether to accept M9 attempt 2 with the one id excluded as a documented race.
- **What happens next.** The coordinator publishes the D.3c launch-binding addendum and writes
  "D.3c launch go"; phase 2 (8-campaign engineering smoke) remains blocked until both. TASL-7 is
  empty and staged at `e277cf48`. No retry was started.

## Decided alone

Used a shell loop of 20 independent pytest invocations per side (no `--count` plugin), a new remote
root outside every checkout, and the existing attempt-2 environment rather than rebuilding it. Did
not alter the base or tip checkout, did not open any partition, and did not start any campaign.
