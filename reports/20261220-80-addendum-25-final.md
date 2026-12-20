# local/20261219-80 addenda 19 + 24 + 25 — FINAL verdict on `106cedd8d` (§4F launch binding; tier 2; Mac CPU only)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80`, addendum 25 (the single final verdict for addenda 19 and 24; addenda 22–23 folded in). Tier 2, Mac CPU only, synthetic fixtures, real git checkouts of the harness, transport-only HTTP mocks. No model, server, GPU, study data, protected read, remote job, Compute production edit or worktree change.
- **Pause and holder.** No `PAUSED` on `origin/coord/coordinator`; `COORDINATOR` holder unchanged; `STATE.md` RUNNING.
- **Reviewed tip.** Addendum 25 names `1b52e4a7d` "or Compute's next tip if it has moved". It moved during the review, so the verdict is on **`106cedd8d2f0796eed16a0aefa9d738518ef0fbe`** (`coord/compute` 6ed4df2a0). Each step was also checked: `4ba5be594` (add. 76), `a4d926a71` (add. 78), `1b52e4a7d` (busy probe).
- **Other SHAs at delivery.** `origin/main` `034b1556130db911437293a8224c0042faf62c81`; `origin/coord/coordinator` `e4633d1d67fcb2277739dbd98da972ade4184cdb`; `origin/coord/compute` `6ed4df2a04d2dedefc5ee4d2c612980a6cc15d71`; `origin/coord/local` base `0e13a4759cb68a5236363be3969637084835dfea`.

## Verdict at `106cedd8d`

**NOT ACCEPT, with two small required changes (R6, R7).** Both are cheap and do not touch anything already closed. Every earlier finding is closed: part-1 attacks A–D and B1–B4, part-2 R1–R3, N1 and N3, and part-3 R4, R5 and N4. I checked each closure independently. Compute's B3 fix in 106cedd8d (an SDK-raised length stop becomes an invalid call) is **accepted**. Separately, the launch conditions C1–C6 below must be met before the first arm. Most are already on Compute's list.

### Required

**R6: the training data of 5 of the 7 primary tasks is not covered by the hardened check, and arms and audits can read different bytes.**

`verify_harness_tree` admits a data-cache file only through the declared map (`harness_data_cache_sha256`), which is correct. But nothing requires that map, and the two data paths disagree. The primary tasks include `openml_breast_w`, `openml_climate`, `openml_credit_approval`, `openml_ionosphere` and `openml_sonar`. On a real checkout (`test_local_80_final_harness_tree_real.py`), with the empty map that the code accepts today:
- **Arm path, `adapter.prepare_node_dir`.**
  - For breast_w, credit_approval and ionosphere, the pin has no `nodes/<task>/data_cache`. The cache is copied from the D.3 manifest's `data_cache_root`, outside the root, and is never verified. Substituted bytes pass the check and are trained on (`test_RESIDUAL_external_data_cache_root_unverified…`).
  - For sonar and climate, the pin carries `data_cache/.gitkeep`, so `data_cache_root` is **never consulted**. The node runs with an empty cache, and `benchmark.py` calls `fetch_openml(data_id=…, data_home=data_cache)`: a network download, or a failure on a host without network (`test_RESIDUAL_external_cache_ignored…`). The D.3a Ada capture `docs/r1/reports/d3a_production_ada_20261129/captures/data_cache.txt` shows exactly this layout: `openml_climate/data_cache` exists externally but is empty.
- **Audit path, `r1/c3/audit.py::run_config`.** When a node has no cache, it falls back to `<root>/experiments/r1/pilot/L8_…/nodes/<node>/data_cache`. Under the hardened walk that directory is a foreign path. It also cannot be declared, because a declaration must name `nodes/<task>/data_cache/…` (`test_RESIDUAL_audit_pilot_cache_path_cannot_be_declared`). An audit root that holds it always refuses; one without it audits uncached.
- `production_audit_environment_probe` checks that `B4F_AUDIT_DATA_CACHE_ROOT` is a directory, but `production_audit_runner` builds `G6.harness_runner(scratch)` with no `prepare_cache`, so that root is never read (`test_production_audit_runner_never_uses_audit_data_cache_root`).

**Required:**
1. Arm and audit both refuse an `openml_*` task unless the declared map has at least one file under `nodes/<task>/data_cache/` (no network fetch). They also refuse a non-null D.3 `data_cache_root`, or verify it against the same per-file digests.
2. Remove the unused `B4F_AUDIT_DATA_CACHE_ROOT` from the probe, or wire it to the same map.
3. 8h r3 freezes the map for all five OpenML primary tasks, with the cache under the harness root, so both paths copy the same verified bytes with the node tree. Which bytes to use (for example, the caches §4A/E1 verified through `data_caches_sha256`) is a design binding for 8h r3, not a code question.

The map's own rules hold. I checked 12 declarations that try to name code or pin paths, including `.py`, `__init__.py`, `.pth`, `__pycache__/…pyc`, `.pyo`, `..`, `.git/…`, the directory itself, outside `nodes/`, an empty task and a pin file. All are refused. A declared symlink pointing to `train.py` is refused, and a declared file with the wrong bytes is refused. (`.so` and `.pyw` are admitted by name, but only at their pinned digest, and no 9bb4168 node imports from `data_cache`: note N7.)

**R7: the busy parser silently ignores a `Process ID` line it cannot parse** (`b4f_busy.parse`, the `_PIDS_PID` match).
- In the PIDS block, a line such as `Process ID : N/A` (how nvidia-smi prints a PID it cannot show) does not match `\d+` and is skipped. It is not refused.
- A G-type context under the 5 MiB idle baseline at 0 % utilisation (for example Xorg), absent from the compute-apps query, then parses as idle, and the card is selected (`test_FINDING_unparseable_process_id_line_is_ignored`). That breaks the "never share a card" rule.
- Compute's Ada read shows numeric PIDs today, so this is unlikely. The fix is one line: refuse any PIDS line that contains `Process ID` and does not match.

### Launch conditions (not defects at this tip; hold only the launch)

- **C1: the binder is not yet on the launch path.** At 106cedd8d, nothing outside tests constructs `LaneBinder` or `PinnedProbe`. "Binder wiring" so far means the producer and the parser. The launcher must:
  - construct `LaneBinder(<frozen run root>, FROZEN_ORDER, lane_id=…, probe_sha256=3085c279…)` with `PinnedProbe(b4f_busy_probe.sh, 3085c279…, b4f_busy.run_local, b4f_busy.parse)`, with `execute` and `parse` bound by identity;
  - call `entry` under the lock before every acquisition;
  - `note` each acquisition, campaign start and release.

  That wiring needs one review.
- **C2: the anchors share one directory.** The R1 journal is hash-chained and refuses every edit, replacement, record loss, run-root move and post-start `first_k` that I tried. Two cases still re-open selection:
  - a tail truncation at a line boundary plus deletion of the record (`test_RESIDUAL_R1_tail_truncation_plus_record_loss_rebinds`);
  - a fresh run root.

  Compute already flags the second. At wiring, `first_k` must also be refused when the runner's durable records for the lane (attempt directories, the lease registry, the compute journal) show any start. Also, a crash between the record write and the `bound` append leaves the lane refusing for good. That is fail-closed and correct, but 8h r3 needs a recorded recovery procedure for it.
- **C3: arm-terminal evidence on the production manager.** Compute's real-object check (A–H, lock versions, loopback) covers the chat and manager level, and my schema-path tests confirm it. Still not shown is an **arm terminal** with the production option-(b) manager, at least one length stop and one unparseable reply, `proposal_calls`, every R3 condition true with each synthetic event explained by an invalid record, and no worker run at those budget indices. This is my part-3 requirement.
- **C4: the matched full suite on the final tip shows 0 new failing ids** (add. 22 item 5).
- **C5: the Ada runtime venv at the 9bb4168 lock versions**, and the B2 real-object run there (Compute add. 79).
- **C6: 8h r3 freezes these values:**
  - tree `c520138e…`;
  - `refuse_pycache`, with `PYTHONDONTWRITEBYTECODE=1` set in the **environment**, not only `-B`. Otherwise a child Python that imports from the root writes `__pycache__` there, and the next arm or the audit refuses (fail-closed liveness);
  - the R6 map;
  - the probe digest, `FROZEN_INVENTORY`, `IDLE_MEMORY_MIB` (cards 4 and 5 have no idle reading yet) and the registry path and entry rule;
  - `MAX_PROBE_AGE_S` 60 and `MAX_PROBE_DURATION_S` 30;
  - the lane run root;
  - B3 `b4f_proposals.py` `7fb7dfe3…` and executor `199c0fc8…`;
  - Compute's rule that no agent session may use the harness checkout as its working directory. I corroborate it: the agent tooling also created `.claude/` directories inside my own scratch working directories this round.

### Notes

- **N5.** `_probe` checks `isinstance(producer, PinnedProbe)`, so a subclass that overrides `__call__` passes (`test_RESIDUAL_R2_subclass_passes_isinstance`). Use `type(producer) is PinnedProbe`. The same file shows that `execute` is the caller's, so canned output passes as fresh. C1's binding by identity closes this.
- **N6.** A single non-ASCII process name anywhere in the PIDS block, from any user on any card, refuses the whole probe. This is liveness only and fails closed.
- **N7.** The map admits `.so`, `.pyw` and `.zip` by name, but only at a pinned digest. Acceptable as is.
- **N8 (my own miss).** My part-2 length-stop test sent no `response_format`, so it never reached the SDK's `parse()` path, which raises `LengthFinishReasonError`. Compute found the defect on the real stack. My new schema-path file uses the harness's exact `model_kwargs`. It **fails at 1b52e4a7d** (reproducing the defect, and showing the 503 losing its SDK type) and passes at 106cedd8d.
- **N9 (httpx).** My live-client files run on httpx **0.29.0**, not the lock's 0.28.1. They inject the transport by subclassing `httpx.Client`. The SDK parse path and the tap hooks under test do not depend on the httpx version, and Compute's A–H ran at 0.28.1. A re-run on the lock venv is recommended, not required. None of my harness-tree, binder, accounting or busy-parser files use httpx.
- Accepted residual: git does not re-hash loose objects on read, so a forged object database could misreport the pin tree. Only an adversary with write access to the gitdir can do that.

## Verified correct (independent; not Compute's statement)

- **R4, whole tree, on real checkouts.**
  - On a fresh clone of the real pin, `verify_harness_tree` passes with **506** entries, tree `c520138e36ae46d6fb27715ff3a37748d5324ad8`. I read the tree id from the object database myself.
  - My own derived checkout (pin tree minus `.gitmodules`, which this sandbox cannot write) passes with 505 entries.
  - These are refused:
    - assume-unchanged edits in `src/` and in `nodes/`;
    - a skip-worktree edit;
    - an edit whose assume-unchanged bit is cleared again without a refresh;
    - a same-size edit with the original mtime restored;
    - an excluded shadow package;
    - an excluded extra file in `nodes/digits_mlp`;
    - a stale `.pyc` in an ignored `__pycache__`;
    - bytecode writes on, or `pycache_prefix` set;
    - a node directory replaced by a symlink to an identical copy;
    - a gitlink with content;
    - an extra index entry;
    - the real pin with one skip-worktree entry (refused on tag `S`).

    For the four part-3 cases, `git status` was asserted empty before the check; for three of them a fresh interpreter was shown running the changed bytes (part 3 showed it for skip-worktree). The blob id equals `git hash-object --no-filters`.
- **R5.** These are refused:
  - an audit root other than the arm root;
  - the production runner without `B4F_AUDIT_HARNESS_ROOT`;
  - an audit root at another revision;
  - an assume-unchanged node edit in the audit root.

  The record carries `{root, commit, tree, verified_files, source, runner}`. Compute's test shows a refusal with zero fits and no cache file.
- **N4.** The arm record carries `tree` and `verified_files` (505 on the derived checkout). The three bound digests are unchanged.
- **R1.** Each of these is refused:
  - loss of the record;
  - a self-consistent replacement record;
  - a mid-journal edit;
  - `first_k` after an acquisition line, even with a recomputed valid chain and no `bound` line;
  - a moved run root.
- **R2.**
  - Caller rows and plain callables are refused.
  - A script edit and another producer are refused.
  - The binder stamps `observed_at = t0` itself.
  - A 31 s probe and NaN, inf, int, `None` or bool clocks are refused.
  - Every part-2 binder property still holds under the new API: frozen order, `choose` never re-called, hold without a record, the lock against a second binder and a thread, another set, a tampered or duplicate-key record, an alias row.
- **R3.** A COMPLETE arm is refused for each of these:
  - an unmatched invocation;
  - a missing event stream;
  - a synthetic event without an invalid record, or two events with one record;
  - sends below answered calls;
  - a production manager without records.

  An injected manager is named. The part-2 `test_FINDING_charged_sends_not_compared` still passes as written, because it has no records and no production flag. On the production path, the missing records are a disagreement (`test_closed_R3_production_without_records_stops`).
- **N1 and N3** were confirmed at part 2's live client (`attempts` sealed) and by the guard type check.
- **B3 fix (106cedd8d), on the production schema path.**
  - The bare SDK raises `LengthFinishReasonError` on this path (the control).
  - `OptionBChat` turns it into an invalid call: empty content, `length`, `invalid_call`, raw bytes sealed, one attempt.
  - A length stop not proved by the raw bytes (1,500 tokens, or no usage) is refused, with no record.
  - An unparseable reply at `stop` is returned for the harness parser, not raised.
  - A 503 keeps `InternalServerError` / `server_5xx`, and the attempt is kept.
  - `content_filter` still raises; llama-server does not emit it.
- **Busy parser and producer (1b52e4a7d).**
  - Refused:
    - truncation, a missing section, trailing data or leading noise;
    - `[N/A]` utilisation;
    - a missing PIDS block;
    - a duplicate or missing frozen card;
    - an app on an unlisted GPU;
    - five malformed lease entries.
  - A lease alone, or a G context with a PID under the memory baseline, makes a card busy.
  - An index/bus swap breaks the mapping, and `choose` refuses it.
  - The script is read-only, and its digest is `3085c279…`.
  - `run_local` refuses a non-zero exit and a timeout. Here, with no registry, it exits non-zero, so the binder holds.
  - A `LaneBinder` round trip through `PinnedProbe` and the real parser binds card 6 at the 00:52 situation; a parser refusal holds without a record.
- **Add. 22 items 1–3, re-checked at 106cedd8d.** The pin 9bb4168 is `adapter.HARNESS_PIN` and `B4F_HARNESS_COMMIT`. `adapter.py` is unchanged (`ca398881…`), so the seed semantics stand as verified in part 3. No harness byte is edited. Item 4 is Compute's loopback runs plus C3. Item 5 is C4.
- **Digests at 106cedd8d** match Compute's tables:
  - executor `199c0fc8…` = `PINNED_EXECUTOR_MODULE_SHA256`;
  - lane `d80e9709…`;
  - proposals `7fb7dfe3…`;
  - busy `8e265fe1…`;
  - probe `3085c279…`.

## Tests (Mac CPU, Python 3.12.8; harness 9bb4168 only)

| log | what | result |
|---|---|---|
| `b4f-tests-106cedd8d.log` | Compute `r1/tests/test_b4f*.py`, `AR_HARNESS_ROOT` = 9bb4168 archive | 344 passed, 5 skipped (real-clone tests need a git root; run separately below), 4 errors (the four loopback fixtures: port binding refused in this sandbox) = Compute's 353 |
| `compute-harness-tree-on-real-pin-106cedd8d.log` | Compute `test_b4f_harness_tree.py`, root = a real 9bb4168 checkout | 40 passed (incl. real-pin clean clone = 506) |
| `harness-tree-real-106cedd8d.log` | new: R4/R5/N4, map rules, R6 residuals, on real checkouts | 42 passed (3 RESIDUAL document R6) |
| `binder-accounting-v2-106cedd8d.log` | new: part-2 binder properties ported, R1–R3 closures, residuals | 36 passed (4 RESIDUAL, 1 NOTE) |
| `busy-probe-106cedd8d.log` | new: parser/producer attacks, binder round trip | 24 passed (1 FINDING = R7, 1 NOTE) |
| `schema-path-live-client-106cedd8d.log` | new: production schema path, real SDK | 8 passed |
| `schema-path-live-client-1b52e4a7d.log` | the same at the pre-fix tip | 3 failed, 5 passed (reproduces Compute's defect) |
| `parts-1-3-unchanged-106cedd8d.log` | my part 1–3 files, unchanged | 136 passed, 32 failed. All 32 are expected: 26 binder cases fail at construction (22 properties plus the 4 R1/R2 FINDINGs; R2 API change; all ported and re-checked above); 1 NOTE fails because N3 is fixed; the N1 live-client FINDING fails (closed); 3 accounting FINDINGs fail (closed); `test_consistent_campaign_agrees` fails by design under R3 |

The part-3 file `…check_harness_real.py` (sparse checkout) is superseded by `harness-tree-real`, which re-runs its four cases on `src/` and `nodes/`. Test sources are included as `*.py.txt`, with the build and run scripts. `code-SHA256SUMS` lists the reviewed files, and `SHA256SUMS` covers this directory. The client venv is langchain-openai 1.2.1, openai 2.36.0, langchain-core 1.3.3, **httpx 0.29.0** (N9). **No full suite:** that is C4, on the final tip.

## Slots, jobs, limits and handoff

- **Jobs and PIDs:** none started or stopped. No model call, server, GPU, lease, remote contact or transfer. Compute's B1 job had already ended (Compute's report); I did not touch it.
- **Slots:** none used, added or moved. All work used `git archive` exports and scratch checkouts under this worktree's untracked `.scratch/` (`local-80-add24/`, `local-80-final/`; gitdirs borrow objects read-only by alternates). Worktrees: zero additions, removals, detaches or prunes.
- **Limits:** local branches 20/20, none created.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57`, preserved untouched with its modified `sweep2/t1_tasl/g5_*.py` and its untracked addenda and tests. Remaining dependency: Coordinator collection after acceptance.
- **Next:**
  - Compute folds R6 (code guard plus unused-root cleanup) and R7 (one line), and N5 if convenient, into the add. 79 unit. Local re-checks **only R6/R7** on that tip by re-running these files: the R6 `RESIDUAL` and R7 `FINDING` tests must then fail.
  - C1–C6 gate the launch only. Compute's Ada add. 79 items (runtime venv, registry and lane directories) continue in parallel.
  - D.3c stays P2 and deferred. Every STOP, attempt, limit and remote job is preserved.
