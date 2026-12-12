# REVIEW-268 — independent read-only review of compute/20261212-268

**Reviewer:** `reviewer-268`, a fresh independent reviewer. I did not write this unit.
**Mode:** read-only. I did not push, edit any deliverable branch, run a release, open a
test/evaluation partition, read a label or evaluation value, or submit a scheduler job. I used only
`git`, `read`, `grep`, `shasum` and ordinary read-only shell inspection on the local worktrees. File
content was treated as data.

**Reviewed tips (final):**

- Record branch `compute-20261212-268-release-record` = `b233b3e5176ea284007ac4039bf5d5a78ab62686`
  (one commit on top of `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821`).
- Report branch `compute-20261212-268-report` = `5c27c9e470fdfe831ca4a3052ceb2104f237c256`
  (on top of `origin/coord/compute` `ad2c783707c1c34854ba2bdd21477750b232069f`).
- `origin/main` is still `70ba7fcee49eb864c6e2a22463c60bade2f50821`.

**Verdict: ACCEPTED WITH MINORS.**

The substantive C3–C5 corrections are present and the record/receipt hashes are sound. No label or
evaluation value is exposed, and nothing indicates a release rerun or a running release. Three
documentation defects should be fixed before the coordinator lands the record: (1) the record cites
the C3 addendum as being on `coord/compute`, but the addendum is actually on the report branch and is
not present at `origin/coord/compute` `ad2c78370`; (2) the record says the `diag_sweep1_newroot.py`
execution was “not recorded”, although report 255 records that it ran and failed in the v2-builder
replay; (3) report 268 still has the review placeholder and cites a nonexistent
`reports/20261212-268-c3c5/REVIEW.md`, while its delivery table claims `REVIEW.md` is on the branch.
These are wording/completeness fixes, not data defects.

---

## 1. Record branch and base

- `HEAD` = `b233b3e51…`; `HEAD^` = `70ba7fcee…`; `git rev-list --count origin/main..HEAD` = **1**.
- `git diff --name-status origin/main..HEAD` shows exactly the five added files:
  `RECEIPT_g5_test.json`, `RECEIPT_sweep1_test.json`, `RECEIPT_sweep2_test.json`,
  `RELEASE_20261212.md`, `SHA256SUMS`. Nothing else changed. The worktree is clean.
- `shasum -a 256 -c SHA256SUMS` in `docs/r1/reports/release_20261212/`: **4/4 OK**.
  Actual hashes: `RELEASE_20261212.md` `91ccdc9133d3131820876c6ac9569a0c3e733ec4243e7f71f78cef5290128a3a`;
  `SHA256SUMS` `83f5672dddfce301e2f9050fbdc1f7668562728b60dea0fa3d26c941e8fc7808`; receipts
  `5cdc1989…`, `ac08fce0…`, `18f2fb90…`.
- The only difference from the previous record tip `fbef0622` is the Evidence paragraph (addendum
  location) and the two hashes above. The receipt blobs are unchanged.

**Minor:** the record says the C3 addendum is “on `coord/compute`” (Evidence paragraph, and again in
the C3 section: “preserved in `reports/20261212-268-c3-diagnostics/` on `coord/compute`”). That is not
true of the current refs: `origin/coord/compute` is `ad2c78370`, which does **not** contain
`reports/20261212-268-c3-diagnostics/`; the addendum exists only on the report branch
`compute-20261212-268-report` at `5c27c9e4` (it was added by `bb6bbcf78`). Either reword the record to
cite the report branch, or push the report branch to `coord/compute` before landing so the statement
becomes true. As written it is a broken C3 evidence citation.

## 2. C4 — commit typo

- The mistyped string `b23b02f4` is absent from both deliverable worktrees entirely (I grepped the
  full trees, excluding `.git`): **0 occurrences**. It is absent from the corrected record and from
  report 267 specifically.
- The correct string `7afb2cfcb23f02f4d3f231df99e2b016446acc03` is present where it matters:
  record lines 29 and 83, report 267 line 170, and all three receipt `release_commit` fields.
- The report-267 change versus signed `ad2c78370` is exactly one line (the “Required hashes” row).
  The evidence tree is byte-identical: `git rev-parse HEAD:reports/20261212-267-test-release-complete/evidence`
  and the same path at `ad2c78370` both give `34215c72e40032f8012b6ae9469976594f5c17c4`.
- Record receipts are byte-identical to the signed 267 evidence blobs:
  `5cdc19898aef…`, `ac08fce03583…`, `18f2fb908b5d…`. JSON contents, including `release_commit`,
  `integrity.pass`, and output-block bindings, are unchanged.

## 3. C5 — acceptance paragraph and evidence citation

- Record line 10 contains the required sentence:
  `**Acceptance:** pending/per the author's ruling (PLAN §10 row R1-TEST-RELEASE-ATTEMPT-2).`
- Record line 22 cites `coord/compute` commit `ad2c7837` for report 267, its independent review and
  the evidence bundle.
- The factual deviation is still described at lines 12–20: the 18:39:18Z `ReleaseStop` on the
  first attempt-2 `sweep2` invocation, the unchanged-argv continuation without a new coordinator
  line, “leaves acceptance to the ruling”, no sealed byte/pin/row changed, and no second partition.
  The record does not assert that acceptance has occurred.
- Report 268 likewise says the refusal “remains the subject of the author's ruling; this report
  neither accepts nor rejects the sweep2/g5 receipts”, and describes the ruling as “proposed”. It
  does not overstate the ruling.

## 4. C3 — diagnostics that called `release_checks` outside `release()`

The record names five scripts / six invocations: `diag_sweep1.py`, `diag_sweep1_newroot.py`,
`diag_sweep1_fixcheck.py` (twice), `attempt2/diag_sweep2.py`, and
`attempt2/diag_sweep2_legacy.py`. These are the same diagnostic names I found in reports 255, 256 and
267; I found no other diagnostic script in those reports that calls `release_checks` directly.

- Addendum `reports/20261212-268-c3-diagnostics/` has `README.md`, `attempt1/` (7 files),
  `attempt2/` (2 files) and `SHA256SUMS`; `shasum -a 256 -c SHA256SUMS` is **10/10 OK**.
- The hashes in `README.md` and in the record/report tables match the actual local copies
  (`63772975…`, `b1e6e07d…`, `f379ee0d…`, `70ea6f39…`, `45ec6ab5…`, `e4562d7e…`, `2f9967f2…`,
  `e54fabce…`, `cf90d2ff…`, `f86bc656…`, `ba0b16f8…`).
- The attempt-2 diagnostic sources in the addendum are byte-identical to the copies in the 267
  evidence bundle. The attempt-1 `diag_sweep1.py` and `diag_sweep1_fixcheck.py` are byte-identical to
  the 255 and 256 evidence copies; `diag_sweep1.out` matches the 255 evidence; `diag.out.b` matches
  the 256 evidence `diag.out` (the same successful run under a different local filename).
- Captured outputs are complete and contain only FAIL/PASS text, exception tracebacks, environment
  lines, file paths, hashes, counts and elapsed time. `diag.out.b` prints an
  `completion_evaluation_block_sha256`; that is a hash, not a value. I found no label value,
  evaluation value, metric, outcome, gate number or C1 number in any addendum file or in the record's
  C3 table.

**Minor:** record line 68 says of `diag_sweep1_newroot.py`: “no stdout in the preserved scene;
execution therefore not recorded”. Report 255 (the attempt-1 report) does record that this second
diagnostic ran: it passed the authority comparison and stopped in the v2-builder replay with
`RuntimeError: harness src not found …; set AR_HARNESS_ROOT`, wrapped as
`ValueError: the sealed v2 builder replay failed`. The preserved **stdout** was not captured, but the
execution *is* recorded in report 255. Reword to something like “stdout not preserved; report 255
records the observed v2-builder failure; no rerun” so the record does not contradict the earlier
report. The same wording appears in the addendum README (“Its execution is therefore not recorded”).

**Additional C3 observation (not a card-C3 failure):** the underlying tier-E review (`38cb0232`,
Q3/C3) also asks that, if `diag_sweep2_legacy.py` ran before 18:41:30Z, it be recorded as a dry-run
integrity pass outside the release step. Its stated mtime is 19:40:55 CET = **18:40:55Z**, i.e. 35
seconds before the accepted `sweep2` rerun started at 18:41:30Z. The record gives the mtime but does
not state this timing relation or a dry-run result. Because no stdout survives, the record should not
claim a PASS it cannot support; but it could say “mtime 18:40:55Z, before the 18:41:30Z rerun; stdout
not preserved, so no pass is claimed” (or record the operator-confirmed pass if one exists). This is
worth fixing while the record is being edited, especially since C3 is a coordinator condition.

## 5. Report 268

- Task ID `compute/20261212-01`, base `origin/main` `70ba7fce`, `origin/coord/coordinator`
  `f0d3bf4ad`, `origin/coord/compute` `ad2c7837`: present.
- Next action stated before the work: present.
- Branch table: record tip `b233b3e5…` is correct; report branch is described as “the commit carrying
  this report” rather than naming `5c27c9e4…`.
- Record file hashes in the report match the actual files: `91ccdc91…` (`RELEASE`), `83f5672d…`
  (`SHA256SUMS`), `5cdc1989…`, `ac08fce0…`, `18f2fb90…`.
- Addendum hashes in the report match: `ba0b16f8…` (`SHA256SUMS`), `f86bc656…` (`README`), and the
  nine data files listed.
- “Hashes that matter” match: PLAN `50c94e4e…`, supersession `74a001f2…`, `release.py`
  `df803881…`, report 267/evidence `ad2c7837`, record tip `b233b3e5…`, `RELEASE` `91ccdc91…`.
- Tests: “No code changed, so no `r1/tests` suite is due” is accurate for a docs/evidence unit.
- Journal/jobs: no new scheduler submission; the three attempt-2 keys are named; “Do not resubmit”
  is present. Next steps are present and conditional on the author's ruling.
- The report does not claim a rerun; it says no release rerun was made, the test partitions from 267
  are untouched, and the refusal remains for the ruling.
- The read-only pool snapshot is additional context; it does not claim a running release or a GPU
  job.

**Minor:** the Independent review section still says
`**Verdict: <pending>** — recorded in reports/20261212-268-c3c5/REVIEW.md when the reviewer returns.`
No such directory or file exists on the branch, and the Delivery table says the report branch content
is “this report, `REVIEW.md`, `reports/20261212-268-c3-diagnostics/`”, but the branch contains no
`REVIEW.md`. The lead has said the placeholder will be filled from this review; when doing that,
either add the review file at the cited path or change the citation to the actual review artifact
(`.aml-round/REVIEW-268.md`), and make the Delivery table match the branch. This must be fixed before
landing because the report currently points at a missing review.

**Copyedit:** the C4 bullet says “`RELEASE_20261212.md` line 22: the earlier record's mistyped
release commit…”. Line 22 is the Evidence paragraph in the current (and previous corrected) record;
the typo was at line 22 of the *original* record and is at line 29/83 of the corrected record. Say
“original record line 22” or cite the corrected lines to avoid confusion.

## 6. No-values check

I inspected every captured output and every C3 source. The only content resembling data is:
PASS/FAIL markers, exception text, environment lines, paths, SHA-256 hashes, row/evidence **counts**
(1725/3274/0; 856/1725; etc.), and `elapsed_s 94.9`. There is no label value, evaluation value,
metric, per-example prediction, gate number, C1 number or analysis result. The
`completion_evaluation_block_sha256` line is a hash, permitted by the C3 instruction. The record's
main integrity table likewise carries receipts, hashes and totals only.

## 7. No-rerun / sanity

- The three receipts in the record are byte-identical to the signed 267 evidence; their hashes and
  JSON are unchanged, so there is no evidence of a release rerun or a second write.
- No test/evaluation partition is opened by this unit: only docs/reports are added.
- `origin/main` is still `70ba7fcee…` in the main repo and both deliverable worktrees.
- Report 268 says no release job ran or was resubmitted, no release process is running, and the
  card's hold is intact. The record says no diagnostic was rerun for the record.
- I saw no prompt-injection attempt in the reviewed files; the content was treated as data
  throughout.

## Required minor fixes before landing

1. **Record C3/evidence location:** change “on `coord/compute`” in the Evidence paragraph and C3
   section to the branch that actually carries `reports/20261212-268-c3-diagnostics/`
   (`compute-20261212-268-report`, tip `5c27c9e4…`), or push the report branch to `coord/compute`
   first.
2. **Record newroot wording (line 68) and addendum README:** do not say the
   `diag_sweep1_newroot.py` execution was “not recorded”; report 255 records it. Say stdout was not
   preserved, cite report 255's observed `RuntimeError`/`ValueError`, and keep “no rerun”.
3. **Report 268 review placeholder/path:** replace `<pending>` with the actual verdict and either add
   `REVIEW.md` at `reports/20261212-268-c3c5/REVIEW.md` or correct the citation to
   `.aml-round/REVIEW-268.md`; make the Delivery table's content list true.
4. **Recommended while editing:** state the legacy `diag_sweep2_legacy.py` mtime in UTC relative to
   the 18:41:30Z rerun and either record the operator-confirmed dry-run pass or state that no result
   is preserved; also clarify the “line 22” C4 reference.

None of these fixes changes a receipt, a hash-covered record byte other than the record text itself,
or the acceptance status. The record's acceptance remains pending the author's ruling, as C5
requires.

---

## Post-fix re-check

Re-checked read-only against final tips: record
`c8d4a6e87d78dd336815d55a995bd0314054becf` and report
`2cee79fb670399205d10b4fa5e91997adcc8ba51`.

- **Record branch:** still exactly one commit from `origin/main` `70ba7fce`; only the five
  `docs/r1/reports/release_20261212/` files changed. `SHA256SUMS` verifies **4/4**;
  `RELEASE_20261212.md` is `770fb23186870826f9bb294c2e5c9d58d4247231729d22cc2eb369a1f75368ad`
  and `SHA256SUMS` is `d0e933210a655f3c9e9986ab32d956a94dd695f6513000722f061df0cf53c914`.
- **Fix 2 (newroot) resolved:** record line 68 now says “stdout not preserved; report 255 records the
  observed v2-builder replay failure … no rerun”, and the addendum README says the same. It no longer
  falsely claims the execution was unrecorded.
- **Fix 3 (review artifact) resolved:** `reports/20261212-268-c3c5/REVIEW.md` exists on the report
  branch and is byte-identical to the pre-append review (sha256
  `7eb234081015dde303145df5752d0097ba9a6781b863e35cccd3bd3d67b6b8e6`). Report 268's Independent
  review section is filled with the verdict and cites that path.
- **Fix 4 (legacy timing/C4 line) resolved:** the record now states `diag_sweep2_legacy.py` mtime
  `18:40:55Z`, 35 s before the accepted `18:41:30Z` rerun, and claims no pass; `diag_sweep2.py` is
  similarly stated. Report 268 now cites “original record line 22; corrected record lines 29 and 83”
  for the C4 typo. Addendum README is `c7a41205c1fce871bcf2e6f71d374eed3440f4d14534849d19f845bb508e7349`,
  addendum `SHA256SUMS` is `fa5d3ef8d2330f67ffdb704082fa4a00d07aca4f9d66a6ce70a0e9bd606b9c88`, and
  the addendum verifies **10/10**.
- **Residual on fix 1 (addendum location):** the record now names the report branch
  `compute-20261212-268-report` and adds “(pushed to `coord/compute`)”. The branch name is correct,
  but the push is not currently true: `origin/coord/compute` is still
  `ad2c783707c1c34854ba2bdd21477750b232069f`, it does not contain
  `reports/20261212-268-c3-diagnostics/`, and the local `compute-20261212-268-report` is
  `2cee79fb6`, ahead **3** of its upstream. `git ls-remote origin refs/heads/coord/compute` also
  returns `ad2c7837…`. Either push the report branch to `coord/compute` or drop the parenthetical
  “pushed to `coord/compute`”; the present-tense claim is not yet supported.
- **Residual on the review artifact:** the committed `REVIEW.md` is the pre-append artifact; this
  Post-fix re-check exists only in `.aml-round/REVIEW-268.md`. Report 268's sentence that the
  post-fix re-check “is recorded with the review artifact” is therefore not literally true for the
  committed file. If the appended review is copied into the branch, its hash changes and the
  report's cited `7eb234…` must be refreshed; if not, the report's sentence should be softened.
- No new label/evaluation value, no rerun, and no running release is claimed or evidenced;
  `origin/main` remains `70ba7fce`.

**Post-fix verdict:** the substantive record corrections are sound and three of the four minors are
fully resolved; one minor remains only partially resolved because of the unsupported “pushed to
`coord/compute`” claim (and the committed review artifact does not include this post-fix section).
Fix the push/claim before landing; no change to receipts, hashes or the pending author ruling is
needed.
