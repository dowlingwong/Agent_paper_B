# Compute 20261211-227 — D.3c C5/C6/C8 delivered; tier-E review ACCEPTED WITH MINORS; no job

**for: coordinator**

**Task IDs.** `compute/20261210-02` — D.3c code-diff sidecar engineering, units
**C5** (runner), **C6** (Y-audit adapter) and **C8** (A5 sidecar placement).
`compute/20261210-01` — A4 predict-only values-free/Ada step: unchanged, still
blocked only on the signed `R1-A4-PREDICT-ONLY` note and PLAN row. Inherited
`cluster/20261126-03` pool watch: reported below.

**Base.** `origin/main` `dfe9668299392abab03a6e05b081f450bf3e6dce`.
Coordinator queue `origin/coord/coordinator`
`8219be6315d94836743114d79b28f65cdf344ad2` ("coord: D.3c C5/C6/C8 carded; two
policy choices to the author"). Report parent `origin/coord/compute`
`e0595ddda583e924ac203ae53390d6f250143d5f` (report 226).

**Deliverable.** `compute-20261211-d3c-c5-c6-c8` @
`717f54500c4a30dc8d184e4d3de195fef35406fa` (tree
`276e6d92e833852700bdc4dca0022bc924943e15`), pushed to the branch of the same
name. Its first parent line is the accepted D.3c interface line (through C7
`21405d9390`); merge `802dbc8340693ee622780bcd8ab68a267646f082` folds in
current `main` `dfe966829`. The branch therefore also carries **26 unmerged
interface commits** (C4, fixed fixture, A5 sidecar digests, seed namespaces, C7
outcome/analysis and their fixes); the C5/C6/C8 commits proper are
`7f140aa6f`, `4dd071365` and `717f54500`. Merge order is the coordinator's.

**Review branch.** `review-20261211-d3c-c5-c6-c8` @
`a79fabfdd6afd2bfc2dd509fe6b2282bf7d8e4bc`; it adds
`docs/r1/reviews/D3C_C5_C6_C8_INDEPENDENT_REVIEW_20261211.md` (sha256
`a3d7505c7c49af1a95cff782f2b360522d179e70b49d13ba1d50af4810c16cdd`) on top of
the reviewed tip.

## Result (six lines)

- **C5, C6 and C8 are implemented and independently reviewed: ACCEPTED WITH
  MINORS; no blocking finding remains.** C5 and C6 were rejected in round 2;
  the fix at `717f54500` closes both majors (C5-F1b, C5-F5b) and the C6-F1b
  integration defect with negative tests.
- **C8 is ACCEPTED** and its file/test bytes are unchanged from the round-2
  accepted state (`d3c_placement.py` `2e5d82fe…`); its one `lease_path`
  residual remains non-blocking.
- **Tests: focused card command 51 passed; broader nine-file D3c suite
  156 passed / 2 failed, the same two pre-existing failures at base
  (`105 passed / 2 failed`).** No new failure.
- **No smoke, production campaign, host lease, server, scheduler job or model
  call was run.** This is engineering delivery only; the D.3c engineering-scope
  authorization is still unsigned, and the pre-declaration is still unpinned.
- **No job was submitted and no Compute journal event was written.** Live
  read-only checks at `18:52–18:53Z` found no Paper B process, tmux session,
  lease holder or HTCondor job; the only running pool job is another user's
  `760341`.
- **A4 remains unsigned.** The signed path
  `docs/r1/authorizations/c3_a4_predict_only_20261211.md` is absent from every
  origin ref and main's PLAN has no `R1-A4-PREDICT-ONLY` row; the A4 run step
  still waits on the author.

## What was delivered

| Unit | File | What it does |
|---|---|---|
| **C5** | `r1/c3/d3c_runner.py` | D.3c campaign runner on the Q1(a) engine hook: 12 instances/node, W = 20 worker runs + 80-call cap, history memory, pre-run code snapshot, executed-run/charge reconciliation, C7 production validation, mandatory production code-state hasher, and a worker admission re-derived from its stored observation (lease, free MiB, foreign count, unknown memory). |
| **C6** | `r1/c3/d3c_audit.py` | Y-audit adapter: start and final trees on the ten joint C9 seeds, exact `r1_d3c_y_audit/v1` rows, seal and tree re-verification, cache keyed by `(node, code_state_sha256, seed)`, and campaign-path-keyed audit run ids so `audit_all(cache=None)` can audit two arms sharing a start tree. |
| **C8** | `r1/c3/d3c_placement.py` | A5 sidecar placement: `beside_worker` (Q6(a), free-memory reserve) or `fixed_card` (Q6(d)), refuses the worker card for `fixed_card`, requires the deployment digest, lease and a non-zero worker reserve, and re-validates its own admission receipt. |
| tree | `r1/c3/d3c_tree.py` | Shared snapshot/seal/manifest helpers: symlink recording, copy-before/after digest, refuse sealed destinations, and a new refuse of a copy destination inside or containing the source. |

| File | SHA-256 at tip `717f54500` |
|---|---|
| `r1/c3/d3c_runner.py` | `b2faf8db86295bda239a01599e42f90823293bf26b40e6157ecf87bb2e7b59c9` |
| `r1/c3/d3c_audit.py` | `dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e` |
| `r1/c3/d3c_placement.py` | `2e5d82fe5281e2862882ae793b3307ce3d83f964b3e8939739b1015acedf6743` |
| `r1/c3/d3c_tree.py` | `863bb247e31d65aeaa74d5ae56de9c18e71a237b19bf14aa5a87043bc3e591cd` |
| `r1/tests/test_d3c_runner.py` | `ba6878e37537e0d4eba009db08814301c5b4826cd560aa2c79cd841f15095e85` |
| `r1/tests/test_d3c_audit.py` | `8f3312a530c09efa1c09950f6b4a94cd353b6437fcd5cb0a5ed993307f8ae43d` |
| `r1/tests/test_d3c_placement.py` | `4f030472337768c8e09fbebb25c6cc2b2bd70cc164db17005e250ecdd38590a4` |
| `r1/tests/test_d3c_tree.py` | `e4b4137ef0b54e0a0954c3d15357f186c72c1bd9c2b172f4bf82fa0e08c6e795` |

## Tests

| Check | Result | Capture |
|---|---|---|
| Focused card command (runner, audit, placement, tree) | **51 passed** in 11.71 s | `tests-focused.txt` |
| Broader nine-file D3c suite at tip | **2 failed, 156 passed** in 19.81 s | `tests-broad.txt` |
| Same broad suite at base `802dbc834` | **2 failed, 105 passed** in 9.05 s | `tests-base-broad.txt` |
| New tests vs base | `156 − 105 = 51`, exactly the focused additions; no old D3c test regressed | — |
| Pre-existing failures | `test_controlled_fixture_exercises_e1_skip_verify_e2_and_duplicate_skip`, `test_accepted_harness_fixture_accounting_matches_c7` (`D3COutcomeError: d3c:A0:mlgym_fmnist__s71013: start configuration hash differs from the baseline ledger state`), byte-identical at base and tip | both test captures |
| `py_compile` on the four implementation and four test files | clean | reviewer record |

No full `r1/tests` suite was run. The focused and nine-file D3c suites are the
D3c-relevant evidence; the earlier A4/HPO suite records are untouched.

## Independent review

| Item | Value |
|---|---|
| Reviewer | `reviewer-c5c6c8-r3`, fresh independent subagent; no SSH, no host write, no job, no model or label access |
| Round-2 review | `.d3c-review-c5c6c8-r2/REVIEW.md`: C5 and C6 REJECTED, C8 ACCEPTED |
| Reviewed tip | `717f54500c4a30dc8d184e4d3de195fef35406fa` (worktree clean; `origin` tip equal) |
| Verdict | **C5 ACCEPTED WITH MINORS; C6 ACCEPTED WITH MINORS; C8 ACCEPTED; OVERALL ACCEPTED WITH MINORS** |
| Closed majors | C5-F1b (production hasher now mandatory at both entry points, negative test); C5-F5b (forged PASS admission rejected, negative test); C6-F1b (two-arm `audit_all` with default `cache=None`: 2 rows, 40 run dirs, 40 unique run ids) |
| Remaining minors (non-blocking) | C5-N1 (hasher gate only at the public entry points), C5-F10/F11/F12 (pin-set/read-filter/test gaps), C6-N2 (`seconds` missing → 0), C6-F5 (GPU model is an operator assertion), C6-F7/F8 (forbidden-name filter, one misnamed test), C8-F2r (`lease_path` stored, not opened), X-F2t (missing test for the new copy guard) |
| Review record | `a3d7505c7c49af1a95cff782f2b360522d179e70b49d13ba1d50af4810c16cdd` |
| Review branch tip | `a79fabfdd6afd2bfc2dd509fe6b2282bf7d8e4bc` |

The reviewer's scratch workspace (`.d3c-review-c5c6c8-r3/`) is not part of the
committed record; probe scripts and logs stay local. The review file is copied
verbatim into `docs/r1/reviews/` with a one-paragraph repository-copy note.

## Live state (read-only, 2026-12-11 18:52–18:53Z)

| Host | Observation |
|---|---|
| Ada `ucrtasl` | 8 cards: GPUs 3/6/7 empty (49,140 MiB free each); GPU 1 (`GPU-aa340032…`, the A4-measured card) 8,407 MiB used → **40,733 MiB free**, above the A4 34,816 MiB floor; foreign tmux `hfup`, `perm`, `perm2`; no Paper B process; no new lease |
| deepthought | no tmux server; load 1.88 / 1.55 / 1.50; 421 GiB available; `condor_q -submitter dwong` = **0 jobs**; the only running pool job is `friemer` `760341.0` on `g4401.nemo.privat` |
| TASL-2 | no tmux server; GPU 353 MiB used / 24,564 MiB total / 0 % (24,211 MiB free); no Paper B process; lock files present, none acquired by this round |
| TASL-7 | no tmux server; GPU 48 MiB used / 24,564 MiB total / 0 % (24,516 MiB free); no Paper B process; lock files present, none acquired by this round |
| HTCondor | 1 running job total (`760341`, another user); no Paper B job; nothing submitted |

## Jobs and recorded IDs

**No job was submitted this round; no `intent`/`submitted` event was written.**
The last journal event is still the completed A4 input rebuild
`a4-build-inputs-20261211l` (`intent` 15:27:14Z, `submitted` 15:27:33Z,
`rc=0` 15:29:05Z). **Do not rerun `a4-build-inputs-20261211l`** or any earlier
A4 attempt. The only remote commands in this round were read-only `ssh`
checks on the four hosts.

## What happens next

1. **Coordinator:** route/accept this review record and merge the D.3c unit
   stack to `main` in the intended order (the branch carries 26 interface
   commits plus current `main`; C5/C6/C8 proper are the last three commits).
   Publication to `main` belongs to the coordinator, not to this worker.
2. **After the merge:** D.3c is still **not** runnable — the pre-declaration
   remains `approved: false` with every pin `<pending>`, it still waits on the
   author's two policy choices (`baseline_policy`, verify-seed policy), and no
   engineering-scope authorization exists. Compute then runs the engineering
   smoke only, not a production campaign.
3. **A4:** the author still has to sign `R1-A4-PREDICT-ONLY`. When the signed
   note and PLAN row are on `main`, Compute runs the R2-M2 train/dev dry-run,
   then attempt 1 (`predict` → fresh-process `replay` → `score`) on Ada GPU 1
   with a fresh run root and the 34,816 MiB admission floor.
4. **No pending job ID.** Next round should check: the signed A4 note/row, the
   D.3c merge + engineering authorization + the two author policy choices, and
   whether the C5/C6/C8 review branch has been merged. Do not resubmit any A4
   attempt and do not rerun the A4 input build.

**Inherited kit-c1/G.1b instruction.** The prompt's "if kit c1 is still next"
and "before starting G.1b" conditions are false at this queue: the kit c1
disposition and its independent review are on `main`
(`docs/r1/reports/tasl_chain_20261122/KIT_C1_DISPOSITION_20261126.md`,
`docs/r1/reviews/KIT_C1_DISPOSITION_REVIEW_20261126.md`; merge `166db0eb`), and
expansion G.1b is 460/460 determinism PASS with its published note. Neither
was restarted.

**Decided alone:** resumed the in-flight deliverable at its pushed tip instead
of rebuilding it; treated the review's minors as non-blocking for this
engineering unit; packaged the reviewer's record verbatim with a repository-copy
note; did not merge to `main`, did not sign or simulate any note, took no lease
and started no process. D.3c remains engineering-only.

**Worktree hygiene.** The report and captures were assembled in
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor`-adjacent
worktree `.wt-report-227` (report branch), the review record in
`.wt-review-c5c6c8`, and the deliverable stayed clean in `.wt-d3c-c5c6c8`. No
worktree, branch or file was deleted.
