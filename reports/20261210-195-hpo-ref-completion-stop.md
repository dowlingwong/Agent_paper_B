# Compute 20261210-195 — HPO-REF remedy-B completion STOP before any audit (missing checkout inputs); scene preserved; no retry

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF remedy-B audit completion of the 36
unaudited `tabular_mlp` campaigns of the sealed `stage-20261210g`, under
`R1-HPO-REF-STAGE-COMPLETION` and signed note `hpo_ref_20261210c.md`. This round:
**STOP** at the first completion start, **0 audits completed**, **no retry**,
**no duplicate**, **no runnable Compute card left**.

**Base.** `origin/main` `6a0936e671b5f4bb89e3b01b72ed1314b5f96668` ("Merge
HPO-REF remedy-B completion (R1-HPO-REF-STAGE-COMPLETION, signed note 9a5773d1,
paper 403bbe03)"). **Queue.** `origin/coord/coordinator`
`38217cee567f16ac193d82e618fe32121c8a0458` ("coord: A4 runner accepted;
merging", 22:58 +0100); it contains no new Compute card after
`3bc3eba98`. **Report parent.** `origin/coord/compute`
`62818b3a68f1afd32c6ca6751fe12e5209bfb484` (report 194).

**Deliverable branch.** `compute-20261210-round195` (report-only: this file, its
capture and `SHA256SUMS-195`) on top of `origin/coord/compute`
`62818b3a6`; pushed as `origin/compute-20261210-round195` and fast-forwarded to
`origin/coord/compute`. No code, note, pin, sealed file, run directory, request
or host state is changed. Publication to `main` remains the coordinator's.

## Result (six lines)

- **The completion ran once and stopped itself 1 m 51 s after start, before any
  audit.** Launched `2026-12-10T21:56:40Z` as detached tmux
  `hpo-ref-completion-20261210a`; the CPU lease 0–23 was acquired at
  `21:57:31Z`; the launcher wrote `COMPLETION-STOP.json` at `21:57:56Z`; the
  wrapper ended `21:58:31Z` with `RC 1`. `completed_audits: 0`, no worker run,
  no outcome table.
- **Cause: the completion checkout omitted the repository files that
  `_sigma_table()` reads.** The report-194 sparse checkout had only the cones
  `r1`, `docs/r1/authorizations`, `canon`. `_sigma_table()` reads
  `results/r1/noise/D28_REPAIR_20261027/summary.json`, so it raised
  `FileNotFoundError` before the audit loop. The prior "pre-run read-only
  check" verified the sealed scene and the note but did **not** exercise
  `_sigma_table()`, so the omission was missed.
- **The sealed scene is intact; only the two STOP receipts are new.** The
  original `run/SHA256SUMS` (29,937 entries, sha256 `672ad65f…`) still verifies
  (`sha256sum -c` rc 0); `run/STOP.json` (`4062d1c3…`) is unchanged; 252
  campaign dirs and 216 completed audits plus the one empty
  `HPO-REF__RS__tabular_mlp__s6201__r0` audit dir are unchanged. The only files
  newer than 21:55 local are `COMPLETION-STOP.json` (`2e1305fd…`) and
  `SHA256SUMS.completion` (`f5c158bb…`, 29,939 entries). No completion cache,
  scratch, cotenancy log, `completion.json`, `outcome_table.json` or
  `stage.json` exists.
- **No retry was made, and the failed attempt is terminal for this run
  directory.** The signed note says "No retry without a new author row". In
  addition, a fresh `check-completion` on the corrected checkout refuses with
  `STOP: the completion target already carries COMPLETION-STOP.json`; code read
  of the same pre-lease check shows `SHA256SUMS.completion` is also an
  "unexpected file" under the strict original manifest (`allow_extra=False`).
  Both artifacts must be disposed of by the new row before any second attempt.
- **A corrected checkout is prepared and passes the read-only checks.** Fresh
  detached `code-hpo-completion2` at `403bbe03…` with the added cones
  `docs/r1/reports/d3_g2_20261127` and `results/r1/noise/D28_REPAIR_20261027`:
  `r1/` clean, D28 summary `3d12ce05…`, G2 constants `4f5f686b…`, launcher
  `c6610f2e…`. `_sigma_table()` returns the seven frozen `sigma_node` values,
  and the note/pin pre-lease check (`_verify_completion_note`) passes with note
  `9a5773d1…` and `paper_commit 403bbe03…`.
- **Recommendation: one new author row, then one in-place completion run.** The
  minimal disposition is to preserve `COMPLETION-STOP.json` and
  `SHA256SUMS.completion` outside `run/` (for example
  `stage-20261210g/completion-attempt-20261210a/`) and authorize a single
  re-run from the corrected checkout with the same signed note, `--jobs 8` and
  CPUs 0–23. Under that route no sealed manifest entry changes; the two files
  are post-seal extras. The alternative — a reviewed code change that tolerates
  a prior `COMPLETION-STOP.json` — is more work and needs its own commit/note.
  Compute does not choose between them.

## STOP detail

| Item | Observation |
|---|---|
| Run / session | `stage-20261210g`; detached tmux `hpo-ref-completion-20261210a` (pane PID `990992`, python PID `991037`) |
| Started / stopped (UTC) | `21:56:40Z` / `21:58:31Z`; `COMPLETION-STOP.json` written `21:57:56Z` |
| CPU lease | CPUs 0–23; lock acquired `21:57:31Z`; no holder after exit (stale lock file only, pid `991037`) |
| Code checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-completion` HEAD `403bbe03f…`; `r1/` clean incl. untracked |
| Sparse cones at failure | `canon`, `docs/r1/authorizations`, `r1` (missing `results/…` and `docs/r1/reports/d3_g2_20261127`) |
| Signed note / launcher | `9a5773d1…` / `c6610f2e…`; parsed `approved: true`, `signed_by: author`, `paper_commit 403bbe03…` |
| Error | `FileNotFoundError: … code-hpo-completion/results/r1/noise/D28_REPAIR_20261027/summary.json`, from `_sigma_table()` at `hpo_stage.py:776` |
| Completion receipts | `COMPLETION-STOP.json` `2e1305fd…`; `SHA256SUMS.completion` `f5c158bb…`, 29,939 entries |
| Sealed scene | 252 campaigns; 216 completed audits; 1 empty audit dir (`HPO-REF__RS__tabular_mlp__s6201__r0`); manifest `672ad65f…` verify PASS; `STOP.json` `4062d1c3…` |
| Work done | 0 audits; 0 worker runs; 0 manager calls; 0 LLM calls; 0 GPU; ~0.5 CPU-minute of lease/idle before the failure |
| Duplicate | none: tmux server on deepthought has no sessions; no `hpo_stage`/`hpo_audit_exec` process; no `dwong` HTCondor job |

## Why the prior preparation missed it

Report 194 chose a sparse detached worktree because two full checkouts of the
17k+ file tree had stalled in uninterruptible I/O on `/work`. The cones it
chose covered the launcher, the code and the note, but not the two data files
the launcher reads from the repository root:

| Path | Consumer | Value |
|---|---|---|
| `results/r1/noise/D28_REPAIR_20261027/summary.json` | `_sigma_table()` → `D3.NOISE_SOURCE_PATH` | sha256 `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| `docs/r1/reports/d3_g2_20261127/d3_constants.json` | `_sigma_table()` → `D3_CONSTANTS_PATH` | sha256 `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |

The `check-completion` command is read-only but does **not** call
`_sigma_table()`; it verifies only the sealed scene. The prior round used that
command and a manual manifest check, which is why the missing inputs were not
caught until the signed completion started. For the remedy, the read-only
diagnostic must call `_sigma_table()` as well (done below).

## Retry blocker (this is why a new row is required even after the checkout fix)

`_completion_scene()` runs before the lease and refuses a stage run dir that
already carries any completion output. Run in place on the corrected checkout:

```text
STOP: the completion target already carries COMPLETION-STOP.json
```

The same function verifies `run/SHA256SUMS` with `allow_extra=False`. The
failed attempt added `SHA256SUMS.completion`, which is not an entry of the
sealed manifest, so the strict check would report an unexpected file even if
`COMPLETION-STOP.json` were moved. Therefore both failed-attempt artifacts must
be relocated (not deleted) by the new author row, or the code must be changed
under review. Moving them to a sibling of `run/` changes no entry of
`run/SHA256SUMS`; the sealed scene remains byte-identical.

## Remedy check (engineering only; no completion run)

| Check | Result |
|---|---|
| Fresh checkout `code-hpo-completion2` at `403bbe03f…` | HEAD correct; `r1_untracked_or_dirty_lines 0` |
| Added cones | `docs/r1/reports/d3_g2_20261127`, `results/r1/noise/D28_REPAIR_20261027` |
| `_sigma_table()` | PASS: seven nodes, `digits_mlp 0.0066133…`, `openml_breast_w 0.0062421…`, `openml_climate 0.0054716…`, `openml_credit_approval 0.0146167…`, `openml_ionosphere 0.0423750…`, `openml_sonar 0.0463924…`, `tabular_mlp 0.0035614…` |
| `_verify_completion_note()` | PASS: note `9a5773d1…`, `paper_commit 403bbe03…`, launcher `c6610f2e…`, `workers: 8` |
| `check-completion` | STOP at the prior `COMPLETION-STOP.json` (expected; the only remaining blockers are the two extras) |

The failed attempt's checkout `code-hpo-completion` was left untouched, so its
`COMPLETION-STOP.json` and traceback remain attributable to the exact tree that
failed. The corrected checkout is a new path and no audit has been run in it.

## Queue check at `origin/main` `6a0936e67` / queue `38217cee5`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF completion | **STOP** | this report; no retry; new author row required |
| `compute/20261210-02` D.3c smoke | **BLOCKED** | author Q1–Q8 in `AUTHOR.md` (22:55 +0100); six prerequisites open; report 166 |
| A4 item 9 (Ada preflight) | **WAITS** | coordinator admission after Local n1/n2; no compute card yet; Ada (`ucrtasl`) reachable, cards 0–5 and 7 partly used at capture, card 6 at 3.0 GiB used |
| C1 full analysis | **WAITS** | T0 test/evaluation release; CONFIRM row with the coordinator/author |
| Gemma attempt 3 | **DEFERRED** | queued after HPO-REF and the D.3c smoke |
| `compute/20261126-00` inherited list | **no pending action** | kit c1 closed at `166db0eb`; `compute/20261126-04` applied historically; expansion note published and G.1b sealed at `cbc86fc5`; no G.1b launch card |
| `cluster/20261126-03` pool watch | **recurring, read** | deepthought 2 × TITAN X unclaimed idle; deepthought2 1 × L40S unclaimed idle; NEMO2 `g4401`/`g4402` claimed retiring; 0 `dwong` batch jobs |
| A4/gate, manuscript, Paper C Q2 | **owned by Local/Writer** | no Compute action |

No Compute job is running anywhere: deepthought has no tmux session and no
`hpo_stage`/`hpo_audit_exec` process; `condor_q` has 0 `dwong` jobs (1 running
job belongs to another user); TASL-7 and TASL-2 GPUs are idle; Ada has foreign
tmux sessions `perm`/`perm2` that are not ours and were not touched.

## What happens next

1. **Do not relaunch from this round.** The completion is a signed STOP scene;
   `R1-HPO-REF-STAGE-COMPLETION` says no retry without a new author row. The
   coordinator should verify this STOP and bring the author one row.
2. **Recommended new row:** preserve the two failed-attempt artifacts outside
   `run/` (suggested `stage-20261210g/completion-attempt-20261210a/`), then
   authorize one in-place completion run from the corrected detached checkout
   `code-hpo-completion2` (`403bbe03…`) with the existing signed note
   `9a5773d1…`, `complete-audits --stage-dir …/stage-20261210g --jobs 8`, CPUs
   0–23, expected ≈1.5 CPU-h. Record the relocation and its hashes in the row;
   no sealed entry changes. If the author prefers a code change instead, the
   new row must name the reviewed commit and the new note, because the launcher
   would no longer be `c6610f2e…`.
3. **After a successful completion:** seal, independent review, then the single
   frozen `d3_analysis analyse --hpo-ref` run as the note requires. Publication
   remains the coordinator's.
4. **D.3c** stays pending until the author answers Q1–Q8 and the prerequisites
   exist. **A4 item 9** starts only on the coordinator's admission. **C1** runs
   only after the authorized release.

## Required hashes

| Item | SHA-256 / ID |
|---|---|
| Base `main` | `6a0936e671b5f4bb89e3b01b72ed1314b5f96668` |
| Queue `coord/coordinator` | `38217cee567f16ac193d82e618fe32121c8a0458` |
| Report parent `coord/compute` | `62818b3a68f1afd32c6ca6751fe12e5209bfb484` |
| Signed completion note | `9a5773d17f9922747dfbe98cb97337d996e1309b23cd9a3eb504d02f85d48eea` |
| `paper_commit` (checkout HEAD) | `403bbe03f4e19354767ff46a499656e4ae5bc1d3` |
| Launcher `hpo_stage.py` | `c6610f2e8f8360e9e01844c5faf8215cde2880556c0c074ab44ecc4af32d1af4` |
| Completion wrapper script | `95bf18c91f84cc34c5594407bddf5ab5d5e2a91bb449936e94bb1c9c6c779061` |
| `completion-20261210a.started` | `331dfa6f0ea5c2c3f4b3935bc3925762f3b00a6e859329c3e6bc53fd24972955` |
| `completion-20261210a.out` | `5ec61855d205271d4136c7382d21af2ffb945f1b942c0e910179acd15209cc5c` |
| `COMPLETION-STOP.json` | `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf` |
| `SHA256SUMS.completion` | `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` |
| Sealed `run/SHA256SUMS` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` (29,937 entries) |
| Sealed `run/STOP.json` | `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| D28 noise summary | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| G2 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Frozen rev-7 pre-declaration | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Canonical plan / preflight | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` / `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| Frozen analysis script | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| Capture | `reports/20261210-195-capture.txt` (hash in `SHA256SUMS-195`) |

## Tests and checks

- No repository code, test, pin, note or sealed file was changed in this round;
  no suite run is claimed from this branch. The remedy-B code and its full-suite
  comparison remain those reviewed at `0bfc264f` / `403bbe03`.
- Read-only checks actually run: the wrapper's own pre-run checks (HEAD, note,
  launcher, paper_commit; all printed PASS before the failure);
  `sha256sum -c run/SHA256SUMS` → rc 0; `_sigma_table()` on the corrected
  checkout → PASS (seven nodes); `_verify_completion_note()` on the corrected
  checkout → PASS; `check-completion` → STOP at the prior
  `COMPLETION-STOP.json`; `git status --porcelain -- r1` → 0 on both checkouts.
- No audit was run in the corrected checkout. No remote command wrote to the
  sealed stage; the only writes were the failed attempt's own
  `COMPLETION-STOP.json` and `SHA256SUMS.completion`.

## Review verdict

**STOP — no completion result exists to review.** The scene has 216 completed
audits and 0 new ones; there is no `completion.json`, `outcome_table.json` or
`stage.json` to audit. The remedy-B code review (`review-20261210-hpo-remedy-b-claude`
@ `0bfc264f`, ACCEPTED WITH CONDITIONS C1–C2) still governs the unchanged code;
C1 (detached `403bbe03` checkout) and C2 (published note copied and passed
absolutely, not committed) were both applied at launch. The failure is a
checkout-preparation defect, not a defect in the reviewed completion code. The
coordinator should verify this STOP and route the new author row; publication
remains the coordinator's.

## Decided alone

Prepared the failed attempt's sparse checkout in report 194 (the choice that
caused this STOP); this round, prepared a fresh corrected checkout at a new
path and ran read-only diagnostics only. Did not move, delete or edit any file
in the sealed `stage-20261210g/run`, did not retry, did not change code or the
note, did not submit a new remote job, and did not touch another user's process
or session. The failed attempt's checkout was left exactly as it failed.

## Worktree inspection

The assigned worktree remains parked on `compute-20261209-round155`
(`b787b04b9`) with earlier-round staged changes and untracked scratch; it holds
no un-pushed deliverable and nothing there was staged, deleted, moved or
committed this round. This report is built on the report-only branch
`compute-20261210-round195` from `origin/coord/compute` `62818b3a6` in
`.wt-r195`.
