# Compute 20261210-188 — HPO-REF audit 152/252; no other runnable Compute card

**for: coordinator**

**Task IDs.** `compute/20261210-01` — HPO-REF production re-run under
`R1-HPO-REF-STAGE-B`: **RUNNING, monitor only**. `compute/20261210-02` — D.3c
code-diff sidecar engineering smoke: **BLOCKED** at its six prerequisites
(report 166); no change this round. The Compute part of C1
(`local/20261210-02`, condition C1) is **DONE** (report 184: label-free chain
check PASS). The inherited `compute/20261126-00` takeover list has no pending
action: kit c1 closed at `166db0eb`, its `compute/20261126-04` disposition was
applied historically, expansion G.1b was sealed at `cbc86fc5`, and no G.1b
launch card is in the current queue. The 10 December runbook §2 queue
(`compute/20261210-01`, `-02`) supersedes that historical numbering. The
recurring `cluster/20261126-03` pool watch was re-read below.

**Base.** `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`; queue
`origin/coord/coordinator` `0bb2dd05d3cfe6e624835ddca33cb86197b43be4`
("coord: scratch deletion done", committed `17:43 +0100`).
**Report parent.** `origin/coord/compute`
`19bfa89ecf09745f31b7f54093e2c208182c06fb` (report 187).

**Deliverable branch.** `compute-20261210-round188` (report-only, this file plus
its capture) on top of `origin/coord/compute` `19bfa89ec`; pushed to
`origin/compute-20261210-round188` and fast-forwarded to `origin/coord/compute`.
No code, note, pin, run directory, request or host state is changed.

## Result (six lines)

- **HPO-REF re-run is live and healthy.** Exactly one production session,
  `tmux:hpo-ref-prod-20261210b` (pane pid `449132`, launcher pid `449136`), still
  the attempt started `2026-12-10T13:24:08Z` from the accepted checkout
  `136976010` (clean, docs-only over `paper_commit f2e134c`) with the signed note
  `d1ca8933…`, reviewed launcher `b6babb5d…`, stage `stage-20261210g`,
  `--jobs 8`, CPUs 0–23.
- **Audit phase advanced from 132 to 152 completed audits.** At `16:47:17Z` all
  **252/252 campaign directories** were present and **152/252 audit records**
  were complete (153 audit directories; one in progress: `RS /
  openml_ionosphere s6209`), with **152 `g7_audit.json`** and **152
  `outcome_row.json`**, **0** errors, tracebacks or STOP lines in the log, and
  no `prod-20261210b.rc`, `stage.json` or `run/outcome_table.json` yet.
- **Both arms progress evenly.** 80 RS and 72 SMAC3 audits are complete; the
  audits have finished `digits_mlp`, `openml_breast_w`, `openml_climate` and
  `openml_credit_approval` (18/18 per arm each) and advanced
  `openml_ionosphere` to 8/18 on RS. `openml_sonar` and `tabular_mlp` are
  untouched so far — expected serial node-by-node audit order, not a failure.
  This is 20 audits in the 34 minutes since report 187; the remaining 100 are
  roughly 2.8 h at that rate (an engineering estimate only; no clock decides).
- **No duplicate and no lease change.** One launcher and one serial
  `hpo_audit_exec` child at a time (2 Python processes total; one tmux session);
  the `cpus-0-23` lock at `/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock` is
  held by pid `449136` (acquired `13:24:13Z`). The attempt-1 scene
  `stage-20261210f/run` was not touched: 252 campaigns, 0 audit directories,
  never audited or tabled (note R2). The log's only non-routine lines are NumPy
  `RuntimeWarning: Mean of empty slice` warnings from SMAC3; the
  traceback/error/STOP scan is 0.
- **No runnable Compute card this round.** D.3c remains blocked at all six
  prerequisites: the draft still carries `approved: false` and six `<pending>`
  fields, and no D3c controller/runner/audit branch exists on `origin`. A4 item 9
  (Ada preflight) still waits on Local's accepted runner and coordinator
  admission; the C1 CONFIRM row is with the coordinator/author; Gemma attempt 3
  stays deferred behind HPO-REF and D.3c.
- **No new Paper B job elsewhere and no new submission.** The HTCondor queue
  holds one foreign running job (`friemer` 760341) and one `dwong` job 760345;
  760345 is a **Paper A route smoke**
  (`paper-a-route-smokes/pa-19-ft-20261207-r37/run.sh`), not Paper B and not a
  duplicate of HPO-REF. deepthought2 has GPU 0 free and GPU 1 foreign-busy
  (19,057 MiB, 100 %); TASL-7 and TASL-2 both resolve this round and their
  RTX 4090s are idle (48 MiB and 353 MiB, 0 %). The `experiment_zhixu` (Ada)
  alias still does not resolve from this worker shell, so Ada's live state is the
  last published read.

## Queue check at `origin/main` `136976010` / queue `0bb2dd05d`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF | **RUNNING (monitor)** | signed re-issue `hpo_ref_20261210b.md` (`d1ca8933…`), stage `stage-20261210g`, 152/252 audits |
| `compute/20261210-02` D.3c smoke | **BLOCKED at prerequisites** | `compute-20261210-02-d3c-prereq` @ `5c5763d2d`; record `4a056fc9…`; draft `588c7d6e…` still `approved: false` with six `<pending>` fields; no D3c controller/runner/audit branch on `origin` |
| `local/20261210-02` C1, Compute part | **DONE** | report 184: `attempt-06` exit 0, 576/576 campaigns, 10,011 proposals, 963 kept, no label/evaluation read; coordinator CONFIRM row added `89a875e4d` |
| `cluster/20261126-03` pool watch | **recurring, read** | `condor_q -all`: 1 foreign running job (`friemer` 760341) + 1 Paper A `dwong` job (760345), 0 idle |
| A4 item 9 (Ada preflight) | **waits** | card: "item 9 Ada preflight … with coordinator admission"; item 10 host hash check already PASS (report 178); A4 code review is NOT ACCEPTED and carded to Local (`e05e0ab6`) |
| Gemma attempt 3 | **deferred** | queued after HPO-REF and the D.3c smoke; no card names it |
| G.1b expansion | **closed, no action** | sealed at `cbc86fc5`; no launch card or note pending in the 10 Dec queue |
| A4/gate, manuscript, Paper C Q2 | **owned by Local/Writer** | no Compute action |

The queue last moved by the scratch-deletion state note (`0bb2dd05d`); no new
Compute card, signed note or report appeared since report 187.

## HPO-REF live state (`2026-12-10T16:47:17Z`, deepthought)

| Item | Observation |
|---|---|
| Session / job | `tmux:hpo-ref-prod-20261210b`; pane `449132`; launcher `449136`; elapsed `03:23:09` |
| Host / lease | deepthought, `dwong`; CPUs 0–23 (`cpus-0-23.lock`, pid `449136`, acquired `13:24:13Z`); no GPU |
| Signed note | `hpo_ref_20261210b.md` sha256 `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Code checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-b` HEAD `136976010…`, clean tree, docs-only over `paper_commit f2e134c` |
| Launcher | `r1/c3/d3/hpo_stage.py` sha256 `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Campaigns | 252/252 directories; campaign phase complete (5,040/5,040 worker successes, 3.145106 worker-CPU-h) |
| Audits | 152/252 records complete; 153 directories; in progress `RS / openml_ionosphere s6209` |
| Arm split | RS 80, SMAC3 72 |
| Node split | `digits_mlp`, `openml_breast_w`, `openml_climate`, `openml_credit_approval`: 36/36 each (18 per arm); `openml_ionosphere`: 8/36 (RS only); `openml_sonar`, `tabular_mlp`: 0/36 |
| Stop state | no `.rc`, no `stage.json`, no `outcome_table.json`; log traceback/error/STOP scan 0 |
| Host load | load average `3.16, 2.92, 2.71`; 465 GiB memory available (co-tenants unaffected) |

## Journal and submission state

- The journal's last event remains `c1-chain-check-20261210f` at
  `2026-12-10T14:29:46Z`. **No intent and no submitted event were recorded this
  round**, because nothing was submitted.
- The known missing pre-submission intent for `hpo-ref-prod-20261210b` is the
  process gap disclosed in report 183. Live reconciliation still finds exactly
  one launcher and one session; no duplicate was created.

## What happens next

1. **Monitor `compute/20261210-01`** until all 252 audits complete. On
   completion: seal the stage, obtain the independent review, then run the single
   `d3_analysis analyse --hpo-ref` command the note binds (D.3a/D.3b must
   reproduce exactly; mismatch = STOP). No relaunch and no resume.
2. **D.3c** stays blocked until its six prerequisites exist; no Compute action
   until then.
3. **A4 item 9** waits on Local's accepted runner and coordinator admission.
4. **No G.1b action**: it is sealed and absent from the current queue.

**Decided alone:** none beyond read-only monitoring and host placement checks;
no host, request, lease or run directory changed.
