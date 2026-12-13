# Independent review — compute/20261213-03

**Reviewer.** Fresh review subagent `review-03` (independent; did not author this
deliverable). **Date/time UTC.** 2026-12-13T05:22Z (host captures
05:14–05:22Z). **Commit reviewed.**
`b308e0dc30dd3aa5145da425c639b9df027126c5` (parent `a6907119b`), branch
`compute-20261213-03-d3c-readiness`. **Base.**
`3ffd580ca25a64aea89df784c8c176f1d5aa77a3` (`origin/coord/compute`); task card
`origin/coord/coordinator` `9fb6e2b03`; published `origin/main` `9e44891ca`.

## Verdict

ACCEPTED WITH MINORS

The substance survives independent checking: the diff is report-only, the
evidence hashes verify, every sampled pin matches the published/base bytes, the
two TASL staging roots are at the stated commits/trees and clean, today's TASL
card/lease/tmux snapshot still matches, the two blockers are real, and no
launch/lease/server/job/attempt was found. The minors are documentation and
M9-procedure inconsistencies, including one stale X2 hash in M9; they must be
fixed before the M9 procedure is used, but they do not invalidate the readiness
conclusion or the authoritative launch-card row.

## Checks

1. **PASS — Diff scope.** `git diff --name-status 3ffd580ca..b308e0dc3` returns
   exactly 11 `A` entries, all under `reports/20261213-03-d3c-launch-readiness*`.
   `git merge-base 3ffd580ca b308e0dc3` = `3ffd580ca`; `git rev-list --count`
   = 2; `git diff --check` clean. No code, journal, protected file or other path
   changed.
2. **PASS — Evidence integrity and coverage.**
   `shasum -a 256 -c reports/20261213-03-d3c-launch-readiness/evidence/SHA256SUMS`
   → 9/9 `OK`. The manifest covers all 8 evidence files plus
   `LAUNCH_CARD_DRAFT.md`; no evidence file is missing and there is no extra
   unlisted evidence file.
3. **PASS — Published pins.** `git show 8d7b1a3e:<path> | shasum -a 256`:
   smoke spec `7db7efe3…`, `DEPLOYMENT_PINS.json` `8f507a54…`, arms-frozen
   `4818c70b…`, A1/A2 constants `6cb2199b…`, fixture `SHA256SUMS` `bcc3a240…`,
   A5 host config `bb0c7251…`; all 13 module hashes in predeclaration §3.3
   match exactly (including `d3c_runner` `6cdd7e86…` and `d3c_audit`
   `dc7493f2…`). `origin/main` has the same bytes for these paths.
4. **PASS — Launch-unit pins.** `git show 3388f7471:r1/c3/d3c_smoke.py |
   shasum -a 256` = `d44cb10f…`; `d3c_control.py` = `9fe873d4…`;
   `d3c_runner.py` = `e71b2948…`; fixture `SHA256SUMS` = `8b1840a5…`.
   `git show 3d008a853:docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md | shasum -a 256`
   = `62a9431d22822b35f8d986d7b608dcc025746f45baa2571851920bbe0ce3c657`;
   the X2 draft at `ca52f5b18` hashes `56ccbbe5…`. The report's final-draft/X3
   claims are correct.
5. **PASS — Staging on both TASL hosts.** `ssh tasl2`/`ssh tasl7`
   `git -C /home/dowling/r1_tracks/d3c_smoke_20261213a/{paper,harness}
   rev-parse HEAD HEAD^{tree}; git -C … status --porcelain=v1 --untracked-files=no`
   → paper `8d7b1a3e`/`671e3c26`, harness `100dd560`/`43d9078b`, detached,
   `dirty=0` on both. `harness_static` = `0af0a49c`, detached, clean, on
   TASL-2 only. `find …/paper/r1 …/harness/src -name __pycache__` → 0;
   `_to_delete/import-pycache-20261213` contains the 12 moved `__pycache__`
   directories. No untracked files in either checkout.
6. **PASS — TASL host/card readiness still matches the snapshot.**
   `ssh tasl2 'nvidia-smi --query-gpu=uuid,memory.used,memory.free,utilization.gpu,driver_version --format=csv,noheader'`
   → `394 MiB`, `23,654 MiB` free, `0 %`, no compute
   apps, driver `580.196.11`. `ssh tasl7 …` → `12,512 MiB` used, `11,561 MiB`
   free, one app PID `3123163` (`tianyu`, `12,454 MiB`), driver `580.196.07`.
   `tmux ls` → no server on either host. `/proc/locks` inode mapping → all five
   `r1_locks/*.lock` FREE on both hosts. `condor_q -submitter dwong` on
   `deepthought` → 0; one foreign job `760341.0` running. Clock recheck:
   TASL-2 +44 s against the Mac and `NTPSynchronized=no`; TASL-7 NTP-synchronised.
7. **PASS — A3/A5 artefact blocker.** `ssh tasl2` checks:
   `…/d3c_smoke_20261213a/artefacts`, `artifacts`, `a3_artifacts`,
   `a5_artifacts`, `paperb_arms_frozen*` and the corresponding
   `…/artefacts/out/…/attempt-02/stage_s/best/manifest.json` are all absent;
   no `*predict-only*` path exists under the staging root. `ssh ada_server
   sha256sum …` rehashes the six named artefacts exactly (`0f54e1ae…`,
   `dcc60720…`, `395c313d…`, `df9271c8…`, `6783cfd2…`, `51dc1879…`),
   `du -sh` = 1.4G, and the P.4 pin in the staged paper is `5b2f9da7…`,
   matching `DEPLOYMENT_PINS.json`. The sealed `a5-predict-only/` tree exists on
   Ada but no copy of it exists on TASL-2. The A5 base 13/13 files on TASL-2
   also rehash exactly against `DEPLOYMENT_PINS.json`.
8. **FAIL (minor, M9 documentation) — M9 executability.** The commands and
   expected values are mostly right, but M9 contains a stale X2 hash, points at
   a non-existent `launch/` tree, and lists two validator fields incorrectly
   (Findings 1–4 below). The driver's own X3 validator, not M9's prose, is
   authoritative, and the report/launch-card launch-commit row names the final
   draft correctly.
9. **PASS (minor gap) — M8.** `evidence/m8_gpu_hours.md` derives the worker
   interval from the sealed terminal `lease_held_seconds`
   (`git show 3388f7471:r1/c3/d3c_smoke.py | grep lease_held_seconds` confirms
   the field at the PASS and STOP paths), adds the external proposer
   `gpu-lease.json` interval, starts each attempt at zero, sums both cards
   across attempts, and treats 6.2 GPU-h as reporting-only. The only gap is that
   the external `flock` holder is described but not supplied (Finding 10).
10. **PASS (minor stale label) — Launch-card draft covers the five requested
    items.** `grep -n` against `LAUNCH_CARD_DRAFT.md` confirms: fresh attempt
    root and output root outside every checkout (lines 44–45); launch-commit
    rule (line 13, with final draft `62a9431d` on `3d008a85` and X3
    `3388f747`); stop rules (lines 73–84); required smoke-report contents,
    including per-campaign worker success/execution counts (lines 86–98); and
    pins/placement/pre-launch gates. No `56ccbbe5` hash is present. Line 105
    still says “X2” as a stale label (Finding 6).
11. **PASS — No hidden launch/attempt.** `ssh tasl2`/`tasl7`: no `attempts`,
    `launch`, `runs`, `outputs` or `lease` directory under the staging root; no
    `d3c`/`smoke`/`llama-server` process (`ollama serve` on TASL-7 is foreign
    and not Paper B); no tmux server; all five locks free; TCP/8095 closed from
    TASL-2 and on TASL-7 localhost. `condor_q -submitter dwong` = 0. The active
    Compute journal `round.json` has no `20261213-03` or `d3c` string (0
    matches); the diff contains no repository journal file. I took no lease, started
    nothing, and wrote nothing on any remote host.
12. **PASS — Card/draft/review provenance.** `git cat-file -t` resolves
    `90b3197e`, `e06a6d6f`, `9fb6e2b03`, `3388f7471`, `3d008a85`, `8d7b1a3e`;
    `AUTHOR.md` item 2 on `9fb6e2b03` marks the D.3c smoke signature READY and
    names final draft `62a9431d` on `3d008a85`; the final draft still has
    `approved: false`. The task card's five requirements are all addressed.

## Findings

### Blocking

None. The two substantive blockers in the report are correctly identified and
outside this card's authority: (1) the frozen A3/A5 artefact root is absent on
TASL-2; (2) the TASL-7 proposer card is occupied by a foreign process. No false
pin, no code change, and no hidden launch was found.

### Minor (non-blocking; fix before the M9 procedure / launch card is used)

1. **M9 still binds the superseded X2 draft.**
   `evidence/m9_prelaunch.md:5-6` says `L` includes “the X2 draft
   `56ccbbe5`”; the final draft is `62a9431d` on `3d008a85` (verified above).
   `evidence/pin_hashes.txt:26` also records only X2 `56ccbbe5` and no final
   draft hash. **Fix:** replace the M9 clause with “the final draft `62a9431d`
   on `3d008a85`”; add the final-draft hash to `pin_hashes.txt`; regenerate
   `SHA256SUMS` and re-run `shasum -a 256 -c`.
2. **M9 points at a `launch/` tree that does not exist.**
   `evidence/m9_prelaunch.md:31-33,85-86` hard-codes
   `/home/dowling/r1_tracks/d3c_smoke_20261213a/launch/{paper,harness,base}`.
   The verified staging root has `.../paper`, `.../harness` and
   `.../harness_static`, and `test -d .../launch` is false on both TASL hosts.
   **Fix:** either use the staged paths or add the exact clone/worktree step
   that creates `launch/paper`, `launch/harness` and `launch/base` from the
   pinned commits before running §A/§B.
3. **M9's fixture-lane field list omits required fields.**
   `evidence/m9_prelaunch.md:141-145` says each lane carries `command`,
   `harness_commit`, `passed`, `skipped`, `log_path`, `log_sha256`. The X3
   validator (`r1/c3/d3c_smoke.py` around lines 533–557) additionally requires
   `name` (`static`/`launch`) and `pass: true`, and reads `passed` separately.
   **Fix:** list `name`, `command`, `harness_commit`, `pass: true`, `passed`,
   `skipped`, `log_path`, `log_sha256`, plus the final
   `<N> passed in <seconds>s` line.
4. **M9's provider-call notation is not the tool's JSON shape.**
   `evidence/m9_prelaunch.md:53` shows
   `per_call_provider_calls: [(2, 79001), (3, 79001)]`; the tool writes a list
   of objects and the validator reads `call_index`/`instance_seed`.
   **Fix:** show
   `[{"call_index": 2, "instance_seed": 79001}, {"call_index": 3, "instance_seed": 79001}]`.
5. **Attempt-root scheme is inconsistent.**
   `LAUNCH_CARD_DRAFT.md:44-45` uses `<launch_id>/attempt-<n>`;
   `evidence/m8_gpu_hours.md:50` and `evidence/m9_prelaunch.md:33` use
   `attempts/<launch_id>-attempt-<n>`. **Fix:** choose one scheme and use it in
   the card, M8, M9 and the receipt paths.
6. **Launch-card draft retains a stale “X2” label.**
   `LAUNCH_CARD_DRAFT.md:105` says “`L` exactly the X3 + S3 + X2 merge”; the
   authoritative row at line 13 correctly names the final draft. **Fix:**
   replace `X2` with `final draft (62a9431d)` so the next-round check matches
   the launch rule.
7. **Report says the launch units are “not in the base”.**
   `reports/20261213-03-d3c-launch-readiness.md:99-101`: `d3c_runner.py`
   (`6cdd7e86…`) and the fixture `SHA256SUMS` (`bcc3a240…`) do exist at the
   base and are replaced by `e71b2948…`/`8b1840a5…`, while `d3c_control.py`,
   `d3c_smoke.py` and `e1_record.json` are additions. **Fix:** say the launch
   commit replaces two files and adds three, rather than “not in the base”.
8. **Report references a non-existent review section.**
   `reports/20261213-03-d3c-launch-readiness.md:43-44` says the independent
   review verdict is in `## Independent review` below, but the report has no
   such section. **Fix:** point to
   `reports/20261213-03-d3c-launch-readiness/REVIEW.md`, or remove the sentence
   until a review section exists.
9. **Rehearsal results are not retained as evidence.**
   `reports/20261213-03-d3c-launch-readiness.md:40-41,147-148` claims
   `5 passed in 0.35s` and an import-smoke PASS, but no pytest log, exit code,
   or hash is committed. The 5-test count is structurally consistent (4 test
   functions, one parametrized over two modes), but the numeric result is not
   independently reproducible from the deliverable. **Fix:** commit
   `evidence/static_fixture.log` (and an import-smoke log) with hashes and add
   them to `SHA256SUMS`, or label the result as an unretained rehearsal rather
   than evidence.
10. **M8 proposer holder is described but not supplied.**
    `evidence/m8_gpu_hours.md:18-31,60-61` requires
    `<attempt>/proposer/gpu-lease.json` and an external `flock` holder, but no
    executable holder/command is provided; the per-attempt script throws if the
    file is missing. **Fix:** add the exact holder command/script (lock path,
    JSON fields, start/end handling) or point to the reviewed launcher that
    writes it.
11. **Snapshot drift at recheck (not a report error, but must be stated).**
    - `reports/…md:33-34,55` say Ada has no
      card with zero foreign processes. At 05:18Z Ada GPU 0 was empty
      (5 MiB used, 0 compute apps), versus 8,754 MiB/98 % at capture. This is
      time drift; placement remains TASL-2/TASL-7, but the “no Ada Q6(a)”
      conclusion should be dated to the capture.
    - `reports/…md:79` / `evidence/staged_checkouts.txt:23` say TASL-2 size
      546 MB; `du -sm` now gives 559 MB (paper 516 + harness 29 +
      harness_static 13 + `_to_delete` 2). TASL-7 is still 544 MB. Clarify
      whether the number is the base checkouts only or includes
      `harness_static`/residue.
    - `reports/…md:48` says the capture window is `04:47–05:02Z`;
      `evidence/model_sidecar.txt:1` says `05:01–05:04Z`. State
      `04:47–05:04Z`.

## Limitations

- No GPU was used, no remote host was written to, no lease was taken or
  released, and no server/tmux/job was started. I therefore could not rerun the
  static fixture or import smoke on TASL-2. Locally, Python is 3.14 (the fixture
  goldens cover 3.11–3.13), torch is absent, and harness commits `0af0a49c`/
  `100dd560` are not in the local harness clone, so the `5 passed in 0.35s`
  claim is **NOT-CHECKED** rather than reproduced.
- `portal_zhixu` did not resolve from this sandbox; I used the `tasl2` SSH
  alias, which identifies as `TASL-2` (the same host named in the task).
- I did not read the sealed `a5-predict-only/` contents. I verified only that
  the Ada source tree exists (name-only) and that no `a5-predict-only` path or
  artefact root was copied to TASL-2.
- I did not inspect the coordinator's private worktree or any journal outside
  the repository. I checked the active Compute `round.json` and the repository
  diff; both have no event for this task.
- Launch-time behaviour (the actual `L` tree, final-fixture/matched-suite
  receipts, and server/runtime binding) cannot be verified because `L` does not
  exist yet. M9 is reviewed as a procedure, not executed.

## Review SHA256SUMS note

I did not alter any evidence file, `SHA256SUMS`, the report, or
`LAUNCH_CARD_DRAFT.md`. Before writing this review,
`shasum -a 256 -c reports/20261213-03-d3c-launch-readiness/evidence/SHA256SUMS`
returned 9/9 `OK`. The only new file is this `REVIEW.md`; I did not add it to
`SHA256SUMS` (that would modify the evidence manifest). No hashes are invented:
all hashes quoted above were observed with the commands shown, and the only hash
I report that is not in the manifest is the SHA-256 of this review file,
reported in the review hand-off message.
