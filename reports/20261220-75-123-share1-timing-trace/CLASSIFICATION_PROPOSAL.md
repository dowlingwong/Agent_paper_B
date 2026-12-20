# Proposed timing-sensitivity classification under B4F-SHARE-1 (compute/20261219-75 add. 123, item 3)

**This is a proposal for Science (`20261220-4f-share1-timing-sensitivity`), not a ruling.** Until Science classes a stage, it does not run shared (owner directive item 4).
- Prior outcomes stand: 1b PASS as recorded, 2b FAIL.
- The only new attempt is `proof-02c-t95-external`.
- Budgets, debits, STOPs and attempt limits are unchanged.

**Test applied** (owner directive items 1–2):
- A stage is **timing-sensitive** if wall-clock timing can decide its outcome. That covers a performance measurement, or a deadline whose miss changes a pass/fail, a decision budget or an endpoint.
- Otherwise it is **timing-insensitive**, and under B4F-SHARE-1 it may share permitted capacity with verified headroom.
- Facts are cited from `TIMING_TRACE.md` (rows Ax/Bx) and `FIXTURE_RESULTS.md`.

**Cleanup criterion under B4F-SHARE-1 (shared stages)**, called *attributed cleanup* below:
- Our processes and descendants are gone, by start identity, uid and lane cgroup.
- Our CUDA contexts and allocations are gone: NVML rows for our pids only.
- Our lease and marker are removed, and the release is journaled.
- Settlement falls within R.
- Unrelated residual activity cannot fail it, and unknown ownership never authorizes cleanup.

**Exclusive stages** keep whole-card idle at entry and exit. Their timing evidence is kept separate from the cleanup evidence (directive item 2).

| Stage | Proposed class | Reason (trace / fixture) | Cleanup criterion | Placement |
|---|---|---|---|---|
| **2c** `proof-02c-t95-external` (T 95 / R 120) | **Timing-sensitive** | The verdict is a set of deadlines on our own tree: TERM at F, gone by F+5, GPU drain by F+15, release by F+18, settlement ≤ R. A miss is a FAIL, and the attempt is unique (failure = STOP → owner). A co-tenant can only delay our teardown (GPU-context release, driver work), never speed it up, so shared execution can produce a false FAIL but not a false PASS. Because the only attempt is at stake, the owner's "deadlines affecting outcomes" applies. 1b's margins were F+3.52 / F+4.09 / F+4.15 s against limits of 5 / 15 / 18 s. | Exclusive: whole-card idle before and after (2b's `card_idle_after` criterion), kept separate from attributed cleanup, which is also recorded | Reservation (route B) or another verified-exclusive placement. Science may instead rule it insensitive *if* it accepts that a deadline miss with foreign activity recorded in [F, F+18] is classed **uncertain, not FAIL** and does not consume the attempt. That is a change to the proof standard and the attempt rule, so it is the owner's/Science's call, not ours |
| **3b / 4b** (T 339, in-job / external) | **Timing-sensitive** | Same verdict structure as 2c, at T 339 | Exclusive (as 2c) | Reservation W1 |
| **5b / 6b** (T 501, in-job / external) | **Timing-sensitive** | Same | Exclusive | Reservation W1 |
| **Long pair** (T 30,579, in-job then external; R 30,604) | **Timing-sensitive for the verdict; the wait itself is insensitive** | The useful phase is a CPU-idle wait with a minimal GPU context (add. 92). Nothing in it is a measurement, so the wait itself is timing-insensitive. The verdict at F is the same deadline set as 2c. Across 8.5 h per path, co-tenant exposure is the largest of all the proofs. | Exclusive at F (whole-card idle before and after the tail) | Reservation W2. A split design (shared wait, exclusive tail) would need an exclusive card from F−δ, which no scheduler on Ada gives today; not proposed |
| **Calibration** (≤ 9,800 s, cleared inputs) | **Timing-sensitive** | It *is* a performance measurement. Prefill/decode rates and component maxima set the ×1.25 matched-mean STOP and `c`, hence `m` and N (8h r3 §7–8). Co-tenant slowdown would bias N downward and could trigger the STOP. | Exclusive. Timing evidence (occupancy record clean over every measured interval, rev 3 rule) is separate from cleanup | Reservation |
| **Rehearsal** (four starts, release/order-zero/blinded checkpoints) | **Timing-sensitive as specified** | (i) Its measured spans feed the "UUID-specific timing coverage" and ×1.25 checks before reliance (8h r2 preconditions). (ii) Its outcome can be cut by the unit deadline B8 (3,600 s) and by F (B10). These are deadlines affecting completion, and at the priced envelope B8 binds anyway (`TIMING_TRACE.md` B8). The decision path itself is timing-invariant (fixtures `latency_x1.5/x3.0`, `stall_*`). | Exclusive while (i) holds | Reservation. It could become insensitive if Science drops (i) for rehearsal and `SHARE1_DELTA.md` D1–D3 are adopted |
| **Qualification** (r5 gates; permanent on failure) | **Mixed: split proposed** | **(a) Timing gates** (actual eight-input conformance within 339 s; matched timing on the bound UUID; every ×1.25 component) are measurements with a permanent failure, so timing-sensitive. **(b) Correctness gates** (eight forecast and decision checks per arm, sealed weight lineage, identity and exclusion checks, deployed digests, 1,024 enforcement) are count/content-based and timing-insensitive (trace A1–A10). | (a) exclusive; (b) attributed cleanup | (a) reservation; (b) shared after Science classes it, with headroom verified. A sidecar OOM during (b) is a K/P-only fallback (B6), so (b) needs the delta D3 handling first |
| **Production** (four arms per start, audited terminal gain) | **Timing-sensitive as the code stands; insensitive only after D1–D7** | Count-based decision budget and scoring (A1–A10; fixtures: ×1.5, ×3 and stalls change no decision field in any arm). But four wall-clock paths change endpoints. **B1** (600 s run limit, scientific STOP of that arm). **B3/B4** (proposer timeout/OOM, INFRA STOP of that arm). **B6** (sidecar OOM → fallback → `fallback_stop`, **K and P only**: asymmetric exposure). **B8/B10** (unit deadline / F truncate later arms; the start loses all audits). B6 and per-arm B1/B3 create **arm-specific missingness that co-tenancy can induce**, which the directive item 3 forbids unless the cross-arm handling is frozen identically beforehand. | Attributed cleanup once D1–D7 hold; exclusive otherwise | Shared only after D1–D7 and Science's ruling. Note that the owner's 260 GPU-h production budget and the 4×30,604 s rows are unchanged |
| **Audit fits** (CPU, per start) | **Timing-insensitive** | CPU only; charged at a fixed 9.2136 s per fit, not measured (A8); scoring is metric-only (A10) | Attributed cleanup (host processes) | Host-shared as now |
| **Refits K / P** (3,600 s liabilities each, one attempt) | **Not asked; flagged** | Training under a fixed liability: a slowdown can exhaust the 3,600 s before completion, and with one attempt each that is a deadline affecting outcome. Proposed **timing-sensitive** unless the refit recipe is step-count bounded with the liability as a spend cap only | Exclusive | Reservation |

**Summary of the proposal:**
- Exclusive: all eight-proof verdicts (2c, 3b–6b, the long pair), calibration, the timing gates of qualification, and (as specified) rehearsal.
- Shared candidates: the correctness gates of qualification and the audit fits now; production only after the delta items D1–D7.
- Nothing here changes a prior outcome, a budget or an attempt limit.
