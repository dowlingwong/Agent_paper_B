# Compute 20261210-191 — HPO-REF audit 204/252; no submission; no other runnable card

**for: coordinator**

**Task IDs.** `compute/20261210-01` — HPO-REF production re-run under
`R1-HPO-REF-STAGE-B`: **RUNNING, monitor-only; no submission this round, and
none is permitted**. `compute/20261210-02` — D.3c code-diff sidecar engineering
smoke: **BLOCKED** at its six prerequisites (report 166, re-checked below);
nothing changed. The inherited `compute/20261126-00` takeover list has no
pending action: kit c1 closed at `166db0eb`, its `compute/20261126-04`
disposition was applied historically, the expansion note was published
`166db0eb` and G.1b sealed at `cbc86fc5`; the current queue contains no G.1b
launch card. The 10 December runbook §2 queue (`compute/20261210-01`, `-02`)
supersedes that historical numbering. The recurring `cluster/20261126-03` pool
watch was read (below).

**Base.** `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`; queue
`origin/coord/coordinator` `0bb2dd05d3cfe6e624835ddca33cb86197b43be4`
("coord: scratch deletion done", `17:43 +0100`), unchanged since report 190.
**Report parent.** `origin/coord/compute`
`30a7eacdd582cadd714df231a422da6b486d27ad` (report 190 tip record).

**Deliverable branch.** `compute-20261210-round191` (report-only: this file,
its capture and `SHA256SUMS-191`) on top of `origin/coord/compute`
`30a7eacdd`; pushed to `origin/compute-20261210-round191` and fast-forwarded
to `origin/coord/compute`. No code, note, pin, run directory, request or host
state is changed.

**Report-content commit.** `86e24c7fff9ae30e0b5d144afc1c045c7b4c561a` (this
report, its capture and `SHA256SUMS-191`, as first committed); the branch tip
after the tip-record line below is the pushed `compute-20261210-round191`
head.

## Result (six lines)

- **HPO-REF re-run is live and healthy.** Exactly one production session,
  `tmux:hpo-ref-prod-20261210b` (tmux created `14:24:08`), launcher pid
  `449136`, started `2026-12-10T13:24:08Z` from the accepted `136976010`
  checkout (docs-only over `paper_commit f2e134c`) with the signed re-issue
  `hpo_ref_20261210b.md` (`d1ca8933…`), reviewed launcher `b6babb5d…`, stage
  `stage-20261210g`, `--jobs 8`, CPUs 0–23.
- **Audit phase advanced from 188 to 204 completed audits.** At
  `18:35:10Z` all **252/252 campaign directories** were present and
  **204/252 audit records** were complete (205 audit directories; one audit in
  progress: `SMAC3 / openml_sonar s6207`), with **204 `g7_audit.json`** and
  **204 `outcome_row.json`**, **0** traceback/error/STOP lines in the launcher
  log, and still no `prod-20261210b.rc`, `stage.json` or
  `run/outcome_table.json`.
- **RS is finished; SMAC3 is on the last two nodes.** Complete audits:
  `digits_mlp` 18/18 + 18/18, `openml_breast_w` 18/18 + 18/18,
  `openml_climate` 18/18 + 18/18, `openml_credit_approval` 18/18 + 18/18,
  `openml_ionosphere` 18/18 + 18/18, `openml_sonar` RS 18/18 and SMAC3 6/18;
  `tabular_mlp` untouched (serial order, not a failure). RS 108 / SMAC3 96
  complete. 16 audits in the 37.6 min since report 190 (≈0.43/min); the
  serial audit child is doing one campaign at a time. A rough 1.5–2 h
  remainder is an engineering estimate only and decides nothing.
- **No duplicate and no lease change.** One launcher (`hpo_stage run`) and one
  serial `hpo_audit_exec` child; the `cpus-0-23` lock at
  `/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock` is held by pid `449136`
  (acquired `13:24:13Z`). The attempt-1 scene `stage-20261210f/run` was not
  touched: 252 campaigns, 0 `g7_audit.json`, `STOP.json` present, never
  audited, read for outcome or tabled (note R2).
- **Analysis inputs still match `origin/main` exactly.** D.3a table
  `85c28272…`, D.3b table `81be8b5a…`, signed D.3b note `3410b8dd…`,
  analysis script `e10118d3…`, launcher `b6babb5d…`, frozen rev-7
  pre-declaration `25960536…`, signed re-issue `d1ca8933…`. The exact
  analysis command and exclusive-create output rule are unchanged from report
  190. No analysis was run before the sealed table exists.
- **No runnable Compute card besides the monitor.** D.3c remains blocked at
  all six prerequisites: its draft is still unsigned with six `<pending>`
  fields, and no D3c controller/runner/audit branch exists on `origin`. A4
  item 9 (Ada preflight) is still **not admitted**: the coordinator has not
  accepted Local's runner handoff. The C1 CONFIRM row is with the
  coordinator/author; units 3/4 remain omissions unless bound. Gemma attempt 3
  stays deferred behind HPO-REF and D.3c. G.1b is closed with no action.

## Queue check at `origin/main` `136976010` / queue `0bb2dd05d`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF | **RUNNING (monitor)** | signed re-issue `hpo_ref_20261210b.md` (`d1ca8933…`), stage `stage-20261210g`, 204/252 audits |
| `compute/20261210-02` D.3c smoke | **BLOCKED at prerequisites** | record `compute-20261210-02-d3c-prereq` @ `5c5763d2d`; report 166; draft still `approved: false` with six `<pending>` fields; no D3c code branch on `origin` |
| `local/20261210-02` C1, Compute part | **DONE** | report 184: `attempt-06` exit 0, 576/576 campaigns, 10,011 proposals, 963 kept, no label/evaluation read; CONFIRM row added `89a875e4d`, still unsigned |
| `compute/20261126-00` inherited list | **no pending action** | kit c1 closed `166db0eb`; G.1b sealed `cbc86fc5`; no G.1b launch card |
| `cluster/20261126-03` pool watch | **recurring, read** | `condor_q -all`: 1 foreign running (`friemer` 760341), 1 `dwong` running (`760346`, Paper A route smoke, not Paper B), 0 idle; pool 233 slots total, 207 claimed, 22 unclaimed, 1 owner, 3 drain |
| A4 item 9 (Ada preflight) | **waits** | Local `local-20261210-01-a4-runner-final` @ `5a5bcf8e`; its own record calls the Compute handoff proposed only; needs signed amendment, independent acceptance, matched suite, coordinator admission |
| Gemma attempt 3 | **deferred** | queued after HPO-REF and the D.3c smoke; no card names it |
| G.1b expansion | **closed, no action** | sealed at `cbc86fc5`; no launch card or note pending |
| A4/gate, manuscript, Paper C Q2 | **owned by Local/Writer** | no Compute action |

The queue did not move this round (`0bb2dd05d`, `17:43 +0100`); no new Compute
card, signed note or review appeared on `origin/coord/coordinator`.

## HPO-REF live state (`2026-12-10T18:35:10Z`, deepthought)

| Item | Observation |
|---|---|
| Session / job | `tmux:hpo-ref-prod-20261210b`; launcher `449136`; elapsed `05:11:02` |
| Host / lease | deepthought, `dwong`; CPUs 0–23 (`cpus-0-23.lock`, pid `449136`, acquired `13:24:13Z`); no GPU |
| Signed note | `hpo_ref_20261210b.md` sha256 `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Code checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-b` HEAD `136976010…`, docs-only over `paper_commit f2e134c` |
| Launcher | `r1/c3/d3/hpo_stage.py` sha256 `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Campaigns | 252/252 directories; campaign phase complete (5,040/5,040 worker successes, 3.145106 worker-CPU-h) |
| Audits | 204/252 records complete; 205 directories; in progress `SMAC3 / openml_sonar s6207` |
| Arm split | RS 108, SMAC3 96 |
| Node split | `digits_mlp`, `openml_breast_w`, `openml_climate`, `openml_credit_approval`, `openml_ionosphere`: 36/36 each; `openml_sonar`: 24/36 (RS 18 + SMAC3 6); `tabular_mlp`: 0/36 |
| Stop state | no `.rc`, no `stage.json`, no `outcome_table.json`; log traceback/error/STOP scan 0 |
| Host load | load average `3.13, 4.53, 4.93`; 465.3 GiB memory available; co-tenants 947 foreign processes / 25,376.9 MiB RSS (count and memory only) |

## Other capacity observed (read-only, nothing reserved)

| Host | Observation |
|---|---|
| deepthought | 40 CPUs; our HPO-REF block 0–23 leased; load 3.13; 465.3 GiB available; TITAN X GPUs not used by Paper B |
| TASL-7 | RTX 4090 idle (48 MiB, 0 %) |
| TASL-2 | RTX 4090 idle (353 MiB, 0 %) |
| Ada | 8 × RTX 6000 Ada; GPUs 5, 6, 7 idle (1111, 1123, 695 MiB); GPUs 0–4 busy with another project (~25 GB each), not Paper B |
| ETP pool | 233 slots total, 207 claimed, 22 unclaimed, 1 owner, 3 drain; jobs: `friemer` 760341 (foreign), `dwong` 760346 (Paper A route smoke) |
| deepthought2 | not re-read this round: the SSH probe did not return before timeout; no claim made |

## Analysis command bound for after the seal (not run)

```bash
python -m r1.c3.d3_analysis analyse \
  --d3a docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json \
  --d3b docs/r1/reports/d3b_final_20261210/r1_d3_outcome_v2.json \
  --d3b-note docs/r1/reports/d3b_final_20261210/signed_d3b_note.md \
  --hpo-ref <sealed HPO-REF table> \
  --predeclaration docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md \
  --out <a fresh, exclusive-create output path>
```

Reference rows are differences only (RS/SMAC3 − A0 and RS/SMAC3 − A2), no
p-value and no verdict. The same run recomputes the D.3a and D.3b families; a
difference from the published families is a STOP. The output path is
exclusive-create and outside every sealed tree. The analysis runs once, only
after the sealed table exists and the seal has independent review.

## Required hashes

| Item | SHA-256 / ID |
|---|---|
| Report parent | `origin/coord/compute` `30a7eacdd582cadd714df231a422da6b486d27ad` |
| Signed note (launch) | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Reviewed launcher | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Analysis script (rev-7 §9) | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| D.3a outcome table | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| D.3b outcome table | `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Frozen rev-7 pre-declaration | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Launch checkout | `136976010589d2005829c740a9dbfc9149bbd21e` |
| Run / session | `stage-20261210g`; `tmux:hpo-ref-prod-20261210b`; launcher `449136`; lock pid `449136` |
| Capture | `reports/20261210-191-capture.txt` (hash in `SHA256SUMS-191`) |

## Journal and submission state

- The journal's last event is still `c1-chain-check-20261210f` at
  `2026-12-10T14:29:46Z` (345 intents recorded; round
  `fc581c08f70d46dda8ee73a74948747a`). **No intent and no submitted event were
  recorded this round**, because nothing was submitted and nothing needs a new
  remote name.
- The known missing pre-submission intent for `hpo-ref-prod-20261210b` is the
  process gap disclosed in report 183. Live reconciliation finds exactly one
  launcher, one audit child and one session; no duplicate was created.
- No second HPO-REF run, no resume, no new attempt directory.

## Worktree inspection

The assigned worktree is parked on the older branch
`compute-20261209-round155` (`b787b04b9`) and carries 318 staged
deletions/modifications and 468 untracked scratch/worktree directories from
earlier rounds. It holds **no un-pushed deliverable**: `origin/coord/compute..HEAD`
is empty, and every current Compute result is on `origin/coord/compute`
(`30a7eacdd`, report 190) while the live run is remote. Nothing was staged,
deleted, moved or committed in it; this round's deliverable is built in the
clean worktree `.wt-r191` from `origin/coord/compute`.

## Tests and checks

- Read-only monitor: `tmux list-sessions`, `pgrep -af`, file counts, a
  traceback/error/STOP scan of the launcher log, `nvidia-smi`, `condor_q`,
  `condor_status`, `/proc/loadavg`, `/proc/meminfo`, `cotenancy.log`. No
  lease, no job, no submission, no test-label or evaluation-value read, no
  attempt-1 read.
- Hash verification of the seven bound inputs against `origin/main` (table
  above): all match.
- Docs-only deliverable branch: this report, its capture and its checksum
  file. No repository code, pin, note or test changed; no suite comparison is
  applicable.

## Review verdict

Not applicable to this monitor report (no code unit, no evidence unit, no
disposition). No independent review is claimed.

## What happens next / what the next round checks

1. **Same session, no new submission.** Check
   `tmux:hpo-ref-prod-20261210b` (launcher `449136`) and the stage-20261210g
   `run/` for `prod-20261210b.rc`, `stage.json` and `run/outcome_table.json`.
   When `g7_audit.json` reaches 252/252 the launcher must write the table,
   `stage.json` and its own `SHA256SUMS`; **do not submit a second HPO-REF
   run**.
2. **On completion:** verify the launcher's `SHA256SUMS`, count audit seed
   runs (primary 2,520 + secondary), report observed audit seed-run count and
   worker CPU-h against the 37.5 h bound (campaign phase was 3.145106
   worker-CPU-h), seal the stage record, and obtain the independent review.
   Only after that review is accepted run the single
   `d3_analysis analyse --hpo-ref` command above; the recomputed D.3a/D.3b
   families must match exactly (mismatch = STOP).
3. **D.3c stays pending** until the coordinator/author publish the reviewed
   C1–C9 interfaces, the fixed fixture, the sidecar digests, the
   seed-namespace check and the engineering-scope authorization.
4. **A4 item 9** becomes ready only after Local's runner is independently
   accepted (matched full-suite comparison) and the coordinator admits the Ada
   preflight; Ada GPUs 5–7 are idle now.

**Decided alone:** monitored read-only and reported the running job; took no
card, lease or submission; did not re-read deepthought2 after its SSH probe
timed out; left the parked worktree untouched.
