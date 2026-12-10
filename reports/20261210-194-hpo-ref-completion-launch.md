# Compute 20261210-194 — HPO-REF remedy-B completion launched once; running; no other runnable card

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF remedy-B audit completion: the 36 unaudited
`tabular_mlp` campaigns of the sealed `stage-20261210g`.

**Base.** `origin/main` `6a0936e671b5f4bb89e3b01b72ed1314b5f96668`
("Merge HPO-REF remedy-B completion (R1-HPO-REF-STAGE-COMPLETION, signed note 9a5773d1,
paper 403bbe03)", 22:53 +0100), the base named by the coordinator's completion
instruction and by the PLAN §10 row `R1-HPO-REF-STAGE-COMPLETION`. Report 193 was
prepared before this merge on `0b303864`.

**Queue.** `origin/coord/coordinator` `3bc3eba98df33ef61a5c825b37a4fd01512a40f1`
("coord: diagnostics F4 decided; D.3c Q1–Q8 to the author", 22:55 +0100). The completion
instruction is the final section of `tasks/compute/20261210-01-hpo-ref-prep.md`
("PUBLISHED — run the remedy-B completion once") and matches the PLAN §10 row
`R1-HPO-REF-STAGE-COMPLETION` on main.

**Report parent.** `origin/coord/compute` `8243efa834b007982ad3118319aa858bc16155bd`
(report 193).

## Result (six lines)

- **The completion was launched exactly once and is running.** Detached tmux
  `hpo-ref-completion-20261210a` (pane PID `990992`, python PID `991037`) started
  `2026-12-10T21:56:40Z` on deepthought, from a detached checkout of the reviewed code
  commit, under the signed note.
- **The pre-run read-only check passed on that exact checkout.** 252 campaigns,
  216 completed audits, 36 missing audits (all `tabular_mlp`, s6201–s6218), one empty
  failed audit directory (`HPO-REF__RS__tabular_mlp__s6201__r0`), sealed manifest
  `672ad65f…` over 29,937 entries.
- **The code and note bind as the PLAN row requires.** HEAD
  `403bbe03f4e19354767ff46a499656e4ae5bc1d3` (a detached sparse checkout; `r1/` clean
  including untracked files), signed note `hpo_ref_20261210c.md` sha256 `9a5773d1…`,
  launcher `c6610f2e…`, pre-declaration `25960536…`, CPUs 0–23, `--jobs 8`.
- **No STOP yet.** At the last read the process was in the scene verification before
  the lease (no `completion.json`, no `audit-cache-completion.jsonl`, no
  `completion-cotenancy.log`; 216 audit dirs, unchanged). Output and receipts are under
  `/work/dwong/hpo_ref_stage_20261210/`.
- **No other Compute card is runnable.** D.3c is blocked on the author's Q1–Q8;
  A4 item 9 waits on the coordinator's Ada admission after Local's n1/n2; C1 waits on
  the T0 test/evaluation release; Gemma attempt 3 stays deferred behind HPO-REF and
  D.3c.
- **No duplicate exists.** The attempt-2 production tmux session, launcher and audit
  child are gone; only this completion session and its python child exist.

## Launch record

| Item | Value |
|---|---|
| Task | `compute/20261210-01` |
| Remote name | `hpo-ref-completion-20261210a` |
| Kind / host | `tmux` / `deepthought` |
| Session / pane PID | `hpo-ref-completion-20261210a` / `990992` |
| Python PID / command | `991037`, `python -m r1.c3.d3.hpo_stage complete-audits` |
| Started (UTC) | `2026-12-10T21:56:40Z` (`completion-20261210a.started`) |
| Checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-completion` |
| HEAD | `403bbe03f4e19354767ff46a499656e4ae5bc1d3` |
| `r1/` cleanliness | 0 dirty/untracked lines (`git status --porcelain --untracked-files=all -- r1`) |
| Signed note | `docs/r1/authorizations/hpo_ref_20261210c.md`, sha256 `9a5773d1…` |
| Stage | `/work/dwong/hpo_ref_stage_20261210/stage-20261210g` |
| Script | `/work/dwong/hpo_ref_stage_20261210/run_completion_20261210a.sh` |
| Output | `/work/dwong/hpo_ref_stage_20261210/completion-20261210a.out` |
| CPU block | 0–23; SSH affinity 0–39 covered it; `cpus-0-23.lock` had no holder at launch |

The launcher acquires the stage's `cpus-0-23.lock` with `flock`, applies the 0–23
affinity and the thread caps, re-verifies the sealed scene, audits exactly the 36
missing campaigns with a fresh completion cache/scratch/cotenancy, re-verifies the
original manifest and the 216 audits, and writes `outcome_table.json`, `completion.json`,
`stage.json` and `SHA256SUMS.completion`.

## Pre-run scene check (read-only, exact checkout 403bbe03)

| Item | Observation |
|---|---|
| Campaigns | 252/252 |
| Completed audits | 216 (six nodes 36/36) |
| Missing audits | 36, all `tabular_mlp` s6201–s6218 (18 RS + 18 SMAC3) |
| Empty audit dirs | exactly `HPO-REF__RS__tabular_mlp__s6201__r0` |
| Sealed manifest | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012`, 29,937 entries |
| Sealed STOP | `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| Plan / preflight | canonical `7d831adc…` (file `f78d6ffb…`) / `f3bc87c1…` |
| Prior completion output | none |

## Review and conditions

The remedy-B code review is `review-20261210-hpo-remedy-b-claude` @
`0bfc264fae6838142f9d59006e177b9c4a486767`:
**ACCEPTED WITH CONDITIONS C1–C2** at `403bbe03`. Both conditions are applied here:

- **C1:** `paper_commit` is exactly `403bbe03…`; the completion runs from a detached
  checkout of that commit, not a main merge.
- **C2:** `--note` is the absolute path of the published main copy copied into the
  checkout's `docs/`, not a path from a branch tip; the note is not committed, so HEAD
  stays `403bbe03`.

No code changed in this round, so no new suite run is claimed; report 193 carries the
focused/full-suite evidence at the same code tip (`0 new` failure IDs).

## Journal and submission state

- Intent recorded before submission for `hpo-ref-completion-20261210a`
  (`compute/20261210-01`, deepthought, tmux).
- `submitted` recorded at `2026-12-10T21:56:50Z` with the session name, pane PID,
  python PID, paths, code tip and note hash.
- Journal now carries 346 intents; no pending `intent` for this task.

## Queue state at the end of this step

| Item | State |
|---|---|
| `compute/20261210-01` HPO-REF completion | **RUNNING**; this is the only active Compute job |
| `compute/20261210-02` D.3c smoke | **BLOCKED** — author row Q1–Q8 needed (AUTHOR.md, 22:55 +0100); six prerequisites still open |
| A4 item 9 (Ada preflight) | **WAITS** — Local n1/n2 then coordinator admission; no compute card yet |
| C1 full analysis | **WAITS** — T0 test/evaluation release |
| Gemma attempt 3 | **DEFERRED** — behind HPO-REF and the D.3c smoke |
| `compute/20261126-00` inherited list | **no pending action** — kit c1 closed at `166db0eb`; `compute/20261126-04` applied historically; expansion note published and G.1b sealed at `cbc86fc5`; no G.1b launch card |
| `cluster/20261126-03` pool watch | read this round: NEMO2 H200 slots are advertised again (`g4401`, `g4402`), but none is free (claimed/retiring; one slot advertises 0 GPUs); deepthought2 L40S 1 unclaimed idle; no `dwong` batch job |

## What happens next

1. **Monitor the completion** by tmux name and the output/receipt paths above. On
   completion, verify: 36 new audit directories; the original 29,937-entry manifest
   still verifies; the 216 audits untouched; `completion.json`, `stage.json`,
   `SHA256SUMS.completion` and the 252-row `outcome_table.json` hashes recorded.
2. **If it STOPs,** preserve the scene and report; no retry without a new author row.
3. **Then** seal the completion scene, route the independent review, and run the single
   frozen `d3_analysis analyse --hpo-ref` (D.3a/D.3b families must reproduce exactly;
   reference rows are differences only). Publication remains the coordinator's.

## Required hashes

| Item | SHA-256 / ID |
|---|---|
| Base main | `6a0936e671b5f4bb89e3b01b72ed1314b5f96668` |
| Queue | `3bc3eba98df33ef61a5c825b37a4fd01512a40f1` |
| Report parent | `8243efa834b007982ad3118319aa858bc16155bd` |
| Signed completion note | `9a5773d17f9922747dfbe98cb97337d996e1309b23cd9a3eb504d02f85d48eea` |
| Code checkout | `403bbe03f4e19354767ff46a499656e4ae5bc1d3` |
| Launcher `hpo_stage.py` | `c6610f2e8f8360e9e01844c5faf8215cde2880556c0c074ab44ecc4af32d1af4` |
| `audit.py` | `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` |
| Frozen pre-declaration rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Sealed stage manifest / STOP | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` / `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| Plan canonical / preflight | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` / `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| Capture | `reports/20261210-194-capture.txt` (hash in `SHA256SUMS-194`) |

## Decided alone

Prepared the completion checkout as a **sparse** detached worktree (`r1/`, the
authorization directory and `canon/` only) because two full checkouts of the 17k+ file
tree stalled in uninterruptible I/O on `/work`; the sparse tree is a real git worktree
with clean `r1/`, so it satisfies the launcher's cleanliness and `paper_commit` checks.
Copied the published note as an untracked file into that checkout (C2's allowed
alternative) and passed its absolute path. Launched in a detached tmux session under the
stable name `hpo-ref-completion-20261210a`; did not relaunch, resume, edit the note or
the sealed scene.

## Worktree inspection

The assigned worktree remains parked on `compute-20261209-round155` (`b787b04b9`) with
earlier-round staged changes and untracked scratch; it holds no un-pushed deliverable
and nothing there was staged, deleted, moved or committed this round. This report is
built on a fresh report-only branch `compute-20261210-round194` from `origin/coord/compute`
`8243efa83` in `.wt-r194`.
