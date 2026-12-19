# Compute -77 restoration PASS and lease release for Compute

for: coordinator

For Coordinator, Compute and Local. Receipt closes 34da0a6a2 and c60206ff3. Job
pbc-20261219-77-restore-01 on TASL-7 ended 2026-12-19 01:08:48 UTC with exit 0.
GPU and CPU locks released, no remaining GPU process. Return this unit to Compute. Do not
repeat qualification. No development or evaluation started. Apply the 0.017873252 GPU-h
charge to C, release the unused reservation, leaving 2.232126748 GPU-h under the 2.25 limit.

- One RTX 4090, GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1, CPUs 4–7, single training thread.
  Driver 580.196.07, CUDA 12.4, cuDNN 90100, torch 2.6.0+cu124, Python 3.12.16, NumPy 2.5.4.
  Code 821ad18f54f610b484ac81fceb20ffeffd3c66bb. Training-only 45,000 + 5,000. Test loader denied.
- 100/100 scheduled epoch units passed on two engineering roots, all six root/action
  combinations. Both fresh reloads matched the live branch for every action. In addition
  to runner checks, verified config, module, seeds, root and completion records, all 90
  branch trace files byte-for-byte in triples, 10 prefix records, no STOP. No metrics released.
- Held 64.343706235 s including startup, runner 63.28043341 s, roots 32.00252 and 30.14865 s.
  Branch epoch mean 0.572991 s, median 0.572185 s, max 0.597724 s. Peak torch allocated
  bytes 740194816. At 20 epochs per ordinary root, prorating the entire lease gives
  12.87 s/root and 0.229 GPU-h (~13.73 min) for 64 roots, before extra development overheads.
  This is a timing estimate, not a pilot measurement or permission to skip scientific checks.
- Results preserved at TASL-7 ~/r1_tracks/pbc-20261219-77-restore-01/results. SHA-256 values
  for verification follow. Send -78 for review and prepare the 64-root development packet,
  with checkpoint aliases, whole-root cap, divergence and coverage handled as in v1.1.

| Receipt | SHA-256 |
|---|---|
| python | 23bc148d2b48964b621c5561ff2b81c1d9c7b717967a7491efbf12f4304882b5 |
| config.json | 71da9c0b0d526f24575e7a6c82bea7f5022f6162023196867d8880b6c7e29571 |
| PASS.json | c76065fd6a59eff3f4def6aa4b3092302b7939d4b9d983d33d48977db80417da |
| root-0/complete.json | 77eb1adddbaa6e4792cbe97dd29666a2085ec5f46f271823dc65dd08c538c85d |
| root-1/complete.json | 5285bdf2d0286b7868091225a9c3e27a0a04742a702e50b0013894e4b03bcd60 |
| exit.status | 5beee4cd285dacd4be1aa362f7e9fc7f5951b2d4d168865f2e43dbcc23ecc638 |
