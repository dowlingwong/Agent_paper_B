# compute/20261213-20 — remote SCRATCH reclamation: remove the 22 CLEARED items (R1-REMOTE-STORAGE-PROTOCOL)

Coordinator clearance: docs/r1/reports/remote_storage_20261213/SCRATCH_CLEARANCE.md on main (merge of coord-20261213-scratch-clearance 5637488c;
sha256 b171bf73…): 22 CLEARED (106.69 GB: Ada 15 / 84.48, TASL-2 2 / 0.15, TASL-7 1, deepthought 4 / 22.06), 40 HOLD. Remove ONLY the CLEARED
rows, one at a time, per protocol §3: immediately before each removal check no open files under the path (lsof +D or equivalent), no symlink
anywhere in our trees pointing into it, and `git worktree list` for checkouts (use `git worktree remove` for registered worktrees); caches only with
their own tool (`conda clean`, `pip cache purge`, `uv cache clean`) where the note says so; never sudo; never another user's file. Log path,
size, time and method per item to a Compute branch; report freed space per host (df before/after; note Ada uvcache is hardlinked into the venv,
so less is freed). Also update the inventory classes for the 30 rows the clearance reclassified (19 EVIDENCE, 10 UNKNOWN, 1 ACTIVE).
HOLD rows awaiting the author (undocumented 4 Dec offloads 42.77 + 2.26 GB; pre-R1/other-paper hf_cache, /ceph/dwong/work, dev_software) are
NOT touched. Priority: after the D.3c launch steps.
