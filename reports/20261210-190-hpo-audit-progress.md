# Compute 20261210-190 — HPO-REF audit 188/252; analysis inputs verified; no other runnable card

**for: coordinator**

**Task IDs.** `compute/20261210-01` — HPO-REF production re-run under
`R1-HPO-REF-STAGE-B`: **RUNNING, monitor-only; no submission this round**.
`compute/20261210-02` — D.3c code-diff sidecar engineering smoke: **BLOCKED**
at its six prerequisites (report 166); nothing changed. The inherited
`compute/20261126-00` takeover list has no pending action: kit c1 closed at
`166db0eb`, its `compute/20261126-04` disposition was applied historically,
G.1b is sealed (`cbc86fc5`), and no G.1b launch card exists in the current
queue. The 10 December runbook §2 queue (`compute/20261210-01`, `-02`)
supersedes that historical numbering. The recurring `cluster/20261126-03`
pool watch was read (below).

**Base.** `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`; queue
`origin/coord/coordinator` `0bb2dd05d3cfe6e624835ddca33cb86197b43be4`
("coord: scratch deletion done", `17:43 +0100`).
**Report parent.** `origin/coord/compute`
`930993ceb7a5c47c36fb1006b51383e1568a36f5` (report 189).

**Deliverable branch.** `compute-20261210-round190` (report-only: this file,
its capture and `SHA256SUMS-190`) on top of `origin/coord/compute`
`930993ceb`; pushed to `origin/compute-20261210-round190` and fast-forwarded
to `origin/coord/compute`. No code, note, pin, run directory, request or host
state is changed.

**Report-content commit.** `36bce9c0b5bb486ff95ba2208ccd3ddfdb7964b6` (this
report plus its capture; the tip-record commit follows it).

## Result (six lines)

- **HPO-REF re-run is live and healthy.** Exactly one production session,
  `tmux:hpo-ref-prod-20261210b` (tmux new-session pid `449131`, launcher pid
  `449136`), the attempt started `2026-12-10T13:24:08Z` from the accepted
  `136976010` checkout (docs-only over `paper_commit f2e134c`) with the signed
  re-issue `hpo_ref_20261210b.md` (`d1ca8933…`), reviewed launcher `b6babb5d…`,
  stage `stage-20261210g`, `--jobs 8`, CPUs 0–23.
- **Audit phase advanced from 175 to 188 completed audits.** At
  `17:57:33Z` all **252/252 campaign directories** were present and
  **188/252 audit records** were complete (189 audit directories; one in
  progress: `RS / openml_sonar s6209`), with **188 `g7_audit.json`** and
  **188 `outcome_row.json`**, **0** traceback/error/STOP lines in the
  launcher log, and no `prod-20261210b.rc`, `stage.json` or
  `run/outcome_table.json` yet.
- **Both arms progress; serial node-by-node order.** Complete audits:
  `digits_mlp` 18/18 + 18/18, `openml_breast_w` 18/18 + 18/18,
  `openml_climate` 18/18 + 18/18, `openml_credit_approval` 18/18 + 18/18,
  `openml_ionosphere` 18/18 + 18/18, `openml_sonar` RS 8/18 and SMAC3 0/18;
  `tabular_mlp` untouched (expected serial order, not a failure). RS 98 /
  SMAC3 90 complete. 13 audits in the 35.5 min since report 189
  (≈0.37/min); a rough 2.5–3 h remainder is an engineering estimate only; no
  clock decides.
- **No duplicate and no lease change.** One launcher and one serial
  `hpo_audit_exec` child at a time; the `cpus-0-23` lock at
  `/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock` is held by pid `449136`
  (acquired `13:24:13Z`). The attempt-1 scene `stage-20261210f/run` was not
  touched (252 campaigns, 0 per-campaign audit directories, 0
  `g7_audit.json`; never audited or tabled, note R2).
- **Analysis inputs are verified and ready for the single post-seal run.**
  Every digest the signed note binds matches `origin/main` exactly: D.3a
  table `85c28272…`, D.3b table `81be8b5a…`, signed D.3b note `3410b8dd…`,
  analysis script `e10118d3…`, launcher `b6babb5d…`, frozen rev-7
  pre-declaration `25960536…`, signed re-issue `d1ca8933…`. The exact
  analysis command and exclusive-create output rule are recorded below. No
  analysis was run before the sealed table exists.
- **No runnable Compute card besides the monitor.** D.3c remains blocked at
  all six prerequisites: the draft still has `approved: false` and six
  `<pending>` fields, and no D3c controller/runner/audit branch exists on
  `origin`. A4 item 9 (Ada preflight) is **still not admitted**: Local
  pushed `local-20261210-01-a4-runner-final` `5a5bcf8de` at `18:43:59 +0100`,
  but its own record calls the Compute handoff *proposed only* and requires
  the signed amendment, independent acceptance, the matched full-suite
  comparison and coordinator routing first. The C1 CONFIRM row is with the
  coordinator/author. Gemma attempt 3 stays deferred behind HPO-REF and D.3c.

## Queue check at `origin/main` `136976010` / queue `0bb2dd05d`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF | **RUNNING (monitor)** | signed re-issue `hpo_ref_20261210b.md` (`d1ca8933…`), stage `stage-20261210g`, 188/252 audits |
| `compute/20261210-02` D.3c smoke | **BLOCKED at prerequisites** | `compute-20261210-02-d3c-prereq` @ `5c5763d2d`; record `4a056fc9…`; draft `588c7d6e…` still `approved: false`, six `<pending>` fields; no D3c controller/runner/audit branch on `origin` |
| `local/20261210-02` C1, Compute part | **DONE** | report 184: `attempt-06` exit 0, 576/576 campaigns, 10,011 proposals, 963 kept, no label/evaluation read; CONFIRM row added `89a875e4d` |
| `compute/20261126-00` inherited list | **no pending action** | kit c1 closed `166db0eb`; G.1b sealed `cbc86fc5`; no G.1b launch card |
| `cluster/20261126-03` pool watch | **recurring, read** | `condor_q -all`: 1 foreign running job (`friemer` 760341), 0 `dwong` jobs, 0 idle; 184 slots total, 164 claimed, 9 owner, 10 unclaimed |
| A4 item 9 (Ada preflight) | **waits** | Local `local-20261210-01-a4-runner-final` @ `5a5bcf8e` (their record: proposed handoff only); needs signed amendment, independent acceptance, matched suite, coordinator admission |
| Gemma attempt 3 | **deferred** | queued after HPO-REF and the D.3c smoke; no card names it |
| G.1b expansion | **closed, no action** | sealed at `cbc86fc5`; no launch card or note pending |
| A4/gate, manuscript, Paper C Q2 | **owned by Local/Writer** | no Compute action |

The queue did not move this round (`0bb2dd05d`, `17:43 +0100`); no new Compute
card, signed note or review appeared on `origin/coord/coordinator`.

## HPO-REF live state (`2026-12-10T17:57:33Z`, deepthought)

| Item | Observation |
|---|---|
| Session / job | `tmux:hpo-ref-prod-20261210b`; new-session `449131`; launcher `449136`; elapsed `04:33:25` |
| Host / lease | deepthought, `dwong`; CPUs 0–23 (`cpus-0-23.lock`, pid `449136`, acquired `13:24:13Z`); no GPU |
| Signed note | `hpo_ref_20261210b.md` sha256 `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Code checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-b` HEAD `136976010…`, docs-only over `paper_commit f2e134c` |
| Launcher | `r1/c3/d3/hpo_stage.py` sha256 `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Campaigns | 252/252 directories; campaign phase complete (5,040/5,040 worker successes, 3.145106 worker-CPU-h) |
| Audits | 188/252 records complete; 189 directories; in progress `RS / openml_sonar s6209` |
| Arm split | RS 98, SMAC3 90 |
| Node split | `digits_mlp`, `openml_breast_w`, `openml_climate`, `openml_credit_approval`, `openml_ionosphere`: 36/36 each; `openml_sonar`: 8/36 (RS only); `tabular_mlp`: 0/36 |
| Stop state | no `.rc`, no `stage.json`, no `outcome_table.json`; log traceback/error/STOP scan 0 |
| Host load | load average `3.59, 3.87, 3.95`; 465 GiB memory available (co-tenants unaffected) |

## Other capacity observed (read-only, nothing reserved)

| Host | Observation |
|---|---|
| deepthought | 40 CPUs; our HPO-REF block 0–23 leased; load 3.59; 465 GiB available; TITAN X GPUs idle (0 MiB) |
| deepthought2 | L40S 0 free (3 MiB), L40S 1 foreign-busy (19,057 MiB, 100 %) |
| TASL-7 | RTX 4090 idle (48 MiB, 0 %) |
| TASL-2 | RTX 4090 idle (353 MiB, 0 %); reached as `dowling@100.120.160.70` after the `portal_zhixu` alias failed to resolve |
| Ada | 8 × RTX 6000 Ada; GPUs 5–7 idle (5 MiB); GPUs 0–4 busy with another project (`vla-reasoning`, ~25 GB each), not Paper B |
| ETP pool | 184 slots, 164 claimed, 9 owner, 10 unclaimed; 1 foreign job (`friemer` 760341); 0 `dwong` jobs |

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
| Report parent | `origin/coord/compute` `930993ceb7a5c47c36fb1006b51383e1568a36f5` |
| Signed note (launch) | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Reviewed launcher | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Analysis script (rev-7 §9) | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| D.3a outcome table | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| D.3b outcome table | `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Frozen rev-7 pre-declaration | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Launch checkout | `136976010589d2005829c740a9dbfc9149bbd21e` |
| Run / session | `stage-20261210g`; `tmux:hpo-ref-prod-20261210b`; launcher `449136`; lock pid `449136` |
| Capture | `reports/20261210-190-capture.txt` (hash in `SHA256SUMS-190`) |

## Journal and submission state

- The journal's last event is still `c1-chain-check-20261210f` at
  `2026-12-10T14:29:46Z`. **No intent and no submitted event were recorded
  this round**, because nothing was submitted.
- The known missing pre-submission intent for `hpo-ref-prod-20261210b` is the
  process gap disclosed in report 183. Live reconciliation finds exactly one
  launcher and one session; no duplicate was created.
- No second HPO-REF run, no resume, no new attempt directory.

## Worktree inspection

The assigned worktree is parked on the older branch
`compute-20261209-round155` (`b787b04b9`) and carries 318 staged deletions and
466 untracked scratch/worktree directories from earlier rounds. **It holds no
un-pushed deliverable**: every current Compute result is on
`origin/coord/compute` (`930993ceb`, report 189) and the live run is remote.
Nothing was staged, deleted, moved or committed in it; this round's deliverable
was built in a clean worktree from `origin/coord/compute` (`.wt-report-190`).

## Tests and checks

- Read-only monitor: `tmux list-sessions`, `pgrep -af`, file counts, a
  traceback/error/STOP scan of the launcher log, `nvidia-smi`, `condor_q`,
  `condor_status`. No lease, no job, no submission, no test-label or
  evaluation-value read, no attempt-1 read.
- Hash verification of the seven bound inputs against `origin/main` (table
  above): all match.
- Docs-only deliverable branch: this report, its capture and its checksum
  file. No repository code, pin, note or test changed; no suite comparison is
  applicable.

## Review verdict

Not applicable to this monitor report (no code unit, no evidence unit, no
disposition). No independent review is claimed.

## What happens next / what the next round checks

1. **Same session, no new submission.** Next round: check
   `tmux:hpo-ref-prod-20261210b` (launcher `449136`) and the stage-20261210g
   `run/` for `prod-20261210b.rc`, `stage.json` and `run/outcome_table.json`;
   when `g7_audit.json` reaches 252/252 the launcher phase is complete.
   **Do not submit a second HPO-REF run.**
2. **On completion:** seal the stage (`SHA256SUMS`), obtain an independent
   review, then run the single `d3_analysis analyse --hpo-ref` command above;
   the recomputed D.3a/D.3b families must match exactly (mismatch = STOP).
   Report the seal tip, hashes, audit seed-run count and CPU-h against the
   37.5 h bound. The campaign phase was 3.145106 worker-CPU-h.
3. **D.3c stays pending** until the coordinator/author publish the reviewed
   C1–C9 interfaces, the fixed fixture, the sidecar digests, the seed-namespace
   check and the engineering-scope authorization.
4. **A4 item 9** becomes ready only after Local's runner is independently
   accepted (matched full-suite comparison) and the coordinator admits the Ada
   preflight; three Ada cards are idle now.

**Decided alone:** monitored read-only and reported the running job; took no
card, lease or submission; reached TASL-2 as `dowling@100.120.160.70` after the
`portal_zhixu` alias failed to resolve (read-only); left the parked worktree
untouched.
