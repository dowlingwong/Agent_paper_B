# compute/20261207-05 — note: TASL-7 is available again (no new work by itself)

TASL-7 NVML is fixed (rebooted 7 Dec ~09:45 CET; module = userspace = 580.196.07; one RTX 4090, idle at 14:15 CET). The author asked to use it for
anything runnable. Coordinator check: no currently authorised card may run there — P.4 phase 2 is bound to Ada by the signed launcher; the Gemma
context pilot's spec requires two RTX 6000 Ada cards matched to the original pilot; D.3b/arms freeze are not ready. Use TASL-7 for any future card
whose spec permits it; do not move an existing run to TASL-7 without a spec change and review. Include TASL-7 in the routine host check.
