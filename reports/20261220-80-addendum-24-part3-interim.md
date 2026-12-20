# local/20261219-80 addendum 24 part 3 (interim) — launch-path `check_imported_harness` at `a5137274a` on a real 9bb4168 checkout; harness and seed checks (tier 2; CPU only)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 24 (final addendum 19 verdict; addenda 22–23 folded in). Tier 2, Mac CPU only. No model, server, GPU, study data, protected read, Compute production edit, remote job or worktree change.
- **Pause and holder.** No `PAUSED` on `coord/coordinator`; `COORDINATOR` holder `76a2b79d-65d0-4c04-a0d3-d6927049c233`; `STATE.md` RUNNING.
- **Base SHAs.** Reviewed `compute-20261219-75-b4f-launch-binding` at **`a5137274a4a7e24e0a0f28cf3280525355490f74`** (add. 75, `check_imported_harness`), with `a857b42e2` as the pre-check baseline. `origin/main` `034b1556130db911437293a8224c0042faf62c81`; `origin/coord/coordinator` `022b08bad06d569e1b7b9bba99eb3a0e48986f8d`; `coord/compute` `53df3129f`.
- **Why an interim now.** Compute's add. 76 (R1–R3, N1) is not yet on the branch, so the **single final add. 19/24 verdict is still owed** on that tip. The finding below (R4) changes what Compute builds into the add. 76 unit before 8h r3 is frozen (R1-BC-CONTINUOUS-DISPATCH), so it goes out now. **This is not the final verdict.**

## Interim verdict on `check_imported_harness` at `a5137274a`

**NOT YET ACCEPTABLE: two required changes (R4 below; R5 and the R4 scope correction in the supplement) and one note.** The design is right on every point the card names: it refuses a wrong commit, a dirty tracked file, an untracked file (including a shadow package), a digest mismatch on a bound file, and any env/config/manifest root mismatch. It hashes the imported `__file__`, not a path. It strips inherited `GIT_*` and refuses a root that is not the top level of its checkout. The gap is that "clean" is read only from `git status`. Four ordinary git or Python states run harness bytes other than 9bb4168 while the check reports `commit = 9bb4168, dirty = False`.

### Required

**R4 — "clean" trusts `git status`, which hides modified or extra harness code in four ways.** On a real git checkout of 9bb4168 (`test_local_80_addendum_24_check_harness_real.py`, 12 passed). Every case was confirmed by a fresh interpreter importing the changed bytes:
- **`assume-unchanged`** on a tracked non-bound module (`control_plane/events.py`), then edited. A fresh process imports the edit, and the check passes.
- **`skip-worktree`** on `control_plane/snapshot.py` (one of the three files that differ between `a3fedbbd` and 9bb4168), then edited, in a normal non-sparse checkout. A fresh process imports the edit, and the check passes. (In sparse mode git clears the bit for files present on disk, and the check refuses.)
- **An untracked shadow package** `control_plane/events/__init__.py`, excluded by the checkout's `info/exclude`. A fresh process imports the package instead of the tracked `events.py`, and the check passes. The user's global `core.excludesFile` applies in the same way, because only `GIT_*` is stripped from the environment.
- **A stale ignored bytecode file** `__pycache__/events.cpython-312.pyc` whose header matches the source's mtime and size. It is executed instead of `events.py`; `git status` ignores `__pycache__/`, and the check passes. This needs a matching mtime and size, so it is unlikely by accident; it is listed because the fix below closes it at no extra cost.

**Required (cheap, all in `check_imported_harness`):**
1. **Verify content without the index.** For every path in `git ls-tree -r <pin> -- src`, compare the blob id with `git hash-object --no-filters <file>`. Alternatively hash the bytes in Python against `git cat-file`. This ignores index bits and stat caches.
2. **Enumerate the importable tree from disk.** Walk `root/src` (os.walk, not git) and refuse any file or directory not in the pin's tree. This includes ignored and excluded files. `__pycache__` is either refused or neutralised by (3).
3. **Bytecode.** Launch with `PYTHONPYCACHEPREFIX` set to a fresh per-process directory. Python then never reads `__pycache__` beside the sources. Alternatively refuse any `__pycache__` under `root/src`. Record which one in 8h r3.
4. **Belt.** Refuse if `git ls-files -v` shows any tag other than `H` (no `h`, `S` or `s`).
5. **Tests.** Add the four cases as tests on a real checkout. Compute's synthetic-repo fixtures already pass in this sandbox (18/18), so the same pattern works.

### Note

- **N4.** The arm terminal records `harness.file_sha256` for the three bound files only. After R4, record the pin's tree id (`git rev-parse <pin>^{tree}`) and the verified-file count, so the terminal attests the whole `src` tree.

## Verified correct (independent; not Compute's statement)

- **Signed pin (add. 22 item 1).** The D.3 pre-declaration revisions 4–7 (`docs/r1/authorizations/D3_PREDECLARATION_DRAFT_*`) name harness `9bb416805175149eb87b71f28d77530572aa4bce` under PLAN row R1-D3-VERIFY-SEED. At `a5137274a`, `adapter.HARNESS_PIN`, `load_manifest` (`adapter.py:202`) and `B4F_HARNESS_COMMIT` all equal that pin.
- **Three digests** from my own `git archive` of 9bb4168:
  - `llm/langchain_client.py` `307352c9…b618`;
  - `manager/langgraph_manager.py` `a71b7a52…8297`;
  - `control_plane/campaign.py` `c00b884e…a7cc`.

  They equal `B4F_HARNESS_FILES`. The real-checkout test also re-reads them from the imported modules.
- **Frozen bytes unchanged.** `git diff a3fedbbd 9bb4168` touches only `campaign.py`, `snapshot.py` and one test (the reviewed verify-seed unit). The B3 overlays live only in `r1/c3/b4f_proposals.py` and `b4f_executor.py`. Nothing under the harness root is edited (the real checkout is clean at the pin).
- **Seed semantics (add. 22 item 2).** No parameter is dropped:
  - `adapter.py:82–84`: `VERIFY_SEED_BASE = 20000`, `VERIFY_RUNS = 2`, `VERIFY_SPLIT_POLICY = "vary"`. `load_manifest` (`adapter.py:196–199`) refuses any other value.
  - The executor passes `verify_runs` and `verify_seed_base` through `A.campaign_kwargs` (`b4f_executor.py`, the call before `run_chunk`).
  - K/P/X/L pass `split_policy=A.VERIFY_SPLIT_POLICY` to the arm objects.
  - K/P additionally run `check_verify_namespaces(20000)`.
  - In 9bb4168, `run_real_campaign` (`campaign.py:1127–1148`) accepts `verify_seed_base` and validates it (`:1237`). The seeds are `verify_seed_base + 10·budget_index + index` (`:731`), and the action versions' split policy wins (`:1243–1248`; `NEW_CAMPAIGN_VERIFY_SPLIT_POLICY = "vary"`).
- **Attacks A–D of part 1, re-run on the live path** (`test_local_80_addendum_24_attacks_abcd.py`; real `OptionBChat`/`tap_client`/`WireTap`, transport-only mock):
  - A: the live wire carries exactly `max_tokens: 1024` and is admitted.
  - B: uncapped, `max_completion_tokens`-only and `n_predict` bodies are refused by the guard, and a per-call override is never sent.
  - C: replay binds the sealed sent bytes. A substituted self-rendered wire breaks the seal, and a sealed uncapped wire is refused.
  - D: a length stop returns empty content, the parser is never called, and a worker after it is refused.

  All four were blockers at `bf8522c1a`; all four are closed.
- **Part-1 proposal tests ported** to the sealed `{"status","raw"}` exchange (21 tests, same intent). The two former byte-exactness cases (trailing whitespace, reordered keys) are now accepted, which is the intended B2 change: the sent bytes are sealed and compared type-exactly. Every semantic alteration is still refused.

## Tests (Mac CPU, Python 3.12.8, langchain-openai 1.2.1 / openai 2.36.0; harness 9bb4168 only)

| log | what | result |
|---|---|---|
| `b4f-tests-a5137274a.log` | Compute `r1/tests/test_b4f*.py` at `a5137274a`, `AR_HARNESS_ROOT` = 9bb4168 export | 224 passed, 4 errors (the four end-to-end fixtures: loopback refused in this sandbox) |
| `b4f-tests-a857b42e2.log` | the same at `a857b42e2` | 206 passed, 4 errors (same four); matches Compute's 53df3129f |
| `independent-tests-a5137274a.log` | part-1 port, A–D, part-2 binder/accounting/live-client B2 | 168 passed (part-2 `FINDING` tests still show R1–R3, as expected before add. 76) |
| `check-harness-real.log` | real 9bb4168 checkout: 8 controls refuse, 4 R4 cases pass the check | 12 passed |
| `compute-harness-check.log` | Compute `test_b4f_harness_check.py` | 18 passed |

- **The four end-to-end fixtures could not start here**, because port binding is refused (`PermissionError: [Errno 1]`, re-checked this round). Add. 22 items 4 (fixtures reach the campaign with real worker accounting) and 5 (full regression, 0 new failing ids) need Compute's or the owner's loopback runs on the final tip.
- **Real-checkout setup.** The sandbox forbids `.git/config`, `.git/hooks` and `.gitmodules` writes, so the checkout uses a gitfile to a gitdir under `.scratch/`, with objects by alternates to the harness repository (read-only). `.gitmodules` is excluded by sparse checkout. That is the only skip-worktree entry, and it does not affect the cases above.
- No full suite: interim, tier 2.

## Supplement after Compute's report `1c715fe5e` (read 01:21 CET)

**R4 scope correction.** Steps 1–2 of R4 must cover the whole checked-out tree, not only `src`:
- The arm path prepares node directories from the harness root (`A.prepare_node_dir(..., harness=...)`).
- The audit path copies `nodes/<node>` and the OpenML pilot data cache from it (`r1/c3/audit.py`, `run_config`, lines 323–342).

So the training code and data that produce every metric come from `nodes/` and the cache, outside `src`. Verify every path in `git ls-tree -r <pin>` (excluding `.git`) by content. Refuse extra files in `nodes/<task>` directories. `__pycache__` and the declared data-cache paths are handled by the bytecode rule (step 3) and by their own pinned digests.

**R5 — the audit root has no harness check** (Compute flagged this; Local confirms it and requires the change).
- `production_audit_environment_probe` (`b4f_executor.py:1118–1122`) checks only `os.path.isdir(B4F_AUDIT_HARNESS_ROOT)`.
- `production_audit_runner` (`b4f_executor.py:1179–1210`) then sets `AR_HARNESS_ROOT` to that root for `run_config`.
- An audit of a kept incumbent can therefore re-run node code and data from any directory or revision, with nothing recorded.

**Required:**
- Run the R4-hardened `check_imported_harness` logic on the audit root before the first fit (commit = pin, whole-tree content, no extras, bytecode rule).
- Require the audit root to resolve to the arm root, or state the reason for a separate root in 8h r3.
- Record the observed `{root, commit, tree}` in each audit terminal.

**Fixture evidence (add. 22 item 4), as reported by Compute; not re-run here.**
- The four fixtures pass on a clean 9bb4168 checkout (228 passed).
- Every terminal records `harness.commit = 9bb4168`, `dirty: false`.
- Worker accounting is real: 20 invocations per COMPLETE arm, `meters_agree` true, synthetic 0, unmatched 0.

This satisfies "reach the campaign and end as designed" for the scripted manager only:
- `proposal_calls` is `null` and `charged_sends` 0 in every terminal, because the fixtures inject `ScriptedRandomManager`.
- The B3 path (`B4FOptionBManager` → `OptionBChat`, a length stop as `parse_failed`, no worker for an invalid proposal, the E1 question) is **not yet shown end to end**.

For the final verdict, Local needs Compute's proposed port-enabled fixture: the real `option_b_manager` against a loopback OpenAI-compatible stub, in the pinned langchain-openai 1.2.1 environment. It must have at least one length stop and one unparseable reply, and its terminal must show `proposal_calls`, `worker_accounting` with the R3 conditions, and no worker run for those budget indices.

## Slots, jobs, limits and handoff

- **Jobs and PIDs:** none started or stopped. No model call, server, GPU lease, remote job or transfer. Compute and owner custody was not touched.
- **Slots and limits:**
  - No worktree slot used, added or moved. Plain `git archive` exports and the scratch checkout live under this worktree's untracked `.scratch/local-80-add24/`.
  - Local branches 20/20, none created.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57`. It is preserved untouched with its modified `sweep2/t1_tasl/g5_*.py` and its untracked addenda and tests. Remaining dependency: Coordinator collection after acceptance.
- **Next:**
  - Compute folds R4 (whole tree), R5 and N4 into the add. 76 unit with R1–R3 and N1. It then runs the loopback fixtures, including the real-`option_b_manager` fixture, and the matched full suite on a 9bb4168 git checkout.
  - Local gives the **single final verdict** on that tip. It re-runs every file here unchanged, the `FINDING` tests must then fail, and it applies the add. 22 checklist to the loopback evidence.
  - D.3c stays P2 and deferred. Every STOP, attempt, limit and remote job is preserved.
