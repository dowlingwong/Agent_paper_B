# HPO-REF completion attempt 2 — independent tier-E review

**Reviewed deliverable tip:** `39914c8f54992549d3c06a017c118c7c2a8e6782` (`compute-20261210-hpo-completion2b`)
**Base / previously reviewed production tip:** `403bbe03f4e19354767ff46a499656e4ae5bc1d3`
**Code tip (last `r1/` change):** `199c79925e7649a80314b7f086f10fd33017ea2b`; later commits are docs-only
**Review branch:** `review-20261210-hpo-completion-attempt2` (this commit; no commits before the review)
**Prior state:** compute 195 STOP — attempt-1 completion stopped before any audit because the sparse checkout lacked the D28 summary and G2 constants `_sigma_table()` reads.

## Independence and scope

I am a fresh independent tier-E reviewer. I did not write the deliverable, edited no deliverable file,
pushed no deliverable branch, started no campaign or audit, and read no sealed scene, label or evaluation
value. The only file I created is this review. I worked in the supplied review worktree only.

The worktree was clean (`git status --porcelain` empty) at the deliverable tip after
`git fetch origin` and `git checkout -B review-20261210-hpo-completion-attempt2 39914c8f5`; the tip
matches `origin/compute-20261210-hpo-completion2b`.

## What I checked

### 1. Branch, scope and sealed-state safety

`git diff --name-status 403bbe03f..39914c8f5` changes exactly 11 paths: 9 additions (the note draft,
the preparation record, and seven capture files) and 2 modifications (`r1/c3/d3/hpo_stage.py`,
`r1/tests/test_d3_hpo_completion.py`). No existing signed note, pre-declaration, label, scene, analysis
script or `main` file changes; no `run/` artifact is added or moved. There is no `/work` path in the
deliverable diff.

`git diff --stat 199c7992..39914c8f5 -- r1/` is empty, and `git diff --name-only 199c7992..39914c8f5`
lists only the note and record/capture docs. The full-suite evidence is therefore at the same code as
the reviewed tip.

`/work` is not mounted on this host, so I could not re-read the sealed stage directly. The hash-pinned
remote capture at `2026-12-10T22:56:12Z` records the two attempt-1 receipts still inside `run/` at the
pinned hashes, the preserved attempt directory absent, and the sealed manifest verifying 29,937/29,937;
that is the preparation state (a move has not happened). The capture's `SHA256SUMS` verifies.

### 2. The failed attempt's cause is addressed

`_sigma_table()` reads exactly `results/r1/noise/D28_REPAIR_20261027/summary.json` and
`docs/r1/reports/d3_g2_20261127/d3_constants.json`, sha256-pins both, requires all seven `D3.NODES`,
and compares every value to the frozen G2 constants by `float.hex()` equality.

`_require_full_checkout()` refuses `core.sparseCheckout=true` / a non-empty `git sparse-checkout list`
and requires both pinned input files. `check_completion()` calls it through
`_verify_completion_note()` when an attempt-2 note is supplied, then calls `_sigma_table()` and
`_completion_code_hashes()` before the sealed-scene read. `complete_audits()` calls
`_verify_completion_note()` and `_sigma_table()` before `_apply_cpu_block()`, `_completion_scene()` and
the `_cpu_lock` lease. `_apply_cpu_block()` only sets process affinity; the actual lease is `_cpu_lock`.

I independently ran `_sigma_source_check()` on this full checkout and reproduced the seven values in
`captures/sigma-source-check.txt`, including `openml_climate = 0.005471612522515804` and
`tabular_mlp = 0.0035613789827285583`; the D28/G2 files hash to the pinned values below.

### 3. Preserved attempt-1 receipts

`_preserved_attempt_files()` accepts exactly `COMPLETION-STOP.json` and `SHA256SUMS.completion`, at the
two frozen attempt-1 hashes. It refuses a third file, a changed byte, a subdirectory/special entry, and
a symlink. `_completion_scene()` rejects both receipt names inside `run/`, verifies the sealed
`run/SHA256SUMS` with `allow_extra=False`, and requires the preserved directory to be inside the stage
but outside `run/`. The original 29,937-entry manifest therefore stays strict and unchanged; the note
pins its hash (`672ad65f…`), which `_verify_completion_note()` checks.

I additionally exercised the symlink refusal with a local temporary directory (two correct files plus a
symlink): it raised `StageStop("the preserved attempt directory contains a symlink")`. The committed
tests cover the third-file, empty-subdirectory and changed-receipt refusals.

### 4. Attempt-2 note binding

I compared the note draft's key block with the signed remedy-B note `hpo_ref_20261210c.md`. The only
shared-field differences are the expected ones: `approved: false`, `signed_by: <pending>`,
`paper_commit: <pending…>`, and the new `launcher_sha256`; the new attempt-2 fields are
`completion_attempt: 2`, `checkout_mode: full`, `completion_preserved_attempt_dir`, and both
`completion_attempt1_*` hashes. Plan, preflight, seal, STOP, analysis, pre-declaration, data-cache,
SMAC, worker/audit pins, arms, nodes, instances, W, cap, repetitions, audit block, host, workers and
CPU block are unchanged from the signed note. `paper_commit` is correctly left pending for the
coordinator; the note cannot pass `_verify_completion_note()` until it is filled.

### 5. Exact hashes computed at the reviewed tip

| Item | SHA-256 |
|---|---|
| Note draft `docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_ATTEMPT2_DRAFT_20261210.md` | `1c212a3a3311bf87d0289256e18f2ecc479432d58e8f125cb2de21f8aa66a101` |
| `r1/c3/d3/hpo_stage.py` (also at `199c7992` and `39914c8f5`) | `5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973` |
| `r1/tests/test_d3_hpo_completion.py` | `25345550fc8dad0e681813114f5f0fd979a7ff95e1b402d40040b6143aa6e0fd` |
| D28 noise summary | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| G2 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Attempt-1 `COMPLETION-STOP.json` (note/code/capture) | `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf` |
| Attempt-1 `SHA256SUMS.completion` (note/code/capture) | `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` |
| Sealed `run/SHA256SUMS` (note/capture) | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` |
| Sealed `run/STOP.json` (note/capture) | `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| Canonical plan hash (note/capture/prior signed note) | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` |
| Preflight receipt (note/capture) | `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| Prior remedy-B launcher (comparison) | `c6610f2e8f8360e9e01844c5faf8215cde2880556c0c074ab44ecc4af32d1af4` |

`sha256sum -c docs/r1/reports/hpo_ref_completion_attempt2_20261210/captures/SHA256SUMS` reports all
six files `OK`. The two `suite-failures-*.txt` files are byte-identical
(`de34c44d8c0a17a5a53c37f4b43b814b74c7f79be044eeca8bc3967581782341`) and contain 266 lines each.

### 6. Focused tests (run locally, real harness)

```
$ AR_HARNESS_ROOT=/tmp/pb-harness-9bb-clean PYTHONDONTWRITEBYTECODE=1 \
  /Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python -B \
  -m pytest -q -p no:cacheprovider r1/tests/test_d3_hpo_completion.py
.....................                                                    [100%]
21 passed in 9.34s
```

This matches the claimed 21 passed. The nine new tests cover the sigma-source refusal before any
lease, the full-checkout refusal, the missing pinned input, the moved receipts PASS, the third-file,
subdirectory and changed-receipt refusals, the prior completion manifest inside `run/`, and the
`--note` route in `check-completion`.

### 7. Full-suite capture

The capture is internally consistent: base `403bbe03` and code tip `199c7992`; base 239 failed /
5,022 passed / 27 errors, tip 239 failed / 5,031 passed / 27 errors; 266 failure/error IDs in each
tree; the two failure-ID files are byte-identical; the delta is exactly +9 passes, the nine new
tests. Both harness runs use the clean `9bb416805175149eb87b71f28d77530572aa4bce` archive. I did not
rerun the 12-minute suite because I found no concrete reason to doubt the capture.

## Findings

**M1 (minor, functional): `check-completion --note` does not thread the note's preserved directory
into the scene check.** `check_completion()` uses its own `--preserved-attempt` argument for
`_completion_scene()` (`r1/c3/d3/hpo_stage.py:1321`), while `complete_audits()` uses
`fields["completion_preserved_attempt_dir"]` (`:1474`, `:1480`). `_verify_completion_note()` verifies
the note directory's two hashes (`:1394-1413`) but does not check that the directory is inside the
stage and outside `run/`; that placement check exists only in `_completion_scene()` (`:1216-1218`).
If an operator supplies `--note` but omits `--preserved-attempt` (or supplies a different valid
directory), and the note's preserved directory is, say, outside the stage, `check-completion` can pass
while `complete-audits` refuses at `_completion_scene()` before the `_cpu_lock` lease. The documented
operator command passes both flags with the same path, so the intended run is covered and this does
not waste a lease; it is a false-green robustness gap. A small fix is to use the note's field (or
cross-check it against `--preserved-attempt`) when `--note` is given.

**m2 (minor, cosmetic): mixed line endings in the remote capture.**
`captures/remote-scene-20261210.txt` contains CRLF in the three OpenSSH warning lines;
`git diff --check 403bbe03f..39914c8f5` reports three trailing-whitespace lines. The capture hash
verifies and the content is unaffected.

No blocking findings. The core stop cause (pre-lease input/checkout failure), the receipt preservation,
the note bindings and the claimed hashes are all real and independently reproduced. I would merge and
publish after the coordinator fills `paper_commit`, with M1 as a follow-up hardening item.

## Verdict

**ACCEPTED WITH MINORS.**
