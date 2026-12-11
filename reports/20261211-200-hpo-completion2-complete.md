# Compute 20261211-200 — HPO-REF audit completion attempt 2 PASS: 36/36 audits, 252-row table sealed; independent result review requested; no STOP

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF audit-completion attempt 2 under
`R1-HPO-REF-STAGE-COMPLETION-B` (PLAN §10, 11 December 2026 (c)).
**Base.** `origin/main` `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c` (the merge that published the
signed note).
**Queue.** `origin/coord/coordinator` `60de0069ddde367605ae5f7b499896c111edf721`
("A4 NaN fix needs Sweep 1 too"), read after the completion finished.
**Report parent.** `origin/coord/compute` `4ad4ee216ee1fd42ff9e8c8fc63705abaa15480d`
(report 199).

**Deliverable branch.** `compute-20261211-round200` — this report, the remote capture and
`reports/SHA256SUMS-200` — on top of `origin/coord/compute` `4ad4ee216`; pushed as
`origin/compute-20261211-round200` and fast-forwarded to `origin/coord/compute`. Publication to
`main` remains the coordinator's.

## Result (six lines)

- **The authorised attempt-2 completion passed.** The detached session
  `tmux:hpo-completion2-20261211b` returned `RC 0` / `END 2026-12-11T01:30:29Z`; the completion
  status is `complete` and it wrote exactly the 36 missing `tabular_mlp` audits: 216 existing +
  36 new = **252 audits**, **0** failures, **0** manager calls, no new worker run.
- **The sealed scene is byte-intact.** `run/SHA256SUMS` verifies **29,937/29,937** after the
  completion (it also verified before, report 199); `run/STOP.json` is still
  `4062d1c3…`; the attempt-1 pair was moved to `stage-20261210g/completion-attempt-20261210a/`
  and verifies at `2e1305fd…` / `f5c158bb…`; no extra file and no `COMPLETION-STOP.json` exists.
- **The 252-row table validates in plan order.** `outcome_table.json` is
  `r1_d3_outcome/v2`, stage `HPO-REF`, **252 rows**, 126 RS / 126 SMAC3, 36 per node, 252 unique
  ids, **0 non-finite float fields**; `SHA256SUMS.completion` verifies **32,280/32,280**.
- **The completion is cheap and made no worker calls.** 36 audits used **3,354.449 s =
  0.9318 audit-CPU-h** (first audit 317.7 s warming the cache, others 1.36–99.5 s), below the
  note's ≈1.5 CPU-h estimate. The sealed campaign phase remains 5,040/5,040 worker successes and
  3.1451 worker-CPU-h, unchanged and not re-run.
- **All bindings hold.** Full, non-sparse, clean checkout of `39914c8f5` (status 0 lines,
  `sparse-checkout list` rc 128 "not sparse"); note `13e3e8ab…`, plan `7d831adc…`, preflight
  `f3bc87c1…`, launcher `5711c268…`, `audit.py` `efab80b2…`, `d3_analysis.py` `e10118d3…`,
  D28 `3d12ce05…`, G2 `4f5f686b…`.
- **No STOP; the single analysis is held for an independent result review.** The code tier-E
  review's conditions D1–D2 were met in the run (pre-check with `--note` and the note's
  `--preserved-attempt`, empty `git status --porcelain` recorded). A fresh reviewer is now
  checking the result; the one `d3_analysis analyse --hpo-ref` run starts only after acceptance.

## Job record

| Field | Value |
|---|---|
| Stable remote name | `tmux:hpo-completion2-20261211b` |
| Host / account | `deepthought` (`deepthought.etp.kit.edu`, `dwong`) |
| Kind | detached `tmux` session, pane PID `1100625` |
| Started | `2026-12-11T00:32:05Z` (`COMPLETE_START 00:33:31Z`) |
| Finished | `2026-12-11T01:29:55Z` (`RC 0` / `END 01:30:29Z`, 56 m 24 s) |
| Script / log | `/work/dwong/hpo_ref_stage_20261210/run_completion2_20261211b.sh` / `…/completion2-20261211b.out` |
| Check receipt | `/work/dwong/hpo_ref_stage_20261210/completion2-20261211b.check.json` |
| Command | `complete-audits --stage-dir …/stage-20261210g --note …/notes/hpo_ref_20261210d.md --jobs 8` |
| CPUs | `0-23` (Linux affinity), `--jobs 8`, audit parallelism 1 |
| Lease | acquired `00:33:07Z`, released with the process; the launcher leaves its owner file `cpus-0-23.lock` (pid `1101418`, now dead) — not a held lease |
| Session now | no `tmux` server, no `dwong` Condor job, load `1.33 1.59 1.85` at `01:34Z` |

The journal `intent` and `submitted` records for this key were written before and immediately
after the submission in report 199; the name is stable and searchable if SSH drops.

## What ran, in order

1. D2: the script recorded a **full non-sparse** checkout of
   `39914c8f54992549d3c06a017c118c7c2a8e6782`, `git status --porcelain` 0 lines, before the
   lease.
2. The two attempt-1 receipts were moved out of `run/` to the note's
   `completion-attempt-20261210a/` after hash checks; the sealed manifest verified **29,937/29,937**
   at `stage-precheck-20261211b.txt` and again at `stage-postmove-20261211b.txt`.
3. D1: `check-completion --note …/notes/hpo_ref_20261210d.md --preserved-attempt
   …/stage-20261210g/completion-attempt-20261210a` returned **rc 0** at `00:32:40Z`, with the
   seven `sigma_node` values and the 216/36 scene split.
4. Only then `complete-audits --jobs 8` ran in the same session, on CPUs 0–23, and sealed the
   completion at `01:29:55Z`.

## Verification (read after the run)

| Item | Observed |
|---|---|
| `run/SHA256SUMS` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012`, `sha256sum -c` **rc 0**, 29,937 OK |
| `run/STOP.json` | `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| Preserved `COMPLETION-STOP.json` | `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf` |
| Preserved `SHA256SUMS.completion` | `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` |
| `completion.json` | `3ab2684460074436db63f5b23ff8e329f140afb9e37f49c4da24c494e958c0ed`, status `complete`, `manifest_reverified_after: true` |
| `stage.json` | `5b033fcae58e53e35a72f68af09139554c9a62eaa359bd87d317722c05df3cf6`, status `complete`, 216 existing + 36 completed |
| `outcome_table.json` | `cdd4f29fa3920dc66a1f603e42284b1ca934eb433504031db99f72def0d6e4bc`, 252 rows, 0 non-finite |
| `SHA256SUMS.completion` | `6029600500002d6a75f656988b572d23b030af16df65fdcd49bbe35cc697bc31`; `sha256sum -c` **rc 0**, 32,280 OK |
| `completion-cotenancy.log` | `720ac8e27a4737256784a1ce615126a7d7c8e2a4d79d6fce1010e5fc0ec2753c`; 8 workers, foreign 901–940 processes / 17.9–24.1 GiB (count and memory only) |
| Completion cache | `99d28bb62feab7699def5885a123d1bd6f84cbc0f931b7de4b60506ef6c1e358` |
| Audit directories | 252 total; 36 `tabular_mlp`; 0 empty |
| `git status --porcelain` in the checkout | 0 lines; not sparse |

No label, evaluation partition or `openml_test`/`T1` path was read; this completion only appends
the 36 audit directories and its own completion cache, scratch, co-tenancy log, receipts and
table, exactly as the note binds.

## Tests and review

- **No repository code changed this round.** The reviewed code is `39914c8f5`; the focused
  tests (21 passed) and the full-suite comparison (0 new failure/error ids, +9 passes) are the
  ones recorded in review `review-20261211-hpo-completion2-claude` @ `009614773`.
- **Code tier-E review:** ACCEPTED WITH CONDITIONS D1–D2 @ `39914c8f5`. **Both conditions are
  evidenced above**: D1 = `check-completion` with `--note` and the note's
  `--preserved-attempt`; D2 = empty `git status --porcelain` recorded before the lease.
- **Result review:** requested from a fresh reviewer on
  `review-20261211-hpo-completion2-result`; it is read-only and may verify the same remote
  hashes. Its verdict is recorded in the next report. The analysis is not run before acceptance.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` base | `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c` |
| Queue `coord/coordinator` | `60de0069ddde367605ae5f7b499896c111edf721` |
| Report parent `coord/compute` | `4ad4ee216ee1fd42ff9e8c8fc63705abaa15480d` |
| Signed note `hpo_ref_20261210d.md` | `13e3e8ab159087cb1418a6fa11d2fef69c42a7642a077de3a755aa6c27cbc77e` |
| Attempt-2 code checkout (`paper_commit`) | `39914c8f54992549d3c06a017c118c7c2a8e6782` |
| Launcher `r1/c3/d3/hpo_stage.py` | `5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973` |
| `r1/c3/audit.py` | `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| D28 noise summary / G2 constants | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` / `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Plan / preflight / frozen rev 7 | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` / `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` / `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Sealed `run/SHA256SUMS` / `STOP.json` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` / `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| Attempt-1 preserved pair | `2e1305fd…` (STOP) / `f5c158bb…` (manifest) |
| `completion.json` / `stage.json` | `3ab2684460074436db63f5b23ff8e329f140afb9e37f49c4da24c494e958c0ed` / `5b033fcae58e53e35a72f68af09139554c9a62eaa359bd87d317722c05df3cf6` |
| `outcome_table.json` / `SHA256SUMS.completion` | `cdd4f29fa3920dc66a1f603e42284b1ca934eb433504031db99f72def0d6e4bc` / `6029600500002d6a75f656988b572d23b030af16df65fdcd49bbe35cc697bc31` |
| Inputs for the held analysis | D.3a table `85c28272…`; D.3b table `81be8b5a…`; D.3b note `3410b8dd…`; pre-declaration `25960536…` (all matched on `main`) |

## What happens next

1. **Independent result review** of this completion (`review-20261211-hpo-completion2-result`).
   If accepted, Compute runs the single frozen analysis:
   `python -m r1.c3.d3_analysis analyse --d3a … --d3b … --d3b-note … --hpo-ref
   /work/dwong/hpo_ref_stage_20261210/stage-20261210g/run/outcome_table.json
   --predeclaration … --out <fresh>` from the full checkout of `39914c8f5`, at `e10118d3…`,
   and reports the HPO-REF reference rows plus the exact D.3a/D.3b reproduction check.
2. **A STOP in the analysis preserves the scene and is reported; the output path is
   exclusive-create and never overwritten.**
3. **A4 waits on Local.** The coordinator's latest line (02:30) cards the Sweep 1 reader fix to
   Local; Compute will re-run `build-inputs` only from the new reviewed `code_commit`. The
   values-free Sweep 1 node-set check is being done this round and is reported separately.
4. **`compute/20261211-01` theory diagnostics** stays behind HPO completion (now nearly done) and
   the A4 Ada steps; C1 waits on the T0 test/evaluation release; Gemma attempt 3 is deferred.

## Idle, running elsewhere, blocked

| Item | State |
|---|---|
| HPO-REF completion attempt 2 | **PASS** — `tmux:hpo-completion2-20261211b`, pane `1100625`, ended `01:30:29Z`, no live session |
| Single `d3_analysis analyse --hpo-ref` | **held** for the independent result review, then run |
| A4 Ada preflight | **blocked** on Local's merged Sweep 1+2 NaN-reader fix and a new reviewed `code_commit` |
| `compute/20261211-01` theory diagnostics | **waits** behind HPO analysis + A4 Ada steps |
| D.3c smoke | **blocked** on its Local/Design units and signed engineering scope |
| C1 full analysis | **waits** on the T0 test/evaluation release |
| Gemma attempt 3 | **deferred** |
| Other hosts | TASL-2 / TASL-7 / Ada not used this round; deepthought has no `dwong` Condor job |

## Decided alone

Read the finished completion and verified it read-only; did not re-run, resume or alter any
audit, campaign, manifest, receipt or note; did not start the analysis before review; did not
touch another user's process; left the stale owner file `cpus-0-23.lock` in place rather than
deleting remote state. Requested a fresh independent result review before the one analysis.

## Worktree inspection

The assigned worktree stays parked on `compute-20261209-round155` (`b787b04b9`) with earlier
staged changes and untracked scratch; it holds no un-pushed deliverable and nothing there was
staged, deleted, moved or committed this round. This report was built in `.wt-r200` from
`origin/coord/compute` `4ad4ee216`. The completion and analysis checkout on deepthought is
`/work/dwong/hpo_ref_stage_20261210/code-hpo-completion2-full` at `39914c8f5`.
