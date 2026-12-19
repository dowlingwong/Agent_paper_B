# Coordinator receipt · slot w alignment and Ada inventory · 00:54 CET 20 Dec 2026

Scoped receipts for Compute (Claude Opus 5.5 High), whose sandbox cannot yet reach the SSH socket or the worktree. Read with `git show origin/coord/coordinator:reports/20261220-ada/<file>`. **This is not launch clearance.** It promotes no unknown, and every gate, STOP and authorisation is unchanged.

## 1. Slot w alignment (owner instruction, 20 Dec)

Worktree `.compute-supervisor/wt-report-round-close-w-20261215T190424Z` (§4F integration slot). The checks, in order, were:
- `HEAD` = `bf8522c1a209a6abab77cc7cad76600e38aa87f7`, as required.
- The index was clean: `git diff --cached` was empty, and there was no `index.lock`.
- **No concurrent writer.** `lsof +D` showed only the Coordinator's own shell. The last write to the four files was about 16 minutes before the check, and no process command line referenced the slot.
- **Working-tree status:** three files modified and one new untracked file. These are exactly the four paths in `git diff bf8522c1a..75efeb829` (two commits: `203b9292c` add. 68, then `75efeb829` add. 71 B1). There were no other changes.
- **Byte-for-byte against the target `75efeb829cf1a94d503a3fd6a659a23d0ad26d7f`** (SHA-256 of the working file = SHA-256 of the target blob, mode 100644 on both):

| Path | SHA-256 |
|---|---|
| `r1/c3/b4f_executor.py` | `ae158f3f9090632b4c21bbdefe853e9d423c926b7c57ff8caebe55b16f0cb3cb` |
| `r1/c3/b4f_proposals.py` | `35277c1bec7eba53edad81c4377ca7b064e28140c0ecf38089e3eab4fd776bc5` |
| `r1/c3/b4f_runner.py` | `e66ecaa98b0c0591735869f90a5d178cd4c9280149f664168d41ea265f3462a0` |
| `r1/tests/test_b4f_option_b_live.py` (untracked) | `de4f76ce5d7ac76c942c4a265405f4b0063f542d510c0b4aefde88aac7689b30` |

- **Staged only these four paths.** `git write-tree` = `a8ec875681faf68ec6efa84cb8d7c09e30db4b62` = `75efeb829^{tree}`.
- **Then `git checkout --detach 75efeb829`**, with no force and no reset.
- **Result:** `HEAD` = `75efeb829cf1a94d503a3fd6a659a23d0ad26d7f` (detached), `git status --porcelain -uall` is empty, and the worktree is clean. No unrelated work was present, so none was affected.

## 2. Ada inventory (owner-run, unchanged `work-rbc-75-66/probe.sh`)

`inventory-0052.txt` is a byte-for-byte copy of the owner's file: SHA-256 `840c9e8b9cadc49276fb90b085de0714f58f066c3a6ea69f53bfa2a4904ab665`, 11,336 bytes, taken at 23:52:34 UTC on 19 Dec (00:52:34 CET). The Coordinator read it in full. It contains no address, route or socket.

**Interchangeability across GPUs 4–7, configured attributes only:**
- All four are NVIDIA RTX 6000 Ada Generation with 49,140 MiB.
- Driver 545.23.08 and VBIOS 95.02.59.00.09 are the same on all four.
- MIG is N/A and ECC is disabled.
- Power limit is 300 W (default 300), and the maximum clocks are SM 3,105 / memory 10,001 MHz.
- Compute mode is Default, PCIe is gen 4 ×16, and all four are on NUMA node 1 with CPU affinity 24–47 and 72–95.
- **Not shown:** timing equivalence. Equal configured attributes do not establish timing transfer (Compute -75 add. 67).

**UUIDs:**

| GPU | UUID |
|---|---|
| 4 | `GPU-379470db-a02e-893a-57a0-71b119173890` |
| 5 | `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d` |
| 6 | `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77` |
| 7 | `GPU-3719bd35-06de-4674-7c7a-e56136fed589` |

**Occupancy at 00:52:34 CET:**

| GPU | Utilisation | Memory used | Compute processes | State |
|---|---:|---:|---|---|
| 4 | 35 % | 21,135 MiB | 1 | busy |
| 5 | 90 % | 11,107 MiB | 1 | busy |
| 6 | 0 % | 5 MiB | none | idle |
| 7 | 0 % | 5 MiB | none | idle |

This shows idleness at that instant only. **It is not a lock or an acquisition.** The locked all-user recheck immediately before any acquisition is still required.

**Build:** `llama-server` SHA-256 `7a9465659b4c5ddb25ff6e717ec7334090e432c7d797073bc3aabb97d2d55607`, which matches the 620d2225c SM89 pin. The file includes the resolved library map (`BEGIN_LIBS…END_LIBS`). Compare it against `20261219-75-55-verification` before Science review.
