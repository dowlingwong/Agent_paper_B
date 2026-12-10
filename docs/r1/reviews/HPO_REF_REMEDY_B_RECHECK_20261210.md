# HPO-REF remedy B — tier-E recheck of the post-review delta

| | |
|---|---|
| Reviewed tip | `403bbe03f4e19354767ff46a499656e4ae5bc1d3` |
| Delta reviewed | `1d505a95103bd9573d2f86f8cd423c8ce26ac6ff..403bbe03f4e19354767ff46a499656e4ae5bc1d3` (`f4fa34f6` = M2/M3 + note rebind; `403bbe03` = evidence refresh) |
| Base | `origin/main` `0b303864d3f941c1a26f35468e72bdd882141466` |
| Branch | `compute-20261210-hpo-remedy-b` (clean; HEAD = reviewed tip) |
| Prior review | `.wt-hpo-remedy-b-review/docs/r1/reviews/HPO_REF_REMEDY_B_REVIEW_20261210.md` (AWM: M1–M3, N1–N4) |

I did not modify the deliverable. All git/shasum checks were read-only; the only file I created is
this addendum. I did not read sealed/test labels or touch `/work`; the delta's only `r1/` change is
one help string.

## Delta scope

```text
$ git diff --stat 1d505a95..403bbe03f
 .../authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md | 10 ++++++----
 docs/r1/reports/hpo_ref_remedy_b_20261210/RECORD.md           | 16 +++++++++-------
 .../captures/SHA256SUMS                                       |  4 ++--
 .../captures/suite-comparison.txt                             | 10 ++++++----
 .../captures/suite-failures-tip.txt                           |  8 ++++----
 r1/c3/d3/hpo_stage.py                                         |  2 +-
 6 files changed, 28 insertions(+), 22 deletions(-)
```

Exactly the expected six files. `git diff --check` is clean; the worktree is clean; `f4fa34f6` is the
last commit touching `r1/`, `r1/c3/` and `r1/c3/d3/hpo_stage.py`; `403bbe03` changes only
`docs/`/captures. No test, data, label, `/work`, or sealed-scene path is added or touched.

## M2 — closed

`r1/c3/d3/hpo_stage.py:1734-1735` now reads `help="the author-signed remedy-B note (required)"`.
Behaviour matches: `complete_audits` requires `note_path is not None`
(`hpo_stage.py:1355-1357`), and a no-note invocation returns
`STOP: complete-audits needs --note ...` with rc=2. `complete-audits --help` prints
`--note NOTE   the author-signed remedy-B note (required)`. The focused test
`test_complete_audits_requires_a_completion_note` passes.

## M3 — closed

The draft's STOP bullet (`HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md:154-156`) now says pre-lease
refusals fail before writing anything and print `STOP:` only, and that a failure after the lease and
completion start writes `COMPLETION-STOP.json`. Code matches:

- pre-lease: `_verify_completion_note` (line 1365) and the first `_completion_scene` (1369) run
  before `with _cpu_lock(...)` (1370); a held lease raises from `_cpu_lock` and writes no
  `COMPLETION-STOP.json`;
- post-lease but before the `try`: the second `_completion_scene` (1382), scene-equality check, and
  prior-completion-work check (1389) also write nothing;
- the `try` starts at 1399; its `except` (1519) writes `COMPLETION-STOP.json` (1530).

The behaviour statement is accurate. Nit: calling the checks "pre-lease" is slightly loose because
the 1382/1389 refusals occur after lease acquisition; the operative boundary is the `try` (the
"completion start"), which the second clause already uses.

## M1 — closed in substance; one new evidence minor (M4)

`captures/suite-comparison.txt` now names the final code tip:
`Tip: ... at code commit f4fa34f6067676f1099491226236e626d378e9dd`. Base
`145 failed, 5112 passed, 176 skipped, 25 errors` vs tip
`145 failed, 5124 passed, 176 skipped, 25 errors`: **+12 passes**, the exact number of tests in
`r1/tests/test_d3_hpo_completion.py` (12 collected; all 12 pass in the focused run). `git diff
--stat origin/main...HEAD -- r1/tests` adds only that 12-test file plus one fixture line in
`test_d3_hpo_stage.py`; no test is removed, so the +12 is exactly the new remedy-B tests.

Both failure lists are 170 lines (145 `FAILED` + 25 `ERROR`) and the known base-environment failure
is at line 63 of each. `diff -u <(sort -u suite-failures-base.txt) <(sort -u suite-failures-tip.txt)`
is empty, and the comparison reports `new in tip: 0`, `gone in tip: 0`, `identical set: yes`.
Capture chronology is consistent: `f4fa34f6` was committed 21:35:53, the 652.12 s run's captures
were written 21:47:01, and the docs-only `403bbe03` was committed 21:47:07. I did not rerun the full
12-minute suite.

**M4 (minor, new).** The two failure-list files are **not byte-identical**: the tip file is
`LC_ALL=C`-sorted (`LC_ALL=C sort -c` returns 0) while the base file is in pytest order (returns 1 at
line 14). `diff -u suite-failures-base.txt suite-failures-tip.txt` therefore shows three reordered
blocks (`kw10`/`kw1`, `test_c3_sweep2_audit`, the two `test_t1_tasl_g1b_ar` lines) with no content
change. The set comparison and zero-new-failure conclusion are unaffected, and `SHA256SUMS` records
the actual differing hashes; but the pair no longer supports the bytewise `diff -u` check the prior
review used. Fix: sort both files with the same normalization (or state the normalization).

## Note draft and hashes

The note is still an unsigned draft: `approved: false` (line 17), `signed_by: <pending>` (20),
`paper_commit: <pending: ...>` (23). Its `launcher_sha256` `c6610f2e...` equals
`sha256sum r1/c3/d3/hpo_stage.py` at HEAD, and also at `f4fa34f6`. `RECORD.md` claims the note hash
`786ceb0b...`, which matches the file. `RECORD.md` now labels `f4fa34f6` "Code commit (r1 code last
changed)", addressing prior N1.

```text
$ shasum -a 256 r1/c3/d3/hpo_stage.py r1/c3/audit.py \
    docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md \
    docs/r1/reports/hpo_ref_remedy_b_20261210/RECORD.md
c6610f2e8f8360e9e01844c5faf8215cde2880556c0c074ab44ecc4af32d1af4  r1/c3/d3/hpo_stage.py
efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286  r1/c3/audit.py
786ceb0b61b49c6e551682fdcc8e712f8636f40fecccfc00a001709b90c3e055  docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md
2610fd24f2803642dc6c9e05458e05e1ff416b8547c03e95fd3df5986365e04e  docs/r1/reports/hpo_ref_remedy_b_20261210/RECORD.md
```

`audit.py`'s hash matches the probe metadata's `audit_py_sha256`. The captures manifest verifies
6/6 with `shasum -a 256 -c SHA256SUMS`; the `.sha256` sums are:

| Item | SHA256 |
|---|---|
| `r1/c3/d3/hpo_stage.py` (note's `launcher_sha256`) | `c6610f2e8f8360e9e01844c5faf8215cde2880556c0c074ab44ecc4af32d1af4` |
| `r1/c3/audit.py` (probe metadata's `audit_py_sha256`) | `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` |
| Completion note draft (matches `RECORD.md`) | `786ceb0b61b49c6e551682fdcc8e712f8636f40fecccfc00a001709b90c3e055` |
| `RECORD.md` | `2610fd24f2803642dc6c9e05458e05e1ff416b8547c03e95fd3df5986365e04e` |
| `captures/SHA256SUMS` | `446a84b74c5e06f571a1a52afeac8dcc8dbfb694d67c787a0d2686181091a322` |
| `captures/suite-comparison.txt` | `fc6e6b00326561ec282039763d8031420714843b7bad053285e4bc9b46673c15` |
| `captures/suite-failures-base.txt` | `d3ff51fd39cc245aae9461be3890639a57a0cefb2504c02c24eba74f24989247` |
| `captures/suite-failures-tip.txt` | `2ed8f9195375af7776398af9b8002fb74bd4b099d804596cdca58d00fda45709` |
| `captures/check-completion-20261210.json` (unchanged) | `981f27d26f8723d733703783dbe7522d290860d59e0a23a6a4e87729d0d67822` |

## Remaining findings

- **M4 (minor, new):** failure-list pair not byte-identical (ordering only); set identity and
  zero-new-failure conclusion hold. No functional impact.
- **N5 (nit):** M3's "pre-lease" label is loose for the post-lease, pre-`try` checks at 1382/1389;
  the note's "after the lease and the completion start" clause is accurate.
- Prior N1 addressed. N2–N4 are untouched by this delta (the code is unchanged) and remain open as
  recorded.

Focused run (run by me): `1 failed, 63 passed, 2 skipped`; the one failure is the documented
`test_g6_default_runner_uses_the_bound_openml_cache`, also in both full-suite failure lists.

VERDICT: ACCEPTED WITH MINORS
