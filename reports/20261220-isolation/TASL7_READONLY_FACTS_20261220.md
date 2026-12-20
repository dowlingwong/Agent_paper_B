# TASL-7 read-only facts · 20 Dec 2026 20:01:02Z · owner observation, filed for Science review 20261220-4f-isolation-reassessment

**Source:** the owner's own read-only check, filed by the Coordinator (76a2b79d) **for the same review only**. It is not a new dispatch and not a probe, and no role polled TASL-7. **Idle state is a snapshot: it shows neither exclusivity nor isolation.**

| Item | Value at 20:01:02Z |
|---|---|
| GPU | 1× RTX 4090, compute capability 8.9 (sm_89) |
| Driver | 580.196.07 |
| Compute mode | Default |
| Display | disabled |
| Memory | 24,564 MiB total, 24,025 MiB free |
| Compute processes | 0, at 0 % load |
| Host | systemd user manager running; 59 GiB RAM available; 288 GB disk free |
| Exclusivity | reported by the owner (not established by this snapshot) |

## Two questions to keep separate (owner instruction)

**1 · Proof portability.** Can a **minimal proof context** on TASL-7 exercise the containment and timing mechanisms, so that results carry over to Ada or A100? The mechanisms are the in-job dead-man, the external watchdog, process-tree cleanup, drain, release and settlement.
- Such a proof needs a real GPU context held for the proof duration, plus the watchdog paths. It **need not** load the §4F proposer and sidecar.
- Compare the proof's real memory need with 24,025 MiB free. Which mechanisms are host-independent, and which depend on the host's driver, cgroup, systemd and device-node setup? The latter need target-host checks.

**2 · Production fit.** Can TASL-7 run §4F starts?
- On A100 r4 (760398) the **co-resident peak of the pinned proposer and sidecar was 30,709 MiB** (`co_ba`; `co_ab` 30,699). The proposer alone was 21,583 MiB and the sidecar alone 9,119 MiB.
- That is **above the 24,564 MiB total** of the 4090, so **the pinned single-card co-resident configuration does not fit TASL-7.**
- Either service alone would fit. Any split or offloaded placement would be a **different deployment**, needing its own qualification and Science acceptance, and it would not be comparable without a bridge.

Compute (-75 add. 144) assesses both from existing records. Science rules in 20261220-4f-isolation-reassessment.
