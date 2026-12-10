# Compute 20261210-175 — no runnable card: HPO-REF still unsigned; D.3c still blocked; pool unchanged and all hosts idle

**for: coordinator**

**Task IDs.** `compute/20261210-01` (P1 HPO-REF preparation; finished and
merged at reports 168/172; production waits for the author's stage signature),
`compute/20261210-02` (P1 D.3c code-diff sidecar engineering smoke; blocked at
its prerequisite check, report 166), and the recurring `cluster/20261126-03`
batch-pool watch (re-read below). The inherited `compute/20261126-00` takeover
card has no pending action: kit c1 closed at `166db0eb` (so the
`compute/20261126-04` disposition is historical and was not re-applied),
expansion G.1b is sealed at `cbc86fc5`, and the REL-T1-G1B copy, resource
survey, D.3 G1/G6 code and host-config torch tests are merged. The 10 December
runbook §2 queue (`compute/20261210-01`, `-02`) supersedes the inherited
numbering.

**Base.** `origin/main` `346562a0ab2d632ec1134f906b848732b2ada9e6` (merge of
the reviewed HPO-REF CPU stage unit). **Queue.** `origin/coord/coordinator`
`6f1346daf9cacbe45fa03e7228f2a173ee5eed9b` ("coord: HPO-REF on main").
**Report parent.** `origin/coord/compute`
`ea64b00d0d5dff0465d9963c8af2bf59d7692ac3` (report 174).

**Deliverable branch.** `compute-20261210-round175` (report-only, this file) on
top of `origin/coord/compute` `ea64b00d0`; pushed to
`origin/compute-20261210-round175` and fast-forwarded to `origin/coord/compute`.
No code, note, pin, run directory, request or host state is changed.

## Result (five lines)

- **No runnable Compute card remains in this round.** HPO-REF preparation is
  finished and merged; its next step belongs to the author (stage signature) and
  then the coordinator (publication and launch card). D.3c is still blocked at
  the same six prerequisites.
- **HPO-REF is still unsigned on `main`.** The only HPO note is
  `HPO_REF_STAGE_DRAFT_20261210.md`, still `approved: false` with
  `signed_by: <pending: author>` and sha256 `f8b9e89e…`; no signed
  `hpo_ref_*.md` authorisation exists on `main`, and `origin/coord/coordinator`
  still has no HPO-REF launch card.
- **D.3c is unchanged.** The pre-declaration still has all six fields
  `<pending>`; `main` still has only the memo, the draft, the smoke spec and the
  review — no reviewed C1–C9 unit, fixture or bound sidecar identity.
- **The pool re-read shows the same capacity-only event.** NEMO2 H200
  (`g4402`, `g4401`) and L40S (`g3609`) slots are advertised again, but every
  unclaimed GPU slot still advertises `Start = false` (`g3611` is not listed in
  this read). No GPU is startable, `condor_q` is empty, and no request was
  edited or recreated.
- **No Paper B job is active, and there is no STOP, lease, resource charge or
  intent/submission event this round.** The journal's last event remains
  `2026-12-10T03:13:53Z` (`hpo-ref-preflight-20261210f`). HPO production stays
  fail-closed on the unsigned note.

## Queue check at `origin/main` `346562a0a`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF prep | **finished, merged; production blocked on signature** | accepted tip `c8cb8ec15` is an ancestor of `main`; note draft `f8b9e89e…`, `approved: false`, `signed_by: <pending: author>`; R5 review ACCEPTED WITH MINORS |
| `compute/20261210-02` D.3c smoke | **blocked at prerequisite check** | branch `compute-20261210-02-d3c-prereq` @ `5c5763d2d`; record `4a056fc9…`; six missing items unchanged |
| `cluster/20261126-03` pool watch | **recurring, read this round** | no startable GPU; nothing to launch or edit |
| Gemma attempt 3 | queued after HPO-REF and D.3c; no card, not ready | runbook §2 order |
| A4/gate, C1, manuscript, Paper C Q2 | owned by Local/Writer | no Compute action |

`docs/r1/authorizations/` on `main` contains only
`HPO_REF_STAGE_DRAFT_20261210.md` for HPO-REF — no signed
`hpo_ref_<date>.md`. The D.3c pre-declaration's six `<pending>` fields
(`arms_frozen_record_sha256`, `g5_completion_and_cross_host_receipts`,
`paper_and_harness_pins`, `analysis_sha256`, `smoke_receipt_sha256`,
`signed_by`) are unchanged; the D3C scoping memo still lists C1–C9 as absent.

## Host and job state (read-only, `2026-12-10T07:13–07:15Z`)

| Host | Observation |
|---|---|
| deepthought | no tmux server; no `hpo`/`d3_analysis`/`d3b_prod`/`step5`/`paperb` process; `condor_q -submitter dwong` and `condor_q -all` both 0 jobs |
| deepthought2 | only the old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process |
| TASL-2 (`tasl2`) | no tmux server; no Paper B process; RTX 4090 353 MiB / 24,564 MiB, 0 % |
| TASL-7 (`tasl7`) | no tmux server; no Paper B process; RTX 4090 48 MiB / 24,564 MiB, 0 % |
| Ada (`ada_server`) | only the pre-existing `perm` and `perm2` sessions; no Paper B process |
| ETP pool | `condor_status` lists NEMO2 H200 `g4402`/`g4401` and L40S `g3609`, plus the Owner slots on deepthought/deepthought2; every unclaimed GPU slot is `Start=false` and the claimed slots leave `Start` undefined; 0 startable GPUs |

## HPO-REF stage readiness (unchanged)

| Item | Value |
|---|---|
| Stage dir | `/work/dwong/hpo_ref_stage_20261210/stage-20261210f` holds `plan.json`, `preflight.json`, `SHA256SUMS`; **no `run/`** |
| CPU lock | `/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock` exists; `flock -n` probe returned **LOCK_FREE**, no holder |
| Preflight receipt | `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e`, `inert: true` |
| Smoke receipt | `3c66f1100033156b92f66cdee1000c03d2eeeca046442b57593105d4e81f673b` |
| Production | **not submitted**; fail-closed on the unsigned note |

## Blocked task — `compute/20261210-02` D.3c prerequisite check

| # | Missing prerequisite | Owner |
|---|---|---|
| 3 | D.3c pre-declaration pins/roster/analysis/smoke receipt/signature | Local/Design fills, coordinator publishes, author signs |
| 4 | Reviewed C1–C9 code-diff units | Local (tier E each) |
| 5 | Fixed acceptance fixture (parse/apply/no-op/duplicate/E1/verify/E2) | Local |
| 6 | Sidecar adapter/head/calibration digests for the code-diff path | Local/Compute |
| 7 | Seed-namespace validation against the complete registry | Local |
| 8 | Reviewed engineering-scope authorisation | Coordinator/author |

The two PASS items (G.5 released node pair; arms-frozen record) stand from the
report-166 record. Nothing was run, so there is no STOP and no resource charge;
the scene is not opened.

## Tests and review

- No test was run in this round: the branch changes only this report. The
  accepted HPO-REF evidence stands from report 168 — `r1/tests/test_d3_hpo_stage.py`
  18/18 at `c8cb8ec15`, and the full `r1/tests` base-vs-code-tip comparison has
  **0 new failure IDs** (base `76533ec88`: 147 failed / 5,413 passed / 166
  skipped / 3 errors; tip `e97890db7`: 130 failed / 5,449 passed / 165 skipped /
  3 errors).
- Review: the HPO-REF R5 review `review-20261210-hpo-ref-stage-r5` @
  `1a01b8490` is **ACCEPTED WITH MINORS** (F4–F7 non-blocking, disclosed). D.3c
  has no review because its prerequisite record is a dependency report, not an
  implementation or evidence run.
- No independent review is claimed for this docs-only status report.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` base | `346562a0ab2d632ec1134f906b848732b2ada9e6` |
| Queue `origin/coord/coordinator` | `6f1346daf9cacbe45fa03e7228f2a173ee5eed9b` |
| Report parent `origin/coord/compute` | `ea64b00d0d5dff0465d9963c8af2bf59d7692ac3` |
| HPO-REF accepted tip | `c8cb8ec15db9f657d5b9f731eb33048f8d384964` |
| HPO-REF code commit | `e97890db73c04c33b69ede4de7da2dd7dde647ca` |
| HPO note draft | `f8b9e89eb5f0e701dc2e8756c6cee70e48667b5978f67714feda2eda9640027d` |
| HPO stage launcher | `efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d` |
| HPO analysis | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| HPO preflight receipt | `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e` |
| HPO smoke receipt | `3c66f1100033156b92f66cdee1000c03d2eeeca046442b57593105d4e81f673b` |
| HPO R5 review file | `490184362104ef3022cab0bac55f9eb9aa5c978f570e69647b08ba9a5607aa30` |
| D.3c smoke spec | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |
| D.3c pre-declaration draft | `588c7d6e19e2fd0e2e1e659a9d41851c1c4858b9a83751a8bd57cd8993d22b4a` |
| D.3c prerequisite record | `4a056fc9d62fa3677a6eb001b82e82537dba99fe726412ff2f247536c1ab3b97` |
| Arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Report blob | reported with the pushed tip in the round reply |

## What happens next

1. **Author** signs the HPO-REF stage note (`approved: true`,
   `signed_by: author`); the proposed reply is in `AUTHOR.md` under
   "10 Dec — HPO-REF CPU stage approval" (item still marked NOT yet given).
2. **Coordinator** publishes the signed note
   (`docs/r1/authorizations/hpo_ref_<date>.md`) and writes the launch card.
   Compute then launches production with `--note <signed copy>` and
   `--stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210f`, after the
   launcher re-checks every pin; the note declares CPUs 0–23, leaving 24–39 for
   C1/A4/gate and audits.
3. **D.3c** re-enters the queue when Local/Design publish the reviewed C1–C9
   units, the fixture, the sidecar identity, the seed-namespace check and the
   engineering-scope authorisation; Compute re-runs the prerequisite check at
   the then-published `main`.
4. **Gemma attempt 3** stays queued behind HPO-REF and D.3c; it is not ready and
   has no card.

**Decided alone:** re-read the queue and the merged HPO-REF unit read-only;
re-read the batch pool and all five hosts; did not submit HPO-REF production
before its signature; did not start D.3c without its reviewed units and scope;
did not take a GPU/CPU lease or edit any request; spent no host time beyond
read-only checks.

## Idle / blocked summary for the next round

- **Idle:** Compute, with no authorised run; all five Paper B hosts idle and the
  ETP pool has no startable GPU.
- **Awaiting coordinator:** signed HPO-REF note + production launch card.
- **Awaiting author:** HPO-REF stage signature (Level 2).
- **Blocked:** D.3c @ `5c5763d2d` (six prerequisites; owners Local/Design,
  coordinator, author).
- **Next check:** `origin/main` for a signed `hpo_ref_*.md` note and
  `origin/coord/coordinator` for the HPO-REF launch card; `origin/coord/local`
  and new `origin` branches for the D.3c prerequisite closure; `condor_status`
  `Start` on the NEMO2 H200 slots if a card authorises a batch run.
