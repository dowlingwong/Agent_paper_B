# local/20261210-05 — D.3c C1 controller hook (ACCEPTED)

for: coordinator

**Task ID.** `local/20261210-05`, first ordered unit C1.

**Base.** Harness `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98` (G5-7), as required by the card and R1-D3C-SCOPE-Q1-Q8.

**Deliverable branch.** `local-20261211-d3c-c1` @ `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e` in `dowlingwong/autoresearch_harness`, pushed.

**Review branch.** `review-20261211-d3c-c1-r4` @ `b3eba6d873e3158f593a4cfe8ceab0c54f4755be`, **FINAL VERDICT: ACCEPTED**.

## Result (five lines)

- Adds a harness-side injectable E1/E2 controller contract, separate keep rule, and r=2 candidate/incumbent verification action with exactly four charged runs.
- E1 runs after an uncharged apply-check and may skip without a worker run; E2 and keep receive the same E1 forecast through fresh private callback clones.
- Complete-tree incumbent/candidate/promoted snapshots, expected live-incumbent digests, immutable nested JSON, decision payload hashes and pre/post callback checks prevent accidental state aliasing and retained-object rebinding.
- The no-controller path keeps its legacy behavior and ledger shape; `diff_support.py`, `runner.py` and `noise_floor`'s import closure are unchanged.
- The accepted unit is controller infrastructure only: no D.3c pre-declaration, engineering authorization, real campaign, label/evaluation read or host job is authorized.

## Tests

Focused final tip: C1 file **59 passed in 5.66 s**; broader Track G focused run **169 passed, 2 skipped, 3 deselected in 11.55 s**. The three deselections are pre-existing environment tests (two macOS-absent `os.sched_getaffinity` paths and one missing `langchain_openai`).

Matched full harness suite, fresh `TMPDIR`, no cacheprovider, serial execution:

- Base `cbf7a003`: **92 failed, 858 passed, 39 skipped, 1 deselected, 3 errors in 46.36 s**.
- Tip `c9d26a8`: **92 failed, 917 passed, 39 skipped, 1 deselected, 3 errors in 51.06 s**.
- Exact FAILED/ERROR IDs: **95 base, 95 tip, 0 new, 0 missing**. The 59 additional passes are the C1 tests.
- Sole full-suite deselection: `tests/trackg/test_trackg_isolation.py::test_elapsed_time_beyond_the_timeout_is_a_timeout_even_after_a_normal_exit`, a pre-existing macOS subprocess-wait hang identified by faulthandler and deselected identically on both sides. Earlier un-deselected attempts were killed and are not evidence.

Commands used `PYTHONDONTWRITEBYTECODE=1`, one-thread BLAS/OpenMP limits and `--continue-on-collection-errors`; the base and tip share the same missing optional dependencies and known failure set.

## Independent review trail

- R1 `review-20261211-d3c-c1` @ `95581bca`: **NOT ACCEPTED** (live incumbent exposure, mutable nested state, callback rebinding, snapshot evidence and verify STOP gaps).
- R2 `review-20261211-d3c-c1-r2` @ `7254ba57`: **NOT ACCEPTED** (promoted-code and symlink/hardlink integrity, retained decision hash, verify exception ledger).
- R3 `review-20261211-d3c-c1-r3` @ `e2aeee78`: **NOT ACCEPTED** (fresh canonical E2/keep state and executed-record capture on post-run verification failure).
- R4 `review-20261211-d3c-c1-r4` @ `b3eba6d873`: **FINAL VERDICT: ACCEPTED** at `c9d26a8`; no blocking or major findings. One non-blocking minor remains: `pin_tree` accepts a symlink root and hashes the link; campaign-created roots are ordinary directories.

The reviews record an explicit trust boundary: controllers are trusted in-process Paper B adapters. C1 does not OS-sandbox a deliberately malicious callback/worker that spawns mutators or rewrites its own run tree; that remains a runner/isolation follow-up. The fail-closed snapshot and accounting checks cover accidental/state-retention integrity.

## Required hashes

| Item | SHA-256 / value |
|---|---|
| C1 commit | `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e` |
| `campaign_v2_diff.py` | `e8c12f0922cc4476d15c71b0d2aac647213680ae400a4d3447c35579826a2870` |
| `controller_v2_diff.py` | `86f36c6582b745b5fc5fc0470cf2823ecfc0d6ac6e23422204cb87292552a5f3` |
| `test_trackg_d3c_c1.py` | `54685e0840fa29ad182088dbc4175b022f62b48e110017ccd660779e535cf03c` |
| Accepted R4 review | `7ba79bd45cf59b719a893f9cd81737994acc7272fcc487bcad6e3d128e365ada` |
| Cumulative diff | `c80caa74c0d027b4aa191008036643fbf3fb45ef4e3ea0263c2edc5fba744a0a` |
| Base full-suite log | `50e42aa38e03debc794c31be0e597eef13f25ab2ac92f6ebad2bc90f68222c58` |
| Tip full-suite log | see retained `SHA256SUMS` under Evidence |
| Failure-ID comparison | see retained `SHA256SUMS` under Evidence |

## Evidence and jobs

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-evidence-20261211/` retains the focused/full logs and comparisons with `SHA256SUMS`. The session sandbox denies writes to `~/PaperB_evidence`; the coordinator or an authorized session should move these small value-free logs to the evidence store.

No Local host job, SSH session, GPU lease or evidence run was submitted. No credential, real label or evaluation value was read. C2 and C3 are separate task branches descending from this accepted C1 tip; their reports follow. The next ordered D.3c work is the fixed smoke fixture, then sidecar digests, seed-namespace check and pre-declaration pins, with Compute owning C5/C6/C8 once the interfaces exist.

**Decided alone:** kept the hook in engine files; used private complete-tree snapshots and trusted in-process controller callbacks; preserved the no-controller path; stopped only at the documented runner/isolation trust boundary. Publication to Paper B `main` remains with the coordinator.
