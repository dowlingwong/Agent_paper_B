# `compute/20261213-10` — D.3c route 1 B-2: effective-harness resolver delivered; focused lanes PASS; matched suites running

**Task.** `compute/20261213-10` (D.3c engineering smoke), coordinator B-2 disposition of 14 Dec
~13:45 on `origin/coord/coordinator` `1a0ad15cd` (task card section "14 Dec ~13:45 — B-2 disposition
(coordinator): ONE effective-harness resolver; no other hard-coded harness commit").
**Base SHAs at start.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`;
`origin/coord/coordinator` `1a0ad15cd`; `origin/coord/compute` `fa67da666`.
**Next action stated before work.** Implement B-2 on the route-1 driver branch, run focused (0 skips)
and both matched suites at the final commits, get an independent tier-E review, then deliver. No
lease, GPU, model load, sidecar, campaign, release, protected read or attempt 6.

## Result (five lines)

- **B-2 implemented on the same driver branch.** Paper branch
  `compute-20261214-10-data-link` @ `53a37b475a322cda08619902daa569cdec6a05b9` (tree
  `bcc9eba6636915c0f3d4fdb10bb4176584e5517a`; parent `ad40b2f54`, base route-1 B-1 tip
  `6cfa88bf8`, original base `c2bdf9aa8`). Harness unchanged at
  `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` (tree `932aabe52a243091b8e284d0622c6fb8e632e849`).
- **One resolver, used by all launch validators.** `r1/c3/d3c_smoke.py` adds
  `effective_harness_commit(note, addendum, *, harness_root=None)`: returns the note's
  `harness_commit`, unless `pin_supersessions.harness_commit` has `from_sha256 == note value`,
  a valid `R1-…` plan_row and `to_sha256` descending from `from_sha256` in the runtime harness
  checkout (fail-closed on missing/mismatched/non-descendant/unformatted). `validate_bindings`,
  `_validate_matched_suite_receipt` (launch fixture lane and `outputs.launch_harness_commit`;
  static lane remains `0af0a49c`) and `_validate_prior_attempts` all use it and require
  `spec.harness_commit == effective`. `_validate_prior_attempts` now takes `note`; prior attempts
  accept the effective harness or the recorded supersession `from` only.
- **Final-fixture tool uses the bound launch harness.** `tools/d3c_final_fixture_receipt.py` no
  longer has a hard-coded launch harness. It takes `--note` and `--addendum` and/or
  `--launch-spec`; the resolved harness is checked against the launch spec (mismatch refused) and
  `HEAD` of `--harness`; it sets `AR_HARNESS_ROOT` before importing the driver module and passes
  `D3C_LAUNCH_HARNESS` to the receipt test. Positive tool run on the B-2 tip / harness `51c4a169`:
  `receipt.json` sha256
  `44d793cabe6cde4800d3adf571e5bb2e7d210197a5365bf54eadbce9755482d5` (pytest 2 passed, 0 skipped,
  distinct pairs true); mismatched launch-spec run refused with no output root.
- **Focused lanes PASS (0 skips).** On TASL-2 (Python 3.12.16, NumPy 2.4.4, `torch312-np244`):
  fixture-static 5, fixture-launch-new 1, fixture-launch-old 1, feature-bytes 18,
  audit-readiness 12, smoke-driver **59**, smoke-runner 20; final-fixture-new **8** and
  final-fixture-old **8** in the corrected focused rerun `d3c-route1-b2-focused-20261214c`
  (two earlier lanes in job `...20261214b` errored on a script env bug, preserved). Harness focused
  lanes (harness-c1 68, harness-integration 16, noise-floor 2, t0-identity 2) were still finishing
  in job `...20261214b` at report time.
- **Both matched full suites are running** in detached TASL-2 tmux job
  `d3c-route1-b2-suites-20261214b` (root
  `/home/dowling/r1_tracks/d3c_route1_b2_suites_20261214b`; script sha256
  `0ec132fb1a8f679fda97c52d7d24c589eab4b445168a740bd32ab30f4440fbc1`; paper base `8d7b1a3e` vs
  tip `53a37b475`, harness base `100dd560` vs tip `51c4a169`, both with the c1 remote ref present).
  **Independent tier-E review: ACCEPTED WITH MINORS** — branch `review-20261214-b2` @
  `7344d9de60c0ef9f99d9e2544539d7b9312d9522` (parent `53a37b475`), `REVIEW.md` sha256
  `dcdf301a4aec772f313dc9397e3f1cd9483a70476308ce022cd3ed5e292d9164`; B-2 is closed with no
  blocking issues. Non-blocking minors recorded in the review: the tool parses only
  `pin_supersessions` from the addendum (the live driver revalidates the full addendum/receipt);
  bound-harness tests gate only when `D3C_LAUNCH_HARNESS` is set; stale test-only
  `.scratch/harness-100dd560` path probe; no automated pytest test for the tool CLI (end-to-end
  run done); historical evidence copy
  `docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py` still contains a
  `100dd560` constant and must not be reused unchanged as the launch-06 sidecar launcher. No
  full-suite receipt is claimed complete here.

## Remaining literals after the sweep (coordinator B-2 item 3)

Grep of both repos for `100dd560`, `0af0a49c` and 40-hex commit literals in launch code paths:
- `r1/c3/d3c_smoke.py:93` `STATIC_FIXTURE_HARNESS_COMMIT = "0af0a49c…"`: **stays** — the static
  fixture golden lane is explicitly unchanged unless superseded the same way.
- `r1/tests/test_d3c_smoke.py:49,51` `.scratch/harness-100dd560` path probe and
  `:162,185` `0af0a49c` static-lane fixture data: **test-only** fixture/helper data, not the
  live launch harness; test harness pins now interpolate the note/spec harness.
- `r1/tests/fixtures/d3c_fixed_smoke/{baseline_receipt,expected}.json` `0af0a49c`, and
  `r1/tests/fixtures/d3c_smoke_note_d9adc780_signed.md` / `docs/r1/authorizations/...`: **stay** —
  fixed fixture goldens and immutable signed-note text; not launch code.
- `r1/tests/test_d3c_final_fixture_receipt.py:3` docstring mentions the reviewed static
  `0af0a49c` goldens; no constant remains. `tools/d3c_final_fixture_receipt.py` and
  `r1/tests/test_d3c_smoke_harness.py`: **no launch-harness constant remains**; both take
  `HARNESS_HEAD`/the resolver result and no longer module-skip on a different HEAD (env mismatch
  raises, skip is failure).
- Harness `src/autoresearch/trackg` at `51c4a169`: **zero** `100dd560` / `0af0a49c` / 40-hex
  commit literals. (Historical copies under `docs/r1/reports/.../evidence/` are sealed report
  evidence, not launch paths.)

## Tests and evidence

- Local desk checks (Mac `.venv`, Python 3.12.8): `test_d3c_smoke.py` 58 passed / 1 Linux-only skip;
  `test_d3c_smoke_harness.py` 6 passed and `test_d3c_final_fixture_receipt.py` 2 passed on harness
  `51c4a169` and `100dd560`; tool positive/negative run reproduced without `AR_HARNESS_ROOT` preset.
- New unit tests: resolver note/no-supersession PASS, recorded-ancestor PASS, and STOP on
  from-mismatch, missing harness checkout, malformed `plan_row`, non-descendant; matched-suite
  receipt with the superseded harness launch lane PASS and stale launch-lane STOP. All prior
  harness-supersession tests updated to pass `note` and remain PASS.
- TASL-2 remote evidence:
  - `d3c-route1-b2-suites-20261214a` (TASL-2 tmux): **STOP rc 2** at 13:06Z before any test:
    the tool imported `r1.c3.d3c_smoke` without `AR_HARNESS_ROOT` set. Root preserved at
    `/home/dowling/r1_tracks/d3c_route1_b2_suites_20261214a`; fixed by follow-up commit
    `53a37b475` (sets `AR_HARNESS_ROOT` from `--harness` before import).
  - `d3c-route1-b2-suites-20261214b` (TASL-2 tmux pane pid `2407314`, running): focused lanes
    above + tool positive/negative + both matched suites; root
    `/home/dowling/r1_tracks/d3c_route1_b2_suites_20261214b`; script sha256
    `0ec132fb1a8f679fda97c52d7d24c589eab4b445168a740bd32ab30f4440fbc1`. Its focused
    `final-fixture-new/old` logs show script-env collection errors (passed path instead of commit
    to `D3C_LAUNCH_HARNESS`); the corrected rerun below supersedes those two logs; matched-suite
    env is unaffected.
  - `d3c-route1-b2-focused-20261214c` (TASL-2 tmux): **DONE EXIT_CODE=0 13:08:50Z**; root
    `/home/dowling/r1_tracks/d3c_route1_b2_focused_20261214c`; `final-fixture-new.log` 8 passed,
    `final-fixture-old.log` 8 passed; script sha256
    `7b21b3899c18bb78bea950e49b2664cb6ea5bb49045671ec0c01c0a5c80a7d2a`.

| Item | Value |
|---|---|
| Paper code branch / tip / tree | `compute-20261214-10-data-link` @ `53a37b475a322cda08619902daa569cdec6a05b9` / `bcc9eba6636915c0f3d4fdb10bb4176584e5517a` |
| Harness branch / tip / tree | `compute-20261214-d3c-data-link` @ `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` / `932aabe52a243091b8e284d0622c6fb8e632e849` |
| B-2 diff base | `6cfa88bf8e66f50972851a72717f9cf3fb72c59f` (parent `ad40b2f54`; follow-up `53a37b475`) |
| Tool receipt sha256 | `44d793cabe6cde4800d3adf571e5bb2e7d210197a5365bf54eadbce9755482d5` |
| Independent review | `review-20261214-b2` @ `7344d9de60c0ef9f99d9e2544539d7b9312d9522`; `REVIEW.md` sha256 `dcdf301a4aec772f313dc9397e3f1cd9483a70476308ce022cd3ed5e292d9164`; **ACCEPTED WITH MINORS** (B-2 closed, no blocking issue) |

## Decided alone

Fixed the one-line tool import-env defect with a follow-up commit rather than amending/force-pushing
(no force push); reran only the two focused lanes in a corrected detached job while leaving the
full-suite job running; kept the failed first job root and its journal record intact; did not touch
the older `d3c-route1-suites-20261214a` harness suite still running. No lease, GPU, model, campaign
or protected read.

## Idle, running elsewhere and blocked

- **Running elsewhere (ours):** `d3c-route1-b2-suites-20261214b` (focused remaining lanes + paper
  matched base/tip + harness matched base/tip; tmux pane `2407314`, root
  `/home/dowling/r1_tracks/d3c_route1_b2_suites_20261214b`). Older
  `d3c-route1-suites-20261214a` still running its harness suite at `fe04114` (obsolete harness tip
  after B-1; do not duplicate; collect terminal state separately).
- **Idle:** TASL-7 (no proposer/lease), TASL-2 GPU (no lease), Ada (no Paper B job), deepthought/ETP
  (no Paper B job; foreign job untouched).
- **Blocked:** launch-06 waits on: coordinator tier-E acceptance of B-2 (independent review is
  ACCEPTED WITH MINORS); coordinator harness/driver supersession PLAN rows; fresh receipts
  (final-fixture at final launch commit, launch-fixture, focused, matched suites) and launch-06
  addendum G / Gate A/B / rehearsal / fresh proposer attestation. `compute/20261213-13` Ada half
  still waits on the unsigned declaration pins
  and Local's accepted runner; no pilot campaign. Stale boot items `compute/20261126-00`,
  `compute/20261126-04` (kit c1) and G.1b remain superseded.

## What the next round should check

1. Collect `d3c-route1-b2-suites-20261214b` terminal state, `suite/compare.json`, seal and copy logs;
   confirm **paper matched suite 0 new FAILED/ERROR ids** and **harness matched suite 0 new ids at
   `51c4a169`**, and focused 0 skips (use corrected `...focused-20261214c` logs for
   `final-fixture-new`/`old`; note `...20261214b` compare will show those two script-env errors).
2. Check `origin/review-20261214-b2` for the independent verdict (`REVIEW.md`, tip, sha256) — the
   reviewer reports **ACCEPTED WITH MINORS**, B-2 closed, no blocking items; verify the branch is
   pushed (`7344d9de6`, `REVIEW.md` `dcdf301a…`), then deliver B-2 for coordinator tier-E.
3. Collect terminal state of older `d3c-route1-suites-20261214a` (do not resubmit).
4. Fetch `origin/coord/coordinator` for B-2 acceptance, the harness/driver supersession PLAN rows
   and launch-06 preparation card; fetch `origin/coord/compute` and `origin/coord/local` for `-13`.

Branch: `compute-report-20261214-10-b2`.
