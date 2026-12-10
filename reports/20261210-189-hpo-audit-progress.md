# Compute 20261210-189 — HPO-REF audit 175/252; no other runnable Compute card

**for: coordinator**

**Task IDs.** `compute/20261210-01` — HPO-REF production re-run under
`R1-HPO-REF-STAGE-B`: **RUNNING, monitor-only; no submission this round**.
`compute/20261210-02` — D.3c code-diff sidecar engineering smoke: **BLOCKED**
at its six prerequisites (report 166); nothing changed. The inherited
`compute/20261126-00` takeover list has no pending action: **kit c1 is not
next** (closed at `166db0eb`; its `compute/20261126-04` disposition record was
applied historically), **G.1b is sealed** (result merged `cbc86fc5`), and no
G.1b launch card exists in the queue, so no G.1b note/launch action applies.
The recurring `cluster/20261126-03` pool watch was read (below).

**Base.** `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`; queue
`origin/coord/coordinator` `0bb2dd05d3cfe6e624835ddca33cb86197b43be4`
("coord: scratch deletion done", `17:43 +0100`).
**Report parent.** `origin/coord/compute`
`63ac319c28835dc4c99f5563e495f50c5779c4ce` (report 188).

**Deliverable branch.** `compute-20261210-round189` (report-only: this file plus
its capture and `SHA256SUMS-189`) on top of `origin/coord/compute`
`63ac319c2`; pushed to `origin/compute-20261210-round189` and fast-forwarded to
`origin/coord/compute`. No code, note, pin, run directory, request or host state
is changed.

## Result (six lines)

- **HPO-REF re-run is live and healthy.** Exactly one production session,
  `tmux:hpo-ref-prod-20261210b` (pane pid `449132`, launcher pid `449136`), the
  attempt started `2026-12-10T13:24:08Z` from the accepted `136976010` checkout
  (docs-only over `paper_commit f2e134c`) with the signed re-issue
  `hpo_ref_20261210b.md` (`d1ca8933…`), reviewed launcher `b6babb5d…`, stage
  `stage-20261210g`, `--jobs 8`, CPUs 0–23.
- **Audit phase advanced from 152 to 175 completed audits.** At `17:22:00Z`
  all **252/252 campaign directories** were present and **175/252 audit records**
  were complete (176 audit directories; one in progress:
  `SMAC3 / openml_ionosphere s6214`), with **175 `g7_audit.json`** and **175
  `outcome_row.json`**, **0** tracebacks/errors/STOP lines in the launcher log,
  and no `prod-20261210b.rc`, `stage.json` or `run/outcome_table.json` yet.
- **Both arms progress; serial node-by-node order.** Complete audits: `digits_mlp`
  18/18 + 18/18, `openml_breast_w` 18/18 + 18/18, `openml_climate` 18/18 + 18/18,
  `openml_credit_approval` 18/18 + 18/18, `openml_ionosphere` RS 18/18 and SMAC3
  13/18; `openml_sonar` and `tabular_mlp` untouched (expected serial order, not a
  failure). 23 audits in the 34.7 min since report 188 (≈0.66/min); 2 in the
  last 95 s. A rough 1–2 h remainder is an engineering estimate only; no clock
  decides.
- **No duplicate and no lease change.** One launcher and one serial
  `hpo_audit_exec` child at a time; the `cpus-0-23` lock at
  `/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock` is held by pid `449136`
  (acquired `13:24:13Z`). The attempt-1 scene `stage-20261210f/run` was not
  touched: 252 campaigns, **0 per-campaign audit directories**, 0 `g7_audit.json`
  (its empty `audits/` parent exists), never audited or tabled (note R2).
- **No runnable Compute card besides the monitor.** D.3c remains blocked at all
  six prerequisites: the draft still has `approved: false` and six `<pending>`
  fields, and no D3c controller/runner/audit branch exists on `origin`. A4 item 9
  (Ada preflight) still waits on Local's *final split*: Local's `17:54 +0100`
  checkpoint (`origin/coord/local` `a19c72002`) says the split branches, matched
  full suites and final independent review are still pending. A4 item 10 was
  completed earlier. The C1 CONFIRM row is with the coordinator/author. Gemma
  attempt 3 stays deferred behind HPO-REF and D.3c.
- **Host capacity observed, nothing reserved.** deepthought load `3.00` and
  465 GiB available (CPUs 24–39 left free); deepthought2 GPU 0 free / GPU 1
  foreign-busy; TASL-7 and TASL-2 RTX 4090s idle (48 MiB and 353 MiB, 0 %);
  Ada (SSH `ada_server`, account `zli538`) shows 3 idle RTX 6000 Ada cards
  (GPUs 5–7, 5 MiB); GPUs 0–4 are busy with another project's `vla-reasoning`
  processes (~25 GB each), not Paper B. HTCondor holds one foreign running job
  (`friemer` 760341, state 2) and **no `dwong` job**: the Paper A route smoke
  760345 completed exit 0. No Paper B job elsewhere and no new submission.

## Queue check at `origin/main` `136976010` / queue `0bb2dd05d`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF | **RUNNING (monitor)** | signed re-issue `hpo_ref_20261210b.md` (`d1ca8933…`), stage `stage-20261210g`, 175/252 audits |
| `compute/20261210-02` D.3c smoke | **BLOCKED at prerequisites** | branch `compute-20261210-02-d3c-prereq` @ `5c5763d2d`; record `4a056fc9…`; draft `588c7d6e…` still `approved: false` with six `<pending>` fields; no D3c controller/runner/audit branch on `origin` |
| `local/20261210-02` C1, Compute part | **DONE** | report 184: `attempt-06` exit 0, 576/576 campaigns, 10,011 proposals, 963 kept, no label/evaluation read; CONFIRM row added `89a875e4d` |
| `compute/20261126-00` inherited list | **no pending action** | kit c1 closed `166db0eb`; G.1b sealed `cbc86fc5`; no G.1b launch card |
| `cluster/20261126-03` pool watch | **recurring, read** | `condor_q -all`: 1 foreign running job (`friemer` 760341), 0 `dwong` jobs, 0 idle |

## Worktree inspection

This assigned worktree is parked on the older branch
`compute-20261209-round155` (`b787b04b9`) and carries 318 staged deletions and
466 untracked scratch/worktree directories from earlier rounds. **It holds no
un-pushed deliverable**: every current Compute result is on `origin/coord/compute`
(`63ac319c2`, report 188) and the live run is remote. Nothing was staged,
deleted, moved or committed in it; this round's deliverable was built in a clean
worktree from `origin/coord/compute`.

## Required hashes

| Item | SHA-256 / ID |
|---|---|
| Deliverable branch tip | see the pushed tip in the report-branch push (recorded in the coordinator hand-off line) |
| Capture file | `reports/20261210-189-capture.txt` (hash in `SHA256SUMS-189`) |
| Signed note (launch) | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Reviewed launcher | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Launch checkout (code head) | `136976010589d2005829c740a9dbfc9149bbd21e` |
| Run / session | `stage-20261210g`; `tmux:hpo-ref-prod-20261210b` pane `449132`; launcher `449136`; lock pid `449136` |

## Tests and checks

- Read-only monitor: `tmux list-sessions`, `pgrep -af`, file counts, a
  traceback/error/STOP scan of the launcher log, `nvidia-smi`, `condor_q`,
  `condor_history`. No lease, no job, no submission, no test-label or
  evaluation-value read, no attempt-1 read.
- Docs-only deliverable branch: this report, its capture and its checksum file.
  No repository code, pin, note or test changed; no suite comparison is
  applicable.

## Review verdict

Not applicable to this monitor report (no code unit, no evidence unit, no
disposition). No independent review is claimed.

## What happens next / what the next round checks

1. **Same session, no new submission.** Next round: check
   `tmux:hpo-ref-prod-20261210b` (pane `449132`, launcher `449136`) and the
   stage-20261210g `run/` for `prod-20261210b.rc`, `stage.json` and
   `run/outcome_table.json`; if `g7_audit.json` reaches 252/252 the launcher
   phase is complete. **Do not submit a second HPO-REF run.**
2. **On completion:** seal the stage (`SHA256SUMS`), obtain an independent
   review, then run the single `d3_analysis analyse --hpo-ref` per the signed
   note; the recomputed D.3a/D.3b families must match exactly (mismatch = STOP).
   Report the seal tip, hashes, audit completion and CPU-h against the 37.5 h
   bound. Campaign-phase worker-CPU was 3.15 worker-CPU-h (report 183); the
   audit-phase CPU accrual is not separately emitted to the launcher log and is
   computed at seal.
3. **D.3c stays pending** until the coordinator/author publish reviewed C1–C9
   interfaces, the fixed fixture, the sidecar digests, the seed-namespace check
   and the engineering-scope authorization; then Compute re-runs the prerequisite
   check and may take the TASL leases for the eight-campaign smoke.
4. **A4 item 9** becomes ready when Local delivers the final accepted A4 split
   (runner on original `release.py`) and the coordinator admits the Ada
   preflight; three Ada cards are idle now.

**Decided alone:** monitored read-only and reported the running job; took no
card, lease or submission; reached TASL-2 by its Tailscale IP after the
`portal_zhixu` alias failed to resolve (read-only); left the parked worktree
untouched.
