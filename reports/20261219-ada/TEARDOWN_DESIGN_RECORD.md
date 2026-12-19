# Ada exact-run teardown design · recorded before any teardown test · 21:04 CET 19 Dec 2026

The owner rule (19 Dec 20:42, and the non-interference clarification): record the teardown design before testing teardown. **Recorded here**, for §4F (Compute -75 addenda 47 and 49) and D.3c (-76 addenda 19 and 20).

**Sources.**
- `coord/compute` 7bbc1f466, `reports/20261219-75-47-49-76-19-20-ada.md` ("Exact-run teardown design for both lanes");
- `coord/compute` 0473292db, `reports/20261219-76-ada20.md` (the D.3c scope candidate `ce4e72418` and the direct-child pidfd restriction).

**The design, as recorded.**
- **Unit.** A unique `pbc-{b4f|d3c}-{32 hex nonce}.scope`. The nonce is persisted in the intent and never reused. It is created with `systemd-run --user --scope` and the properties `RuntimeMaxSec`, `TimeoutStopSec=3s`, `KillMode=control-group`, `SendSIGKILL=yes` and no restart.
- **Checks before the payload.** Verify `Linger=yes`, cgroup v2, the effective properties, the invocation id and monotonic activation.
- **The scope is the sole whole-tree hard limit.** There is no tag reaper.
- **Controller.** It sits outside the scope, behind a launch barrier.
- **Durable identity.** Run key, attempt, boot id, unit, invocation id, cgroup path, GPU UUID, leader PID and start ticks.
- **Stop.** Seal admissions. Then verify the boot, unit, invocation id and cgroup against the durable record. **Only the matching transient scope may be stopped.** Autonomous expiry is preferred. A recreated name is never followed.
- **No signal by UID, tag, process name or GPU occupancy. No GPU reset.** No independent PID signalling is planned. The only exception is D.3c's restriction to a **direct child, through a pidfd**, of the run's own controller.
- **On ambiguity:** touch nothing unrelated, hold the lane and report.

**Coordinator check against the owner rules: CONSISTENT.** The scope is job-specific and verified; any process signal goes only to a positively identified direct child, held through a pidfd, so PID reuse cannot redirect it; there is no same-UID sweep and no GPU reset.

**Conditions:**
- the live teardown test may run only on our own idle card, among 4–7, after the fresh checks of every user's processes and UUIDs;
- it uses a payload that holds no study data;
- every step is logged against this record.

Any departure from this record needs a new record first.

## Amendment 1 · 21:17 CET 19 Dec 2026 · §4F second path, as a proposal (recorded before any test)

Science (`B4F_ADA_CONTAINMENT_R1_SCIENCE_RULING.md`) requires two independently enforceable paths for §4F. It notes that the recorded pidfd exception covers D.3c only. The owner's rule allows signals to "positively identified processes belonging to that exact run with PID reuse protection". On that basis, the Coordinator **extends the pidfd exception to §4F, on these terms only:**
- a dedicated §4F watchdog, outside the scope, is the **direct parent** of every GPU-holding payload process of the run (the llama-server manager and the K/P sidecars);
- it holds each child's pidfd from spawn, before admission;
- at the absolute monotonic deadline, it signals only those pidfds.

There is no other signal, no UID or name matching and no GPU reset. Compute must prove by construction that no descendant, external helper or transferred resource can keep a GPU allocation. If any process could, the design fails and the lane is held. This amendment takes effect only when Compute's exact design is written here, as amendment 2, before any test.

## Amendment 2 · 21:20 CET 19 Dec 2026 · exact §4F design, recorded before any test, CPU fault tests included

**Source.** Compute -75 addendum 52, `coord/compute` 382da4e01, `reports/20261219-75-52.md`, section "Proposed exact record for §4F only", items 1–5. The design is recorded **verbatim by reference**: that file's sections 1–5 at that commit are the record.

**Summary.**
- **Roles outside the scope.** The CPU controller, the workers, the durable ledger observer and an independent minimal watchdog. CPU roles get kernel-level device denial.
- **Launchers.** The watchdog alone spawns one blocked native launcher per GPU service lifetime: the manager, and each K/P instance. It takes each pidfd atomically at creation and keeps it through reaping. Each launcher's PID, parent, start ticks, executable digest and role are persisted.
- **The scope.** It is created by the systemd user `StartTransientUnit` **with the blocked PIDs**, replacing `systemd-run` parenting. This is a departure from the original record, and it is recorded here. Its properties are verified: membership, invocation id, cgroup, `RuntimeMaxSec`, `TimeoutStopSec=3s`, `KillMode=control-group` and `SendSIGKILL`.
- **Before exec.**
  - Close all undeclared descriptors.
  - Set no-new-privileges.
  - Install a seccomp filter that denies process creation (fork, vfork, clone3), descriptor transfer, ptrace, `pidfd_getfd` and io_uring, and allows threads only within the same thread group.
  - Exclude MPS, shared services, external helpers and CUDA IPC.
- **Deadline.** It is prearmed on `CLOCK_MONOTONIC`, with t0 derived from the verified scope expiry; F = t0 + 4 + T.
- **At F, two independent paths:**
  1. **Scope:** TERM, then KILL after 3 s.
  2. **Watchdog:** TERM through its retained direct-child pidfds only, then KILL at F + 3 s. There is no synchronous logging and no manager call on this path.
- **Budget from dispatch.** 3 s grace + 2 s escalation + 10 s driver drain + 3 s confirmation.
- **Settlement.** Persisted liability, settled once and only on unambiguous evidence.

**Coordinator check against the owner's non-interference rule: CONSISTENT.** Signals go only through the job's own verified scope, and through pidfds retained from spawn on the watchdog's own direct children. There is no UID, name or occupancy matching and no GPU reset.

**Authorized by this record:** **CPU-only fault tests** of this design on the Mac or the Ada CPU. **Not authorized:** any GPU acquisition, rehearsal or change to the guard.

## Amendment 3 · 22:11 CET 19 Dec 2026 · D.3c nested layout; one CPU-only live scope test authorized

**Source.** Compute -76 addendum 21, `coord/compute` 5b00a411e, `reports/20261219-76-ada21/README.md`, candidate `051257076`.

**The change.** The per-run `pbc-d3c-<32hex>.scope` is created with `Delegate=yes`. Inside it, the leader moves to a nested `driver` group, memory and pids are enabled at the scope root, and workers and audits run in a nested `workers` group (memory, zero swap), with fresh `ar_*` children. The sidecar inherits the driver's placement. The scope is the sole whole-tree limit: `RuntimeMaxSec` 8,380, grace 3 s, scope-only teardown. All of this is unchanged from the record.

**Authorized now:** **one CPU-only live scope test on Ada**, to settle the open question of whether a transient user scope on systemd 249 permits delegation, nested creation, controller writes, fork and join, and complete recursive cleanup. Its terms:
- the payload is our own `sleep` and `python` stubs only;
- **no GPU** (`CUDA_VISIBLE_DEVICES` empty and device access denied), and no study data;
- only our own fresh scope unit is created and stopped. That includes one expiry through `RuntimeMaxSec` with a short value, for example 20 s, and one explicit stop of the matching unit;
- recursive `cgroup.procs` membership is verified before the stop, and emptiness after it;
- no other unit or process is touched, and no host setting changes;
- on any ambiguity, stop and report.

Log every step against this record.
