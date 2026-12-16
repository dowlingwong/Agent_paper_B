# compute/20261216-25 — after -24 · Ada and TASL-2 are back: readiness for the §4A confirmation (tier 1, read and synthetic checks only, NO launch)

Seen by the Coordinator on 16 Dec 23:03 CET, one login each:
- **TASL-2** (`tasl2`): up 3.5 h, RTX 4090 with 23.5 GiB free, idle, `/` 247 GB free.
- **Ada** (`ada_server`, hostname `ucrtasl`): cards 0, 5 and 6 empty, card 2 nearly (46.9 GiB free); other cards in use by others. `/` is 98 % full, `/data1` 1.6 TB free. Write only under `/data1/dowling`. A Slurm job of another user runs there.

The pilot does not move: deepthought2, pins as built. This card prepares the larger stage after it.

1. **Ada lanes.** How many pairs of proposer plus sidecar fit on cards that are really free (one 48 GB card holds both, 21.6 + 8.7 GiB, or two cards)? Are the pinned files there with equal digests: GGUF, llama-server build, A5 deployment, X model, harness, worker environment and data caches? List what is missing and its size. Do not copy yet.
2. **Same decisions across hosts.** Which existing evidence shows equal A5 outputs and equal proposer outputs on Ada and L40S (D.3b receipts, -08)? If a gap is left, describe the smallest synthetic check. Do not start services in this card.
3. **Time.** Wall clock for 112, 168 and 252 starts with 2 and with 3 arms: deepthought2 alone, Ada alone, both. Both arms of a start always on the same host and pair.
4. **Kev folds stay on TASL-7.** No split over hosts in the middle of the batch.
5. **TASL-2:** no work now. CPUs 8 to 11 stay unused. D.3c stays P2.

Login rule: one connection per check, no waiting loops. Do not touch the tmux sessions `perm`, `perm2` and `talent` on Ada. Report one page.
