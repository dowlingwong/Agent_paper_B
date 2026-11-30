# compute/20261130-05 — D.3b route check: loader stacks of the v1 and Track P v2.2 GPU images on the rev 7 Ada direct route (acceptance item 2 of D3B_SIDECAR_CHECKS_20261130.md)

Record both candidate image digests named there, compare their loader stacks (torch/peft/transformers versions, `r1.c3.serve` import, pinned loader) and
deployment options on the rev 7 Ada direct route with proposer GGUF, binary, shim and server arguments exactly pinned. Engineering, label-free, no model
forward on real data; record + review. Do not use HTCondor co-residence in place of Ada (needs an author decision). Priority: after the A3 environment
check `compute/20261130-04` (now unblocked — local handed the exact command).
