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
