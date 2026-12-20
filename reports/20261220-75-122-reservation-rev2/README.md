# compute/20261219-75 add. 122 · reservation request rev 2, admission guard (code) and 1b portability comparison

for: coordinator (A → Science, B → Local, C → Science)

- **Task.** compute/20261219-75 add. 122 (15:10 CET), card from origin/coord/coordinator 85bc5d16a; ruling
  `reports/20261219-sci-packets/B4F_ADA_RESERVATION_DRAFT_SCIENCE_RULING.md` (REVISE). Based on origin/coord/compute
  f573782de (add. 121).
- **GPU: none. No submission, lease, receipt use or journal intent. Nobody was contacted.**
  - One read-only Ada contact for C (device attributes only) at 14:14:02Z through the authorized transport,
    about 9 min after the previous one (guard checked at 530 s, then stamped).
  - Round link = health link = the round's connection id; health issues none.

## A · `ADA_RESERVATION_REQUEST_DRAFT.md` rev 2 (NOT sent)

Index 5 (`GPU-5357dc5f…`, `00000000:A1:00.0`, 195:7) and the dated W1/W2 table are kept. Rev 2 makes these
changes, listed item by item at the end of the draft:

1. **Windows.** Only two **conditional** windows, W1 and W2. Each is committed only after written date confirmation,
   verified enforcement, the dated evidence and confirmed charges. W3 is indicative only, and production is excluded.
   W2: **at most 74 min 56 s** from the latest first settlement (14:30:04Z) to the latest second start (15:45:00Z);
   a missed start means no start. Rev 1 said "≤ 75 min", 4 s over. The holiday restoration exception is
   **deleted**. §3.4 adds bounded arrangements:
   - our failure: hand-back ≤ 60 min after the evidence read;
   - expiry: the window ends only by written hand-back;
   - delayed hand-back: at most 2 h past the cleanup end, without reassignment, after which a restoration is an
     incident on our side;
   - loss of the restriction on the administrator's side: STOP, with no replay.
2. **Scope.** The card is exclusive to the identified reservation, account and authorized workload, including its
   two services. Excluded: unrelated jobs of the same account, existing and future sessions, containers, alternate
   access paths and privileged workloads. A uid-only rule is stated as insufficient, and the administrator is asked
   how the workload is identified (e.g. a dedicated cgroup or slice). Also required:
   - durable enforcement through node re-creation (cgroup v2 `c 195:7` policy expected);
   - the administrator verifies the restriction before our protected entry;
   - no foreign handles after enforcement;
   - Default mode, both services and the other cards kept.
3. **Evidence and protection.**
   - Dated deployed-policy and controlled-denial evidence are **required** (a matching existing record is enough).
   - Protection runs from before the entry inspection through termination, drain F+15, release F+18, settlement
     within R, the post-release idle check and the **written** hand-back, independently of our release or failure.
   - The restoration is documented.
   - **All charges and the payer are confirmed before commitment.**
   - Owner section: 63,108 of 63,198.746 GPU-s planned, headroom 90.746; full W1+W2 charging would exceed the
     allowance by **33,401.254 GPU-s**; the internal ledger does not settle site billing.
4. **Per-use checks.** §4 is kept, with **restoration evidence** (§4.6) and the guard refusal (§4.1) added.

Coordinator-side conditions (draft, last part):
- Local verifies the guard before any receipt.
- The runner must enter the administrator's dedicated cgroup or slice if one is named. That is a launcher change,
  for Local before 2c.
- Item 4 checks before `proof-2c.txt`.
- 1b carry-over (see C).

## B · Admission guard (code, inactive until Local accepts)

- **Commit `21dfb92d855151d34904294229c5020db6444153`** on `compute-20261219-75-b4f-launch-binding` (fast-forward from
  `182da5b23`; parent unchanged). Files:
  - `r1/c3/b4f_reservation.py` (new);
  - `r1/tests/test_b4f_reservation.py` (new, 37 tests);
  - `r1/c3/b4f_lane_launch.py` (`LaneSession.acquire(…, admission=None)`);
  - `tools/b4f_job_wrapper.py` (optional `reservation` = {path, sha256} for both wrappers; refused off `ada_lane`);
  - `tools/b4f_proof_launch.py` (render `--reservation-path/--reservation-sha256`; module added to
    `MANIFEST_PATHS`).
- **Rule.** The first-idle order is unchanged; the guard never selects a card.
  - **`before_lease`** runs under the lane lock, after `LaneBinder.entry`, before the C8 marker and the lease. It
    re-reads the pinned reservation record and checks its digest and validity window, plus
    `need_until = F + tail = t0 + R`. It then requires:
    - **selected UUID = reservation UUID**;
    - the PCI address and minor read fresh (≤ 30 s) from `nvidia-smi --query-gpu`, `nvidia-smi -q`, the driver's
      `information` file and the device node (char **195:minor**) all equal the reservation's.
  - **`after_binding`** runs inside the lease, after the services start, before `acquisition` is journaled. It
    requires:
    - the wrapper's `CUDA_VISIBLE_DEVICES`, each service's verified `/proc/<pid>/environ` value, and NVML
      (`--query-compute-apps`) for **every service pid** show the reserved UUID and PCI address only;
    - a service pid without an NVML context is a STOP.

    Only our pids' rows are kept.
- **STOP.** A missing, stale or mismatched identity raises `ReservationStop`, a `RuntimeError`, never a hold.
  - There is no substitution: the binder record is already written, so the lane stays bound to the selected card
    and every later entry STOPs again or holds.
  - Before the lease, nothing is created. After it, the existing cleanup stops the services and removes the lease,
    and nothing is journaled.
  - Each decision is appended (fsynced) to `reservation_admission.jsonl` in the lane run root.
  - The proof job records `status: reservation_stop` and disarms the in-job dead-man.
- **Tests (both paths).**
  - Matching: reserved 5, idle → admitted, lease and `acquisition`.
  - Reserved 6 with 5 idle → STOP, no marker or lease (Science: reserving 6 cannot skip an idle 5).
  - After the STOP: 5 busy → hold, 5 idle → STOP again (no substitution).
  - Reserved 5 busy → the binder moves to 6 → STOP.
  - 8 identity mismatches (UUID, PCI, minor per source, node major/char/minor).
  - Reader failure, stale reading, window not yet open / expired / too short, altered and missing record.
  - 5 binding mismatches (wrapper env, service env, NVML other card, NVML missing pid, no services), each with
    cleanup.
  - Parsers on the formats captured on Ada; wrapper config validation; manifest inclusion.
- **Results** (Mac sandbox, `compute/.venv`, harness 9bb4168; the tested tree = the committed tree):
  - new **37 passed** (`test_b4f_reservation.log`);
  - affected (11 files) **386 passed, 2 skipped** (`affected.log`);
  - **full b4f suite on the final code: 778 passed, 5 skipped, 0 failed** (`b4f-suite-final.log`).

  The 5 skips are host-only: cgroup ×2 (Ada scope), F3 subreaper (Linux), `/proc` format (Ada) and `ps` refused
  (sandbox).
- **Inactive.** Without `reservation` in a launch config, nothing runs. 2c's launch config must carry it once Local
  accepts; that is a receipt condition for the Coordinator. The real readers (`nvidia-smi`, `/proc`, `/dev`) have
  not run on Ada. They are exercised in tests with the captured formats only.

## C · 1b portability comparison (report: `PORTABILITY_1B_INDEX5_VS_6.md`)

- **Hardware: interchangeable.** Index 5 and index 6 (where 1b ran) are the same on every attribute named by the
  ruling and read at 14:14:02Z (`ada_portability.txt`):
  - model, device/subsystem ID, VBIOS 95.02.59.00.09;
  - driver 545.23.08, compute mode Default, persistence Enabled, ECC off;
  - PCIe Gen 4 (device max 4, host max 5; Gen 1 at idle on both), width x16/x16;
  - **NUMA node 1** with the same CPU list, SYS topology;
  - clocks and 300 W limit.

  They differ only in UUID, PCI address and minor.
- **1b's configuration was card-free.** Its launch config names no card. Index 6 was the binder's run-time choice
  because 5 was busy. 1b margins: tree gone F+3.52 s (limit 5), drain F+4.09 s (15), release F+4.15 s (18),
  settled F+4.16 s (hard end 21).
- **Implementation: not unchanged.** 1efe727b8 → 182da5b23 adds only the inactive occupancy module (not in the
  manifest). The B guard changes the launch path: it adds refusals before admission and nothing after. The 2c
  bundle therefore cannot be 1b's `4f163556…`.
- **Environment.** The same runtimes, host, kernel and driver are planned.
- **Service bindings.** The card binding is `CUDA_VISIBLE_DEVICES` = the bound UUID by design.
- **Not shown.** Nothing ran on the GPU of index 5, and per-card health was not read.
- **For Science.** Does 1b carry over on identical hardware with the guard-only implementation change? If not:
  - reserve index 6 (`GPU-3b36edea…`, 195:5); this also does not recover 1b's exact implementation;
  - or the owner authorizes a fresh in-job proof on 5, which needs a budget line, since the headroom is 90.746 GPU-s.

## Files

| File | What |
|---|---|
| `ADA_RESERVATION_REQUEST_DRAFT.md` | A: request rev 2 (NOT sent) |
| `PORTABILITY_1B_INDEX5_VS_6.md` | C: the comparison |
| `ada_portability.txt` | C: read-only capture, host-name token removed from line 1 and ANSI codes stripped from the topo header. Full capture SHA-256 `b315289b0ba2f4fe96043199bcf3308ad8c24af339202fd215936c5c35ebbfab` |
| `portability_probe.sh` | the exact read-only commands |
| `test_b4f_reservation.log`, `affected.log`, `b4f-suite-final.log` | B: test logs |

## Next

- The Coordinator sends A to Science, B to Local (-80) and C to Science. Compute: off the GPU, with no open job.
- 2c and 3b–6b stay held. No receipt is used.
- Zero new local branches and zero worktrees.
  - The code was committed in the existing private clone `.compute-supervisor/work-rbc-75-add116`, detached at
    21dfb92d8, and pushed to the task branch.
  - This report was published from the fetched origin/coord/compute tip through a private index.
