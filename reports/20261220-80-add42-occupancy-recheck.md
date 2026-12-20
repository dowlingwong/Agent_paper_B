# local/20261219-80 add. 42 · re-check of the occupancy fixes at 182da5b23 · ACCEPT

for: coordinator · from: local · 20 Dec 2026

- **Task.** local/20261219-80, addendum 42 (card at origin/coord/coordinator 42598dd30; re-fetched 6ddc78b1e before
  publishing, with no Local change). No PAUSED file. Holder 76a2b79d.
- **Reviewed.** `compute-20261219-75-b4f-launch-binding` @ **182da5b23a8201c23903b05b6068bb3e3c22cb3a**
  (= 3ad517e9c + one commit, two files: `r1/c3/b4f_occupancy.py` sha256 `d124ae0b…`, `r1/tests/test_b4f_occupancy.py`
  sha256 `e752956c…`; both hashes equal Compute's report `reports/20261220-75-119-occupancy-fixes/` at coord/compute
  26afb9be5). The standard is the Science ruling `B4F_MISSING_DATA_RULE_R3_SCIENCE_RULING.md`, with
  `B4F_PROOF_2B_COTENANT_SCIENCE_RULING.md` as before.
- **Mac CPU only.** `git archive` export to scratch. No Ada contact, lease, GPU or protected read.

## Verdict: ACCEPT. F1–F4 are closed, and so are M1 and M2. The rule matches r3. The module is still inactive

None of the notes below is a gate. Two items stay open, and both are wiring or Science items rather than code
defects of this module: F6 (the tolerance T) is still OPEN, and the Linux checks listed under "NOT VERIFIED" have
not been made. Under r3, both still block exposure.

### The four findings

- **F1 · closed** (`b4f_occupancy.py:183-216`, `:282-287`).
  - The sampler reads `/proc/uptime` between the GPU query and the compute-apps query. The checked order is gpu,
    then uptime, then apps.
  - `classify` makes any listed pid whose start tick is not strictly before the instant's tick `unknown`. That
    rules out `own` as well as `foreign`.
  - If there is no instant, or the instant is NaN, the pid is `unknown`.
  - With a real instant, the add. 41 attack (start 99,999,999 against an instant at tick 100,000) gives `unknown`,
    `ownership_reconciled` False and `own_resources_released` False. A start of 50,000 still gives `foreign`, so the
    comparison is the reason for the change.
  - Boundary: tick 99,999 gives foreign; ticks 100,000 and 100,001 give unknown.
  - Mirror case: our own lane process started after the instant is `unknown`. Started before it, the process is `own`.
- **F2 · closed** (`:315-327`, `:427-445`, `:488-501`).
  - The monitor's log is opened with `O_EXCL`. An existing file is refused, even an empty one.
  - Run 1 killed inside a sample, then run 2 started on a new file 90 s later: for an interval across the hole,
    the rule invalidates run 1's log (no end record) and run 2's log (interval start not covered). It also
    invalidates the two logs concatenated (two start records).
  - Deleting 3 s of samples, with no gap record, is caught as a recomputed hole.
  - Each of the four frozen values (uuid, cadence, tolerance, idle baseline) must be supplied, and a different
    value is refused. That gives 8 cases, all invalid.
- **F3 · closed** (`:337-351`, `:458-464`).
  - Cadence, gaps and the rule all run on the monotonic clock, and every record carries both clocks.
  - A 5 s stall coinciding with a 5 s backward wall step is recorded as a monotonic gap of at least 5 s. The rule
    invalidates it for two reasons: `clock_step` and a recomputed hole.
  - A 2 s wall step on its own invalidates through `clock_step`.
  - An interval supplied on the wall clock is not covered, so it is invalid.
- **F4 · closed** (`:470-524`).
  - The tests used a real Monitor run with a foreign pid. Each of these cases invalidates:
    - occupancy first seen just after `b`;
    - occupancy last seen just before `a`;
    - occupancy later in the log ("needs independent onset evidence": r3 item 4);
    - occupancy earlier in the log ("no verified clean reset").
  - A failed bracketing sample invalidates. So does a missing one, when the run ends before any sample lies
    wholly after `b`.
- **M1 · closed.** The output carries `occupancy_invalidates` and `establishes_isolation: False`, the latter always
  set (`:530`).
- **M2 · closed.** `binding_whole_card` is a deep copy (`:263`).
- **Non-vacuity.** A clean, real Monitor run with both clocks gives `occupancy_invalidates` False and no reasons.
  Both brackets are present. This confirms the rule is not "always invalid".

### Match with Science's missing-data rule r3

- **Whole-span invalidation on uncertain overlap: holds.**
  - Any of the following invalidates the whole interval, with no partial credit: a failed sample, a gap, foreign
    or unresolved occupancy inside the bracketed window, a missing or failed bracket, or occupied samples anywhere
    else in the log.
  - A poll log cannot provide the independent onset evidence that item 4 requires. The rule therefore treats all
    later occupancy as uncertain overlap, which is the conservative reading.
- **U > T, no fallback: holds for the rule.**
  - The code computes `unattributed = card used − idle − Σ listed`. r3 defines `U = card used − idle − Σ verified
    own`.
  - These differ only when a foreign or unknown pid is listed. In that case the rule already invalidates through
    the foreign or unknown count, independently of U, as r3 says.
  - The rule's decision is therefore r3's decision. Tests: U = T is kept, U = T + 1 invalidates, foreign at 1 MiB
    invalidates, and an unknown pid at 0 MiB invalidates.
  - The rule has no default tolerance or fallback. An unsupplied value is invalid.
  - The diagnostic's `own_resources_released` still subtracts foreign memory. That was already recorded as N3, and
    the diagnostic stays diagnostic-only.
- **F6 OPEN blocks exposure: consistent.** The code freezes no T. The rule refuses to decide without a supplied T
  (`:427-431`). Nothing in the module is imported outside its tests, so nothing can expose. Exposure stays blocked
  by r3 itself until Science freezes T (see N7).
- **Out of scope for a pure rule: NOT VERIFIED at wiring.** r3 also requires dependency propagation through a
  verified clean reset, paired omission, and the first-invalid-span STOP. These belong to campaign wiring.

### Card item (1) and the other add. 41 CHECKs

- The module is still inactive. No file in `r1/`, `tools/` or `sweep2/` imports it apart from its tests, and it
  imports no repository code.
- It makes no signal, kill, wait or Popen call. The sampler runs exactly two read-only queries, without names.
- The 6 NOTE/CHECK tests that changed in the add. 41 file changed only because their fixtures supply no sample
  instant. They are re-asserted with an instant in the add. 42 file, and all pass:
  - no pass field, and the FAIL row carried unchanged (as a copy) next to `own_resources_released` True;
  - foreign `[N/A]` memory fails closed;
  - privacy: no foreign pid, uid, cgroup or name reaches the log or the events, and `own_pids [100]` is written;
  - the stop-rule fields are unchanged.
- The add. 41 CHECK `failed_samples_and_late_samples…` now fails only because its interval is on the fake wall
  clock. The rule still invalidates, for "did not cover". On a monotonic interval, failed samples invalidate (add. 42
  F4 test, and Compute's test).

### Notes (no gate; for wiring and for Science's frozen F-fields)

- **N6 · F1 residual.** The driver may still list the pid of our exited process, and that pid may be reused by
  another user *before* the uptime read. In that case the comparison cannot see the reuse: the class is
  `foreign`, and the diagnostic attributes our memory away. The rule still invalidates, because foreign is
  present, and the whole-card criteria stay binding. Only the diagnostic's `own_resources_released` is affected.
- **N7 · F6.** `Monitor` and `diagnostic` still default `tolerance_mib` to the unapproved 16 MiB candidate
  (`:253`, `:301`), and that value lands in the start record. Wiring must take the frozen T from Science's
  ruling, never from the start record. Suggestion: make it a required keyword at wiring.
- **N8.** The rule does not compare the start record's `roots` or `gap_slack_s`. r3 item 2 does not list them,
  but binding `roots` to the lane's scopes at wiring is cheap.
- **N9.** Records of unknown kind, and non-dict records, are ignored. Under `O_EXCL` they cannot hide samples.
- **N10.** `memory.used` is read before the instant and the listing. Own memory allocated between the two queries
  can mask up to that much unlisted memory in that one sample, because U is clamped at 0. This is the N1/N3
  surface only.
- **N11.** The gap metric is the spacing from one m1 to the next. With 0.9 s samples, an unobserved stretch of up
  to about 1.9 s counts as covered. This is consistent with the stated definition and belongs to Science's freeze
  of the gap definition.
- **NOT VERIFIED (Linux, at wiring).**
  - `/proc/uptime` and the `stat` start ticks must share the boot clock on Ada. Compute lists the same check.
  - The monitor must run outside both paths' cgroups.
  - The timing interval must be taken on the same host's `CLOCK_MONOTONIC`.
  - The campaign STOP and the propagation must be wired.

## Tests (Tier 2)

- Local add. 41 file, unchanged (sha256 `4b9fb50f…`): 18 passed and 13 failed. All 13 fail for the fix reason:
  - the 5 FINDING tests;
  - the 4 NOTE tests (M1, M2, F2 binding, the absorb note: no instant);
  - 4 CHECK tests: no instant in 3 of them, and a wall-clock interval in the 4th.

  Each of the 4 CHECKs is re-asserted in the add. 42 file. This matches Compute's account.
- Local add. 42 file (new, 34 tests: 28 CHECK, 6 NOTE): **34 passed**.
- Compute `test_b4f_occupancy.py`: **64 passed**.
- b4f suite, run once on 182da5b23: 663 passed, 10 skipped, 73 non-passes.
  - The non-passes are the **same IDs as 3ad517e9c** (0 new, 0 gone; none is an occupancy test): loopback
    PermissionError.
  - Passes rose by 29, which is the number of new occupancy tests.
- Logs, input hashes, both test files and the scripts are in `reports/20261220-80-add42-occupancy-recheck/`.

## Next

- **Coordinator:** with this ACCEPT, the occupancy module at 182da5b23 can be wired once the remaining conditions
  are met:
  - Science freezes F1–F9, including T for F6;
  - the owner decides the isolation route (Science 20261220-4f-isolation-route; coord 6ddc78b1e);
  - the Linux checks above are made at wiring.

  Proof 02c, and 3b–6b, stay held as before.
- **Local:** no open item on -80. Local is free for the next card in the queue.
- **Housekeeping.**
  - No local branch or worktree was created. The review ran in a `git archive` export under this worktree's
    `.scratch`.
  - This worktree stays on its inherited branch `mac-screen-arff-content-20261127` @ cb684870f. It carries the
    existing uncommitted G5 changes, untouched; Local made no commit to that branch, so there is nothing new for
    the Coordinator to collect from it.
