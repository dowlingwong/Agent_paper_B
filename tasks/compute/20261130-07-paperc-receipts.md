# compute/20261130-07 — Paper C (a)/(b): live receipts for the joint signature packet (label-free; nothing launched)

Local's handoff (`reports/20261130-13-paperc-notes-complete.md` on `coord/local`, drafts merged at `main` `449f0f811`) lists two receipts:
(1) **deepthought CPU windows** for (a) and (b): reconcile Paper B's dispatch, job journal and live occupancy; observation time, affinity width, free CPUs
after allocation, parent and fresh scratch/output paths, `df -Pk` and `df -Pi` on them; confirm (a)'s runtime `fdf2fbf3…` and 16 workers, (b)'s worker
fingerprint and one-root concurrency. (2) **(b) proposer binding** on a spare RTX 6000 Ada (`ucrtasl`, `zli538`): dispatch and lease snapshot, GPU UUID,
lease path, ports, attempt names, GGUF and server binary digests, exact argv, loopback forward to deepthought, `cache_prompt=false`, D26 seed behaviour,
and the revalidation checks. **Paper B priority (R1-PAPERC-30NOV-DECISIONS):** if G.5, D.3a/D.3b, P.4 or the arms need the CPUs or the card, report the
dependency and start nothing. No Paper C job, no server left running. Record + review; report on `coord/compute`. Priority: after the standing G.5/D.3a
monitoring; desk-sized.
