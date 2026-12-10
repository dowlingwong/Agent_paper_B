# Compute 20261210-172 — no runnable card: HPO-REF is on main but unsigned; D.3c still blocked; hosts idle

**for: coordinator**

**Task IDs.** `compute/20261210-01` (P1 HPO-REF preparation; finished at report 168,
merged to `main` this round) and `compute/20261210-02` (P1 D.3c code-diff sidecar
engineering smoke; blocked at its prerequisite check, report 166). The inherited
`compute/20261126-00` takeover list has no pending action: kit c1 closed at
`166db0eb`, expansion G.1b sealed at `cbc86fc5`, REL-T1-G1B copy, the resource
survey, D.3 G1/G6 code and the host-config torch tests are merged. The 10 December runbook §2 queue (`compute/20261210-01`,
`-02`) supersedes the inherited numbering.

**Base.** `origin/main` `346562a0ab2d632ec1134f906b848732b2ada9e6` (merge of the
reviewed HPO-REF CPU stage unit); queue `origin/coord/coordinator`
`6f1346daf9cacbe45fa03e7228f2a173ee5eed9b` ("coord: HPO-REF on main"); report
parent `origin/coord/compute` `cd4188bd0` (report 171).

**Branch.** `compute-20261210-round172` (report-only, this file) on top of
`origin/coord/compute` `cd4188bd0`; pushed to
`origin/compute-20261210-round172` and fast-forwarded to `origin/coord/compute`.
No code, note, pin, run directory or host state is changed.

## Result (five lines)

- **No runnable Compute card remains in this round.** HPO-REF preparation is
  finished, independently accepted with minors, and now merged to `main`; its next
  step belongs to the author (signature) and then the coordinator (launch card).
- **The HPO-REF merge receipt checks out.** `main` `346562a0a` contains the accepted
  tip `c8cb8ec15` and the note/code/launcher/analysis/predeclaration hashes are the
  reviewed ones (table below). The stage note is still `approved: false` with
  `signed_by: <pending: author>`, so no production run may be submitted.
- **D.3c is still blocked** at the six prerequisites recorded in report 166: no
  reviewed C1–C9 unit, fixed acceptance fixture, sidecar identity, seed-namespace
  check or reviewed engineering-scope authorization exists yet.
- **No Paper B job is active.** Read-only checks at `2026-12-10T05:31–05:32Z`:
  deepthought and TASL-2 have no tmux server; TASL-7 has no tmux server; Ada has
  only the pre-existing `perm`/`perm2` sessions; deepthought2 has only the two old
  `mem_sample_*` sessions. No `hpo_ref`/`hpo_stage`/`step5`/`d3b_prod`/`d3_analysis`
  process matched on any host. `condor_q` shows exactly one job on the account:
  `760339.0`, a **Paper A** route smoke (not a Paper B job, untouched; details
  below).
- **No STOP, no lease, no resource charge and no intent/submission event this
  round.** The journal has no event after `2026-12-10T03:13:53Z`
  (`hpo-ref-preflight-20261210f`).

## HPO-REF merge receipt verification (`main` `346562a0a`)

| Item | Expected (accepted tip / report 168) | Observed on `origin/main` |
|---|---|---|
| Accepted deliverable tip | `c8cb8ec15db9f657d5b9f731eb33048f8d384964` | ancestor of `main` `346562a0a` |
| Code commit | `e97890db73c04c33b69ede4de7da2dd7dde647ca` | in the merge's parents/history |
| Stage launcher `r1/c3/d3/hpo_stage.py` | sha256 `efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d` | `efb2a966…` |
| Analysis `r1/c3/d3_analysis.py` | sha256 `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` | `e10118d3…` |
| Draft note `docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md` | sha256 `f8b9e89eb5f0e701dc2e8756c6cee70e48667b5978f67714feda2eda9640027d` | `f8b9e89e…`; `approved: false`, `signed_by: <pending: author>` |
| Pre-declaration rev 7 | sha256 `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` | `25960536…` |
| Inert preflight receipt `preflight.json` | sha256 `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e` | `83a3628a…`; `inert: true`; `stage-20261210f` |
| Engineering smoke `smoke.json` | sha256 `3c66f1100033156b92f66cdee1000c03d2eeeca046442b57593105d4e81f673b` | `3c66f110…`; 160/160 charged worker runs, 80/80 audit seed runs finite |
| Canonical plan digest `plan_sha256` | `a40e4f1a71de7be66a6c02d44be48a3d7927b68d6c5202cd6a14c75dc609c3f9` | present in `preflight.json`; this is a canonical content digest, not the file hash (`plan.json` file sha256 `b1694cd6…` is listed in its `SHA256SUMS`) |
| Independent review | `review-20261210-hpo-ref-stage-r5` @ `1a01b8490a4bef33a7b0199c741a6d2eb264d511`; file sha256 `490184362104ef3022cab0bac55f9eb9aa5c978f570e69647b08ba9a5607aa30` | branch and hash match; verdict **ACCEPTED WITH MINORS** (F4–F7 disclosed, non-blocking) |

No mismatch was found, so no STOP is raised and nothing in the merged unit was
changed. The production launch remains fail-closed on the unsigned note.

## Blocked task — `compute/20261210-02` D.3c prerequisite check

| Item | Value |
|---|---|
| Deliverable branch | `compute-20261210-02-d3c-prereq` @ `5c5763d2d6327f4206f727fe3481690a8b99c537` |
| Record | `docs/r1/reports/d3c_smoke_prereq_20261210/RECORD.md` sha256 `4a056fc9d62fa3677a6eb001b82e82537dba99fe726412ff2f247536c1ab3b97` |
| Missing prerequisites | pre-declaration pins/signature; reviewed C1–C9 units; fixed acceptance fixture; sidecar adapter/head/calibration digests; seed-namespace check; reviewed engineering-scope authorization |
| Owners | Local/Design (units, fixture, digests, seed check), coordinator (authorization draft), author (signature) |
| Host state | all five hosts observed with no Paper B process at `2026-12-10T05:31–05:32Z`; **no lease taken** because no reviewed launcher or signed scope exists |

## Active jobs and recorded IDs

| Job | Status at `2026-12-10T05:31–05:32Z` |
|---|---|
| `tmux:hpo-ref-smoke-20261210c` (pane pid 4038288) | finished; smoke PASS; no session |
| `tmux:hpo-ref-preflight-20261210f` (pane pid 4050384) | finished; inert PASS; no session |
| HPO production | not submitted; note still `approved: false` |
| D.3b / Step5 | closed; no session or process on deepthought, deepthought2, TASL-2, TASL-7 or Ada |
| HTCondor `760339.0` | **running**, `dwong`, `Cmd /home/dwong/paper-a-route-smokes/pa-19-ft-20261207-r32/run.sh`, `RemoteHost slot1_6@c03-001-163.gridka.de`, QDate `2026-12-10T05:10:08Z`, started `05:11:25Z`, 1 CPU / 4 GB / 0 GPU, matched a TOPAS slot. It is a **Paper A** route smoke, not a Paper B job; it was not submitted by this round and was not touched. |

The journal's last event is the `hpo-ref-preflight-20261210f` submission at
`2026-12-10T03:13:53Z`. No duplicate submission was made; the completed IDs above
are the ones the next round should reuse when reconciling.

## Tests and review this round

- No test was run in this round: the branch changes only this report. Report 168's
  comparison stands as the current evidence for the accepted HPO-REF tip — base
  `76533ec88`: 147 failed / 5,413 passed / 166 skipped / 3 errors; code tip
  `e97890db7`: 130 failed / 5,449 passed / 165 skipped / 3 errors; **0 new failure
  IDs**. The stage test `r1/tests/test_d3_hpo_stage.py` passed 18/18 at the code tip.
- Review: HPO-REF R5 is **ACCEPTED WITH MINORS**; D.3c has no review because its
  prerequisite record is a dependency report, not an implementation or evidence run.
- No independent review is claimed for this docs-only status report.

## What happens next

1. **Author** signs the stage note (`approved: true`, `signed_by: author`); the
   proposed reply is in `AUTHOR.md` under "10 Dec — HPO-REF CPU stage approval".
2. **Coordinator** publishes the signed note and a launch card, then Compute launches
   production only with the signed copy and
   `--stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210f`, after the
   launcher re-checks every pin. Production must not take the CPU blocks needed by
   the A4/gate and C1 runs (the stage note declares CPUs 0–23 on deepthought).
3. **D.3c** re-enters the queue when Local/Design publish the reviewed C1–C9 units,
   the fixture, the sidecar identity, the seed-namespace check and the
   engineering-scope authorization; Compute then re-runs the prerequisite check at
   the then-published `main`.
4. **Gemma attempt 3** stays queued behind HPO-REF and D.3c; it is not ready and has
   no card.

**Decided alone:** verified the coordinator's HPO-REF merge receipt read-only and did
not change the merged unit; did not submit HPO-REF production before its signature;
did not start D.3c without its reviewed units and scope; did not take a GPU/CPU lease;
recorded one docs-only round status and spent no host time beyond read-only checks.

## Idle / blocked summary for the next round

- **Idle:** Compute, with no authorized run.
- **Awaiting coordinator:** signed HPO-REF note + production launch card.
- **Awaiting author:** HPO-REF stage signature (Level 2).
- **Blocked:** D.3c @ `5c5763d2d` (six prerequisites; owners Local/Design,
  coordinator, author).
- **Next check:** `origin/main` for a signed `hpo_ref_*.md` note and
  `origin/coord/coordinator` for the HPO-REF launch card; `origin/coord/coordinator`
  and `origin/local` for the D.3c prerequisite closure.
