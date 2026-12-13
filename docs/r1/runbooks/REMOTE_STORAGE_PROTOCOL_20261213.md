# Storage, backup and reclamation protocol for the remote hosts (13 Dec 2026)

**Status.** Approved by the author on 13 Dec 2026 ("证据目录永久保留，并补一份异地备份，拉回 mac_mini_backup. 远端服务器清理条例我批准"),
row R1-REMOTE-STORAGE-PROTOCOL. Companion to the Mac protocol
[STORAGE_AND_BACKUP_PROTOCOL_20261210.md](STORAGE_AND_BACKUP_PROTOCOL_20261210.md). Applies to deepthought and deepthought2 (shared
`/work`, `/ceph`), TASL-2, TASL-7 and Ada, for directories owned by our accounts only (`dwong`, `dowling`, `zli538`). Other users'
files and processes are never touched.

## 1. Classes

| Class | What it is | Rule |
|---|---|---|
| **EVIDENCE** | Sealed run and campaign directories, receipts, ledgers and journals, frozen artefacts, release roots and test/evaluation partitions, gate and C1 scenes and captures, stop scenes, anything a signed note, PLAN row or published record binds | Kept permanently on the host. A second copy is pulled to `/Volumes/mac_mini_backup/paperb_evidence/remote/<host>/<path>` with a per-file `SHA256SUMS` verified on the drive. Never deleted, moved or rewritten. |
| **ACTIVE** | Running jobs, launch staging paths, the checkout of a running or pending one-time read, leases | Untouched until the job or card closes. |
| **SCRATCH** | Old checkouts and worktrees not bound by any note, pytest and build temporaries, pip/conda/model caches we can rebuild, superseded attempt directories that no note or record cites | Reclaimed by Compute after the checks in §3. |
| **UNKNOWN** | Anything the inventory cannot classify | Treated as EVIDENCE until the coordinator classifies it. |

## 2. Off-site backup of evidence

- The coordinator pulls each EVIDENCE directory from the host to the drive with `rsync -a` (never `--delete`), then verifies every file
  against a manifest computed on the host. A directory is recorded as backed up only after verification. Record host, path, file
  count, bytes and manifest hash in `STATE.md`; repeat after each newly sealed run.
- **Sealed partitions** (test and evaluation blocks, raw label blocks under `/ceph/srv/dwong/paperb/`): copied only as an unextracted
  `tar` archive plus its hash, under `paperb_evidence/remote_sealed/` with mode `700`. No agent extracts, opens or parses them on the
  Mac; a restore goes back to the host first. One-time read procedures remain the only way their contents are used.
- Nothing is pulled that another user owns. Credentials and key files are never copied.

## 3. Reclamation of scratch

1. Compute takes a read-only inventory (size, owner, last change, class, binding citation) and reports it.
2. The coordinator checks the SCRATCH list against PLAN rows, signed notes, receipts and open cards, and marks each item cleared.
3. Compute removes only cleared items, one at a time, logging path, size and time. Use `git worktree remove` for registered
   worktrees and `conda clean`/`pip cache purge` for caches. Anything whose state is uncertain is left in place.
4. Triggers: a host's home or system disk above 85% used, `/work` below 200 GB free, or a scratch total above 50 GB per host. A
   routine reclamation round runs weekly.
5. Never reclaim EVIDENCE, ACTIVE or UNKNOWN; never touch shared system paths or other users' data; never use `sudo`.

## 4. Reporting

Daily: free space per host and per filesystem we use, the last evidence backup per host, and reclaimed bytes. A shortfall that
blocks admission (BATCH_EXECUTION §2) is reported at once.
