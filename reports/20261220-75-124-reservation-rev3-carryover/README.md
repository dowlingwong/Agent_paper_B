# compute/20261219-75 add. 124 items 2 and 3 · reservation rev 3 (HELD) and the 1b carry-over comparison

CPU only: no GPU, no Ada contact, no submission, no external contact, no spending. Item 1 (trace and fixtures to the
ruling's item 1/6 standard) follows as a separate commit.

## Item 2 · `ADA_RESERVATION_REQUEST_DRAFT.md` rev 3 (HELD, not sent)

The r2 amendments from Science ruling `20261220-4f-ada-reservation-draft-r2`:
- **§3.4:** the expiry text verbatim. Administrator incident custody under bounded charging terms; elapsed time
  alone never permits restoration or reassignment; written hand-back and safe clearance before restoration;
  contingency charges and payer confirmed (also in §5).
- **§4:** checks 1–4 (identity, effective exclusion on 195:7, other cards, clean occupancy) **before each proof**;
  check 5 (post-release idle) **after each proof**; checks 6–7 (written hand-back, restoration evidence) **per window**.
- **§2:** "a missed deadline means no start; redating grants no retry".
- **Conditions:** add. 125 L1/R1/R2, the Local r2 items and the item 3 result.
- **New from item 3 (§3.1).** The authorized workload must include our own read-only §4 checks and the monitor.
  NVML opens the device node, so the requested policy would otherwise refuse them from a login session. They run
  outside the job's process tree.

Status: held under B4F-SHARE-1 and the add. 124 timing-sensitivity ruling. Route B is kept for sensitive
operations, which means all remaining ones. Compute has contacted no one.

## Item 3 · `PORTABILITY_1B_VS_FINAL_GUARDED_LAUNCH.md`: carry-over **not shown**

| Dimension | Result |
|---|---|
| Code after admission | **byte-identical** (blob ids in `manifest_blobs.txt`). The guard inserts refusals only, before the marker and before `acquisition` |
| Timing | ordering kept: the guard adds at most about 50 s, all before F, and `holding` still leads F − 5 by at least 34 s. Billing does not grow. Real g1/g2 durations come from L1 |
| Service bindings | the same runtimes and hold-package bytes. `CUDA_VISIBLE_DEVICES` is the reserved UUID, by design. The hold's context exists before `/ready`, so the NVML check passes on the success path |
| Hardware | identical except UUID, PCI and minor (add. 122) |
| Reservation cgroup | **cannot be shown**: the administrator has not named it, and entering it changes the runner (Local) |
| Monitoring | **cannot be shown**: absent in 1b; the monitor is INACTIVE and not approved; its NVML calls would run alongside the drain probe |
| GPU on index 5 under the policy | **cannot be shown** without a run |

So a fresh in-job proof on index 5 needs owner authority and at least **29.254 GPU-s** beyond the 90.746 GPU-s
headroom. It answers the question only inside the final guarded launch, in W1 before 2c. Reserving index 6 instead
cures only the hardware dimension.

## Files

| File | What |
|---|---|
| `ADA_RESERVATION_REQUEST_DRAFT.md` | rev 3 (held) |
| `PORTABILITY_1B_VS_FINAL_GUARDED_LAUNCH.md` | item 3 comparison |
| `manifest_blobs.txt`, `launch_path_1b_to_final.diff`, `occupancy_importers.txt` | code evidence (1efe727b8 vs 32654d7d2) |
| `blobs.sh` | the script that wrote them |
| `SHA256SUMS` | digests of the files above |

Preserved: the owner pause, the 2b FAIL/STOP, the consumed receipt and its evidence, §4A protection and zero
retries. Only `proof-02c-t95-external` has new authority. 3b–6b stay held, with no shared fallback.
