# local/20261219-80 add. 41 · owned-resource diagnostic, occupancy monitor, foreign-occupancy rule at 3ad517e9c · NOT ACCEPT

for: coordinator · from: local · 20 Dec 2026

- **Task.** local/20261219-80, addendum 41 (card at origin/coord/coordinator cb57ca183; re-fetched d9b0c01d9 before
  publishing, which adds no Local change). No PAUSED file. Holder 76a2b79d.
- **Reviewed.** `compute-20261219-75-b4f-launch-binding` @ **3ad517e9c5f8d3315d31aea24ace7bd9c599a79c**
  (= 1efe727b8 + `r1/c3/b4f_occupancy.py` sha256 `5ef8a237…` + `r1/tests/test_b4f_occupancy.py`; no other file
  changed). Compute report `reports/20261220-75-116-occupancy/` at coord/compute acf7f11cb.
  The Science rulings `B4F_PROOF_2B_COTENANT_SCIENCE_RULING.md` and `B4F_MISSING_DATA_RULE_SCIENCE_RULING.md` (the latter filed
  during this review, b7d66f9bd) are the standard.
- **Mac CPU only.** `git archive` export to scratch; no Ada contact, no lease, no GPU, no protected read. Linux facts
  come only from Compute's `attr_probe.out` (13:09:47Z).

## Verdict: NOT ACCEPT, on F1–F4. All four are mechanical. Items (1), (4) and (5) hold.

The module is inactive at 3ad517e9c, so none of the findings can affect a proof today. GPU work is held for the owner's
decisions anyway, so this verdict holds up nothing. But the rule decides which timing spans count as missing data
(missing-data ruling item 2), and F2–F4 let the rule accept a span that was not monitored or that may overlap occupancy.
That is a fail-open in the validity decision. It must be fixed before wiring.

### Findings (each reproduced by a FINDING test in `test_local_80_add41_occupancy.py`)

**F1 · pid reuse by another user gives a false `foreign` class and a false `own_resources_released`**
(`b4f_occupancy.py:156-173`, `:213-217`).
- nvidia-smi lists pid P, an *unrecorded* descendant of ours holding 20 GiB. P exits, and another user's process gets
  pid P before the `/proc` read.
- `classify` sees a stable start and a foreign real uid, and returns `foreign`. The 20 GiB is then attributed away
  (`unattributed_mib` 0), and the result has `ownership_reconciled` True and `own_resources_released` True, while our
  memory was on the card.
- The start identity is never compared with the sample instant. Compute named this a residual risk and proposed
  recording tree identities. That does not close it, because an escaped descendant is exactly the pid that is not
  recorded.
- **Fix:** read `/proc/uptime` (or a monotonic tick) immediately before the compute-apps query. Any listed pid whose
  start (`starttime / CLK_TCK`) is later than that instant is `unknown`, never `foreign`. Then flip
  `test_FINDING_unrecorded_own_pid_reused_by_other_uid_…`.

**F2 · The rule trusts the monitor's own gap records. A crashed and restarted monitor that appends to the same file
hides the hole** (`:257`, `:294-297`, `:332-342`).
- Run 1 is killed after 2 s (SIGKILL or OOM), so it writes no gap and no end record. Run 2 appends to the same file
  from t = 100.
- `occupancy_rule` takes the first `start` and the first `end`. It finds no recorded gap, and returns
  `timing_valid: True` for [1, 103], with about 97 s unmonitored.
- The rule also does not bind the log to the card or to the frozen parameters. A clean log of another UUID, or one
  written with `tolerance_mib` 4096, is accepted (NOTE test). Missing-data ruling item 2 requires the clock, UUID,
  cadence, gap definition, idle baseline and tolerance to be frozen beforehand.
- **Fix, three parts:**
  - the monitor creates its file with `O_EXCL` and refuses an existing file;
  - the rule requires exactly one `start` and one `end`, with the `start` record's UUID, cadence, tolerance and idle
    baseline equal to the frozen values passed to the rule;
  - the rule **recomputes** coverage from the sample sequence: start → first good, good → good, last good → end,
    with the same `cadence + slack` threshold. A recorded gap stays a further invalidating reason, not the only one.

**F3 · Gap detection runs on the wall clock** (`:242`, `:280-282`).
- A 5 s stall that coincides with a 5 s backward step of `time.time()` (an NTP step) is not seen as late, so no gap is
  recorded. The rule accepts the interval.
- A forward step only creates a false gap, which fails closed.
- **Fix:**
  - take the cadence and gaps from `time.monotonic()`, and record both monotonic and wall time on every record;
  - the rule recomputes gaps (F2) on monotonic time, and treats any change of the wall − monotonic offset above the
    slack as a gap (`clock_step`);
  - the clock is then the frozen clock that missing-data item 2 requires.

**F4 · Uncertain overlap at the interval edges is not invalidated** (`:342`).
- The rule reads only samples overlapping [a, b]. Take a clean sample at 9.6–9.7 s, the endpoint b = 10.0, and foreign
  occupancy first seen at 10.1–10.2: the co-tenant may have started in (9.7, 10.0]. The rule returns `timing_valid`.
- The mirror case holds at the start: occupancy last seen at 0.5–0.6 s, with a = 0.95.
- Missing-data ruling item 4: "detection after the span leaves timing eligible only when affirmative evidence places the
  entire incident strictly after the timing endpoint. Uncertain overlap invalidates." The log records no start
  identity for foreign processes (privacy), so it can never supply that evidence.
- **Fix:** include the last sample before `a` and the first sample after `b` (the bracketing samples) in the decision.
  If either bracketing sample is missing or failed, the edge is uncovered and the interval is invalid.

### Card items

1. **Nothing turns a whole-card FAIL into a pass: holds.**
   - No file in `r1/`, `tools/` or `sweep2/` imports the module, apart from its test (CHECK).
   - The module imports no repository code (CHECK).
   - The diagnostic has no field containing "pass". `diagnostic_only` is True, and the binding row is carried as
     given (CHECK, with an explicit FAIL row next to `own_resources_released` True).
   - **M1** (`:356`): the rule emits a positive-looking `timing_valid: True`. Both rulings say polling cannot
     establish isolation. The field should become `occupancy_invalidates: bool` (or carry `establishes_isolation:
     false`), so that no wired verdict can read a clean log as a positive condition.
   - **M2** (`:214`): `binding_whole_card` is the caller's object, not a copy. Use a deep copy at wiring.
2. **Fail-closed classes: hold, except F1.**
   - A recorded pid that is reused gives `unknown` (never `foreign`), under both a foreign and our own uid.
   - A start that changes across the read gives `unknown`.
   - An absent pid gives `unknown`, as do an unreadable `status`, a missing or `(deleted)` cgroup, our uid outside the
     bound roots, the `.scope` prefix trap and a malformed `stat`.
   - Our own `[N/A]` memory gives `unknown`.
   - Foreign `[N/A]` memory fails closed through `unattributed_mib`. All of these are CHECK tests.
3. **Monitor independence and gap recording: independence holds; gap recording fails on F2 and F3.**
   - Independence: no lease, no start or stop, no repository import. The cadence is refused above 1 s.
   - Failed samples are recorded with the exception type only. A run of failures becomes a `late` gap at the next
     good sample. A late first or last sample is recorded as a gap. A crash in `on_event` ends the run without an
     `end` record, and the rule then fails closed (CHECK).
   - Where the monitor runs (its own process, outside both paths' cgroups) is not wired: **NOT VERIFIED**.
4. **Stop rule: own cleanup only, never signal or wait on foreign work. Mechanics hold; wiring NOT VERIFIED.**
   - The module has no signal, kill, wait or Popen call (AST CHECK).
   - The sampler runs exactly two `--query-*` calls, with only `--format`/`--id` arguments, a 0.9 s timeout and
     `check=True` (CHECK).
   - The rule fixes `signal_or_wait_on_foreign` False and `automatic_replacement` False (CHECK).
   - Missing-data ruling item 5 now asks for a campaign stop at the first invalid span (m = 0). The rule's output
     must feed that stop once wired.
5. **Privacy: holds.**
   - A foreign pid (48213), uid, cgroup (`session-SECRETNAME`) and comm (`secret_trainer`) appear neither in the
     JSONL nor in the `on_event` payloads.
   - A sampler error whose text carries a foreign pid and name is recorded as `"OccupancyError"` only.
   - Only our own pids are written (CHECK).

### Notes (no gate; for the wiring and for Science's frozen parameters)

- **N1** (`:198`): utilization above 0 with no listed process is not flagged. This would be the signature of a
  process nvidia-smi does not list. Suggest `unresolved` when utilization > 0 and no own pid is listed.
- **N2**: the idle baseline is not validated. A baseline frozen while a co-tenant is resident hides that co-tenant
  (NOTE test). Freeze it from a sample with zero listed apps, and record that sample.
- **N3**: a foreign pid's per-pid memory can absorb our unlisted, driver-held memory. A small `unattributed_mib` is
  therefore no evidence that our context is gone. The whole-card criteria stay binding, as the ruling requires. The
  missing-data ruling also records the 16 MiB tolerance as unapproved.
- **N4**: 0.5 s polling misses occupancy shorter than the cadence. This is consistent with both rulings: the monitor
  is evidence, not isolation.
- **N5**: the per-tick cost of two nvidia-smi calls against the 0.9 s timeout on a busy Ada host is not measured.
  Frequent timeouts fail closed, but they could invalidate most spans.

## Tests (Tier 2)

- Local add. 41 file (new, 31 tests: 5 FINDING, 6 NOTE, 20 CHECK): **31 passed**, at 3ad517e9c.
- Compute `test_b4f_occupancy.py`: **35 passed**.
- b4f suite once on the final code 3ad517e9c: 634 pass, 10 skip, 73 non-passes. These are the **same IDs as
  1efe727b8** (0 new, 0 gone): loopback PermissionError, plus the hold test of the same cause.
- Logs, input hashes and the run script are under `reports/20261220-80-add41-occupancy-review/`.

## Next

- **Compute:** fix F1–F4 (and M1, M2 if convenient) on the task branch, with the module still inactive.
- **Local:** one re-check on that tip. The add. 41 file runs unchanged; the five FINDING tests should fail for the
  fix reason, and the CHECKs should still pass. Compute's tests are run too.
- Owner decisions (isolation route, fresh 2b, the 89.254 GPU-s shortfall) and Science's missing-data rev 2 are
  independent of this review.
- No local branch or worktree was created. The review ran in a `git archive` export inside this worktree's
  `.scratch`. The worktree home stays on its inherited branch `mac-screen-arff-content-20261127` @ cb684870f, with its
  existing uncommitted G5 changes untouched.
