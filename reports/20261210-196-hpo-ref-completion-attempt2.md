# Compute 20261210-196 — HPO-REF completion attempt 2 prepared and independently reviewed; no run before the published note

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF completion attempt-2 preparation (the
`R1-HPO-REF-STAGE-COMPLETION-RETRY` row). **Base.** Retry row merged at
`origin/main` `420266e22dde91d73a34ca5f9e06c1ccede2d5a8`; main read again at the
end of the round `969c9ba03ba8820788db12d077dc2f9ddbaac7c0` (the later D.3c scope
merge changes no HPO file). **Queue.** `origin/coord/coordinator`
`30d4a978b5a68fd6facca4b0c3bae5b9b1310d7a` ("D.3c scope decided; Local
unblocked"). **Report parent.** `origin/coord/compute`
`9a9c7f3a16b2bb5904314f3084e48998a41bad45` (report 195).

**Deliverable branch.** `compute-20261210-hpo-completion2b` @
`39914c8f54992549d3c06a017c118c7c2a8e6782`, pushed to
`origin/compute-20261210-hpo-completion2b`. **Code tip (last `r1/` change).**
`199c79925e7649a80314b7f086f10fd33017ea2b`; the later commits are docs-only.
**Review branch.** `review-20261210-hpo-completion-attempt2` @
`d0567ee4e430d048b5e29a9ba5fdd8cdd6ca6a8f`, pushed.

## Result (six lines)

- **The attempt-2 preparation is complete and independently accepted with
  minors.** It adds the full pre-lease input/checkout check the attempt-1
  operator missed, a hash-pinned carry of the two attempt-1 receipts out of
  `run/`, the full-checkout rule, tests and a re-issued note draft.
- **No completion ran.** Attempt 1 is still the only execution: it stopped
  before any audit on 10 Dec. No attempt-2 completion starts until the
  coordinator publishes the signed re-issue `hpo_ref_20261210d.md`.
- **The sealed scene is unchanged.** The 29,937-entry `run/SHA256SUMS` verifies
  `29937/29937`; the attempt-1 receipts are still inside `run/` at
  `2e1305fd…` / `f5c158bb…`; `completion-attempt-20261210a/` does not exist; no
  `completion.json`, `outcome_table.json` or `stage.json`; no completion tmux
  session is live.
- **The review verdict is ACCEPTED WITH MINORS, no blockers.** M1: with
  `--note`, `check-completion` uses its own `--preserved-attempt` argument
  rather than the note's `completion_preserved_attempt_dir`, so the documented
  command (which passes both, same path) is covered but a false-green is
  possible if the flag is omitted. m2: three CRLF lines in a capture. The
  reviewer reproduced the 21 focused tests and the exact hashes.
- **This round's only change is docs-only.** `39914c8f5` fixes the stale
  launcher-hash reference (`126d27e4…` → the actual `5711c268…`) and the
  record's stale "20 passed" → "21 passed"; the note hash is rebound. The
  reviewed code is unchanged.
- **No other Compute card is runnable.** A4 preflight was attempted this round
  and STOPped before any label read or GPU lease; report 197 carries that STOP.
  D.3c still waits on its prerequisites, C1 on its release, theory diagnostics
  on HPO completion + A4, Gemma attempt 3 is deferred.

## What changed and what is reviewed

| Item | Value |
|---|---|
| Attempt-2 code/test branch | `compute-20261210-hpo-completion2b` @ `39914c8f5` |
| Code commit (last `r1/` change) | `199c79925e7649a80314b7f086f10fd33017ea2b` |
| Prior reviewed production tip | `403bbe03f4e19354767ff46a499656e4ae5bc1d3` |
| This round's commit | `39914c8f5` — `docs(hpo): correct the attempt-2 launcher and focused-test references` |
| Note draft | `docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_ATTEMPT2_DRAFT_20261210.md` sha256 `1c212a3a3311bf87d0289256e18f2ecc479432d58e8f125cb2de21f8aa66a101` |
| Launcher | `r1/c3/d3/hpo_stage.py` sha256 `5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973` |
| Test file | `r1/tests/test_d3_hpo_completion.py` sha256 `25345550fc8dad0e681813114f5f0fd979a7ff95e1b402d40040b6143aa6e0fd` |
| Review | `docs/r1/reviews/HPO_REF_COMPLETION_ATTEMPT2_REVIEW_20261210.md` @ `d0567ee4e`; **ACCEPTED WITH MINORS** |

The deliverable adds 9 files and modifies 2 relative to `403bbe03f`: the note
draft, the preparation record with seven captures, and the two `r1/` files.
No signed note, pre-declaration, label, sealed path or `main` file changes.
`git diff --stat 199c7992..39914c8f5 -- r1/` is empty.

## Tests and checks

- **Focused** (this round, real harness): `21 passed in 8.10s` with
  `AR_HARNESS_ROOT=/tmp/pb-harness-9bb-clean`.
- **Full suite** (captured before this docs-only commit, at code tip
  `199c7992`): base `403bbe03` 239 failed / 5,022 passed / 27 errors; tip
  239 failed / 5,031 passed / 27 errors; 266 identical failure/error IDs, 0
  new, 0 gone; the +9 passes are the nine new tests. The two failure-ID
  captures are byte-identical.
- **Reviewer's independent checks:** branch clean at the tip; all six capture
  checksums verify; `_sigma_source_check()` reproduced all seven frozen values;
  the preserved-directory refusals (third file, subdirectory, symlink, changed
  byte) were exercised; note bindings compared field by field with the signed
  `hpo_ref_20261210c.md`; no blocking finding.

## Sealed scene (read-only check, deepthought, 2026-12-10T23:35Z)

| Item | Observation |
|---|---|
| Sealed manifest | `672ad65f…`, 29,937 entries, `sha256sum -c` rc 0, 29,937 OK |
| Sealed STOP | `4062d1c3…` unchanged |
| Attempt-1 `COMPLETION-STOP.json` | still in `run/`, `2e1305fd…` |
| Attempt-1 `SHA256SUMS.completion` | still in `run/`, `f5c158bb…` (29,939 entries) |
| `completion-attempt-20261210a/` | absent (the operator move has not happened) |
| Completion outputs | `completion.json`, `outcome_table.json`, `stage.json` absent |
| Live completion | tmux `hpo-ref-completion-20261210a` absent |

## Required hashes

| Item | SHA-256 |
|---|---|
| Attempt-2 note draft | `1c212a3a3311bf87d0289256e18f2ecc479432d58e8f125cb2de21f8aa66a101` |
| Launcher `hpo_stage.py` (tip) | `5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973` |
| Test file | `25345550fc8dad0e681813114f5f0fd979a7ff95e1b402d40040b6143aa6e0fd` |
| Attempt-1 `COMPLETION-STOP.json` | `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf` |
| Attempt-1 `SHA256SUMS.completion` | `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` |
| Sealed `run/SHA256SUMS` / `STOP.json` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` / `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| D28 noise summary / G2 constants | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` / `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Frozen rev 7 / plan / preflight | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` / `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` / `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| Review branch / record | `d0567ee4e430d048b5e29a9ba5fdd8cdd6ca6a8f` / `docs/r1/reviews/HPO_REF_COMPLETION_ATTEMPT2_REVIEW_20261210.md` |

## Review minors and the pre-run condition

- **M1 (functional, non-blocking).** `check-completion --note` verifies the
  note's preserved directory hashes but passes its own `--preserved-attempt`
  argument to the scene check. The documented operator command passes both
  flags with the same path, so the intended run is covered; if the flag were
  omitted or pointed elsewhere, `check-completion` could pass where
  `complete-audits` would refuse. **Pre-run condition:** the launch command
  must pass `--preserved-attempt` equal to the note's
  `completion_preserved_attempt_dir`; the coordinator should record that in the
  launch instruction. A small hardening fix is a follow-up, not a blocker.
- **m2 (cosmetic).** Three CRLF lines in `captures/remote-scene-20261210.txt`;
  the capture hash verifies.

## Idle, running elsewhere, blocked

Read at `2026-12-10T23:36Z`, after the A4 STOP and the final queue fetch
(`origin/main` `969c9ba0`, queue `30d4a978`):

| Item | State |
|---|---|
| HPO-REF completion attempt 2 | **blocked on the coordinator** — signed `hpo_ref_20261210d.md` not yet on main; no session, no lease, no run |
| A4 Ada preflight | **blocked on a reviewed runner fix** — report 197; build jobs `a4-preflight-build-20261211a`/`b` ended rc 2, no artifact, no GPU |
| D.3c | **blocked** — author scope answered (main `969c9ba0`), but the compute smoke still needs its six prerequisites and the Local-side scoping memo; no compute card change |
| `compute/20261211-01` theory diagnostics | **waits** — the card puts it after HPO completion attempt 2 and the A4 Ada steps |
| C1 full analysis | **waits** — T0 test/evaluation release |
| Gemma attempt 3 | **deferred** — behind HPO-REF and D.3c |
| Other hosts | deepthought: no tmux session, 0 `dwong` batch jobs, TITAN X idle; TASL-2/TASL-7: no Paper B tmux session, only foreign GPU memory; Ada: only foreign sessions/processes, no Paper B server |

The only live HPC job visible is another user's HTCondor job (1 running,
0 `dwong`); it is not ours and was not touched. No Compute job is running.

## What happens next

1. **Coordinator:** verify this report and the review; publish the signed
   attempt-2 note at `docs/r1/authorizations/hpo_ref_20261210d.md`, with
   `paper_commit` filled with the exact full-checkout commit (`39914c8f5` or
   the reviewed code tip), the measured/launcher hashes as the note requires,
   and the PLAN row. Do not overwrite `hpo_ref_20261210{,b,c}.md`.
2. **Compute after publication:** create a **full non-sparse** detached
   checkout of that commit; move the two attempt-1 receipts to
   `stage-20261210g/completion-attempt-20261210a/`; run `check-completion
   --preserved-attempt <dir> --note <published note>`; only then run one
   `complete-audits --jobs 8` on deepthought CPUs 0–23. Expected ≈1.5 CPU-h,
   no new worker runs, no GPU.
3. **On completion:** seal, route independent review, then the single frozen
   `d3_analysis analyse --hpo-ref` run; D.3a/D.3b must reproduce exactly.
   A STOP preserves the scene; no retry without a new author row.

## Decided alone

Resumed the parked attempt-2 branch; corrected two stale documentation
references (a launcher hash that was never the candidate and a test count) in
a docs-only commit, re-hashed the note, and asked a fresh independent reviewer
to review the delivered tip. Did not change completion code after the review,
did not move or read any sealed file, did not start a completion, and did not
retry attempt 1.

## Worktree inspection

The assigned worktree remains parked on `compute-20261209-round155`
(`b787b04b9`) with earlier-round staged changes and untracked scratch; it holds
no un-pushed deliverable and nothing there was staged, deleted, moved or
committed this round. The deliverable was resumed in
`.wt-hpo-attempt2-20261210`; the review was built in `.wt-hpo-a2-review`; this
report is built on `compute-20261210-round196` from `origin/coord/compute`
`9a9c7f3a1` in `.wt-r196`.
