# D.3b terminal audit checkout B (wrapper seal paths): independent review (Claude, tier E)

Code-Commit: eb85fff43947efcdb124ac4a19e2b30a8b761ec7
Verdict: ACCEPTED

**Reviewed.** Branch `local-20261209-02-d3b-audit-seal-paths` @ `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`
("Accept original D.3b wrapper seal paths"). It is one commit on main `8349f87e`. The card is
`tasks/local/20261209-02-d3b-audit-seal-paths.md` on `coord/coordinator`.

**Baseline.** The accepted checkout is `052aa576` (my review there, ACCEPTED, published as
`D3B_TERMINAL_AUDIT_REVIEW_20261208.md` and bound by PLAN §10 `R1-D3B-TERMINAL-AUDIT`).

**Authority.** Unchanged. It is the signed D.3b note `docs/r1/authorizations/d3b_20261208.md` (sha256 `3410b8dd…`) and
frozen rev 7 (`25960536…`).

**Method.** I read committed bytes only, in a scratch clone, and opened no sealed payloads. I used Python 3.11 with
`AR_HARNESS_ROOT` set to a clean harness at `9bb416805175149eb87b71f28d77530572aa4bce`.

## Scope of the change

`git diff eb85fff4~1 eb85fff4` touches five files:

- `r1/c3/d3/audit_launcher.py`: `_entries(data, *, allow_dot_prefix=False)` removes one leading `./` when the flag is
  set. `_chunk_files` sets the flag only for `stage == "b"`. The emptiness test changes from `name` to `path.parts`.
- `r1/c3/d3/assemble.py`: `check_stage_b_fallbacks` applies `name.removeprefix("./")` to each seal entry before its
  duplicate check and lookups.
- `r1/c3/d3/d3b_audit.py`: `REVIEW` becomes `docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md` and `AUDIT_ROW`
  becomes `R1-D3B-TERMINAL-AUDIT-B`.
- `r1/tests/test_d3b_audit.py` and `r1/tests/fixtures/d3b_a05_style_chunk_sha256sums.txt`: tests only.

Between `052aa576` and the parent `8349f87e`, main added only `r1/c3/train/step5_dev_blind.py` and its test. Nothing in
the audit imports them, and `git diff 052aa576 eb85fff4~1` is empty for `r1/c3/d3`, `r1/c3/d3_analysis.py`,
`r1/c3/d3_outcome_table.py`, `r1/c3/audit.py` and `r1/tests/test_d3_analysis.py`. The audit code at `eb85fff4`
therefore equals `052aa576` plus the three production hunks above.

## Checks

### 1. Exactly one `./` is removed, and every existing check still applies

After the one removal, the unchanged condition still refuses each of the following:
- a second prefix: `././chunk.json` becomes `./chunk.json`, whose `as_posix()` is `chunk.json`, so the name differs;
- `.//x` and `/chunk.json`, as absolute paths;
- `./../x` and `./campaigns/../x`, because of the `..` part;
- `./campaigns//x` and `./campaigns/./x`, which `as_posix` normalizes to a different name;
- `./`, `./.` and a bare `.`, which have no parts. The bare `.` passed before; it is now refused. This is stricter and
  harmless.

Duplicates after removal are refused: `./chunk.json` together with `chunk.json` fails `name not in entries`.

Nothing else is normalized. I checked by hand that stage-a (D.3a) parsing still refuses `./chunk.json`, so D.3a
behaviour is unchanged.

The existing guards are untouched:
- refused names (`refuse_input_path` and `refuse_sealed`);
- symlinks (`_path` resolve equality, `_seal`, `_check_transfer`);
- the transfer and audit seals, which are written canonically by `_seal` and parsed without the flag.

`assemble.check_stage_b_fallbacks` keeps its duplicate check after the removal. A name that still has a `./` cannot
match a canonical lookup, so it fails as "SHA-256 differs". This function reads only staged chunks whose original seals
already passed the strict `_entries` in `_inputs`.

Odd names such as `./ x` or a backslash-escaped name were accepted before this change, are still accepted, and are
harmless. Only the required canonical names are looked up, and each must match its file's digest.

### 2. The three wrapper formats and digest binding

All three production wrappers seal with the same `seal_dir` command:

`( cd "$dir" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS )`

I checked each wrapper:
- **a03 `d5120c4e`**: on main, in `d3b_attempt03_conditions_20261209/scripts/`, line 92.
- **a04 `f6831333`**: the a04 base `294f0e7b` (line 95) minus the D2 tag-08 case. The a05 prep README records
  `f6831333` as the accepted base.
- **a05 `c486f284`**: on `compute-20261209-d3b-attempt05-launch`, line 112. `captures/wrapper.diff` (f683→c486) does not
  touch `seal_dir`.

GNU `sha256sum` therefore writes `<hash>  ./<path>` for every chunk file. The parametrised test
`test_audit_and_frozen_reporting_path[a03-a04-a05]` rewrites all 14 synthetic seals into that form. It then runs the full
path: stage → `_inputs` → deepthought run (synthetic runner) → `_verify_audit` → `finish`. That includes G7, the
token/fallback check on `./` seals and the frozen analysis.

The test asserts three things:
- the staged `SHA256SUMS` bytes equal the original bytes;
- `STAGED.json` `chunks[name]` equals the admission `seal_sha256`;
- both equal the sha256 of the original bytes.

`_chunk` hashes the raw seal before parsing and copies it byte for byte. The admission and staging record therefore still
bind the original seal bytes, which are the values in the run records and the expected-seal allowlist.
`test_wrapper_generated_manifest` parses the committed a05-style fixture: the strict parse refuses it and the stage-b
parse returns the five canonical names.

### 3. No other design change

The following are unchanged from the accepted `052aa576`:
- seeds `6700 + 10 i + k` and the audit population (G6);
- the deepthought route and lease;
- G7, including the per-call positive-token reconciliation;
- the frozen analysis, tests, predeclaration, constants and D.3a pins;
- the exclusive-`--out` single-run guard;
- per-instance pairing and the five-contrast D.3b Holm family;
- the `results.json` table.

My earlier minors m2–m6 still apply as operator steps. The stage-admission builder (`local/20261209-01`) is not part of
this commit. Its admission schema is the same as at `052aa576`. Its per-chunk `seal_sha256` must be the digest of the
original `./` seal bytes.

### 4. Gate

`_authority` now requires exactly one PLAN §10 row that starts with `| R1-D3B-TERMINAL-AUDIT-B | `. That row must
backtick the note path, the note sha, HEAD, `docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md` and that file's
sha256 on published main. The published review must also have the lines `Code-Commit: <HEAD>` and
`Verdict: ACCEPTED`.

The old `| R1-D3B-TERMINAL-AUDIT | ` row does not satisfy the new prefix. The updated unit test shows that the old row
alone is refused.

I simulated the gate with a local origin: main `8349f87e` with this branch merged, a stub review at the new path, and
the row in §6. Checked out detached at `eb85fff4`, the real `_authority` passed. As with `052aa576`, the code commit must
be this tip. The main merge commit will not do, because HEAD has to equal the review's `Code-Commit:`.

### 5. Tests

- `r1/tests/test_d3b_audit.py`: 17 passed.
- D.3 suite (`test_d3*.py` plus `test_exam_cache_d3_guard.py`):
  - this tip: 9 failed, 634 passed, 4 skipped;
  - main `8349f87e`: 9 failed, 622 passed, 4 skipped.

  The 9 failure IDs are identical, the same environment failures as at `052aa576` (8 in `test_d3_gate_output.py`, 1 in
  `test_d3_hpo_runner.py`).

## Findings

**BLOCKING.** None.

**MAJOR.** None.

**MINOR.** None.

**NIT.**
- **n1.** A seal that mixes `./` and canonical lines is accepted as long as the names do not collide. The real wrappers
  emit only one form, and every digest is still checked.
- **n2.** The old row still validates `052aa576` at the gate. That checkout would refuse at `stage` on these seals, so it
  fails safe. The coordinator may note in the `-B` row that it supersedes the old one, as the suggested text below does.
- **n3.** The test fixture is "a05-style" synthetic bytes, not a production seal. The wrapper commands above establish
  the format.

## 6. Row for the coordinator

Insert this row in PLAN §10. The digest is the sha256 of this file's bytes at
`docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md` on published main. Merge the branch first, and run detached at
`eb85fff4`.

```markdown
| R1-D3B-TERMINAL-AUDIT-B | Under the signed D.3b note `docs/r1/authorizations/d3b_20261208.md` (sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`), which authorizes the deepthought terminal audit, G7 assembly and single frozen analysis for run `d3b-prod-20261208-a`, the coordinator binds audit code commit `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` (supersedes `R1-D3B-TERMINAL-AUDIT` at `052aa576`: accepts the production wrapper's single leading `./` in original chunk seals; no other design change) and independent review `docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md` (sha256 `<sha256 of this file on main>`). |
```

FINAL VERDICT: ACCEPTED @ eb85fff43947efcdb124ac4a19e2b30a8b761ec7
