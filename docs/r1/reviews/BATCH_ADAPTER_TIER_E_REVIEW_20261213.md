# Batch host adapter: tier-E review, 13 Dec 2026

**Verdict: CHANGES REQUIRED before any production use. Safe to merge to main only as inert code.**

> **Update, §7 Re-check 13 Dec:** the Compute fixes at `95722c4fc` close B1–B6, and the Local validator at `e927870f8` is accepted with minors. Both are safe to merge as inert code. Production still waits on the integration items in §7.4.

| Item | Value |
|---|---|
| Branch under review | `compute-20261213-02-batch-host-adapter` @ `21a47d9e57a950e120a118b487a4549dbbe65db3` (code tip `46c974775`) |
| Author report | `origin/coord/compute` `a3b31367a`, `reports/20261213-02-batch-host-adapter.md` (rounds a to j; the last is ACCEPTED WITH CONDITIONS with no blocking findings) |
| Spec | `origin/main` `docs/r1/runbooks/BATCH_EXECUTION.md` §§1–5; card `tasks/compute/20261213-02-batch-host-adapter.md` (`origin/coord/coordinator`) |
| Synthetic reference | `codex/paper-bc-batch-simulation-dec12` `461c572e`, `tools/check_paired_batch_protocol.py` |
| Reviewer | Tier-E (coordinator side). Did not write the code. Worked in a detached worktree. Ran no remote host and read no credential, sealed, test or label data. |
| Probes | 21 scratch pytest probes, all passing, which means every finding below reproduces. Copy in `BATCH_ADAPTER_TIER_E_PROBES_20261213.py.txt` (run with `REVIEW_REPO=<checkout> PYTHONPATH=<checkout>`). |

## 0. Summary

The adapter has solid engineering. Intents are written and fsynced before submission. Idempotency
uses an `O_EXCL` stable-name claim. The fenced writer sits behind an `flock` guard. A freeze still
allows read-only reconciliation. The lexical allowlist is tight against interpreter, shell and
wrapper tricks. All of that held up under my probes.

Earlier rounds missed five issues that block production. Each one contradicts an explicit
requirement in BATCH_EXECUTION §§1, 3 or 4, and the synthetic reference already implements three
of them correctly:

- **B1.** The infrastructure-failure streak follows completion order, not manifest order. A late
  success from an earlier root erases the streak.
- **B2.** Retries do not require reconciled charges, and do not require the old attempt to be
  verified terminal.
- **B3.** "Absent" is treated as proof that a job is absent. An ssh failure, or a launch with no
  status yet, can be retried into a duplicate run.
- **B4.** The writer fence is not re-checked before the submit side effect, and a late earlier
  attempt is never detected.
- **B5.** The §1 exclusions can be bypassed. They are checked only lexically on literal paths. A
  symlinked root reaches `r1/c3/gate.py`, and the unit child inherits the checkout on `PYTHONPATH`.

**B6** (cancellation trusts a PID the unit can write) is blocking only once `cancel` is wired. The
monitor never calls it today.

## 1. Safety exclusions (§1)

**Holds.** My probes confirmed that the validator refuses every one of these:

- `python3 -c`, `-m`, `-mr1.c3.gate`, `-Wignore`, `-X importtime`, `-I -c`
- `bash -c` and `bash -lc`
- `env python3 …` and `/usr/bin/env python3 …`
- relative scripts and `..` traversal
- `r1/c3/release.py`, and `R1/C3/Gate.py` with mixed case

The wrapper repeats the executable and script digest check right before `Popen`. Option-like
arguments after the script are accepted as unit data. That is correct.

**B5 (blocking): the exclusion check is lexical on literal strings and does not survive resolution
or imports.**

1. *Symlinked root.* `manifest.py:336-342` scans the literal `run_root` and `code_root` strings, and
   `manifest.py:250-265` confines the script to the *resolved* root. If `code_root` is a symlink to
   `<repo>/r1/c3`, the manifest
   `["python3", "<code_root>/gate.py"]` validates and passes the wrapper re-check
   (`wrapper._verify_command` returns `None`). The same holds for `arms_freeze.py`,
   `d3_analysis.py` and `gate_input_builder.py`. These are the real gate, arm-freeze and analysis
   modules (probe `test_FINDING_symlinked_code_root_reaches_r1_c3_gate`; validation only, nothing
   executed). The stems `gate`, `freeze` and `analysis` are not on the list either, so only the
   literal `r1/c3` prefix protected these paths.
2. *Over-broad roots.* `host.code_root = "/"` is accepted (`test_FINDING_code_root_slash_is_accepted`),
   which turns the confinement into "any absolute path that is not lexically excluded".
3. *Imports.* `adapter.py:294-301` prepends the checkout to `PYTHONPATH`, and `wrapper.py:225` starts
   the unit child with the inherited environment. Even with `PYTHONPATH` unset in the monitor, a
   stage-local script sees the checkout on `sys.path`
   (`['/Users/wongdowling/.paperb-coordinator/rev-batch-20261213']`), so it can `import r1.c3.release`
   or `r1.c3.gate` without naming either in the manifest (`test_FINDING_unit_child_inherits_repo_on_pythonpath`).
   Script contents are hashed but never pinned by the Coordinator: `Root.script_sha256` is computed
   by the validator, not compared with a reviewed value.

*Fix.*

- Run `_check_text` on `Path(x).resolve()` as well as on the literal, for both roots, the
  executable and the script.
- Refuse a root that is a symlink, `/`, `$HOME`, the repository checkout or any ancestor of it.
- Add `gate`, `freeze` and `analysis` path components to the stems, or better, keep an allowlist of
  stage directories.
- Start the unit child with an explicit environment that drops `PYTHONPATH`. The wrapper can find
  its own package without passing it on.
- Require a Coordinator-supplied `script_sha256` (and `executable_sha256`) in each root and compare
  the computed digest with it. The approval then binds reviewed content, not whatever happened to
  be on disk at validation time.
- Add a negative test for each bypass above.
- State plainly that real enforcement against sealed paths is an OS boundary: another uid,
  unreadable mounts. The scheduler's lexical check is defence in depth.

## 2. Idempotency and recovery (§3)

**Holds.**

- `begin_attempt` appends `reserve` (with `fsync`) and writes `intent-N.json` before `submit`.
- The `O_EXCL` claim stops two same-name launches.
- `LostAck` and generic submit exceptions become `unknown`, never `failed`.
- A second writer gets `WriterBusy`.
- Three processes appending concurrently through takeover produced a gap-free sequence
  (`test_concurrent_append_processes_serialised`).
- Re-ticking after verification changes nothing, with `starts == 1`.
- A stage or body digest mismatch freezes.

**B3 (blocking): an adapter's "absent" is counted as proof of absence, so a command whose
execution is uncertain becomes retryable.**

`monitor.py:200-221` turns two `absent` reads into a terminal `infrastructure_lost_ack` and then
`_maybe_retry`. The adapters return `absent` when they do not actually know:

- `TmuxAdapter.status` at `adapter.py:494-496` maps *any* non-zero `ssh … cat`, including ssh
  rc 255 or no route, to `absent`. In the probe, the remote side really started attempt 1, the ack
  was lost, ssh failed twice, and attempt 2 was submitted, so two sessions were started
  (`test_FINDING_tmux_ssh_failure_reads_as_absent_and_is_retried`).
- `SubprocessAdapter.status` at `adapter.py:320-324` ignores the `claim` and `launched.json` that its
  own `submit` writes. With a live launched PID and no `status.json` yet, the unit was re-dispatched
  as attempt 2 (`test_FINDING_subprocess_absence_ignores_launch_evidence`).
- The ssh runner at `monitor.py:565-572` has no timeout, so a hung submit can outlive a takeover
  (see B4).

§4 says that "uncertainty about whether a command ran" is ineligible. §3.1 says that "a lost
acknowledgement is an unknown submission until proven otherwise".

*Fix.*

- Give adapters three outcomes: `absent` (positive proof), `unreachable` and `unknown`.
- For tmux, treat ssh rc 255 or a timeout as `unreachable`, which freezes. Return `absent` only when
  `tmux has-session -t =name` returns 1 *and* the run directory has no claim, launch or status file.
- For the subprocess adapter, a `claim` or `launched.json` without `status.json` is `unknown` until
  the launched PID is proven gone, by PID plus start time, and no child exists.
- Add `timeout=` to every ssh call.

**B4 (blocking): the fence does not cover the submit side effect, and a late earlier attempt is
invisible.**

- `monitor.py:353-380`: `begin_attempt`, which is fenced, then `adapter.submit`, which is *not*
  fenced. If writer A stalls longer than `stale_after_s` inside or just before `submit`, writer B
  takes over, proves absence twice and submits attempt 2. Then A's submit lands. Both run
  (`test_FINDING_fence_not_rechecked_between_reserve_and_submit`: `starts == 2`, and A only learns
  it is fenced at its next append). The heartbeat is written once per tick (`monitor.py:134`), so a
  slow tick is enough.
- `scan_orphans` at `monitor.py:464-471` treats every attempt name up to the current attempt as
  "known". `_reconcile_unit` polls only the latest name. A materialised attempt 1, running alongside
  attempt 2, is never polled and never flagged (`test_FINDING_late_first_attempt_after_retry_is_invisible`).

*Fix.*

- Call `ledger.heartbeat()`, which asserts the fence, right before `submit`.
- Pass the writer epoch to the adapter, and have the claim or wrapper refuse when the ledger's
  epoch has moved.
- On every tick, poll all earlier attempt names of a retried unit. If any of them is not
  positively absent, freeze with "duplicate attempt".

**Minor M1: conflicting receipts do not halt.** At `ledger.py:367-375` and `ledger.py:503-506`, a
second receipt with `ok=False` for a verified unit turns it into `stopped` with no freeze. It also
overwrites `receipt.json` and leaves `verified` counted. The monitor itself does not re-collect
today, so this is latent. The reference (`check_paired_batch_protocol.py:56-58`) halts on any
receipt that differs for the same key. Fix: make `record_receipt` refuse a second receipt that
differs and freeze, and make an identical replay a no-op.

**Minor M2.** `clear_freeze` (`ledger.py:538-545`) unlinks `FREEZE.json` *before* the fenced
append, so a fenced-out process can delete the file. The writer's state still holds the freeze.
Takeover staleness compares a wall-clock heartbeat across hosts (`ledger.py:152`), which is subject
to clock skew. Creating `ledger.jsonl` does not fsync its directory.

## 3. Retry policy (§4)

**Holds.**

- Nothing is retried unless the manifest allowlists the reason.
- `max_per_unit` and `streak_limit` above their §4 values are refused.
- A second failure on the same unit stops.
- A non-zero exit with no infrastructure reason is never retried.
- The retry uses a new attempt directory with the same command.

**B1 (blocking): the streak follows completion order, not manifest order.**

`_update_infra_streak` (`monitor.py:223-240`) runs at the moment a unit's terminal state is
observed (`monitor.py:197` and `209`), and any `done` from a root outside the streak resets it
(`monitor.py:234-235`). Take roster A, B, C with two lanes. A succeeds but finishes last, and B and
C have first-attempt infrastructure failures:

1. B's failure puts B in the streak, and B's retry succeeds.
2. A's late success empties the streak.
3. C's failure is then retried.

§4 requires a stop before C's retry, because B and C are consecutive distinct roots in manifest
order (`test_FINDING_streak_reset_by_late_success_of_earlier_root`). The "resolve any out-of-order
gap" rule is not implemented either: B's retry is authorised while the earlier root A is still
unresolved. The reference does both (`check_paired_batch_protocol.py:77-78` for roster adjacency
over first attempts, and `:96-100` for blocking a retry while an earlier root has no first-attempt
outcome).

*Fix.*

- Persist `first_attempt_outcome[root_id]` (`ok`, `infra`, `scientific`, `empty`) in the ledger.
- Compute the streak over roster-adjacent pairs.
- Refuse a retry until every earlier roster root has a first-attempt outcome.
- Add the A/B/C regression above.

**B2 (blocking): retries do not require reconciled charges or a verified terminal old attempt.**

- On a failed unit, `_collect` (`monitor.py:257-268`) records the charge as unverified and goes
  straight to `_maybe_retry`, even with `require_independent_charge: true`. The probe retried with
  `charge_ok = None` and no freeze (`test_FINDING_failed_unit_retried_without_independent_charge`).
- The lost-ack path (`monitor.py:207-221`) retries with no charge at all.
- `_maybe_retry` (`monitor.py:306-321`) never checks `charge_ok` or terminal evidence.

§4 requires that "the old job has a verified terminal state, work and charges reconcile".

*Fix.* In `_maybe_retry`, require `unit["charge_ok"] is True`, or an explicit stage waiver recorded
in the manifest. Also require terminal evidence that comes from the adapter, not from inferred
absence (see B3). Otherwise freeze.

**Minor M3.**

- A scientific failure, meaning a non-zero exit with no infrastructure reason, freezes the whole
  stage (`test_scientific_failure_freezes_stage_not_retained`).
- A failed attempt gets no receipt, but §3.4 asks for "one reconciliation receipt per attempt".
- §3 asks for the declared terminal taxonomy (`scientific_failure`, Q2 `empty`), which is missing.

Freezing is conservative and therefore safe. But it means a T1 or Q2 stage with expected
scientific failures cannot run unattended, so this needs Local's status taxonomy (see §6).

## 4. Isolation and resources (§2)

**B6 (blocking before `cancel` is wired; latent today): token-scoped cancellation trusts a PID the
unit can write.**

`SubprocessAdapter.cancel` (`adapter.py:385-404`) reads `pid` and `token` from `status.json` in the
unit's own run directory, which the unit can write, and then calls `killpg(pid)`. A unit that
rewrites its status, or a reused PID, sends SIGTERM to any process group owned by the same user. The
probe killed an unrelated `sleep` session (`test_FINDING_cancel_trusts_pid_in_unit_writable_status`).
That violates §2.2: "cancelling a test request cannot stop its sibling. Never stop another owner's
process."

*Fix.* Take the PID and PGID from the adapter-written `launched.json`, kept outside anything the
unit can write. Before signalling, verify the process start time and the token in its environment
or command line.

**Major before any GPU stage: GPU visibility.**

- `_admit` (`monitor.py:446-456`) probes each candidate on its own. Two roots on the same UUID were
  both admitted in one tick (`test_FINDING_same_gpu_two_lanes_admitted_in_one_tick`). Nothing
  reserves the card for in-flight units.
- Nothing sets `CUDA_VISIBLE_DEVICES`, so a unit is not confined to its card.
- `gpu.default_probe` runs `nvidia-smi` on the *monitor* host, not the `tmux-ssh` target.
- Post-spawn occupancy is **not** verified by the monitor. Only the separate `r1.batch.gpu` probe
  does that, and it ran once on TASL-2. This is documented, and I confirm it.

**Holds: disk admission.** The check is `free >= Σ(in-flight reserved + peak) + candidate reserved
+ candidate peak + 5 GiB`. That is at least as strict as §2.4 and exact at the boundary. A failed
disk probe blocks without submitting.

**Minor M4: disk and caps.**

- Only the `run_root` volume is checked. §2.4 says "each affected volume".
- Caps exist only for units, GPU-hours, CPU-hours and CNY. There is no per-arm, worker, manager,
  token, device or USD cap.
- "Stale accounting" has no freshness test.
- A running unit has no liveness timeout. A SIGKILLed remote wrapper stays `running` forever.

## 5. Tests

| Run | Result |
|---|---|
| Batch tests at the tip `21a47d9e5` (`python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_*.py`) | **100 passed, 0 skipped**, 5.5 s |
| Same, on a local merge of the tip into `origin/main` `9e44891ca` (merge `6431d39a3`) | **100 passed, 0 skipped**, 6.1 s |
| Tier-E probes (scratch, appendix file) | **21 passed**: 15 reproduce findings, 6 confirm properties that hold |
| Full `r1/tests`, base `origin/main` `9e44891ca` vs merge `6431d39a3` (fresh `TMPDIR` each, `AR_HARNESS_ROOT` harness-0af0a49c, same two `--ignore`s as the author) | Base: `147 failed, 5572 passed, 183 skipped, 25 errors` (2405.7 s). Merge: `146 failed, 5673 passed, 183 skipped, 25 errors` (2439.6 s). The merge has **0 new failure or error IDs** and 101 more passes, which are the 100 batch tests plus one flake. The one missing ID, `test_t1_tasl_g1b_ar.py::test_ar_seal_assemble_summarise_are_its_own`, failed only on base under load, and it passed twice when rerun alone on base. Another worker's full suite was running at the same time. |

Static checks:

- The branch adds only new files under `r1/batch/`, `r1/tests/test_batch_*` and
  `docs/r1/reports/batch_adapter_20261213/`. It modifies no existing file.
- `git merge-tree` against `origin/main` is clean.
- No module outside `r1/batch` and the batch tests imports `r1.batch`.

## 6. Merge and production

**Merging to main as inert code is safe.** No production entry point imports or runs it, and its
tests are self-contained. The merge commit or README should say "not enabled; tier-E CHANGES
REQUIRED: B1–B6".

**Before any production enablement:**

1. Close B1–B6, each with a regression test. The probe file gives one per finding. Then get a
   fresh review.
2. **Integration with Local** (card `local/20261213-02`, not delivered). Local must:
   - accept or amend `SCHEMA.md`;
   - supply the manifest validator, including reviewed script and executable digests (B5), batch
     boundaries and the terminal-status taxonomy (M3);
   - supply persistent reservations, the independent per-unit verifier and the synthetic failure
     replay.
   The monitor must call that validator instead of its own thinner checks.
3. **Batch semantics are absent.**
   - `batch.size` is parsed (`manifest.py:407`) but never used. Refill walks the whole roster.
   - There is no batch close, no hash-linked batch receipt and no §5 per-batch report.
   - `stop.max_consecutive_failures` and `absence_grace_s` are unused.
   - The reference implements batch closure (`check_paired_batch_protocol.py:80-88`).
4. **Real host wiring.**
   - The tmux-ssh path has never run against a remote host.
   - It needs ssh timeouts, `has-session`-based absence (B3), a remote GPU probe and
     `CUDA_VISIBLE_DEVICES` pinning.
   - It needs an independent charge source. Without one, `require_independent_charge: true`
     freezes after every unit.
   - There is no HTCondor or Ada backend.
5. **First engineering block** (D.3c smoke, two FashionMNIST starts × four arms). Run it under its
   own signed note and smoke driver, with no automatic transition to evidence (§1 table). It must
   also show the §2.2 isolation items that are still non-claims: the A/A pre-action restore, two
   live GPU lanes with occupancy checked after spawn, and distinct ports, caches and service
   contexts. The Coordinator then records accepted pins and the stage manifest (§5 Coordinator row).

## 7. Re-check 13 Dec

### What was re-checked

| Half | Ref | Report |
|---|---|---|
| Compute fixes | `compute-20261213-04-batch-adapter-fixes` @ `95722c4fc9ddcdf4b76463e9503f3bba04db3375` | `origin/coord/compute` `b2922eab1`, `dac232cd6` |
| Local validator | `local-20261213-02-batch-manifest-validator` code tip `e927870f856e3e6cc455b6b511109d3ccc32a671` (branch tip `71e72a22c`, which adds evidence only) | `origin/coord/local` `4bd437d81` |

I used detached worktrees. I ran no remote host and read no sealed, test or label data.

### 7.1 Verdicts

- **Compute fixes: ACCEPTED WITH MINORS.** B1–B6 and M1/M3 are closed.
- **Local `r1/c3/batch.py`: ACCEPTED WITH MINORS**, as a validator and reference ledger.
- **Production: still not ready.** The two halves are separate implementations, and the
  integration in §7.4 is a precondition for any engineering block.

### 7.2 Compute: the original probes and whether the regression tests are real

The tip now requires a Coordinator-supplied `script_sha256` (and `executable_sha256` for a
path-valued executable). Run unchanged, the original 21 probes give **18 failed, 3 passed**. Every
one of the 18 fails because the unsafe behaviour is gone or the new pin is missing. The 3 that pass
are the property probes that should still hold.

I rewrote the 21 probes with valid pins so that each asserts the *safe* outcome, and added two more:
an intermediate-symlink root, and a pin that is wrong or missing. The file is
`BATCH_ADAPTER_TIER_E_RECHECK_PROBES_20261213.py.txt`. Result: **23 passed** at `95722c4fc`.

| Original finding | Behaviour at `95722c4fc` |
|---|---|
| B5 symlinked `code_root` into `r1/c3` | Refused for `gate`, `arms_freeze`, `d3_analysis`, `gate_input_builder`, `labels` and `a4_run`. An intermediate symlink is refused too. |
| B5 `code_root="/"` | Refused. |
| B5 unpinned or wrong pin | Refused. |
| B5 unit child sees the checkout on `sys.path` | It no longer does, with or without `PYTHONPATH` in the monitor's environment (`[]`). |
| §1 lexical probes (`-c`, `-m`, `-W`, `-X`, `bash -c`/`-lc`, `env`, relative paths, `..`, `release.py`) | Still refused. Arguments after the script are still accepted as data. |
| M1 conflicting receipt | Freezes the stage. |
| Replaying a tick after verification | No change; one start. |
| B4 late attempt 1 after a retry | Detected. The freeze reads "duplicate attempt … a01 is running while attempt 2 is current". |
| B4 stale writer takes over during submit | `Fenced` is raised. At most one start. |
| Two writers | `WriterBusy`. Three processes appending concurrently give a gap-free sequence. |
| B1 A/B/C streak | B's retry is held while A is still running. After A's late success, C's first-attempt infrastructure failure freezes with "two consecutive distinct roots". C is not retried. |
| B2 retry without a reconciled charge | No retry; freeze. |
| Lost ack with the charge required | No retry; freeze. |
| M3 scientific failure | Kept as `scientific`. No retry and no freeze. |
| B3 tmux ssh rc 255 | Reported as `unreachable`, which freezes. Never more than one `new-session`. |
| B3 subprocess launch evidence without a status file | Reported as `unknown`, which freezes. No second attempt. |
| B6 forged `status.json` PID | Cancellation is refused. |
| B6 forged `.adapter` launch record (same uid) | Also refused, because the token does not appear in the target's command line. The foreign process survived. |
| GPU, two roots on one UUID | One start per tick. |
| Disk margin and failed disk probe | Unchanged and still correct. |

**Mutation check.** I removed each fix in turn on a scratch copy and ran the 121 non-demo batch
tests. These fixes each have a test that fails when the fix is removed:

- B1 roster adjacency and B1 gap hold;
- B2 charge guard;
- B3 tmux `unreachable` and B3 subprocess launch evidence;
- B5 `PYTHONPATH` drop and B5 script-pin comparison;
- B6 launch record (two tests fail);
- M1 conflict.

Three single-layer mutations survive only because a second layer still catches the same case:

- B4 earlier-attempt poll, backed up by `scan_duplicates`;
- B4 monitor fence, backed up by the adapter's `fence_check`;
- B5 symlinked or resolved root, backed up by the script's resolved-path scan.

Removing both layers of each B4 pair fails the matching B4 test, so those tests are real. **Two
manifest checks have no test of their own:**

- the checkout or ancestor root refusal (`manifest.py:188`);
- the symlink and resolved-root checks for a root whose script is outside `r1/c3`.

**Remaining Compute minors (none blocks merging as inert code):**

- **m1, roots inside a checkout.** `manifest.py:188` refuses only the monitor's *own* checkout and
  its ancestors. Another checkout of the research repo (`~/Documents/agent_paper_B`) is accepted
  as `code_root`. So is a subdirectory of the own checkout such as `<checkout>/r1`. A pinned script
  there can still add the repo to `sys.path` and import `r1.c3`, so the only thing in the way is the
  Coordinator's review of the pinned content. Fix: refuse any root that contains `.git` or
  `r1/c3`, or that lies inside any git work tree, and add a test.
- **m2, inherited GPU selection.** When a unit has no `gpu_uuid`, `wrapper.py:249-250` leaves an
  inherited `CUDA_VISIBLE_DEVICES` in place. The author already discloses this.
- **m3, GPU probes.**
  - The post-spawn GPU check runs only when a `gpu_probe` is injected. The CLI `main` injects none,
    so a CLI run checks the card before spawn but never after.
  - `gpu.default_probe` (`gpu.py:229`) still queries the monitor host, not the tmux target.
- **m4, still open as the author reports.** Per-arm, worker, token, device and USD caps; accounting
  freshness; a liveness timeout for running units. The matched full suite at `95722c4fc` was not
  finished in the author's report. See §7.5 for my combined run.

### 7.3 Local `r1/c3/batch.py`

The 140 Local tests pass. I wrote 10 adversarial probes (`BATCH_ADAPTER_TIER_E_LOCAL_PROBES_20261213.py.txt`),
and all 10 pass.

**These hold:**

- **Short final batch.** 18 roots at size 8 give 8/8/2, and 12 at size 4 give 4/4/4. Batches split
  at every task boundary.
- **Streak in roster order.** Roots B and C both have first-attempt infrastructure failures while A
  is still open. The ledger halts, and A's late success cannot clear the halt.
- **Replay.** Replaying an identical receipt returns `False` and appends nothing.
- **Conflicting receipt.** Raises `BatchConflict` and halts the ledger.
- **Empty receipts.** An empty receipt is valid only for an empty-enabled `c_q2_digits_e2` Paper C
  root that has exactly one reference child.
- **Unknown billing.** Halts the ledger and blocks a retry.
- **Batch close.** Close records form a hash chain. A close is refused while any job, lease,
  billing item, artifact or intent is unresolved. Batch *n*+1 cannot reserve until batch *n* is
  closed.

**Minors and integration hazards:**

- **L1, a premature retry halts the ledger.** Asking to retry while an earlier roster root has no
  first-attempt receipt raises at `r1/c3/batch.py:1122`, and `reserve` then halts the whole ledger
  (`:708`). The reference implementation and Compute both *hold* in this case. A two-lane monitor
  that asks too early would halt a normal stage. Fix: return "not yet" instead (the hold the
  reference uses), or have Compute ask only after its own gap check.
- **L2, a halt affects every stage in the file.** Halt records are written with
  `stage_digest "*"` (`:609`), so a halt in one stage blocks every other stage that shares the
  ledger file. Use one ledger per stage, or scope halts to a stage.
- **L3, owner must be stable.** If a reservation is replayed with a different `owner`, for example
  after a restart from another checkout, the conflict check at `:673` halts the ledger. Compute must
  pass one owner identity per stage, not one per process.
- **L4, the empty Q2 reference run cannot be charged.** An `empty` receipt must have zero resources
  and zero actual charge (`:1001`). If the reference child actually runs inside the root, there is
  nowhere to record its cost. Design and Local must decide where the reference run is accounted
  (§5 Design row).
- **L5, the exclusions cover labels only.** The Local manifest has no command and no paths, so the
  symlink and import bypasses do not apply to it, and it cannot restrict what actually runs. A
  homoglyph stage ID (`gаte-read`, with a Cyrillic а) is accepted. The real launch boundary is
  Compute's pinned command plus the Coordinator's review of the pinned scripts, with an OS boundary
  before any evidence stage.
- **L6, location.** The module sits inside `r1/c3`, the package that holds `release.py`, `gate.py`
  and the freeze code. The scheduler should never need to import `r1.c3`, and Compute's validator
  refuses `r1/c3` paths. Move the module to `r1/batch/policy.py`, or similar, during integration.

### 7.4 What must be integrated before any engineering block

1. **Unit granularity, which is the most serious gap.** The handshake projects "one execution
   command per child" into separate Compute roots. But Compute's concurrency, retry, streak and
   `first_attempt_outcomes` all count *Compute roots*. With that projection, a retry would rerun
   one arm of a paired root, and children of a single root would count as "distinct roots" in a
   streak. That contradicts §1 ("Batch size counts roots, never arms"; indivisible unit). Fix: one
   Compute unit per Local root, with a pinned root driver that runs the ordered children. If that
   is not possible, Compute must group children by Local `root_id` for every count and decision.
2. **One canonical ledger.** Use Compute's event log: it carries the submit-side fence, epoch,
   attempts and orphan/duplicate state. Local's `BatchLedger` then serves only as a reference and
   for tests, and nobody writes both. Local's policy functions (`validate_receipt`,
   `_retry_allowed`, `_halt_after_receipt`, `batches()`, close and hash chain) run over a snapshot
   built from Compute's ledger, and must be tested against it.
3. **Manifest projection.** A deterministic, tested tool derives the Compute manifest from the
   accepted Local manifest:
   - root order and seeds are kept;
   - Local `stage_digest` is bound into Compute's manifest;
   - script and executable pins and host roots are supplied by the Coordinator;
   - CNY only, unless a reviewed currency adapter exists.
   Neither manifest is written by hand.
4. **Receipt production and who validates what.**
   - *Compute* checks the process level: exit status, token, unit key, artifact hashes, pins,
     independent charge, duplicates and orphans.
   - *The unit driver* must emit the scientific fields Local requires: children, order, seed sets,
     A/A pairs, start and restore hashes, per-child checksums, `worker_runs`, `manager_calls`,
     `device_seconds`, `cpu_seconds`, `tokens`, and missingness. None of these is produced today.
   - *Local's `validate_receipt`* must pass against the canonical snapshot before a unit counts as
     verified. A `BatchStop` must freeze the stage.
5. **One retry and streak decision point.** Compute holds a retry on a gap, then asks Local's
   `_retry_allowed`, and both must agree. Fix L1 so that asking early holds instead of halting.
6. **Batch boundaries.** Compute's refill must stop at Local `batches()` boundaries and wait for a
   hash-linked close. The close's `jobs`, `leases`, `billing` and `artifacts` lists come from
   Compute's reconciliation: orphans, unknown jobs and unverified charges.
7. **Status taxonomy.**

   | Compute | Local |
   |---|---|
   | `scientific` | `scientific_failure` |
   | infrastructure failure | `infrastructure_stop`, with `failure_cause` set to the reason |
   | freeze | `policy_stop` |

   Compute also needs a way for a unit to declare an empty Q2 root, which it does not have today.
   L4 must be resolved at the same time.
8. **Identity and scope.** One stable owner per stage (L3), one ledger per stage (L2), and the move
   out of `r1/c3` (L6).
9. **Accounting.** An independent charge source per backend (scheduler or GPU accounting). The
   alternative is an explicit, signed `require_independent_charge: false` for the engineering block
   only. Without either, every unit freezes. Any remaining m4 caps go here too.
10. **First engineering block (D.3c smoke).** Run it under its own signed note, after items 1–9,
    on the tmux path with real ssh. It must show two live GPU lanes with post-spawn occupancy, the
    A/A restore, and a kill and restart from a second checkout. A fresh tier-E review of the
    *integrated* code follows.

### 7.5 Tests and merge recommendation

| Run | Result |
|---|---|
| Compute batch tests at `95722c4fc` | **122 passed** |
| Local batch tests at `e927870f8` | **140 passed** |
| Both merged into `origin/main` (local merge `e0e8f3a59`, whose main parent is `bc28e7230`): `r1/tests/test_batch_*.py` | **262 passed**, no collection clash |
| Full `r1/tests` at the combined merge `e0e8f3a59` (same harness, the same two `--ignore`s, fresh `TMPDIR`) | `147 failed, 5862 passed, 183 skipped, 25 errors` in 1759.6 s. Compared with my §5 base IDs at `9e44891ca`, there is one new ID: `test_d3_gate_output.py::test_release_record_accepts_real_t0_v1_t1_v2_rows`. Main moved to `bc28e7230` (the gate-wrapper merge) while I worked, and that merge added this test. It also fails on `bc28e7230` alone, with `GateStop: NumPy 1.24.3 is not the pinned NumPy 2.4.4`; `test_d3_gate_output.py` shows the same 9 failures on main and on the merge. **None of the failures is attributable to the batch code.** The one missing ID is the §5 flake. |

Static checks:

- Both branches add only new files. Neither modifies an existing file.
- `git merge-tree` against `origin/main` is clean for each branch and for the two together.
- Nothing outside the batch tests imports `r1.batch` or `r1.c3.batch`.

**Merge recommendation.** Merge both to main now as **inert** code. Mark them as not enabled,
pending the integration card (§7.4), in the merge message or README.

- Compute: merge `95722c4fc`.
- Local: merge `e927870f8`, or `71e72a22c`, which adds evidence only. The move out of `r1/c3` (L6)
  can be done in the integration card.

Neither branch authorizes or enables a stage.

## 8. Integration review 13 Dec

### What was reviewed

| Item | Value |
|---|---|
| Integrated tip | `local-20261213-12-batch-integration` @ `c3afae7f45c77f5c5f50a72875a16fc4972c6c83`. It contains Compute `9e913126c`. |
| Reports | Compute: `origin/coord/compute` `deaca4c9a`, `ed0bea10b`, `2c7d61192`. Local: `origin/coord/local` `c4bed6b92`. |
| Worktrees | Two detached worktrees of the tip, `…-int` (checkout A) and `…-int2` (checkout B). |

I ran no remote host and read no sealed, test or label data.

### 8.1 Verdict

**CHANGES REQUIRED before the integrated code carries any engineering block.**

All ten integration items are present, and the orchestration behaves correctly end to end across
two checkouts. However, three accounting and admission defects (I1–I3) stop a real stage from
running. I1 and I2 stall it silently. I3 leaves GPU hours unaccounted. The authors' synthetic
end-to-end run cannot reveal them, because every charge in it is zero.

**Merging to main as inert code is safe.** The branch adds or moves only batch files. It merges
cleanly into `origin/main` `80431e48f` (local merge `e5161f049`). All 316 batch tests pass on the
merge, and nothing outside the batch code imports `r1.batch`.

### 8.2 The ten integration items

| # | Item | Status at `c3afae7f4` |
|---|---|---|
| 1 | One unit = one Local root | **Done.** `interop.project_local_manifest` launches one pinned driver per Local root, and the Local root is carried verbatim. |
| 2 | Compute's event log is the only ledger; Local's policy runs on it | **Done.** `snapshot_for_local` is read-only. `retry_decision` returns ALLOW, HOLD or DENY. `validate_receipt` runs before a unit counts as `verified`, including for failed attempts. |
| 3 | Manifest generator | **Present, but see I2.** It re-checks the Local digest and binds stage identity, pins, authorization note, hash and row, roster, arms, batch policy and retry policy (`monitor._local_binding_problem`). It is CNY only. |
| 4 | Receipt fields, and Local validation before a unit counts | **Done.** The driver writes the `local_receipt.json` sidecar. A driver status that contradicts what the adapter observed freezes the stage. One remaining weakness is N14 (§8.4). |
| 5 | One retry decision point, L1 hold | **Done.** `policy.retry_decision`. Local now holds instead of halting. |
| 6 | Batch boundaries and batch receipt | **Done.** Refill never crosses an unclosed batch. Batch receipts are hash-linked, and the short final batch closes as-is. |
| 7 | Status mapping, including the empty Q2 root | **Done.** The empty receipt carries a `reference_run` with its own resources and charge (L4 closed). |
| 8 | Stable owner, one ledger per stage, module moved | **Done.** `stage_owner`; halts are now scoped to one stage (L2 closed). `r1/c3/batch.py` became `r1/batch/policy.py`, and nothing in `r1/batch` imports `r1.c3`. |
| 9 | Independent charge source | **Partial.** Host `ps`/`nvidia-smi` counters are used only as a lower bound on the unit's own report. GPU hours are not functional (I3). |
| 10 | Compute minors | **Closed.** m1: roots inside any Git work tree, or containing `r1/c3`, are refused; I probed another checkout, `<checkout>/r1`, `<own>/r1/scripts`, and a copy holding `r1/c3`. m2: an inherited `CUDA_VISIBLE_DEVICES` is cleared. m3: the GPU probe runs on the target host. m4: caps, liveness and freshness are present. |

### 8.3 Probes and the end-to-end run

**Earlier probes.**

- The 23 Compute probes give 22 passes. The exception, `p14`, now *retries* a lost
  acknowledgement under required accounting. That change is deliberate (B8): positive absence
  records a zero reconciled charge. I accept it, because positive absence is now proven by the
  adapter and no longer inferred.
- The 10 Local probes, retargeted to `r1.batch.policy`, give 7 passes. The 3 that fail are my old
  findings L1 (gap halt), L2 (global halt) and L5 (homoglyph), which are now fixed.
- The §1 exclusions still hold: lexical refusal, symlinked and over-broad roots, pins, and no
  checkout on the unit's `sys.path`.

**My own end-to-end run** (`BATCH_ADAPTER_TIER_E_INTEGRATION_E2E_20261213.py.txt`). Unlike the
authors' run, it uses real subprocess units through `SubprocessAdapter`, real wrapper processes,
and a pinned driver that writes the Local sidecar. Each scenario has two phases:

1. A monitor started from **checkout A** submits two lanes, then kills itself with `SIGKILL`.
2. A monitor started from **checkout B** takes over the stale fence and runs the stage to the end.

The charge probe echoes the wrapper's own charge, so this run tests orchestration, not
independent accounting. The per-root host metadata is set consistently (`cpu_hours`,
`device_hours`).

| Scenario | Result |
|---|---|
| T0-like, 5 roots, size 2, two lanes. root-1 attempt 1 loses its wrapper to `SIGKILL` (infrastructure failure). root-2's first submit loses its acknowledgement. | Takeover worked. Six run directories for six real starts (5 roots + 1 retry), with no duplicates. The lost acknowledgement was reconciled in place. root-1 retry ALLOW, attempt 2 verified. Batches [0,1], [2,3], [4]. Three closes form a hash chain. No freeze. |
| Streak: root-1 and root-2 both fail on attempt 1, in different batches | root-1 was held until root-0 resolved, then retried and verified. Batch 1 closed. root-2's failure froze the stage with "two consecutive distinct roots". root-2 was not retried. |
| Empty Q2 (Paper C, 3 roots) | All three verified as `empty` with zero branch resources. root-0 carries `reference_run.actual_charge = 1.0`. Two closes: [0,1], then the short [2]. |

**The same run with the generator's default caps.** I first ran it with no per-root
`cpu_hours` or `device_hours`, and then with `cpu_hours` alone. **All three scenarios stalled
silently** (I1, I2).

- With no `cpu_hours`, the CPU-hour cap was 0. After the first verified unit used about 8e-6 CPU-h,
  the next admission was refused on every one of 60 ticks. The run produced 59 identical
  `blocked_cap` events, no freeze and no alert. The batch never closed.
- With `cpu_hours` alone, the very first admission was refused on the device-hour cap.

`BATCH_ADAPTER_TIER_E_INTEGRATION_PROBES_20261213.py.txt` reproduces both stalls with the
synthetic adapter (3 tests pass).

### 8.4 Blocking before any engineering block

- **I1: a hard-cap or storage refusal stalls silently instead of freezing.**
  - At `monitor.py:859`, `_refill` records `blocked_cap` or `blocked_disk` and returns. It does
    this on every tick, indefinitely. The batch can never close and nobody is alerted.
  - §4 lists "storage shortfall, forecast hard-cap breach" as freeze conditions that must alert the
    Coordinator.
  - Fix: freeze, with the IDs, the reason and the reservations, when a cap or disk refusal cannot
    clear on its own. A cap that is already reached, or an in-flight forecast over a hard cap,
    can never clear. Keep only transient refusals, such as a busy GPU lane, as blocks, and put a
    bounded retry count on those.
- **I2: the generator derives caps inconsistently.**
  - The `cpu_hours` cap comes only from the optional per-root metadata, defaults to 0, and ignores
    the Local budget's `cpu_seconds` (`interop.py:199`).
  - The `max_device_hours` cap comes from Local `device_seconds` (`interop.py:205-210`). But when
    `device_hours` is not given, a root's device-hour *consumption* defaults to
    `gpu_hours + cpu_hours` (`monitor.py:1089` and `:1100`).
  - So a valid Local manifest with plausible metadata projects into a stage that cannot admit its
    first root, or stops after its first unit.
  - Fix:
    - derive every cap *and* every per-root reservation from the same Local budget fields
      (`cpu_seconds` to `cpu_hours`, `device_seconds` to `device_hours`);
    - refuse a zero cap wherever the Local budget is positive;
    - add an end-to-end test with **non-zero** real charges. The current synthetic run uses zero
      charges, which is why it passed.
- **I3 (blocks any GPU block): GPU hours are not accounted.**
  - The wrapper's terminal `gpu_hours` comes from the `BATCH_GPU_HOURS` environment variable,
    which defaults to 0 (`wrapper.py:47`).
  - The host probe credits GPU time only when the driver's *direct* child PID appears on the
    admitted card (`charge.py:64`).
  - If the driver itself holds the card, the sample is above 0 and the terminal value is 0, so
    every unit freezes. If a grandchild holds it, which is the usual case for a trainer or a
    llama server, both values are 0, the GPU-hour cap never binds, and the cumulative charge is
    understated.
  - Fix: measure device time per admitted card over the whole process session (PGID or session)
    in both the wrapper and the probe, reconcile the two, and test it on a real card.

**Required before a live stage, but not before the smoke:**

- **N14** (`monitor.py:573-603`). When an infrastructure-terminal attempt has a sidecar that is
  present but cannot be projected, the sidecar is replaced by a synthesized stop that says no child
  started and has zero resources. A partly run attempt then under-counts against the caps. It
  should freeze instead.
- **Driver-declared resources are never checked against process counters.** In my empty Q2 run the
  driver declared `cpu_seconds = 0` while its process used CPU.
- **Independent charge is only a lower bound.** The unit's self-report is accepted whenever it is
  at least the host sample. A scheduler or invoice source should replace this before evidence
  stages.

### 8.5 Can it carry the first engineering block?

**Not yet.**

- **D.3c engineering smoke.** By §1 it runs under its own smoke driver and separate approval, not
  through this scheduler. It can proceed independently of these findings.
- **Budget pilot or D.3c production through the batch scheduler.** This needs:
  1. I1 and I2 closed;
  2. I3 closed for any GPU use;
  3. my end-to-end run repeated with generator-default caps and non-zero charges, ending verified
     and closed with no stall;
  4. one real-host tmux run showing GPU-hour reconciliation on an admitted card;
  5. a fresh tier-E delta review.

  None of these changes alters the orchestration, which held under interruption, lost
  acknowledgement, retry, streak, empty Q2 and short-batch conditions.

## 9. Delta review 13 Dec

### What was reviewed

| Item | Value |
|---|---|
| Compute half | `compute-20261213-16-batch-accounting-fixes` @ `537f87c6b` (report `origin/coord/compute` `77595bd12`) |
| Local half | `local-20261213-17-batch-generator-caps` @ `c1627ddfb` (report `origin/coord/local` `1404cc850`) |
| Joint tree | I rebuilt it locally: `c1627ddfb` merged with `537f87c6b`, keeping both appended test groups. The merge commit is `4710b125b`. Its tree is `f934da9d5`, identical to the tree Local reported, and `interop.py` and the test file have the reported SHA-256 values. |
| Worktrees | Two detached worktrees of that merge (`…-d1`, `…-d2`). |

I ran no remote host and read no sealed data.

### 9.1 Verdict

**ACCEPT for merge to main as inert code.** I1, I2 and N14 are closed and the orchestration still
holds.

**The budget pilot may use the integrated code only if conditions C1–C4 below are met.** Two of
the requested accounting properties, the resource cross-check and a two-sided charge
reconciliation, are **not implemented**. Compute's report says so.

### 9.2 Item by item

| Item | Finding |
|---|---|
| **I1**: a blocked cap or disk check must freeze and alert | **Closed.** A hard cap or disk refusal now freezes on the first refill with the reason and the reservation. A transient refusal (busy lane, failed probe) freezes after `TRANSIENT_BLOCK_TICKS=5` consecutive refills, and the count is durable across restarts. A probe that overruns the cap freezes instead of stalling. |
| **I2**: generator caps and consumption in the same units, from Local budgets, with defaults | **Closed.** Every root reserves `cpu_seconds/3600`, `device_seconds/3600`, tokens and `reserved_charge`. GPU hours are reserved only when the root has a GPU placement. Metadata that conflicts with these values is refused, as is a zero cap where the Local budget is positive. My old I2 probes now fail as intended: the CPU cap is no longer 0, and the conflicting `cpu_hours` metadata is refused. |
| **I3**: GPU hours over the whole process tree | **Wrapper side closed.** It measures device time per card over the child's whole session and process group (`wrapper.py` `_wait_with_gpu_accounting`), and a failed card probe is recorded as `no_sample`, which freezes (`monitor.py:448`). The real TASL-7 run is credible: a 30 s `torch` burn in a **grandchild** gave the wrapper `0.009475` GPU-h against `0.008433` from a probe. **Not an independent source:** that probe (`gpucheck-b03/probe.py`) is an ad hoc script that repeats the wrapper's own `nvidia-smi` + `ps` session method on the same host. The wrapper was also called directly, without the monitor, adapter, ledger or `--allowed-root`, so the production lower-bound path (`charge.py`) never ran on a card. |
| **N14**: an unusable receipt must freeze | **Closed.** A missing sidecar (`InteropReceiptAbsent`) is distinguished from a present sidecar that cannot be projected, and the second case freezes and keeps the evidence. |
| **Resource cross-check against process counters** | **Not implemented.** In my empty Q2 run, each driver declared `cpu_seconds = 0` while its process used 6e-6 to 7e-6 CPU-h, and all three were verified (`interop.py:358` takes the driver's resources as given). |
| **Charge check as a real reconciliation** | **Not implemented.** `receipts.reconcile_charge_lower_bound` (`receipts.py:80`) is still one-sided: the unit's own report is accepted whenever it is at least the host sample. At the production 60 s cadence, with the both-ends rule, a unit shorter than about 60 s gets a lower bound of 0. |

### 9.3 Runs

**Batch tests:** 350 passed on the joint merge. Compute alone has 339; Local reports 327 focused.

**My end-to-end run** (the §8 script, unchanged, with **no per-root metadata**, so every cap is the
generator default). Monitor phase A runs from `…-d1` and is SIGKILLed after its first tick. Phase B
runs from `…-d2`. Units are real subprocesses with **non-zero CPU charges** (rusage), echoed by
the charge probe.

| Scenario | Result |
|---|---|
| main | 5/5 verified. Six real starts (5 + 1 retry), one lost acknowledgement reconciled, takeover. Three hash-linked closes. No freeze. `charges.cpu_hours = 4.0e-5`. |
| streak | root-1 was held, then retried and verified. Batch 1 closed. The stage froze with "two consecutive distinct roots" and root-2 was not retried. |
| q2 | 3 empty roots verified, two closes. |

This replaces the §8 stall, where the defaults left the stage stuck for 59 ticks.

**Delta probes:** 5 pass (`BATCH_ADAPTER_TIER_E_DELTA_PROBES_20261213.py.txt`). They reproduce:

- the default-caps run with non-zero charges completes;
- an overrun freezes;
- the three risks D1–D3 below.

**Older probes:** the 23 Compute probes and 10 Local probes give the same results as in §8.

### 9.4 Conditions before the budget pilot uses this code

These are in addition to the pilot's own launch-commit tier-E review.

- **C1. Prove GPU accounting on the pilot's actual host (Ada) through the production path.** That
  means monitor + adapter + ledger + `charge.host_charge_probe` at the pilot cadence. TASL-7 does
  not stand in for Ada, as Local's report also says. The run must show non-zero GPU hours on the
  admitted UUID with the probe's lower bound above 0.
- **C2. Freeze, do not verify, a GPU-placed root whose measured device time is 0.**
  - **D1:** `wrapper.py:232` returns a *measured* 0 whenever the card is sampled but no session PID
    is listed on it. That happens with a container PID namespace or a restricted `nvidia-smi`.
  - The monitor freezes only on `no_sample` (`monitor.py:448`).
  - On a host where PIDs do not match, every GPU unit would report 0 GPU-h, and the GPU cap would
    never bind.
- **C3. A lane taken by a sibling unit must not count toward the transient-block limit.**
  - **D2:** two roots with the same `gpu_uuid` and two lanes give a busy-lane block for the second
    root (`monitor.py:1133`).
  - After five ticks it freezes the stage (`monitor.py:906`). At the 60 s cadence that is any
    sibling running longer than about 5 minutes.
  - Either fix the count, or the pilot manifest must give each lane its own card or use one lane.
- **C4. State the remaining limits in the pilot's launch note:**
  - the charge check is one-sided;
  - driver-declared Local resources are not cross-checked;
  - `BATCH_GPU_HOURS` in the monitor's environment replaces measurement (**D3**, `wrapper.py:49-55`),
    and the monitor does not flag `env_override`. It must be unset in the pilot environment.

  A scheduler or invoice source, and the process-counter cross-check, must exist before any
  *evidence* stage. That requirement does not apply to the pilot.

**Matched full suite:**

- Local's run on its own branch tip reports 0 new failure IDs.
- Compute's run was still in progress when it reported.
- I did not run a full suite on the joint tree. The delta touches only `r1/batch/*` and the batch
  tests, and no other module imports `r1.batch`.

## 10. C1–C4 re-check 13 Dec

### What was reviewed

| Item | Value |
|---|---|
| Code | `compute-20261213-18-batch-gpu-conditions` @ `b0953f47d`. Its parent is `c30c2e49e`, which descends from `90f25c5c9` and contains both `537f87c6b` and `c1627ddfb`. |
| Reports | `origin/coord/compute` `ceb89393e` and `91d1f9751` (suite addendum: 0 new and 0 missing failure/error IDs) |
| C1 evidence | `reports/20261213-18-batch-gpu-conditions/evidence/c1-attempt-b/` |

I ran no remote host.

### 10.1 Verdict

**ACCEPT for pilot use, with one pilot-launch condition (P1) and the declared limits below.
Merging to main as inert code is safe.**

- All 358 batch tests pass.
- The branch merges cleanly into `origin/main` `0366b17b9`.
- The delta touches only `r1/batch/{monitor,receipts,wrapper}.py`, the batch tests and an
  engineering-only `r1/scripts/batch_gpu_accounting_probe.py`.

### 10.2 Conditions C1–C4

**C1: GPU-hour accounting on Ada through monitor → adapter → ledger. Met, with one deviation.**

Attempt b ran on Ada (`ucrtasl`, `GPU-379470db…`) through the real path:
`Monitor` → `SubprocessAdapter` → wrapper → `Ledger`, using the production
`charge.host_charge_probe` at the 60 s cadence. The code hashes match `b0953f47d`.

| Field | Value |
|---|---|
| `gpu_hours` | `0.050629` |
| `gpu_hours_source` | `nvidia_smi_session` |
| Host lower bound | `0.03355` |
| `charge_ok` | true |
| Unit | `verified` |
| Batch close | sealed; the stage digest re-derives correctly |
| `frozen` | null |
| Engineering spend, both attempts | about 0.10 GPU-h, within the 1 GPU-h allowance |

**Deviation:** the probe script replaced GPU admission with a visibility-only lambda
(`gpu_probe=lambda uuid: uuid in _visible_uuids()`). It then ran on a card that a foreign
8,230 MiB process already occupied. At the time, all eight Ada cards had foreign apps.

- The production CLI path (`monitor._make_probes` → `gpu.default_probe` / `remote_probe` →
  `assert_free`) refuses any card with a foreign compute app. My probe
  `test_FINDING_production_probe_refuses_any_foreign_held_card` passes, confirming that.
- Each GPU root would therefore be blocked as transient and freeze after five ticks.
- The accounting itself is sound under co-tenancy, because only PIDs in the unit's own session
  are counted.
- C1 did not exercise the Local-manifest generator path. The synthetic §9 run covers that path.

**C2: a GPU-placed root that measures zero freezes. Met.**

- An admitted unit whose measured device seconds are ≤ 0 now becomes `no_sample` (`wrapper.py`
  `_charge`), and the monitor freezes on it.
- My §9 probe D1 now fails as intended, and the C2 probe passes.
- Minor (worker finding 4): a value under 1.8 ms can round to `0.0` and still be labelled
  `nvidia_smi_session`. That is negligible.

**C3: a card held by a sibling unit is not counted as a stuck lane. Met.**

- A busy card held by the stage's own in-flight unit is marked `sibling` (`monitor.py:1179`) and
  skips the bounded counter (`monitor.py:921`).
- My probe ran 12 ticks with no freeze, and the waiting root then started once the card was free.
- A card held by a foreign process still freezes after five ticks.
- §9 probe D2 now fails as intended.
- Minors (worker findings 2 and 3):
  - a `retry_pending` unit counts as holding the card;
  - one `blocked_cap` event is logged per tick while waiting.
- Pilot sizing still says one card per lane.

**C4: `BATCH_GPU_HOURS` is refused on a GPU stage, and limits can be declared. Met.**

- The monitor freezes before any submission if the variable is non-empty on a GPU stage
  (`monitor.py:151`).
- It also freezes at collect if a unit's charge has source `env_override` or
  `env_override_invalid`, which covers a remote wrapper's environment.
- Probes pass for both paths.
- Minor (worker finding 1): the early return skips read-only reconciliation of units already in
  flight, contrary to §4. It is a minor issue if the operator does not restart with the variable set.
- The launch note must declare the limits, because the code cannot (worker finding 5).

### 10.3 Evidence-stage items: all still open

These are not required for the engineering pilot. Each is required before any evidence stage.

- **No scheduler charge source.** Every adapter's `scheduler_charge` still returns `None`
  (`adapter.py:315`, `565`, `725`). The host-process counter is the only independent figure.
- **Driver-declared Local resources are not cross-checked** against process counters
  (`interop.py:358`).
- **The charge check is one-sided.** `reconcile_charge_lower_bound` (`receipts.py:84`) accepts any
  unit report at or above the host sample. In C1 that sample was about 34% below the wrapper's
  figure, which is consistent with a 60 s both-ends rule.

### 10.4 Pilot launch condition and declarations

- **P1. Card admission on Ada.** The pilot runs through the production CLI. The note must choose
  one of these:
  - (a) wait for, or reserve, cards with no foreign compute app, so `assert_free` passes and the
    probe is not overridden; or
  - (b) a reviewed, card-sharing admission rule with memory headroom (R1-CARD-SHARE) is
    implemented and tested before launch.

  Overriding `gpu_probe` as the C1 probe script did is not acceptable for the pilot.
- **Declare in the launch note:**
  - `BATCH_GPU_HOURS` unset;
  - one card per lane, two lanes, two cards;
  - the 65 GPU-h pilot ceiling and the manifest's own caps and units;
  - charges reconciled one-sidedly against host counters, with no scheduler source;
  - Local resources driver-declared and not cross-checked;
  - worker minors 1–4 accepted;
  - liveness and transient limits.

**Re-check probes:** `BATCH_ADAPTER_TIER_E_C1C4_PROBES_20261213.py.txt`, 6 passed. The §9 delta
probes D1 and D2 now fail as intended. The §9 D3 probe still passes, because the wrapper still
records `env_override`, but the monitor now freezes on that value.
