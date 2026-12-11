# Compute 20261211-221 — round close: A4 is blocked on the runner's one-root contradiction; independent two-root audit; no job

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free Ada steps
(`build-inputs` → `measure` → `admit` → `preflight` → train/dev dry-run);
`compute/20261210-02` — D.3c engineering smoke. This round is a read-only
root-split audit and a round close, not a new attempt and not a scientific
result.

**Cutoff.** Final fetch and live checks at `2026-12-11T14:15Z` (Ada
`14:15Z`; deepthought/TASL/pool `14:15Z`).

**Base.** `origin/main`
`8ca9f302cff69940f9906e5aaa5addea28f0a00b` ("Merge the structured accepted
review binding …", 13:57:41 +0100); coordinator queue
`850feb5729d9f6efe0af322eb9295d2984dd5b2f` ("A4 runner repo-root fix carded",
14:59:17 +0100); report parent `origin/coord/compute`
`56d697260c8110a27ff3de76e9d67d0e84288858` (report 220).

**Deliverable branch.** `compute-20261211-round221`, based on
`origin/coord/compute` @ `56d697260`. Its tip is the commit that adds this
report, the four captures and `reports/SHA256SUMS-221`; the exact tip is
stated in the round delivery line. `coord/compute` is advanced by fast-forward;
no history is rewritten.

## Result (six lines)

- **No Compute card is runnable at this queue.** A4 is blocked on Local's
  `B1` runner fix; D.3c is blocked on named prerequisites. Nothing was
  submitted, no lease was taken and no Paper B job is live.
- **The independent review's `B1` reproduces on the published code.** At the
  main checkout the code check fails with `running HEAD differs from the signed
  A4 code_commit`; at the `faaf7cc4` checkout it passes, but the signed note is
  absent. The exact pair of errors is in `repro.txt`.
- **The blocker is exactly the one-root use in `load_authorized_inputs`.** The
  signed amendment passes on both checkouts, and
  `verify_code_review_commits(..., head=None)` passes on both; only the
  `head=code_commit` call in `load_signed_manifest` and the note-at-HEAD read
  conflict. No second authority-file defect was found.
- **The fix must not be a global drop of `head`.** `build_inputs` calls the
  same `_verify_code_commits` helper and legitimately needs
  `HEAD == code_commit`; removing the check everywhere would weaken the
  `build-inputs` binding. The execution-root check must move to
  `load_signed_manifest` (or a new code-root argument), while `build-inputs`
  keeps it.
- **The post-run record check must use the authority main root.**
  `a4_freeze._check_sources` requires `code_review_commit` to be an ancestor of
  `HEAD`; that is true at main (`rc=0`) and false at the execution checkout
  (`rc=1`). `check_record` must therefore be given the authority main
  checkout, not the execution checkout where the run's Python lives.
- **The published main's A4 modules are byte-identical to `faaf7cc4`.** The
  fix creates a new execution commit; the inputs manifest and the note's
  `code_commit` / `code_review_commit` / `inputs_manifest_sha256` must be
  rebuilt. The measurement receipt `99afd702…`, the 34,816 MiB floor, the
  6,658-ID roster `9ebc6139…`, the template and argv `6963c435…` stay valid.

## Queue at the cutoff

| Card | State | Exact blocker and owner |
|---|---|---|
| `compute/20261210-01` — A4 values-free Ada steps | **BLOCKED (P0)** | `build-inputs` PASS at `faaf7cc4` (manifest `aad9bb17…`); `measure` / `admit` / `preflight` PASS at attempt `i` (`99afd702…`); the note review at `4f295e71` returned **NOT ACCEPTED** for `B1`. Owner: Local to publish the two-root fix with the end-to-end test; Coordinator to review, publish a new execution commit plus a new review-only binding; Compute to rebuild inputs and run R2-M2 under the signed note. |
| `compute/20261210-02` — D.3c engineering smoke | **BLOCKED (P1)** | C4 `6210b29a…`, fixture `b8081b6a…` and sidecar `d514a625…` are accepted but not on `main`; the seed-namespace B1/M1 is resolved at `7cfb99b4…` (recheck `6e4c411f0` accepted conditional on a matched full suite); C5–C9, the filled pre-declaration, the smoke-spec approval and a separate engineering authorization remain absent. Owners: Local, Coordinator, Design, Author. |
| `cluster/20261126-03` — pool watch | **REPORTED, unchanged** | `condor_q -submitter dwong` = 0; one other-user job running; 550 slots, 1 running. No GPU advertised (`CUDADeviceName` undefined on every slot). Nothing submitted. |
| HPO-REF, theory diagnostics, C1 chain check, G.1b/kit c1/REL-T1-G1B, survey, houseprice, screening | **CLOSED** | Final records published; no rerun. |

## Independent reproduction of `B1` (read-only, this Mac)

Checkouts: `main_root` = `8ca9f302c` (the published main); `code_root` =
`faaf7cc4da6b86451a91990bc2e87c572451a408`. The published pair is
`faaf7cc4` / `e5d17740`. Full output in `repro.txt`.

| Check | `main_root` | `code_root` |
|---|---|---|
| `verify_code_review_commits(..., head=code_commit)` | **`A4FreezeError: running HEAD differs from the signed A4 code_commit`** | PASS |
| `verify_code_review_commits(..., head=None)` | PASS | PASS |
| `check_amendment` | PASS `139339a6…` | PASS `139339a6…` |
| `check_run_authorization` (signed note path) | n/a (note not yet published) | **`ReleaseStop: …c3_a4_predict_only_20261211.md is absent or a symlink`** |
| `code_review_commit` is an ancestor of `HEAD` | **rc 0** | **rc 1** |

The first two rows are the contradiction in one table: the main root satisfies
the note/PLAN publication check but fails the execution-head check; the code
root satisfies the execution-head check but has no note. The amendment and the
ancestry/review-only rule are not the problem.

## Root split: what the fix must preserve

The CLI takes one `--repo-root` and uses it for both authority reads and the
executing-code check (`a4_run.py:2202, 2235, 2248, 2293–2306`). The audit
found these consumers:

| Consumer | Site | Must read from |
|---|---|---|
| signed note, PLAN row, amendment, confirmed record | `a4_freeze.check_run_authorization` (`1425`, `1430`), `check_amendment` (`1244`), `_load_primary` (`1255`, `1433`) | **authority main checkout** (the note is published after the execution commit) |
| release guard (no test/eval row) | `release_guard=lambda: F.test_release_rows(Path(args.repo_root))` (`2293`, `2301`, `2306`) | **authority main checkout** |
| running code = `code_commit` | `_verify_code_commits` (`1067–1072`), called by `build_inputs` (`1257`) and `load_signed_manifest` (`1435`) | **execution checkout** |
| review-only ancestry / changed-files rule | `verify_code_review_commits(..., head=None)` (`a4_freeze.py:240–292`) | either checkout with `refs/remotes/origin/main` |
| post-run record check (`check_record`) | `a4_freeze._check_sources` (`744–746`) requires `code_review_commit` ancestor of `HEAD` | **authority main checkout** |

Three consequences for the fix:

1. **Keep `head=code_commit` in `build_inputs`.** `build_inputs` is run from
   the execution checkout and must refuse a working tree that is not the
   signed commit. The fix should split `_verify_code_commits` into an
   execution-root check and an authority-root ancestry check, not remove the
   head check globally.
2. **Use the execution root in `load_signed_manifest`.** The run command must
   execute the modules from the `code_commit` tree (the runner imports
   `p3_split`, `arms_freeze`, `prior_model` and the G.5 tail-law code, so
   comparing only the three A4 modules is not sufficient), while
   `--repo-root` points at a published main checkout for the note, PLAN,
   amendment and record. A `--code-root` or a `Path(__file__)`-root check is
   the cleanest, with the note's usage block updated.
3. **Run `check_record` from the authority main checkout.** The execution
   checkout at `faaf7cc4` fails the `HEAD`-ancestry test for `e5d17740`
   (`rc=1`); a main checkout after the signed note passes. If the fix writes
   the completion receipt from the execution checkout, the coordinator's
   freeze check must still be run from the authority checkout.

## Consequences for the next A4 attempt

| Item | Effect of the fix |
|---|---|
| execution code | new commit `X` (the two-root change); a new review-only commit `Y` binding `X` follows |
| `a4_run.py` / `a4_freeze.py` / `a4_contract.py` | change at `X`; `a4_run.py` `1c7542d6…` and `a4_freeze.py` `c9bee210…` are the current bytes |
| inputs manifest | rebuild at `X`/`Y`; the SHA changes from `aad9bb17…` |
| note `code_commit` / `code_review_commit` / `inputs_manifest_sha256` | all three change |
| measurement receipt | **unchanged** `99afd702…`; it binds card UUID `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f` (Ada GPU 1), peak 21,676 MiB, floor 34,816 MiB |
| roster, counts, dropped fields, template, argv, floor, fallback/retry rules | **unchanged** (`9ebc6139…`, 6,658; `metric` 4,999/5,012/0; `ae53464b…`; `6963c435…`; 34,816; 1 %, 2 attempts) |
| run root | `/data1/zli538/a4-predict-20261211a` remains absent (checked in three spellings at `14:15Z`) |

**Card scheduling constraint.** The measurement receipt names Ada GPU 1
(`GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`). At `14:15Z` that card held
9,462 MiB foreign memory, i.e. 39,678 MiB free, above the 34,816 MiB floor.
The run must use that UUID (or re-measure and re-sign); another RTX 6000 Ada
is not admissible under this note.

## Jobs and recorded IDs

**No job was submitted this round.** The audit ran in local worktrees; the only
remote commands were read-only `ssh` (`hostname`, `date`, `tmux ls`, `ps`,
`nvidia-smi`, `condor_q`, `condor_status`, `cat` of the bound measurement
receipt, `test -e` on the run root). No lease, server, tmux session or
scheduler job was created. No Compute journal `intent`/`submitted` event was
written because there is nothing to record.

Live read-only state at the cutoff (`host-state.txt`):

| Host | State |
|---|---|
| Ada `ucrtasl` | foreign tmux `hfup`, `perm`, `perm2`; no `a4_*`, `llama-server` or Paper B process; eight RTX 6000 Ada, GPU 1 has 9,462 MiB used and GPU 0/3/5 have 26,406 / 26,294 / 26,624 MiB used; no Paper B lease |
| deepthought | no tmux server; load 1.27; `condor_q -submitter dwong` = 0; 550 slots, 1 other-user job running |
| TASL-2 | GPU 353 MiB used, 0 %; no tmux; load 0.30 |
| TASL-7 | GPU 48 MiB used, 0 %; no tmux; load 0.01 |
| HTCondor | no Paper B job; no GPU advertised (`CUDADeviceName` undefined on every slot) |

**Do not rerun or treat as live:** `a4-preflight-20261211i` (complete rc 0),
`a4-build-inputs-20261211j` (STOP rc 2), `a4-build-inputs-20261211k`
(complete rc 0; do not rerun), `a4-build-inputs-20261211c`–`f`,
`a4-preflight-20261211g`/`h`, `a4-valuesfree-20261211a`/`b`,
`hpo-completion2-20261211b`, `hpo-ref-analyse-20261211a`,
`hpo-final-verify-20261211a`, `theory-diagnostics-20261211a`/`b`.

## Tests and review

- **Docs/evidence only.** This branch adds the report, four text captures and
  `reports/SHA256SUMS-221`. No code, test, pin, note, signed file, label or
  sealed path was changed. `git diff --check` and `sha256sum -c` pass.
- **No `r1/tests` suite was run**, because no executable changed. The
  reproduction imports the published `r1.c3.a4_freeze` from the main checkout
  and calls its public checks; it does not patch or shim the runner.
- **Review verdict: not applicable to this round close.** `B1` is a code unit:
  it needs the independent tier-E review, the new review-only binding, and a
  matched full-suite comparison on the exact new commit. This audit does not
  accept or sign the note.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` at the cutoff | `8ca9f302cff69940f9906e5aaa5addea28f0a00b` |
| Coordinator queue at the cutoff | `850feb5729d9f6efe0af322eb9295d2984dd5b2f` |
| Report parent (`coord/compute` 220) | `56d697260c8110a27ff3de76e9d67d0e84288858` |
| A4 execution commit (`code_commit`) | `faaf7cc4da6b86451a91990bc2e87c572451a408` |
| A4 review-only commit (`code_review_commit`) | `e5d177409973b461ca84f4221a16480213fb0cf9` |
| `r1/c3/a4_run.py` at main / `faaf7cc4` | `1c7542d64bd38c04b20dd36a166375d55fce02cfb0c0c019ac11930e753e49a0` |
| `r1/c3/a4_freeze.py` at main / `faaf7cc4` | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| `r1/c3/a4_contract.py` at main / `faaf7cc4` | `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287` |
| A4 authorization draft | `cdc99d4330d506518da7af0e3b667237466f09c4336f67445bcc344cf4c46de6` |
| A4 review addendum | `4f295e715b2b4fbdf6c6f7b4b5b9b2341f16e627` (file `e9395631…`) |
| Inputs manifest | `aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f` |
| 6,658-ID roster | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Measurement receipt | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| Measured card | `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f` (Ada GPU 1) |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Primary arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A1 constants | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| D.3c seed-namespace candidate / recheck | `7cfb99b4c87f3ccf76748a16a3595e7870e7c883` / `6e4c411f0` |

Capture hashes are in `reports/SHA256SUMS-221`.

## What happens next

1. **Local (blocking A4):** implement the two-root fix with the three
   constraints above; add the end-to-end test that publishes a synthetic note
   after the execution commit and runs `load_authorized_inputs` → predict
   admission; keep `build_inputs` on the execution-root head check; run the
   matched full suite; report the new execution tip.
2. **Coordinator:** route the tier-E review of the fix; publish the new
   execution commit and its review-only binding; then the writer refreshes the
   note's three pins and Compute re-runs the pre-signature check.
3. **Compute, after the merge:** rebuild `build-inputs` at the new
   execution/review pair (values-free, minutes; confirm the dropped-field
   counts and 6,658 roster), then run R2-M2 from the execution checkout with
   `--repo-root` = published main, on Ada GPU 1 if it still meets the 34,816
   MiB floor.
4. **Author:** sign `R1-A4-PREDICT-ONLY` only after the three pins are
   rechecked; the coordinator publishes the note and the matching PLAN row.
5. **D.3c:** after C4/fixture/sidecar merge and the seed-namespace matched
   suite, assemble C5–C9 and the filled pre-declaration, then the smoke-spec
   approval and engineering authorization. No D.3c job starts before those are
   published.
6. **Do not rerun** the A4 attempts `c`–`k`, HPO-REF, theory diagnostics, the
   values-free counts or the screening/houseprice work. No test/evaluation
   value was read.

**Inherited c1/G.1b instruction.** The round prompt's "if kit c1 is still next"
and "before starting G.1b" conditions are false at this queue: kit c1 and its
launch path merged in `166db0eb`, G.1b is 460/460 determinism PASS, and the
REL-T1-G1B copy, survey, houseprice and screening cards are closed. No rerun
was made.

**Decided alone:** treated both cards as blocked at their named external
dependencies; chose a read-only root-split audit over idling; reproduced the
review's `B1` on the published code with two checkouts; did not patch the
runner, sign or simulate a signature, take a lease, start a server or submit a
job; left every foreign process and the other-user HTCondor job untouched.

**Worktree hygiene.** The assigned worker worktree is the preserved Dec-9
checkout and was not modified. This round was assembled in
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/deliver221`;
the two read-only checkouts are `.rr-221-main` (main) and `.wt-221-code`
(`faaf7cc4`) under the compute worktree.
