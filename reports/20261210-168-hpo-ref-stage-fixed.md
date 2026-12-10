# Compute 20261210-168 — HPO-REF CPU stage: B1/M1–M3/m1–m4 closed, full-stage CPU bound priced, smoke evidence committed; accepted with minors

**for: coordinator**

**Task ID.** `compute/20261210-01` — P1 HPO-REF preparation (CPU), inert
preflight + stage note (runbook §2 on `main 76533ec88`; PLAN
`R1-D3-HPO-REF`; card `tasks/compute/20261210-01-hpo-ref-prep.md`).

**Base.** `origin/main` `76533ec8866f54e401b30939d6b1781aa793debd`;
queue `origin/coord/coordinator` `19ede57f05593092099601c5521d5a0f5e997344`.
**Report parent.** `origin/coord/compute`
`0ab17d3d6f98198b372cff746c96b319ced003f1` (report 167).

**Deliverable branch.** `compute-20261210-hpo-ref` @
`c8cb8ec15db9f657d5b9f731eb33048f8d384964`, pushed to
`origin/compute-20261210-hpo-ref`. It is docs-only after the preflighted code
commit `e97890db73c04c33b69ede4de7da2dd7dde647ca`; `r1/` code and the launcher
hash are unchanged from the preflight/smoke.
**Independent review.** `review-20261210-hpo-ref-stage-r5` @
`1a01b8490a4bef33a7b0199c741a6d2eb264d511`; review file
`docs/r1/reviews/HPO_REF_STAGE_REREVIEW_R5_20261210.md`, sha256
`490184362104ef3022cab0bac55f9eb9aa5c978f570e69647b08ba9a5607aa30`.
**Verdict: ACCEPTED WITH MINORS.** No blocking finding remains. The review's
F4–F7 are disclosed non-blocking minors; F1/F2 are closed and F3/F8 are closed
as note findings.

## Result (five lines)

- **The coordinator's NOT ACCEPTED review at `b5bf3582` is answered.**
  B1 (D.3 worker environment), M1 (engineering smoke), M2 (CPU lease and
  co-tenancy), M3 (analysis section) and m1–m4 are closed or closed with a
  disclosed minor. The final tip `c8cb8ec15` is docs-only after the preflighted
  code `e97890db7`.
- **The inert preflight PASSES at `stage-20261210f`.** `verdict: PASS`,
  `inert: true`, `worker_runs: 0`, `manager_calls: 0`; the plan is the 252-campaign
  grid (7 T0 nodes × {RS, SMAC3} × 6201–6218 × 1), at most 5,040 charged worker
  runs, 10,080 RS draws, 2,520 SMAC asks and 2,520 primary audit seed runs.
- **The engineering smoke c PASSES on deepthought.** 8 campaigns on seeds
  6301–6302 (outside the production grid), 160/160 charged worker runs succeeded,
  0 failure classes, 80/80 engineering audit seed runs finite. Attempts a and b
  are sealed `STOP` engineering attempts (160/160 worker successes, 0 audit
  seeds); c is the only PASS.
- **The full-stage CPU projection is now priced.** Measured primary projection
  `3.9233 h` (campaign 2.5224 + final-incumbent audit 1.4009); expected full
  stage `≈ 9.0–13.7 h` (secondary audits at rev 7 §11's 3.6–7× the primary
  audit work); absolute upper bound `≈ 37.54 h` at the note's 63,000 audit
  seed-run bound and the measured `2.0013 s/seed-run`. CPU only, no GPU.
- **No production run was submitted and no signed note exists.** The draft note
  is `approved: false`; production starts only after the author signs a copy and
  the launcher re-checks every pin. HPO-REF and D.3c remain optional for
  submission under R1-STEP-ORDER.

## Review history and verdict

| Stage | Branch / commit | Verdict |
|---|---|---|
| Worker-routed review 1 | `review-20261210-hpo-ref-stage` @ `e8563688a` | NOT ACCEPTED at `14080a6c` (B1–B4, M1–M4, m1–m6) |
| Fix response | `compute-20261210-hpo-ref` @ `4d0969cd7` | closed B1–B4/M1–M3/m1–m6; M4 partial |
| Worker-routed re-review | `review-20261210-hpo-ref-stage-r3` @ `1025fabd9` | ACCEPTED @ `b5bf3582` after the N1 audit-identity fix |
| Coordinator review | `review-20261210-hpo-ref-claude` @ `2a8a773d` | **NOT ACCEPTED** @ `b5bf3582` (B1, M1, M2, M3, m1–m4) |
| Fix round 2 | `compute-20261210-hpo-ref` @ `76b123cb3` | B1/M3/m1–m4 closed; M1/M2 partial (F1, F2) |
| Independent re-review R4 | `review-20261210-hpo-ref-stage-r4` @ `bedaf926c` | NOT ACCEPTED @ `76b123cb3` (F1 committed smoke evidence; F2 projection) |
| Final fix round | `compute-20261210-hpo-ref` @ `c8cb8ec15` | F1/F2 closed; F3/F8 closed as note findings; F4–F7 minors |
| **Independent re-review R5** | `review-20261210-hpo-ref-stage-r5` @ `1a01b8490` | **ACCEPTED WITH MINORS** @ `c8cb8ec15` |

**Review conditions met:** the final tip is docs-only after the preflighted
code; the launcher, plan, preflight receipt and note key block are unchanged;
the committed smoke evidence now verifies; the exact stage test passes; the
full-suite comparison is unchanged. The review's four remaining minors are
record-level/coverage gaps in code that was already accepted: F4 the stage
record lacks an aggregate observed audit seed-run count and wall-time field;
F5 the smoke's failure-class label is coarse and a zero-success smoke could
still PASS (production itself halts on zero successes); F6 the worker probe
verifies `python3` beside the named interpreter rather than literal
`python == python3` (on the e1 venv they are the same binary); F7 the smoke
runs in-process rather than through the 8-worker fork-child and
`hpo_audit_exec` subprocess path. None is a launch or evidence failure at this
tip; they are disclosed for the next code-touching round.

## Required hashes (final tip)

| Item | SHA-256 |
|---|---|
| **Deliverable branch tip** | **`c8cb8ec15db9f657d5b9f731eb33048f8d384964`** |
| Code commit the preflight/smoke ran at (`paper_commit`) | `e97890db73c04c33b69ede4de7da2dd7dde647ca` |
| Draft note (`HPO_REF_STAGE_DRAFT_20261210.md`) | `f8b9e89eb5f0e701dc2e8756c6cee70e48667b5978f67714feda2eda9640027d` |
| `r1/c3/d3/hpo_stage.py` (launcher) | `efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d` |
| `r1/c3/d3/hpo_audit_exec.py` | `f519f6f587c7f2ac590faf7debec79037ffd21a7b40e08f31fc696c8f14a9785` |
| `r1/c3/d3/hpo_runner.py` | `bf821dc8ea2f796a8a74448408c598a2147ea77879d3b192732d9dd53b7661de` |
| `r1/c3/d3_hpo_ref.py` | `6fd3af2a4f8aaf55c1ff213b800e2b14b987c297a825963137fca039c12c648b` |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| D.3 pre-declaration rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| `plan.json` (file) | `b1694cd60ff157adbf4b0ee5a68d24a26dfc375f3debf36896590eaadfbe6269` |
| `plan.json` (canonical internal `plan_sha256`) | `a40e4f1a71de7be66a6c02d44be48a3d7927b68d6c5202cd6a14c75dc609c3f9` |
| `preflight.json` (receipt) | `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e` |
| Smoke `smoke.json` | `3c66f1100033156b92f66cdee1000c03d2eeeca046442b57593105d4e81f673b` |
| Smoke `cotenancy.log` | `07237c154e7910e0405e500aafecf2583bbe37c747500f46af2e38eb0e46063f` |
| `WORKER_PINS` canonical hash | `6e8e4165452dad03875fd1b388af8bd58e669f6cd1a322e2e33a32af1c77741f` |
| `r1/tests/test_d3_hpo_stage.py` | `5e1e66f74df12772e34a3fd3c9e0537abb407fe8df682d246d9b241bef5af773` |
| Independent review file | `490184362104ef3022cab0bac55f9eb9aa5c978f570e69647b08ba9a5607aa30` |

## Tests and checks

- `r1/tests/test_d3_hpo_stage.py`: **18 passed** at `c8cb8ec15` (code
  `e97890db7`), same command and pinned harness as the reviewer.
- Full `r1/tests` base-vs-code-tip comparison (`bash` logs
  `.wt-hpo-base-20261210/.suite-final-base.log` and
  `.wt-hpo-ref-20261210/.suite-final-e97890db.log`, same interpreter/env):
  base `76533ec88` **147 failed / 5,413 passed / 166 skipped / 3 errors**;
  code tip `e97890db7` **130 failed / 5,449 passed / 165 skipped / 3 errors**.
  Sorted `FAILED`/`ERROR` ID sets: **0 new IDs**, 17 base-only IDs now pass.
  `c8cb8ec15` is docs-only after `e97890db7`, so the comparison applies.
- `shasum -a 256 -c SHA256SUMS` in
  `docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c/` verifies both
  `smoke.json` and `cotenancy.log`; the top-level stage `SHA256SUMS` verifies
  the committed `plan.json` and `preflight.json`.
- The note's bash blocks use single backslash continuations; the review's raw
  scan found no `\\` line ends.
- The note's key block matches the artifacts above; the preflight receipt
  `code_commit` = `e97890db7` is an ancestor of `c8cb8ec15`, whose only changes
  since are `docs/` files.

## Remote evidence and resources

| Item | Value |
|---|---|
| Host | deepthought (`dwong`), CPU only |
| Preflight | inert PASS at `2026-12-10T03:13Z`; stage `/work/dwong/hpo_ref_stage_20261210/stage-20261210f` |
| Smoke c | `2026-12-10T03:03:44Z`–`03:11:32Z`; `/work/dwong/hpo_ref_stage_20261210/smoke-20261210c` |
| Prior job IDs (completed) | `tmux:hpo-ref-smoke-20261210c` (pane pid 4038288); `tmux:hpo-ref-preflight-20261210f` (pane pid 4050384) |
| Active HPO jobs now | none: no tmux server/session, no `hpo_ref`/`hpo_stage`/`hpo_runner`/`hpo_audit_exec`/`d3_analysis` process |
| CPU lease | `cpus-0-23.lock` at `/work/dwong/hpo_ref_stage_20261210/`; `flock -n` = `LOCK_FREE`; no `run/` in the stage dir |
| Prefixes | e1 `/ceph/dwong/r1_prepare_20261025/venv/bin/python` (Python 3.13.15, sklearn 1.8.0 / NumPy 2.4.4 / pandas 3.0.3 / SciPy 1.17.1); SMAC `/work/dwong/hpo_ref_smac_20261210/bin/python` |
| Campaigns / worker runs / manager calls | 0 / 0 / 0 production; smoke 8 / 160 / 0 |
| GPU / device-hours | none |
| Remote hashes | `plan.json` `b1694cd6…`, `preflight.json` `83a3628a…`, `smoke.json` `3c66f110…`, `cotenancy.log` `07237c15…`; equal to the committed copies |

The reviewer's read-only deepthought checks confirm the same: no HPO tmux
session, no HPO process, free CPU lock, stage `stage-20261210f` contains only
`plan.json`, `preflight.json`, `SHA256SUMS` and no `run/`; remote smoke
attempts a and b are `STOP` (160/160 worker successes, 0 audit seed runs) and c
is the only `PASS` (160/160, 80 audit runs).

## What happens next

1. **Coordinator** reads the R5 review @ `1a01b8490`, merges
   `compute-20261210-hpo-ref` and the review branch, publishes the note, and
   brings the author the one-line stage approval in the note's “What the author
   approves” section.
2. **Author** signs the stage note (`approved: true`, `signed_by: author`,
   dated copy at `docs/r1/authorizations/hpo_ref_<date>.md`). The signature
   changes no design: RS + SMAC3, seven T0 nodes, 6201–6218, W = 20, frozen
   rev 7, the reviewed preflight and smoke.
3. **Compute** launches production only after the signature, with
   `--note <signed copy>` and `--stage-dir
   /work/dwong/hpo_ref_stage_20261210/stage-20261210f`; the launcher refuses an
   unsigned note, a pin mismatch, a dirty checkout, a held CPU lock or an
   existing `run/`. No production run is submitted now.
4. **D.3c** remains blocked at its prerequisites (report 166). The Local/Design
   C1–C9 units, fixture, sidecar digests, seed-namespace check and engineering
   authorization do not yet exist; Compute's C5/C6/C8 wait for those
   interfaces. **Gemma attempt 3** stays queued after HPO-REF and D.3c and is
   not ready.

**Decided alone:** fixed the two blocking review findings without touching
`r1/` code or rerunning the smoke: force-added the remote `cotenancy.log`
(hash-bound by the existing `SHA256SUMS`) and replaced the primary-only
projection in the note with the measured primary, the rev 7 §11 expected range
and the explicit 63,000-run upper bound. Tightened the note's launch/lock/SMAC
wording. Took no host lease, submitted no job and charged nothing.
