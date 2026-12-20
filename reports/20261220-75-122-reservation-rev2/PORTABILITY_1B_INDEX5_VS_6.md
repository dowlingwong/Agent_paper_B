# 1b portability comparison: index 6 (where 1b ran) vs index 5 (the proposed reservation) · compute -75 add. 122 C

For Science (ruling `20261220-4f-ada-reservation-draft`, item 5). A report only. **No GPU was used.** One read-only
device-attribute read was made on Ada at 14:14:02Z through the authorized transport, ≥ 5 min after the previous
contact (guard checked and stamped). The capture is `ada_portability.txt` (remote host-name token removed from line
1; full capture SHA-256 in the README) and the script is `portability_probe.sh`. Nothing about other users was read:
no process list, no occupancy, no names.

## 1 · What 1b proved, under which pins (historical; preserved)

| Item | Value |
|---|---|
| Receipt | `coord/coordinator:reports/20261220-proof-receipts/proof-1b.txt` (SHA-256 `48ad9362d1f453036cb09a3a0ffb54703f022d3db5fda18203d3e541ee9b5514`), issued 11:47:20Z |
| Scope | tag `proof-01b-t95-injob`, span `control_120` (T 95 s, R 120 s), **path in_job alone** (external disabled) |
| Template | `754cabd2a947b7740aa8374f88073415c6109ffe5b9bc42fa2eccb20f324e714` |
| Code | `1efe727b82b3366eb6df3a1fd2e83624a8431195`; bundle `4f163556f3cd6c9b…` (read-only, node-local) |
| Runtimes | wrapper/containment `runtime/venv-9bb4168` (3.11.12); hold service `runtime/trackp-gpu-50238e5a` (python 3.12.10, torch 2.6.0+cu124, site-packages S2a `53354e84b613821a…`, exe `8a652c48…`) |
| Placement | `ada_lane`, frozen order 5 → 6 → 7 → 4, first completely idle card. **Index 5 was busy, so the binder chose index 6** (`GPU-3b36edea…`, PCI C1:00.0, 195:5) |
| Result | `coord/compute:reports/20261220-75-114-proof01b-read/` (add. 114): **PASS, 20/20 items** |
| Margins (from the published `settled.in_job.json` / `receipt.json`) | TERM at F + 0.068 s; tree confirmed gone F + 3.522 s (limit F + 5); drain F + 4.090 s (limit F + 15); release F + 4.154 s (limit F + 18); settled F + 4.155 s (hard end F + 21 = t0 + R) |
| Card-dependent items | `cuda_context_held`, `card_busy_before_F`, `context_cleared`, `drain_by_F+15`, `card_idle_after`, `hold_on_billed_card`. The rest (termination, cgroup kill, release claim, settlement, other path inert, production refusal) are process, cgroup and file properties on the host |

**The 1b launch configuration names no card.** `proof__launch_config.json` binds the hold service by argv, exe,
tree and site-packages digests and the port, but no UUID, index, PCI address or minor. The card is a run-time
selection by the binder under the lane lock (`CUDA_VISIBLE_DEVICES` = the bound UUID). The same template would have
bound index 5 if index 5 had been idle at entry. 2b's FAIL/STOP and consumed receipt are preserved and not touched
here.

## 2 · Physical identity, index 5 vs index 6 (read-only, 14:14:02Z)

| Attribute | Index 5 (`GPU-5357dc5f…`) | Index 6 (`GPU-3b36edea…`, 1b) | Same |
|---|---|---|---|
| Model | NVIDIA RTX 6000 Ada Generation | NVIDIA RTX 6000 Ada Generation | yes |
| PCI device / subsystem ID | 0x26B110DE / 0x16A110DE | 0x26B110DE / 0x16A110DE | yes |
| VBIOS | 95.02.59.00.09 | 95.02.59.00.09 | yes |
| Driver | 545.23.08 (open kernel module) | 545.23.08 | yes (host-wide) |
| Compute mode | Default | Default | yes |
| Persistence mode | Enabled | Enabled | yes |
| MIG / ECC | N/A / Disabled | N/A / Disabled | yes |
| Memory | 49,140 MiB | 49,140 MiB | yes |
| PCIe generation: max / device max / host max | 4 / 4 / 5 | 4 / 4 / 5 | yes |
| PCIe generation current (idle) | 1 (2.5 GT/s) | 1 (2.5 GT/s) | yes |
| PCIe width: max / current | 16x / 16x | 16x / 16x | yes |
| NUMA node / local CPUs | 1 / 24-47,72-95 | 1 / 24-47,72-95 | yes |
| Topology to other GPUs | SYS to all | SYS to all | yes |
| Max SM / memory clock | 3105 / 10001 MHz | 3105 / 10001 MHz | yes |
| Power limit (default / current) | 300 W / 300 W | 300 W / 300 W | yes |
| Kernel | 5.15.0-151-generic (host) | same host; 1b's read recorded the same kernel | yes |
| UUID / PCI address / minor | GPU-5357dc5f… / A1:00.0 / 195:7 | GPU-3b36edea… / C1:00.0 / 195:5 | no (identity only) |

Every attribute that Science named (model, driver, compute mode, persistence, PCIe generation and width, NUMA
node) is the same for the two cards. So is every other attribute read. They differ only in their identity: UUID,
PCI address and device minor.

## 3 · Implementation, environment and service bindings

- **Implementation.** From 1b's code `1efe727b8` to the current task tip `182da5b23` the diff is **two added files
  only** (`r1/c3/b4f_occupancy.py`, `r1/tests/test_b4f_occupancy.py`). No existing file changed, and the occupancy
  module is inactive and not in the proof code manifest. **The add. 122 B admission guard does change the launch
  path** (commit in the README):
  - new module `r1/c3/b4f_reservation.py`, added to the proof code manifest;
  - an optional `admission` argument in `LaneSession.acquire`;
  - optional `reservation` wiring in `tools/b4f_job_wrapper.py` and in `b4f_proof_launch.py render`.

  Without a `reservation` in the launch configuration the behaviour is 1b's (the 386 affected tests pass
  unchanged). With one, it adds only refusals, before the lease and before the acquisition is journaled.
  It changes nothing after admission, so it touches none of the termination, drain, release or settlement steps
  that 1b proved. Even so, the 2c bundle will **not** be 1b's bundle `4f163556…`: the code tip and manifest differ.
- **Environment.** 2c is to use the same runtimes (`venv-9bb4168`, `trackp-gpu-50238e5a`, S2a `53354e84…`) on the
  same host, kernel and driver. A render at the new tip re-hashes them, and any difference refuses the render.
- **Service bindings.** The hold service spec is card-free (§1). Its card binding is `CUDA_VISIBLE_DEVICES` = the
  bound UUID, set at acquisition. That value is the reserved UUID instead of index 6's, by design. The guard
  additionally checks it through the service environment and NVML.

## 4 · What this shows, and what it cannot show

- **Shown.** Index 5 is interchangeable with index 6 in every hardware and configuration attribute the ruling
  names and that can be read without using the card. 1b's configuration was card-agnostic: index 6 was a run-time
  choice forced by index 5 being busy, not a binding.
- **Not shown.**
  1. Nothing GPU-side was executed on index 5: no CUDA context, drain or idle check ran on that card. Per-card
     health (Xid history, thermals, silicon) was not read, and with ECC disabled there are no ECC counters.
  2. **The implementation is not unchanged**: the 2c code tip adds the guard and the occupancy module, so 2c
     cannot be 1b's exact bundle.

  1b's card-dependent margins were wide (drain 10.9 s and release 13.8 s inside their limits). The ruling asks
  whether "relevant implementation … bindings remain unchanged". **Strictly, they do not**, because of the guard
  that Science itself requires.
- **For Science to rule.** Whether 1b's PASS carries to index 5 when the hardware is identical and the
  implementation differs only by added pre-admission refusals and an inactive module. If not, the fallbacks are:
  - **(i)** reserve index 6 (`GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`, PCI 00000000:C1:00.0, 195:5) under the same
    terms. The guard then binds that reservation, and it STOPs if the binder selects an idle index 5 (Science item 6).
    Note that this does not recover 1b's exact implementation either;
  - **(ii)** the owner authorizes a fresh in-job proof on index 5 (R 120 s; it would need its own budget line, since
    the headroom is 90.746 GPU-s).

Historical 1b (PASS) and 2b (FAIL/STOP) are preserved unchanged.
