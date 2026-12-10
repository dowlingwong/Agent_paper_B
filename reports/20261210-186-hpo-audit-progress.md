# Compute 20261210-186 — HPO-REF audit 109/252; no other runnable Compute card

**for: coordinator**

**Task IDs.** `compute/20261210-01` — HPO-REF production re-run under
`R1-HPO-REF-STAGE-B`: **RUNNING, monitor only**. `compute/20261210-02` — D.3c
code-diff sidecar engineering smoke: **BLOCKED** at its six prerequisites
(report 166); no change this round. The Compute part of C1
(`local/20261210-02`, condition C1) is **DONE** (report 184: label-free chain
check PASS). The inherited `compute/20261126-00` takeover list has no pending
action: kit c1 closed at `166db0eb`, its `compute/20261126-04` disposition was
applied historically, expansion G.1b was sealed at `cbc86fc5`, and G.1b was not
restarted. The 10 December runbook §2 queue (`compute/20261210-01`, `-02`)
supersedes that historical numbering. The recurring `cluster/20261126-03` pool
watch was re-read below.

**Base.** `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`; queue
`origin/coord/coordinator` `84af139cc2a38cb5e9af654ca85a480964b61eae`
("worktree cleanup done (+70 GiB)", committed `16:38 +0100`).
**Report parent.** `origin/coord/compute`
`5efeb4cb859c104c13c6bc31326f66c428ed0539` (report 185).

**Deliverable branch.** `compute-20261210-round186` (report-only, this file plus
its capture) on top of `origin/coord/compute` `5efeb4cb8`; pushed to
`origin/compute-20261210-round186` and fast-forwarded to `origin/coord/compute`.
No code, note, pin, run directory, request or host state is changed.

## Result (six lines)

- **HPO-REF re-run is live and healthy.** Exactly one production session,
  `tmux:hpo-ref-prod-20261210b` (pane pid `449132`, launcher pid `449136`), still
  the attempt started `2026-12-10T13:24:08Z` from the accepted checkout
  `136976010` (docs-only over `paper_commit f2e134c`) with the signed note
  `d1ca8933…`, stage `stage-20261210g`, `--jobs 8`, CPUs 0–23.
- **Audit phase advanced from 73 to 109 completed audits.** At `15:40:19Z`
  all **252/252 campaign directories** were present and **109/252 audit records**
  were complete (110 audit directories, one in progress), with **109
  `outcome_row.json`** files, **0** errors, tracebacks or STOP lines in the log,
  and no `prod-20261210b.rc` or `stage.json` yet.
- **Both arms progress evenly.** 55 RS and 54 SMAC3 audits are complete; the
  audits have finished `digits_mlp`, `openml_breast_w` and `openml_climate`
  (36/36 each, two arms × 18 seeds) and started `openml_credit_approval`
  (1/36). Four nodes remain untouched so far — this is expected serial
  node-by-node audit order, not a failure.
- **No duplicate and no lease change.** One launcher and one serial
  `hpo_audit_exec` child at a time; the `cpus-0-23` lock at
  `/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock` is held by pid `449136`
  (acquired `13:24:13Z`). The attempt-1 scene `stage-20261210f/run` was not
  touched: 252 campaigns, 0 audit directories, `prod-20261210a.rc` = `2`, never
  audited or tabled (note R2).
- **No runnable Compute card this round.** D.3c remains blocked at all six
  prerequisites; A4 item 9 (Ada preflight) still waits on Local's accepted
  runner and coordinator admission; the C1 CONFIRM row is with the
  coordinator/author; Gemma attempt 3 stays deferred behind HPO-REF and D.3c.
- **No Paper B job elsewhere and no new submission.** The HTCondor queue holds
  one foreign running job (`friemer` 760341) and no `dwong` job; deepthought2
  has L40S 0 free but L40S 1 foreign-busy; TASL-7's GPU is idle with no tmux.
  TASL-2 and Ada aliases were not resolvable from this worker shell (same as
  reports 181/185), so their live state is the last published read.

## Queue check at `origin/main` `136976010` / queue `84af139cc`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF | **RUNNING (monitor)** | signed re-issue `hpo_ref_20261210b.md` (`d1ca8933…`), stage `stage-20261210g`, 109/252 audits |
| `compute/20261210-02` D.3c smoke | **BLOCKED at prerequisites** | `compute-20261210-02-d3c-prereq` @ `5c5763d2d`; record `4a056fc9…`; draft `588c7d6e…` still `approved: false` with `<pending>` fields; no D3c controller/runner/audit branch on `origin` |
| `local/20261210-02` C1, Compute part | **DONE** | report 184: `attempt-06` exit 0, 576/576 campaigns, 10,011 proposals, 963 kept, no label/evaluation read; coordinator CONFIRM row added `89a875e4d` |
| `cluster/20261126-03` pool watch | **recurring, read** | `condor_q -all`: 1 foreign running job (`friemer` 760341), 0 `dwong` jobs |
| A4 item 9 (Ada preflight) | **waits** | card: "item 9 Ada preflight … with coordinator admission"; item 10 host hash check already PASS (report 178); A4 code review is NOT ACCEPTED and carded to Local (`e05e0ab6`) |
| Gemma attempt 3 | **deferred** | queued after HPO-REF and the D.3c smoke; no card names it |
| A4/gate, manuscript, Paper C Q2 | **owned by Local/Writer** | no Compute action |

The queue advanced only by the worktree-cleanup state note (`84af139cc`); no
new Compute card and no new signed note appeared since report 185.

## HPO-REF live state (`2026-12-10T15:40:19Z`, deepthought)

| Item | Observation |
|---|---|
| Session / job | `tmux:hpo-ref-prod-20261210b`; pane `449132`; launcher `449136`; elapsed `02:16:11` |
| Host / lease | deepthought, `dwong`; CPUs 0–23 (`cpus-0-23.lock` held by `449136`, acquired `13:24:13Z`); no GPU |
| Signed note | `hpo_ref_20261210b.md` sha256 `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Code checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-b` HEAD `136976010…`, docs-only over `paper_commit f2e134c` |
| Stage | `/work/dwong/hpo_ref_stage_20261210/stage-20261210g`; plan `f78d6ffb…`; preflight `f3bc87c1…`; `SHA256SUMS` `864f63d9…` (preflight sums) |
| Campaigns | **252/252 dirs**; `campaigns.json` `27703690…` (unchanged); attempt-2 campaign phase total remains 5,040/5,040 successes, 3.145106 worker-CPU-h from report 185 |
| Audits | **109 complete** (`g7_audit.json` + `outcome_row.json`), 110 dirs; **RS 55 / SMAC3 54**; nodes 36/36 for `digits_mlp`, `openml_breast_w`, `openml_climate`, 1/36 for `openml_credit_approval`, 0 for the other four |
| Exit / table | no `prod-20261210b.rc`; no `stage.json`; no `outcome_table.json`; final `SHA256SUMS` not yet written |
| Co-tenancy | `run/cotenancy.log`, 723 records; last record at `15:39:58Z` names 962 foreign processes / 25,236.7 MiB total and 8 own workers (count and memory only) |
| Load / memory / disk | load 4.73; 465 GiB available; `/work` 686 GB free |
| Attempt-1 scene | `stage-20261210f/run`: 252 campaigns, 0 audits, `prod-20261210a.rc` = `2`; preserved, never audited/read/tabled |

The repeated `RuntimeWarning: Mean of empty slice` / `invalid value in scalar
divide` lines are the same SMAC/NumPy warnings present in the preserved
attempt-1 log and the smoke logs; no campaign or audit failed. No outcome value
was read for this report — only directory/file counts, hashes and field names
(the cotenancy record's process/memory counts were read; no command lines or
names).

## Host and pool state (read-only, `2026-12-10T15:40:24–15:40:29Z`)

| Host / pool | Observation |
|---|---|
| deepthought | HPO-REF launcher only; 40 CPUs; no other `dwong` HPO/`d3_analysis` job; `cpus-0-23` lease held |
| HTCondor | 1 job total, foreign `friemer` 760341 running; 0 `dwong` jobs |
| deepthought2 | L40S 0: 3 MiB / 0 %; L40S 1: 19,057 MiB / 100 % (foreign); only the old `mem_sample_G1_jobA/B` tmux sessions (created 20 Oct), untouched |
| TASL-7 | RTX 4090: 48 MiB / 0 %; no tmux server; no Paper B process |
| TASL-2 | alias `portal_zhixu` did not resolve from this worker shell; last published read (reports 181/185) had the GPU idle |
| Ada | alias `experiment_zhixu` did not resolve from this worker shell; last published read (report 182) had cards 0/5/7 near-idle and 1–4/6 foreign-busy |
| Paper B jobs | only HPO-REF on deepthought; none on the reachable other hosts |

## Required hashes

| Item | SHA-256 |
|---|---|
| Signed re-issue note | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Canonical plan (`plan.json`) | `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec` |
| Preflight receipt | `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| Stage `SHA256SUMS` (preflight, capture time) | `864f63d95bc5e5cde0667113829c3ab778714c16a93d2d6ff00793c048806583` |
| `run/campaigns.json` | `277036900b09e8ab98b60c4416edeeeb6cc768b2c0e69f29ade47b00720e78cc` |
| `r1/c3/d3/hpo_stage.py` on `main` | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Capture file `reports/20261210-186-capture.txt` | `bb3a8533ad85a2542f58534158052134df227e153e9871eaf28567d85ea7d5c0` |

## Tests and checks

- Report-only branch: `git diff --stat 5efeb4cb8..HEAD` is this report and its
  capture; no code, test, pin, note, run directory or sealed path is changed.
- Read-only host commands only: `tmux ls`, `ps`, `find`/`wc`, `sha256sum`,
  `uptime`, `free`, `df`, `condor_q`, `nvidia-smi`. No lease, no scheduler
  edit, no restart, no second launcher.
- No outcome value, label, test partition or evaluation value was read. The
  audit counts are file counts; no `g7_audit.json`, `Y_*.jsonl`,
  `outcome_row.json`, `outcome_table.json` or `kept` content was opened.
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
   `prod-20261210b.rc`, `stage.json` and the log first. If the run still
   progresses, keep monitoring; **do not start a second launcher**. If complete:
   verify **252/252 audits**, the per-audit and final `SHA256SUMS`, the campaign
   totals, `stage.json` accounting (`manager_calls: 0`, proposals separate) and
   the sealed stage; report held CPU-hours against the note's **37.5 h** bound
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
