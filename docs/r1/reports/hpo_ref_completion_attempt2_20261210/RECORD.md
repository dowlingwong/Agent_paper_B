# HPO-REF completion attempt 2 — preparation record (compute 196)

`compute/20261210-01` · ENGINEERING_ONLY · no completion run · 10 December 2026

This record prepares the second completion attempt for the sealed HPO-REF stage after the compute
195 STOP. It runs no audit, moves no sealed file and does not touch the sealed scene. The author gave
the retry row on 11 December (`R1-HPO-REF-STAGE-COMPLETION-RETRY`, main `420266e22`); the completion
may start only after the re-issued note is published and the reviewed code is merged.

## Base and branches

| Item | Value |
|---|---|
| `origin/main` read for the queue | `9236d17c705817bb9cee51aa9d17acdfbf239d9c`; the author row merged at `420266e22dde91d73a34ca5f9e06c1ccede2d5a8` |
| Queue `origin/coord/coordinator` | `f32256c73cfbfcecb80c320e6bcadd16cc020016` |
| Task code branch | `compute-20261210-hpo-completion2b` |
| Existing WIP resumed | `fcc19bca889591f3d036703e8756a6f7c11f9e2d` (attempt-2 code and tests; note draft untracked) |
| Code commit after this round's hardening | `199c79925e7649a80314b7f086f10fd33017ea2b` |
| Code tip's parent lineage | `403bbe03f4e19354767ff46a499656e4ae5bc1d3` (reviewed remedy-B tip) |

**Why the branch is based on `403bbe03`, not on current `main`.** The completion note's
`paper_commit` is checked by `_verify_completion_note`: the checkout must descend from the sealed
stage's `code_commit` (`f2e134ce`) and may change production code only in
`r1/c3/audit.py` and `r1/c3/d3/hpo_stage.py`. Current `main` also contains the later A4 and C1
production files; a detached checkout of `main` would fail that whitelist. The run therefore uses a
detached checkout of this branch tip, while the coordinator merges the reviewed branch to `main` as
usual. This is the same launch/merge split remedy B used.

## Result

- **The attempt-2 preparation is implemented and tested; nothing ran.** It adds the full pre-lease
  input check the attempt-1 operator skipped, a defined hash-pinned carry of the two attempt-1
  receipts out of `run/`, a hard full (non-sparse) checkout rule, and a new attempt-2 note draft.
- **The sealed scene is intact and complete.** The read-only capture at `2026-12-10T22:56:12Z`
  shows 252 campaign directories, 216 `outcome_row.json` audits (217 audit directories including the
  one empty failed audit), the sealed `run/SHA256SUMS` `672ad65f…` verifying **29,937/29,937**
  entries, `run/STOP.json` `4062d1c3…`, and no `completion.json`, `outcome_table.json` or
  `stage.json`. The attempt-1 receipts are still inside `run/` at the expected hashes:
  `COMPLETION-STOP.json` `2e1305fd…` and `SHA256SUMS.completion` `f5c158bb…` (29,939 entries).
- **No live job and no duplicate.** `tmux ls` reports no server, `pgrep` finds no `hpo_stage` /
  `hpo_audit_exec`, and the preserved attempt directory does not exist yet.
- **The failed checkout is confirmed sparse.** `/work/dwong/hpo_ref_stage_20261210/code-hpo-completion`
  is at `403bbe03`, clean in `r1/`, with `core.sparseCheckout=true` and the three cones
  `canon`, `docs/r1/authorizations`, `r1`; the D28 summary and G2 constants are outside those cones.
- **A full local checkout passes the missed check.** `_sigma_source_check()` reads the pinned D28
  summary `3d12ce05…` and G2 constants `4f5f686b…` and returns the seven frozen `sigma_node`
  values.

## The four attempt-2 requirements

| Card requirement | Implementation |
|---|---|
| (1) `check-completion` exercises the full pre-audit path, incl. `_sigma_table()` and audit inputs, read-only | `check_completion` now calls `_sigma_table()` and `_completion_code_hashes()` before it reads the sealed scene, and with `--note` it also runs `_verify_completion_note` (signed note, pins, full checkout, probe and host checks). It writes nothing. A checkout without the D28 summary or G2 constants stops before the CPU lease. |
| (2) defined, hash-pinned carry of the attempt-1 receipts | The attempt-2 note binds `completion_preserved_attempt_dir` and the two exact receipt hashes. The operator moves the pair from `run/` to the sibling directory; `_preserved_attempt_files` accepts exactly those two files at those hashes and refuses a third file, a changed byte or a symlink. `_completion_scene` then requires the sealed `run/` tree to be strict (`allow_extra=False`): the 29,937-entry manifest is byte-identical and no attempt-1 extra remains inside `run/`. The move changes no manifest entry. |
| (3) full (non-sparse) clean detached checkout | `_require_full_checkout` refuses `core.sparseCheckout=true` / a non-empty `git sparse-checkout list`, and requires the D28 summary and G2 constants at their pinned paths. `_verify_completion_note` requires `checkout_mode: full` for attempt 2 and applies this before the CPU lease. |
| (4) re-issued attempt-2 note draft; tests; full suite | `docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_ATTEMPT2_DRAFT_20261210.md` binds every unchanged sealed hash plus the attempt-1 pair, the preserved directory, `checkout_mode: full`, the new paper commit and the new launcher. Focused tests: 21 passed. Full suite base vs tip: 266 failure/error IDs in both trees, 0 new, 0 gone; base 239 failed / 5,022 passed / 27 errors, tip 239 failed / 5,031 passed / 27 errors, the +9 passes being the nine new tests (`captures/suite-comparison.txt`). |

## Code changes

| File | Change |
|---|---|
| `r1/c3/d3/hpo_stage.py` | `_is_sparse_checkout` / `_require_full_checkout`; `check_completion(..., note_path=)` and the `--note` CLI option; attempt-2 note fields `completion_attempt`, `completion_preserved_attempt_dir`, `completion_attempt1_*`, `checkout_mode: full`; strict refusal of both attempt-1 extras inside `run/`; sigma and checkout mode recorded in `completion.json` / `stage.json`. |
| `r1/tests/test_d3_hpo_completion.py` | Nine new synthetic tests: sparse checkout refusal, missing pinned input, sigma-source refusal before any lease, signed-note check in `check-completion`, moved attempt-1 receipts, a third preserved file, an empty subdirectory, a changed preserved receipt, and the prior completion manifest in `run/`. |

The campaign, method, audit and analysis units, the pre-declaration, seeds, grid, caps, worker and
audit pins, CPU block and host are unchanged. No production code outside the already-reviewed
completion files changes relative to the sealed stage commit.

## Note and launch path

The draft leaves `paper_commit` as `<pending>` because the note is copied into the completion
checkout untracked: the coordinator fills it with this branch's final tip at publication, re-hashes
the note and records it in the PLAN row. The draft's `launcher_sha256` is the candidate
`5711c268…` at `199c7992`; re-hash after any review edit.

The operator sequence after the author row and the signed note:

```bash
stage=/work/dwong/hpo_ref_stage_20261210/stage-20261210g
pres="$stage/completion-attempt-20261210a"
test ! -e "$pres" && mkdir "$pres"
sha256sum "$stage/run/COMPLETION-STOP.json"     # 2e1305fd…
sha256sum "$stage/run/SHA256SUMS.completion"    # f5c158bb…
mv "$stage/run/COMPLETION-STOP.json" "$pres/"
mv "$stage/run/SHA256SUMS.completion" "$pres/"
(cd "$stage/run" && sha256sum -c SHA256SUMS)    # 29,937/29,937
```

Then run `check-completion` with `--preserved-attempt` and `--note` from the full detached
checkout. Any STOP there is before the lease and writes nothing.

## Hashes

| Item | SHA-256 / commit |
|---|---|
| Attempt-1 `COMPLETION-STOP.json` | `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf` |
| Attempt-1 `SHA256SUMS.completion` | `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` |
| Sealed `run/SHA256SUMS` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` |
| Sealed `run/STOP.json` | `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| D28 noise summary | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| G2 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Launcher at `199c7992` | `5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973` |
| Attempt-2 note draft | `0e4860ccf3fb66e7f8fd3309e9a4fe5600665faddefb57e23e800b2a1567feee` |
| Focused tests | 20 passed (`captures/focused-tests.txt`) |
| Full suite | base `403bbe03` 239 failed / 5,022 passed / 27 errors; tip `199c7992` 239 failed / 5,031 passed / 27 errors; 266 identical failure/error IDs, 0 new (`captures/suite-comparison.txt`) |

## What waits

- **Author row:** given 11 Dec (`R1-HPO-REF-STAGE-COMPLETION-RETRY`, main `420266e22`). The run is
  no longer waiting for a decision.
- **Coordinator:** publish the attempt-2 note from the reviewed draft, fill `paper_commit`, record
  the stage row, merge the reviewed code. The run uses a detached checkout of the branch tip, not
  the main merge.
- **Compute after signature:** move the two attempt-1 receipts, run `check-completion` (with
  `--note`), then one `complete-audits --jobs 8`; on success seal and route the independent review;
  then the single frozen `d3_analysis analyse --hpo-ref`.
- **Unchanged:** `compute/20261210-02` D.3c stays blocked; A4 item 9 waits on coordinator
  admission; C1 waits on the T0 test/evaluation release; Gemma attempt 3 stays deferred; kit c1
  and G.1b remain closed with no pending action.
