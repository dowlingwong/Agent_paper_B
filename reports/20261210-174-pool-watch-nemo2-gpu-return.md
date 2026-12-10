# Compute 20261210-174 — pool watch: NEMO2 H200/L40S advertised again but every GPU slot is `Start=false`; HPO-REF unsigned; D.3c blocked

**for: coordinator**

**Task IDs.** `cluster/20261126-03` (recurring batch-pool watch; this round's
action), `compute/20261210-01` (P1 HPO-REF preparation; finished and merged at
reports 168/172, production waits for the author's stage signature),
`compute/20261210-02` (P1 D.3c code-diff sidecar engineering smoke; blocked at
its prerequisite check, report 166). The inherited `compute/20261126-00`
takeover list has no pending action: kit c1 closed at `166db0eb`, expansion G.1b
sealed at `cbc86fc5`, and the REL-T1-G1B copy, resource survey, D.3 G1/G6 code
and host-config torch tests are merged. The 10 December runbook §2 queue
(`compute/20261210-01`, `-02`) supersedes the inherited numbering.

**Base.** `origin/main` `346562a0ab2d632ec1134f906b848732b2ada9e6` (merge of the
reviewed HPO-REF CPU stage unit).
**Queue.** `origin/coord/coordinator` `6f1346daf9cacbe45fa03e7228f2a173ee5eed9b`
("coord: HPO-REF on main").
**Report parent.** `origin/coord/compute`
`cfc93d20cdaa600f3be809a369eca096f029ea1d` (report 173).

**Deliverable branch.** `compute-20261210-round174` (report-only, this file) on
top of `origin/coord/compute` `cfc93d20c`; pushed to
`origin/compute-20261210-round174` and fast-forwarded to `origin/coord/compute`.
No code, note, pin, run directory, request or host state is changed.

## Result (five lines)

- **Pool-watch event: NEMO2 GPUs are advertised again after the 26 Nov absence.**
  At `2026-12-10T06:39–06:41Z` the collector lists `g4402.nemo.privat` (H200,
  139.8 GB/device) and `g4401.nemo.privat` (H200, 139.8 GB/device) again, plus
  `g3609.nemo.privat` / `g3611.nemo.privat` (L40S, 44.4 GB/device).
- **No GPU is startable.** Every GPU slot advertises `Start = false` (or leaves
  `Start` undefined on a claimed slot). The read shows 7 unclaimed/Idle GPU
  slots but **0 startable GPU slots**, so the return is capacity news only.
- **No T1 action applies.** Job `760065` is gone: `condor_history 760065`
  returns `JobStatus 3` (removed), and `condor_q` has 0 jobs for `dwong` and
  0 for all users. T1 labels were released long ago; no current card authorises
  a new H200 job.
- **Still no runnable Compute card.** HPO-REF is merged but its stage note is
  still `approved: false` / `signed_by: <pending: author>`; D.3c remains blocked
  at the same six prerequisites; no launch card exists.
- **No STOP, no lease, no resource charge, no intent/submission event.** The
  journal's last event remains `2026-12-10T03:13:53Z`
  (`hpo-ref-preflight-20261210f`). Nothing was submitted and no request was
  edited.

## Pool watch — read-only observation (`deepthought`, 06:39–06:41Z)

`condor_q -submitter dwong` → **0 jobs**. `condor_q -all` → **Total for all
users: 0 jobs; 0 completed, 0 removed, 0 idle, 0 running, 0 held, 0 suspended**.

`condor_status -gpus` / `condor_status -constraint "GPUs > 0"`:

| Machine | Device | Advertised | State | Foreign user | Start |
|---|---|---|---|---|---|
| `g4402.nemo.privat` | H200, 139.8 GB | 1 slot, 0 GPU free; 2 slots × 2 GPUs | Unclaimed/Idle; Claimed/Busy | `mmartini@etp.kit.edu` (4 GPUs) | `false` |
| `g4401.nemo.privat` | H200, 139.8 GB | 2 slots × 1 GPU; 1 slot × 1 GPU; 1 drained 0-GPU slot | Unclaimed/Idle; Claimed/Retiring; Drained/Retiring | `mmartini@etp.kit.edu` (1 GPU) | `false` (claimed slot `undefined`) |
| `g3609.nemo.privat` | L40S, 44.4 GB | 1 slot, 0 GPU free; 1 slot × 4 GPUs | Unclaimed/Idle; Claimed/Retiring | `fherdtweck@etp.kit.edu` (4 GPUs) | `false` |
| `g3611.nemo.privat` | L40S, 44.4 GB | 1 slot × 1 GPU | Drained/Idle | — | `false` |
| `deepthought.etp.kit.edu` | GTX TITAN X, 11.9 GB | 1 slot × 2 GPUs | Unclaimed/Idle | — | `false` |
| `deepthought2.etp.kit.edu` | L40S, 44.4 GB | 1 slot × 1 GPU | Unclaimed/Idle | — | `false` |

- `condor_status -gpus` totals: **7 Idle / 4 Claimed / 1 Drain** slots, but the
  `Start=false` literal overrides every unclaimed slot.
- **Job `760065`** (the old T1 H200 request): `condor_history 760065 -af
  JobStatus` → `3` (removed); `Cmd` =
  `/work/dwong/paperb/work/trackp-p4-cluster-20261125/T1_versions/versions.sh`.
  It is not queued and did not match. No request was recreated or changed.
- **Why nothing was launched:** no current note or card authorises an H200 job,
  the old T1 request is removed, and `Start=false` makes the slots unstartable.
  The pool watch asks for a report at once; this file is that report. No probe,
  no request edit, no `condor_submit`.

## Queue check at `origin/main` `346562a0a`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF prep | **finished, merged; production blocked on signature** | accepted tip `c8cb8ec15` is an ancestor of `main`; note draft `f8b9e89e…`, `approved: false`, `signed_by: <pending: author>`; R5 review ACCEPTED WITH MINORS |
| `compute/20261210-02` D.3c smoke | **blocked at prerequisite check** | branch `compute-20261210-02-d3c-prereq` @ `5c5763d2d`; record `4a056fc9…`; six missing items unchanged on `main` |
| Gemma attempt 3 | queued after HPO-REF and D.3c; no card, not ready | runbook §2 order |
| A4/gate, C1, manuscript, Paper C Q2 | owned by Local/Writer | no Compute action |

`docs/r1/authorizations/` on `main` contains only
`HPO_REF_STAGE_DRAFT_20261210.md` for HPO-REF — no signed
`hpo_ref_<date>.md`, and `origin/coord/coordinator` has no HPO-REF launch card.
D.3c's six `<pending>` fields, missing C1–C9 units, fixture, sidecar identity and
seed-namespace check are unchanged from the report-166 record.

## Host state (read-only, `2026-12-10T06:39–06:41Z`)

| Host | Observation |
|---|---|
| deepthought | no tmux server; no Paper B process; load 0.74/0.83/0.92; 471 GiB available RAM; 4 GTX TITAN X idle (0/0/0/1 MiB used, 0–1 %); `/work` 722 G available (35 % used) |
| deepthought2 | only the old `mem_sample_G1_jobA/B` tmux sessions; no Paper B process; load 5.66; L40S 0 3 MiB / 0 %, L40S 1 13,607 MiB / 82 % (other user, not touched) |
| TASL-2 | no tmux server; no Paper B process; load 0.35; RTX 4090 353 MiB / 24,564 MiB / 0 % |
| TASL-7 | no tmux server; no Paper B process; load 0.00; RTX 4090 48 MiB / 24,564 MiB / 0 % |
| Ada | only the pre-existing `perm`/`perm2` sessions; no Paper B process; load 27.94; cards 0–3, 5–6 held by other users (3.2–32.0 GiB used, 72–95 % util), card 4 3.9 GiB / 2 %, card 7 493 MiB / 0 %; none touched |

## HPO-REF stage readiness (unchanged)

| Item | Value |
|---|---|
| Stage dir | `/work/dwong/hpo_ref_stage_20261210/stage-20261210f` holds `plan.json` (97,491 B), `preflight.json` (6,058 B), `SHA256SUMS`; **no `run/`** |
| CPU lock | `cpus-0-23.lock` exists; `flock -n` probe returned **FOUND** (free), no holder |
| Preflight receipt | `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e`, `inert: true` |
| Smoke receipt | `3c66f1100033156b92f66cdee1000c03d2eeeca046442b57593105d4e81f673b` |
| Production | **not submitted**; fail-closed on the unsigned note |

## Active jobs and recorded IDs

| Job | Status at `2026-12-10T06:39–06:41Z` |
|---|---|
| `tmux:hpo-ref-smoke-20261210c` (pane pid 4038288) | finished; smoke PASS; no session |
| `tmux:hpo-ref-preflight-20261210f` (pane pid 4050384) | finished; inert PASS; no session |
| HPO production | not submitted; note still `approved: false` |
| D.3b / Step5 | closed; no session or process on any host |
| HTCondor | 0 jobs for `dwong`; 0 for all users; `760065` removed |

The journal's last event is the `hpo-ref-preflight-20261210f` submission at
`2026-12-10T03:13:53Z`. No duplicate submission was made and no intent was
recorded because nothing was submitted.

## Tests and review

- No test was run in this round: the branch changes only this report. Report
  168's evidence stands for the accepted HPO-REF tip — `r1/tests/test_d3_hpo_stage.py`
  18/18 at `c8cb8ec15`, and the full `r1/tests` base-vs-code-tip comparison has
  **0 new failure IDs** (base `76533ec88`: 147 failed / 5,413 passed / 166
  skipped / 3 errors; tip `e97890db7`: 130 failed / 5,449 passed / 165 skipped /
  3 errors).
- Review: HPO-REF R5 `review-20261210-hpo-ref-stage-r5` @ `1a01b8490` is
  **ACCEPTED WITH MINORS** (F4–F7 non-blocking, disclosed). D.3c has no review
  because its prerequisite record is a dependency report, not an implementation
  or evidence run.
- No independent review is claimed for this docs-only status report.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` base | `346562a0ab2d632ec1134f906b848732b2ada9e6` |
| Queue `origin/coord/coordinator` | `6f1346daf9cacbe45fa03e7228f2a173ee5eed9b` |
| Report parent `origin/coord/compute` | `cfc93d20cdaa600f3be809a369eca096f029ea1d` |
| HPO-REF accepted tip | `c8cb8ec15db9f657d5b9f731eb33048f8d384964` |
| HPO-REF code commit | `e97890db73c04c33b69ede4de7da2dd7dde647ca` |
| HPO note draft | `f8b9e89eb5f0e701dc2e8756c6cee70e48667b5978f67714feda2eda9640027d` |
| HPO stage launcher | `efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d` |
| HPO preflight receipt | `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e` |
| HPO smoke receipt | `3c66f1100033156b92f66cdee1000c03d2eeeca046442b57593105d4e81f673b` |
| HPO R5 review file | `490184362104ef3022cab0bac55f9eb9aa5c978f570e69647b08ba9a5607aa30` |
| D.3c smoke spec | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |
| D.3c pre-declaration draft | `588c7d6e19e2fd0e2e1e659a9d41851c1c4858b9a83751a8bd57cd8993d22b4a` |
| Arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Report blob | reported with the pushed tip in the round reply |

## What happens next

1. **Author** signs the HPO-REF stage note (`approved: true`,
   `signed_by: author`); the proposed reply is in `AUTHOR.md` under
   "10 Dec — HPO-REF CPU stage approval".
2. **Coordinator** publishes the signed note
   (`docs/r1/authorizations/hpo_ref_<date>.md`) and a launch card. Compute then
   launches production with `--note <signed copy>` and
   `--stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210f`, after the
   launcher re-checks every pin. Production must not take the CPU blocks needed
   by A4/gate and C1 (the note declares CPUs 0–23; 24–39 stay free).
3. **D.3c** re-enters the queue when Local/Design publish the reviewed C1–C9
   units, the fixture, the sidecar identity, the seed-namespace check and the
   engineering-scope authorisation; Compute then re-runs the prerequisite check
   at the then-published `main`.
4. **Capacity note for the coordinator:** NEMO2 H200/L40S advertisements are
   back, but no GPU slot is startable (`Start=false`). No current Paper B card
   needs a batch GPU; HPO-REF is CPU-only. If the resource card in
   `canon/COMPUTE.md` is refreshed, record "advertised again on 10 Dec,
   Start=false, 0 startable".
5. **Gemma attempt 3** stays queued behind HPO-REF and D.3c; it is not ready and
   has no card.

**Decided alone:** reported the NEMO2 GPU advertisement at once as the pool-watch
card requires; did not submit an H200/T1 job because `760065` is removed, no
current card authorises one and every GPU slot is `Start=false`; did not submit
HPO-REF production before its signature; did not start D.3c without its reviewed
units and scope; took no lease; changed no request; spent no host time beyond
read-only checks.

## Idle / blocked summary for the next round

- **Idle:** Compute, with no authorised run; all five Paper B hosts idle for
  Paper B.
- **Awaiting coordinator:** signed HPO-REF note + production launch card;
  optional `canon/COMPUTE.md` capacity refresh.
- **Awaiting author:** HPO-REF stage signature (Level 2).
- **Blocked:** D.3c @ `5c5763d2d` (six prerequisites; owners Local/Design,
  coordinator, author).
- **Next check:** `origin/main` for a signed `hpo_ref_*.md` note and
  `origin/coord/coordinator` for the HPO-REF launch card; `origin/coord/local`
  and `origin` branches for the D.3c prerequisite closure. Pool: re-read
  `condor_status -gpus` for a `Start=true` GPU slot; job `760065` is removed and
  must not be recreated.
