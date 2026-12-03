# Independent tier-E binding review of the Paper C digits E2 a03 note

Task: local/20261202-07 (binding review)
Code-Commit: b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f
Spec-SHA256: 4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088
Reviewed-Tip: dedd2e04315c920e1c62eb8b07073daeec5217da
Verdict: ACCEPTED

The reviewer did not write the note, spec, preflight binding, runner or
preflight record. The verdict covers three files at the reviewed tip:

- unsigned note `docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_A03_AUTHORIZATION_DRAFT_20261202.md`
  (unsigned bytes `cdeba772685138abd716d6c9a2a038f8cfd47e2d2f7caf95b00f48f67c651b50`);
- spec `docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json`
  (`4faa25a3…a088`);
- preflight binding `docs/r1/reports/e2_a03_samehost_preflight_20261202/E2_A03_PREFLIGHT_BINDING_20261202.md`
  (`683f2d9e…b13d`).

It does not sign or approve the launch. Launch still needs the author's
signature on the exact note, the PLAN §10 row `R1-PAPERC-E2-A03-LAUNCH`
with the signed note's digest, and publication on main.

No blocking finding. Items 1–8 are checks that passed. Items 9–12 are
non-blocking observations.

## Findings

1. **Key block matches the spec and runner constants.** The note's key
   block parses with the runner's `audit._key_block` to exactly 12 keys.
   `stage` = `paperc_digits_e2_relevance_pilot`, `task` = `local/20261202-07`
   and `attempt_id` = `20261201T1430Z-a03` match `e2_pilot_run.py`
   (`SAME_HOST_ID`, the a03 branch of `authorize`). `paper_commit` matches
   the spec. `spec_sha256` equals `shasum -a 256` of the spec bytes.
   `preflight_sha256` equals the binding file bytes (`683f2d9e…b13d`).
   `spec_path`, `review_path` and `preflight_path` match the runner's three
   `re.fullmatch` patterns. `approved: false`, `signed_by: pending` and
   `review_sha256: pending` are left unfilled as intended.
2. **Caps and roster are correct.** Spec `limits.manager_calls_total` =
   4386 and `cpu_executions_total` = 12515 equal `SAME_HOST_CAPS` and
   the PLAN row `R1-PAPERC-E2-A03-DEEPTHOUGHT2` on main. The arithmetic
   checks out against main: 4,800 − 413 (a01 `STOP_SUMMARY.json`) − 1
   (a02, per PLAN `R1-PAPERC-E2-ROUTE-KEY-B`) = 4,386. For CPU executions,
   13,860 − 1,344 − 1 = 12,515. Per-root limits (80/20/1/K=10, 60 roots)
   are unchanged. `manifest_sha256` is `c65bb4d9…c09265`, the same as
   the a01 and a02 specs. A field-by-field diff of the a02 spec on main
   (`a9329cb1…`) against a03 shows no change to `cpu`, `expected_worker`,
   `harness_commit`, `starting_config_sha256`, `manifest_sha256`, registry
   or design artifacts. The registry extension reserves `[54000, 54060)`
   and `[10500000, 10560000)`, as the note states.
3. **Placement matches the governing row.** The only proposer fields
   changed from a02 are placement: account `dwong`, host `deepthought2`,
   hardware `NVIDIA L40S`, GPU `GPU-201a1f72-…`, lease `…/gpu0.lock`,
   route `R1 deepthought2 local loopback`, GGUF and server paths, and the
   server-library digest. `base_url` `http://127.0.0.1:18095/v1`,
   `remote_port` 18095, `gguf_sha256` `2959c1b0…`, `server_sha256` `1d01aca7…`,
   model, temperature 0.2, thinking off and all `server_settings` are
   byte-identical to a02. That covers bind 127.0.0.1, ctx 32768,
   parallel 1, ngl 999, jinja, q8_0 K/V and cache_prompt false. Every
   placement value matches attempt-6 `RESULT.json` and `server_ps.txt`
   on main. The note's fresh output, scratch, seal and admission paths are
   a03-only and equal the runner's `paths()` and `SAME_HOST_WINDOW`. The
   note keeps a01 and a02 separate and says "Its observations alone enter
   the relevance denominator".
4. **Artifacts match published bytes, except the runner.** All 12
   `artifacts` entries match the bytes at the tip, and the key set equals
   the runner's `expected_artifacts` for schema v3. Eleven of them match
   origin/main (`082ac52d`) exactly. The exception is
   `paperC/src/paperc/e2_pilot_run.py` (`1d0580c6…`), which exists only on
   this branch (see item 9).
5. **The preflight binding is correct and truthful.** It contains the
   runner's four required lines, each on its own line: `Code-Commit: b4f14a2b…`,
   `Spec-SHA256: 4faa25a3…`, `Verdict: ACCEPTED` and
   `Attempt-ID: 20261201T1430Z-a03`. All seven digests in its evidence
   table equal the bytes on the tip, and those files are unchanged from
   origin/main. That covers RECORD `ed66fc92…`, R4 `ef4316bb…`,
   SHA256SUMS `9725c76a…`, RESULT `7111bea3…`, ready `fc0f7342…`,
   revoked `e3cc72b9…` and timing `7453e3bb…`. `shasum -c SHA256SUMS`
   reports 24/24 OK, and all 23 `RESULT.json.captures` digests match.
   The stated facts match `RESULT.json`: card 0 empty, lease held then
   free, real "OK" reply, revocation 5.761450275 s, load 19.69, affinity
   0-62 for server pid 2733997 and watcher pid 2734218, port closed,
   zero pilot work. The R4 addendum accepts final tip `ffe565d7c`, and
   both `ffe565d7c` and `082ac52d` are ancestors of origin/main. The watcher
   module and entry digests in the binding equal the spec's
   `e2_route.py` and `e2_route_watch.py` pins.
6. **Code under the note equals the reviewed runner.**
   `git diff b4f14a2b HEAD -- paperC/` is empty (0 bytes). Running
   `pytest -q paperC/tests/test_e2_reissue.py paperC/tests/test_e2_pilot.py`
   with the pinned interpreter gave **29 passed, 9 skipped, 0 failed**.
   The skips are environmental: one test lacks `openai`, and eight need
   `AR_HARNESS_ROOT`.
7. **The runner accepts the real spec and the publication plan.**
   - **`bind()`:** run in-process on the real spec bytes, with only the
     hostname, checkout-location and git calls stubbed, it passes:
     limits, artifact digests, the `check_same_host_proposer` placement
     guard, the fixed a01 bindings and the roster digest.
   - **`authorize()`:** the reviewer built a local-only, never-pushed
     simulated publication commit and ran the unmodified function against
     it. The commit was origin/main merged with this tip (a fast-forward),
     plus the note copied to `paperc_digits_e2_pilot_a03_20261202.md`
     with approved/signed/review digest filled, a stub review carrying
     the three lines, and a `R1-PAPERC-E2-A03-LAUNCH` row with the note
     digest. `authorize()` passed.
   - **Against current origin/main:** it fails closed, because the note
     is not published.

   The simulation's worktree was removed.
8. **The prose does not contradict the PLAN rows.** No pre-approval is
   claimed. The note says launch follows "independent acceptance and the
   separate author signature", and its publication step fills
   `approved: true` only at publication. Host, account, L40S lease,
   loopback port, caps, roster and seed keys, not-pooled status and
   Paper B priority all agree with `R1-PAPERC-E2-A03-DEEPTHOUGHT2`. The
   watcher CLI flags in the note exist in `e2_route_watch.py` and match
   the attempt-6 watcher command line.
9. **(Observation) The runner and its review are not yet on main.**
   `b4f14a2b` is not an ancestor of origin/main, and the runner bytes
   and `PAPERC_DIGITS_E2_A03_RUNNER_REVIEW_20261202.md` exist only on this
   branch. `authorize()` requires both, so the branch must be merged to
   main with the note, spec, this review and the preflight binding before
   the launch row. This matches the note's publication plan. The runner
   review's content was taken as an accepted input. It was committed by
   the authoring worker (`11a8604fa`), and its original reviewer artifact
   was not independently re-read here.
10. **(Observation) The four runner lines in the preflight binding were
    written by the note author, not by Compute or R4.** Attempt 6 ran at
    code `3db387b7` and against no a03 spec. Its watcher and entry digests
    are identical to the spec pins, and the runner changes after
    `3db387b7` were not exercised by the synthetic preflight. This review
    is the independent acceptance of those lines. The binding states
    that the synthetic receipt is historical, and that the live label-free
    preflight under the production receipt is still required.
11. **(Observation) The a02 STOP and seal-receipt digests are not on
    main.** The note's prose digests (`41b5f4b8…`, `4822823a…`) and its
    a02 STOP link resolve only at `5cc8384ee`, which is on
    `coord-compute-report-*` branches. a02's 1/1 consumption is
    independently on main in `R1-PAPERC-E2-ROUTE-KEY-B`, so the caps
    stand. The runner does not check these digests. Compute should verify
    the a02 seal against them before dispatch, as the note requires.
12. **(Observation) The server binary is identical to a02's, but the
    library set is not.** `server_sha256` equals a02's (same build
    `620d2225c`), and `server_libraries_sha256` differs (`88cf04cd…`,
    host-specific). That is consistent with the attempt-6 capture and
    allowed by the runner's placement set. The decision row pins
    model and inference settings, which are unchanged.

## What was checked

- **Tree and history:** worktree at `origin/local-20261202-07-e2-a03-exact-note`;
  `git rev-parse HEAD` = `dedd2e04315c920e1c62eb8b07073daeec5217da`;
  `git diff --stat origin/main...HEAD` (6 files).
- **Digests:** `shasum -a 256` of the spec, the preflight binding and
  every cited evidence file; spec artifact digests against the tip and
  against `origin/main`.
- **Spec diffs:** a03 against the a02 spec and the a01 spec on main.
- **PLAN rows on main:** `R1-PAPERC-E2-A03-DEEPTHOUGHT2`,
  `R1-PAPERC-E2-ROUTE-KEY-B` and `R1-PAPERC-E2-PILOT-REISSUE-LAUNCH`.
- **Runner:** `e2_pilot_run.py` constants, `bind`, `authorize`, `run`
  and `paths`, plus `audit._key_block` and `_published_bytes_ref`.
- **Preflight evidence:** attempt-6 SHA256SUMS, `RESULT.json` captures,
  `server_ps.txt`, `procs_at_ready.txt`, `preflight6.log`, and the R4 verdict
  and addendum.
- **Tests and simulation:** the pytest run above; the in-process `bind`
  check and the simulated-publication `authorize` check.

No note, spec, preflight or code file was edited. No host was contacted.
