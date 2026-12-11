# Compute 20261211-199 — HPO-REF audit-completion attempt 2 is running after a PASS pre-check; no STOP

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF audit completion attempt 2 under
`R1-HPO-REF-STAGE-COMPLETION-B` (PLAN §10, 11 December 2026 (c)).
**Base.** `origin/main` `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c`; the signed note
`docs/r1/authorizations/hpo_ref_20261210d.md` is on that tree.
**Queue.** `origin/coord/coordinator` `2077df9516f7796e6c255443fa9bba1851b9cad9`
("HPO attempt-2 published; run cleared"), whose card says: move receipts → clean full
checkout → pre-check → `complete-audits` once.
**Report parent.** `origin/coord/compute` `a4557233d3e2cd62a84497b1a9cb47a26d4d8e73`
(report 198).

**Deliverable branch.** `compute-20261211-round199` (progress report: this file, the capture,
the check JSON and `SHA256SUMS-199`) on top of `origin/coord/compute` `a4557233d`; pushed as
`origin/compute-20261211-round199` and fast-forwarded to `origin/coord/compute`. Publication to
`main` remains the coordinator's.

## Result (six lines)

- **The authorized attempt-2 completion is running.** `check-completion` passed at
  `2026-12-11T00:32:40Z` with `--note` and the note's exact `--preserved-attempt`, after the
  operator move; `complete-audits --jobs 8` then started in a detached tmux on deepthought
  CPUs 0–23. It audits the 36 unaudited `tabular_mlp` campaigns only.
- **The scene was in the expected pre-run state and is preserved.** The sealed manifest
  verified `29,937/29,937` before and after moving the two attempt-1 receipts to
  `completion-attempt-20261210a/`; both receipt hashes are unchanged at the preserved path, and
  neither file remains under `run/`.
- **The D2 checkout is the reviewed full checkout.** Detached at
  `39914c8f54992549d3c06a017c118c7c2a8e6782`, `git status --porcelain` empty, not sparse,
  launcher `5711c268…`, D28 summary `3d12ce05…`, G2 constants `4f5f686b…`.
- **The D1 receipt says exactly what the note expects:** 252 campaigns, 216 completed audits,
  36 missing audits (RS and SMAC3 `tabular_mlp` s6201–s6218), seven frozen `sigma_node` values,
  preserved attempt stop `2e1305fd…` and manifest `f5c158bb…`, note hash `13e3e8ab…`, plan hash
  `7d831adc…`.
- **No label, evaluation value, campaign or earlier audit was written.** The completion only
  appends the 36 new audit directories and its own completion cache, scratch, co-tenancy log,
  receipts and table. No worker run is re-executed and no GPU is used.
- **No other Compute card is runnable while it runs.** A4 stays blocked on Local's NaN-reader
  fix, D.3c on its units/signed engineering scope, theory diagnostics behind this completion and
  the A4 Ada steps, C1 on the T0 test release, Gemma attempt 3 deferred.

## Job record

| Field | Value |
|---|---|
| Stable remote name | `tmux:hpo-completion2-20261211b` |
| Host / account | `deepthought` (`deepthought.etp.kit.edu`, `dwong`) |
| Kind | detached `tmux` session, pane PID `1100625` |
| Started | `2026-12-11T00:32:06Z` (`COMPLETE_START 00:32:40Z`) |
| Script / log | `/work/dwong/hpo_ref_stage_20261210/run_completion2_20261211b.sh` / `…/completion2-20261211b.out` |
| Check receipt | `/work/dwong/hpo_ref_stage_20261210/completion2-20261211b.check.json` |
| Command | `complete-audits --stage-dir …/stage-20261210g --note …/notes/hpo_ref_20261210d.md --jobs 8` |
| CPUs | 0–23 (Linux affinity), `--jobs 8`, audit parallelism 1 (the reviewed code) |
| Status at this report | running, first audit `HPO-REF__RS__tabular_mlp__s6201__r0` in flight since `00:33:39Z`; no STOP |

Journal `intent` and `submitted` records were written with the same task, host, kind and key
before and immediately after the submission; the remote name is stable and searchable if SSH
drops.

## What ran, in order

1. The published note was copied from `origin/main` to
   `/work/dwong/hpo_ref_stage_20261210/notes/hpo_ref_20261210d.md` (absolute path outside the
   completion checkout) and hashed `13e3e8ab…`.
2. `run/SHA256SUMS` verified `29,937/29,937`; `COMPLETION-STOP.json` `2e1305fd…` and
   `SHA256SUMS.completion` `f5c158bb…` were moved into the fresh
   `completion-attempt-20261210a/`; the manifest verified `29,937/29,937` again.
3. In `code-hpo-completion2-full`: `git status --porcelain` printed zero lines; `git
   sparse-checkout list` returned rc 128 ("this worktree is not sparse").
4. `check-completion --stage-dir … --preserved-attempt …/completion-attempt-20261210a
   --note …/hpo_ref_20261210d.md` returned rc 0 and the receipt summarized below.
5. Only then the script started `complete-audits` in the same detached session; the check and
   the completion share the session so a check refusal would leave no run.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` base | `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c` |
| Queue `coord/coordinator` | `2077df9516f7796e6c255443fa9bba1851b9cad9` |
| Report parent `coord/compute` | `a4557233d3e2cd62a84497b1a9cb47a26d4d8e73` |
| Signed note `hpo_ref_20261210d.md` | `13e3e8ab159087cb1418a6fa11d2fef69c42a7642a077de3a755aa6c27cbc77e` |
| Attempt-2 code checkout (`paper_commit`) | `39914c8f54992549d3c06a017c118c7c2a8e6782` |
| Launcher `r1/c3/d3/hpo_stage.py` | `5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973` |
| D28 noise summary / G2 constants | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` / `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Sealed `run/SHA256SUMS` / `STOP.json` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` / `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| Attempt-1 receipts (now preserved) | `COMPLETION-STOP.json` `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf`; `SHA256SUMS.completion` `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` |
| Plan / preflight / frozen rev 7 | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` / `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` / `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| D1 check receipt | `reports/20261211-199-check.json` sha256 `b008e3278efac6bbb403470961b6c9c59acf25034a7db48f7ef8f022070e3671` |

## Review status

No completion result exists to review yet; the tier-E review and the single
`d3_analysis analyse --hpo-ref` run come after the completion seals, in that order. The reviewed
code is unchanged from `39914c8f`; this round changed no repository code, test, note, pin or
sealed file.

## What happens next

1. **This round's session continues elsewhere:** poll `tmux:hpo-completion2-20261211b` on
   deepthought and read `completion2-20261211b.out`. A clean exit has `RC 0` and `END`.
2. **On completion:** verify `run/SHA256SUMS` still `672ad65f…` and `29,937/29,937`, count 252
   audits, read `completion.json`, `stage.json`, `outcome_table.json` and
   `SHA256SUMS.completion` hashes, confirm 5,040/5,040 worker successes and the 36 new audit
   receipts, and route an independent tier-E review.
3. **A STOP preserves the scene.** Report it and do not relaunch: the author's retry row allows
   one further completion attempt only, and this is it.
4. After independent review, run the single frozen `d3_analysis analyse --hpo-ref`
   (`r1/c3/d3_analysis.py` sha256 `e10118d3…`), with D.3a/D.3b reproducing exactly.
5. A4 preflight resumes only after Local's `_strict_jsonl` NaN fix and a new reviewed runner
   commit; the theory diagnostics card then follows this completion and the A4 Ada steps.

## Idle, running elsewhere, blocked

| Item | State |
|---|---|
| HPO-REF completion attempt 2 | **running** — `tmux:hpo-completion2-20261211b`, pane `1100625`, deepthought CPUs 0–23 |
| A4 Ada preflight | **blocked** — Local's NaN-reader fix not yet a reviewed `code_commit` (report 197) |
| D.3c smoke | **blocked** — prerequisites and signed engineering scope still missing |
| `compute/20261211-01` theory diagnostics | **waits** — behind this completion and the A4 Ada steps |
| C1 full analysis | **waits** — T0 test/evaluation release |
| Gemma attempt 3 | **deferred** |
| Other hosts | TASL-2/TASL-7/Ada were not used this round; deepthought has no `dwong` HTCondor job |

## Decided alone

Ran the operator move and the one completion the published note authorizes, in one detached
session that performs the D1/D2 checks before the audit phase, on deepthought CPUs 0–23. Did not
change code, note, pins, the sealed manifest or any earlier audit; did not read a label or
evaluation value; did not start a GPU job or touch another user's process. Stopped the round with
the completion running rather than waiting on it.

## Worktree inspection

The assigned worktree stays parked on `compute-20261209-round155` (`b787b04b9`) with earlier
staged changes and untracked scratch; no un-pushed deliverable is there. This report was built in
`.wt-r199` from `origin/coord/compute` `a4557233d`. The completion checkout on deepthought is
`/work/dwong/hpo_ref_stage_20261210/code-hpo-completion2-full` at `39914c8f`.
