# Independent review delta — compute/20261213-03

**Reviewer.** Fresh review subagent `review-03` (independent; did not author
this deliverable). **Date/time UTC.** 2026-12-13T06:35Z (delta checks
06:28–06:35Z). **Commit reviewed.**
`da4c31dcbd9504fdcd9a44fe01e5abaf1eec2091` (parent `a22de90db`, grandparent
and previously reviewed tip `b308e0dc3`), branch
`compute-20261213-03-d3c-readiness`. **Base.**
`3ffd580ca25a64aea89df784c8c176f1d5aa77a3` (`origin/coord/compute`).

## Verdict

ACCEPTED WITH MINORS

All eleven original findings are closed. The delta fixes the stale X2 pin, the
M9 launch-checkout paths and field shapes, the attempt-root scheme, the launch
card's X2 label, the report's replace/add wording, the missing review section,
the unretained rehearsal logs, the M8 holder/pid split and the snapshot dating.
Integrity is now clean at 13/13. Three residual, non-blocking procedure notes
(N1–N3) remain; none changes a pin, the readiness conclusion or the two real
blockers.

## Delta checks

1. **PASS — Delta scope.** `git diff --name-status b308e0dc3..da4c31dcb`
   returns exactly the 11 expected paths: the report, launch card, committed
   `REVIEW.md`, `SHA256SUMS`, two import-smoke logs, `m8_gpu_hours.md`,
   `m9_prelaunch.md`, `pin_hashes.txt`, the snapshot recheck and
   `static_fixture.log`. `git diff --name-only … | grep -v '^reports/20261213-03'`
   is empty; `git diff --check` is clean. No code, journal or protected file.
2. **PASS — Integrity at the final tip.** `shasum -a 256 -c
   reports/20261213-03-d3c-launch-readiness/evidence/SHA256SUMS` → **13/13
   `OK`**. Coverage is all 12 evidence files plus `LAUNCH_CARD_DRAFT.md`; no
   missing and no extra. (At the superseded intermediate `a22de90db` the
   manifest had a stale `m9_prelaunch.md` hash, 12 OK / 1 FAILED;
   `da4c31dcb` replaces it with the current `3485a6fc…` hash.)
3. **PASS — Tip delta is only the promised change.**
   `git diff a22de90db..da4c31dcb` shows only (a) `m9_prelaunch.md` changing
   `L=<launch commit…>` to `L="<L>"` and (b) the regenerated
   `m9_prelaunch.md` line in `SHA256SUMS`. The bash block now parses.
4. **PASS — Worktree state.** Before writing this file,
   `git status --porcelain` was empty; `REVIEW.md` is committed in the delta
   and unchanged at sha256
   `9499bb266ce57265cb144487506230d1da3aceb8c64a7655211adafe4421dbb2`
   (matching the hash quoted in the report's review section). The only new
   file after this review is `REVIEW_DELTA.md`.
5. **PASS — M9 header/§0/paths/field shapes.** `m9_prelaunch.md:6` now names
   final draft `62a9431d` on `3d008a85`; §0 (`:11-42`) creates
   `launch/{paper,harness,base}` from the staged checkouts; §A/§B use
   `$L_ROOT`; `:85` shows `per_call_provider_calls` as JSON objects; `:175`
   lists `name`, `command`, `harness_commit`, `pass: true`, `passed`,
   `skipped`, `log_path`, `log_sha256`. Residual N1 on the §0 fetch remote.
6. **PASS — Launch card.** `LAUNCH_CARD_DRAFT.md:48` now uses the unified
   `.../attempts/<launch_id>-attempt-<n>` root; `:109` names the final draft;
   no `X2` or `56ccbbe5` string remains.
7. **PASS — Report accuracy fixes.** `reports/20261213-03-d3c-launch-readiness.md:118-126`
   now says the launch commit replaces two pins and adds three, with exact
   files; `:195` adds `## Independent review` and points to `REVIEW.md`;
   `:41` records the retained `static_fixture.log` and `:66` dates the Ada
   snapshot drift.
8. **PASS — Retained rehearsal evidence.**
   `static_fixture.log` records `5 passed in 6.83s` and `EXIT=0`;
   `import_smoke.log` records all seven imports and `EXIT=0`;
   `import_smoke_attempt1_env_only.log` preserves the failed first attempt
   (`RuntimeError: harness src not found … set AR_HARNESS_ROOT`, `EXIT=1`).
   All three are in `SHA256SUMS`.
9. **PASS — No new blocking issue.** The delta is documentation/evidence only.
   No new launch, lease, server, tmux or scheduler job was created by it; the
   earlier read-only host checks stand, and no pin or expected value changed
   except the corrected M9 hash.

## Disposition of findings 1–11

1. **CLOSED** — `m9_prelaunch.md:6` now binds final draft `62a9431d` on
   `3d008a85`; `pin_hashes.txt` adds that hash and marks X2 `56ccbbe5` as
   provenance-only.
2. **CLOSED** — `m9_prelaunch.md:11-42` creates `launch/{paper,harness,base}`
   and §A/§B use `$L_ROOT`, so the previously missing `launch/` tree is now
   produced; residual fetch issue N1.
3. **CLOSED** — `m9_prelaunch.md:175` now lists `name`, `pass` and `passed`
   (and the other validator-required lane fields) instead of omitting them.
4. **CLOSED** — `m9_prelaunch.md:85` now shows the provider calls as
   `[{"call_index": 2, "instance_seed": 79001}, …]`.
5. **CLOSED** — `LAUNCH_CARD_DRAFT.md:48` and the M8/M9 paths all use
   `.../attempts/<launch_id>-attempt-<n>`.
6. **CLOSED** — the launch card no longer contains `X2`/`56ccbbe5`; `:109`
   names the final draft `62a9431d` on `3d008a85`.
7. **CLOSED** — `reports/20261213-03-d3c-launch-readiness.md:118-126` replaces
   the “not in the base” wording with the exact “replace two / add three” list.
8. **CLOSED** — `reports/20261213-03-d3c-launch-readiness.md:195` now has a
   real `## Independent review` section referencing `REVIEW.md` (hash matches).
9. **CLOSED** — the retained static/import logs and the preserved failed
   import attempt exist and are covered by `SHA256SUMS` (13/13 OK).
10. **CLOSED** — `m8_gpu_hours.md:28-76` supplies the proposer holder and
    separates holder `pid`, server `proposer_pid` and the attestation's
    health-server `pid`; residual `set -e`/`wait` issue N2.
11. **CLOSED** — `reports/20261213-03-d3c-launch-readiness.md:60-79` dates
    Ada to the capture, adds the `05:18–05:26Z` drift note, the 559 MB size
    breakdown and the +33 s clock recheck; the snapshot file is present and
    hashed.

## Residual minors (new, non-blocking)

- **N1 — M9 §0 fetches L from the wrong remote.**
  `m9_prelaunch.md:25` runs `git -C "$L_ROOT/paper" fetch --no-tags origin
  "<L-ref>"`. The clone's `origin` is the local `$ROOT/paper` (the staging
  checkout), not GitHub; the staging repo currently has only
  `refs/heads/main` `9e44891c` and `origin/main`, with no L branch. A
  coordinator-published `<L-ref>` on GitHub will therefore not be fetched.
  Fix: fetch from the GitHub URL, or `git -C "$ROOT/paper" fetch origin
  "<L-ref>"` before cloning/fetching.
- **N2 — M8 holder skips its finalizer on a nonzero server exit.**
  `m8_gpu_hours.md:66` has `wait "$SERVER"; RC=$?` under `set -e` (`:42`).
  A nonzero `wait` exits the holder before the final Python block writes
  `ended_utc`/`held_seconds`, leaving a null charge record on exactly the
  server-failure STOP path. Fix: `wait "$SERVER" || RC=$?`, or `set +e`
  around `wait`, before the finalizer.
- **N3 — retained static log is not directly a fixture-lane log.**
  `static_fixture.log` ends with `EXIT=0` and `0`, not the exact
  `<N> passed in <seconds>s` line the X3 lane validator checks
  (`r1/c3/d3c_smoke.py` around the lane-log check). The retained file is valid
  evidence of the run, but if reused as the focused check's `log_path` it
  fails. Keep a clean pytest-only lane log for the receipt.

## Limitations

- No GPU, remote write, lease, server, tmux or scheduler job was used. The
  delta is docs-only; I did not rerun the static fixture, import smoke or any
  M9 command. The §0 fetch defect is inferred from the staged repo's refs and
  the clone's local `origin`, not from executing it.
- The actual `L` tree, final-fixture/matched-suite receipts and live sidecar
  binding cannot exist before the coordinator builds `L`; M9 is reviewed as a
  procedure.
- I did not read sealed `a5-predict-only/` content; the previous artefact
  checks stand.

## Review SHA256SUMS note

I did not alter any evidence file, `SHA256SUMS`, the report, the launch card or
`REVIEW.md`. At `da4c31dcb`, `shasum -a 256 -c
reports/20261213-03-d3c-launch-readiness/evidence/SHA256SUMS` returned 13/13
`OK` before this file was written. `REVIEW_DELTA.md` is the only new file and
is deliberately not added to `SHA256SUMS`; its hash is reported in the review
hand-off message.
