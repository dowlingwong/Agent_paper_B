# Compute 20261210-185 — HPO-REF re-run auditing (73/252); no other runnable Compute card

**for: coordinator**

**Task IDs.** `compute/20261210-01` — HPO-REF production re-run under
`R1-HPO-REF-STAGE-B`: **RUNNING, monitor only**. `compute/20261210-02` — D.3c
code-diff sidecar engineering smoke: **BLOCKED** at its six prerequisites (report
166); no change this round. The Compute part of C1 (`local/20261210-02`,
condition C1) is **DONE** (report 184: label-free chain check PASS). The
inherited `compute/20261126-00` takeover list has no pending action: kit c1
closed at `166db0eb`, its `compute/20261126-04` disposition was applied
historically, expansion G.1b was sealed at `cbc86fc5`, and G.1b was not
restarted. The 10 December runbook §2 queue (`compute/20261210-01`, `-02`)
supersedes that historical numbering. The recurring `cluster/20261126-03` pool
watch was re-read below; the HTCondor queue has no `dwong` job.

**Base.** `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`; queue
`origin/coord/coordinator` `89a875e4d6efa2f929f972066c262b1dc132557d`
("C1 chain check PASS; CONFIRM row to the author", committed `15:55 +0100`).
**Report parent.** `origin/coord/compute`
`0304b9dab36d12a2184bbbb1dfc689410f5681d9` (report 184).

**Deliverable branch.** `compute-20261210-round185` (report-only, this file
plus its capture) on top of `origin/coord/compute` `0304b9dab`; pushed to
`origin/compute-20261210-round185` and fast-forwarded to
`origin/coord/compute`. No code, note, pin, run directory, request or host state
is changed.

## Result (six lines)

- **HPO-REF re-run is live and healthy.** Exactly one production session,
  `tmux:hpo-ref-prod-20261210b` (pane pid `449132`, launcher pid `449136`),
  started `2026-12-10T13:24:08Z` from the accepted checkout
  `136976010` (docs-only over `paper_commit f2e134c`) with the signed note
  `d1ca8933…`, stage `stage-20261210g`, `--jobs 8`, CPUs 0–23.
- **Campaign phase complete; audit phase progressing.** At `15:05:59Z` all
  **252/252 campaigns** were present with **5,040/5,040 worker successes,
  3.145106 worker-CPU-hours**; **73/252 audit records** were complete
  (74 audit directories, one in progress), with **0** errors, tracebacks or
  STOP lines in the log and no `prod-20261210b.rc`.
- **No duplicate and no lease change.** One launcher and one serial
  `hpo_audit_exec` child at a time; the `cpus-0-23` lock is held by pid `449136`
  (acquired `13:24:13Z`). The attempt-1 scene `stage-20261210f/run` is untouched:
  252 campaigns, **0** audit directories, `prod-20261210a.rc` = `2`, never
  audited or tabled (note R2).
- **No runnable Compute card this round.** D.3c remains blocked at all six
  prerequisites; A4 item 9 (Ada preflight) still waits on Local's accepted runner
  and coordinator admission; the C1 CONFIRM row is with the coordinator/author;
  Gemma attempt 3 stays deferred behind HPO-REF and D.3c.
- **No Paper B job elsewhere and no new submission.** The HTCondor queue holds
  one foreign running job (`friemer` 760341) and no `dwong` job; deepthought2
  has L40S 0 free but L40S 1 foreign-busy; TASL-7's GPU is idle with no tmux.
  TASL-2 and Ada aliases were not resolvable from this worker shell (same as
  report 181), so their live state is the last published read.
- **No STOP, no new lease/request, no new intent/submission event.** The
  journal's last event remains `c1-chain-check-20261210f` at
  `2026-12-10T14:29:46Z`. The known missing pre-submission intent for
  `hpo-ref-prod-20261210b` is the process gap disclosed in report 183; live
  reconciliation still finds exactly one launcher.

## Queue check at `origin/main` `136976010` / queue `89a875e4d`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF | **RUNNING (monitor)** | signed re-issue `hpo_ref_20261210b.md` (`d1ca8933…`), stage `stage-20261210g`, checkpoints below |
| `compute/20261210-02` D.3c smoke | **BLOCKED at prerequisites** | `compute-20261210-02-d3c-prereq` @ `5c5763d2d`; record `4a056fc9…`; draft `588c7d6e…` still `approved: false` with `<pending>` fields; no D3c controller/runner/audit branch on `origin` |
| `local/20261210-02` C1, Compute part | **DONE** | report 184: `attempt-06` exit 0, 576/576 campaigns, 10,011 proposals, 963 kept, no label/evaluation read; coordinator CONFIRM row added `89a875e4d` |
| `cluster/20261126-03` pool watch | **recurring, read** | `condor_q -all`: 1 foreign running job (`friemer` 760341), 0 `dwong` jobs |
| A4 item 9 (Ada preflight) | **waits** | card: "item 9 Ada preflight … with coordinator admission"; item 10 host hash check already PASS (report 178); A4 code review is NOT ACCEPTED and carded to Local (`e05e0ab6`) |
| Gemma attempt 3 | **deferred** | queued after HPO-REF and the D.3c smoke; no card names it |
| A4/gate, manuscript, Paper C Q2 | **owned by Local/Writer** | no Compute action |

## HPO-REF live state (`2026-12-10T15:05:59Z`, deepthought)

| Item | Observation |
|---|---|
| Session / job | `tmux:hpo-ref-prod-20261210b`; pane `449132`; launcher `449136`; elapsed `01:41:51` |
| Host / lease | deepthought, `dwong`; CPUs 0–23 (`cpus-0-23.lock`, pid `449136`, acquired `13:24:13Z`); no GPU |
| Signed note | `hpo_ref_20261210b.md` sha256 `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Code checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-b` HEAD `136976010…`, docs-only over `paper_commit f2e134c` |
| Stage | `/work/dwong/hpo_ref_stage_20261210/stage-20261210g`; plan `f78d6ffb…`; preflight `f3bc87c1…` |
| Campaigns | **252/252 dirs**; `campaigns.json` `27703690…` (78,415 bytes); 5,040/5,040 successes; 3.145106 worker-CPU-h |
| Audits | **73 complete** (`g7_audit.json` + `outcome_row.json`), 74 dirs (one in progress); target 252 |
| Exit | no `prod-20261210b.rc`; log `1,809` lines, 0 traceback/error/STOP matches |
| Load / memory / disk | load 1.99; 466 GiB available; `/work` 691 GB free; `/ceph` 331 TB free |
| Attempt-1 scene | `stage-20261210f/run`: 252 campaigns, 0 audits, `prod-20261210a.rc` = `2`; preserved, never audited/read/tabled |

The repeated `RuntimeWarning: Mean of empty slice` / `invalid value in scalar
divide` lines are the same SMAC/NumPy warnings present in the preserved
attempt-1 log; no campaign or audit failed. No outcome value was read for this
report — only directory/file counts, hashes and field names.

## Host and pool state (read-only, `2026-12-10T15:05–15:06Z`)

| Host / pool | Observation |
|---|---|
| deepthought | HPO-REF launcher only; 40 CPUs, load 1.99; no other `dwong` HPO/`d3_analysis` job; `cpus-0-23` lease held |
| HTCondor | 1 job total, foreign `friemer` 760341 running; 0 `dwong` jobs |
| deepthought2 | L40S 0: 3 MiB / 0 %; L40S 1: 19,057 MiB / 100 % (foreign); only the old `mem_sample_G1_jobA/B` tmux sessions (created 20 Oct), untouched |
| TASL-7 | RTX 4090: 48 MiB / 0 %; no tmux server; no Paper B process |
| TASL-2 | alias `portal_zhixu` did not resolve from this worker shell; last published read (report 181/182) had the GPU idle |
| Ada | alias `experiment_zhixu` did not resolve from this worker shell; last published read (report 182) had cards 0/5/7 near-idle and 1–4/6 foreign-busy |
| Paper B jobs | only HPO-REF on deepthought; none on the reachable other hosts |

## Required hashes

| Item | SHA-256 |
|---|---|
| Signed re-issue note | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Canonical plan (`plan.json`) | `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec` |
| Preflight receipt | `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| Stage `SHA256SUMS` (capture time) | `864f63d95bc5e5cde0667113829c3ab778714c16a93d2d6ff00793c048806583` |
| `run/campaigns.json` | `277036900b09e8ab98b60c4416edeeeb6cc768b2c0e69f29ade47b00720e78cc` |
| `r1/c3/d3/hpo_stage.py` on `main` | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Capture file `reports/20261210-185-capture.txt` | `1f19bf5fd8de11e025211470edb12f1e4098f92e1dffbaa41a9f28aab80fc71b` |

## Tests and checks

- Report-only branch: `git diff --stat 0304b9dab..HEAD` is this report and its
  capture; no code, test, pin, note, run directory or sealed path is changed.
- Read-only host commands only: `tmux ls`, `ps`, `find`/`wc`, `sha256sum`,
  `uptime`, `free`, `df`, `condor_q`. No lease, no scheduler edit, no restart,
  no second launcher.
- No outcome value, label, test partition or evaluation value was read. The
  audit counts are file counts; no `g7_audit.json`, `Y_*.jsonl`,
  `outcome_row.json` or `kept` content was opened.
- No repository suite is re-run for a docs-only report; HPO-REF's final seal and
  the analysis still require their own independent review.

## Review verdict

- HPO-REF final stage: **not yet reviewable** (run incomplete). Report 180's
  tier-E remedy review **ACCEPTED WITH CONDITIONS** `760694d2` and the
  coordinator's short recheck **ACCEPTED** `1ea5f05b` remain the basis for the
  launcher/note; no new review is claimed for this monitoring checkpoint.
- C1: code review **ACCEPTED WITH CONDITIONS** `c969939d` @ checkout
  `3c5d3597`; chain check **PASS** (report 184). The CONFIRM row is the
  coordinator's/author's.
- D.3c: not reviewable; the six prerequisites are not met (report 166).

## What happens next

1. **Next Compute round:** re-read `tmux ls`, pid `449136`, audit counts,
   `prod-20261210b.rc` and the log first. If the run still progresses, keep
   monitoring; **do not start a second launcher**. If complete: verify
   **252/252 audits**, the per-audit `SHA256SUMS`, the campaign totals and the
   sealed stage; report held CPU-hours against the note's **37.5 h** bound
   (attempt-1's 3.218482943 worker-CPU-h stays separate); then independent
   tier-E review and the single `d3_analysis analyse --hpo-ref` run per the
   note. D.3a/D.3b must reproduce exactly; a mismatch is a STOP.
2. **Coordinator:** the C1 CONFIRM row is in `AUTHOR.md` (`89a875e4d`); no
   Compute action. After the signed T0 test/evaluation release, Compute runs the
   bound C1 analysis once from the same code bytes (report 184).
3. **D.3c:** blocked; no Compute action until Local/Design supply the six
   prerequisites and a reviewed engineering-scope authorization.
4. **A4 item 9:** waits on Local's accepted runner and coordinator admission.

**Decided alone:** kept monitoring only; did not start a second launcher, did
not seal an incomplete stage, did not read outcome values, and made no host write
outside this report branch.

**Journal.** No new intent or submission event this round; the live job is the
existing `hpo-ref-prod-20261210b` (report 183). The missing pre-submission intent
for that key is disclosed there; reconciliation again finds exactly one launcher
and no duplicate.

Publication to `main` remains the coordinator's.
