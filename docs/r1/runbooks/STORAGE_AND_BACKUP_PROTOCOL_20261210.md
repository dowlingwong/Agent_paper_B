# Storage and backup protocol for the Mac workers (10 Dec 2026)

**Status.** Adopted by the author on 10 Dec 2026. Requested by the author on 10 Dec 2026 ("本地worker一些垃圾文件不要存本地/用完后删掉。只有运行后原始结果，ledger和重要的analysis留下。这些重要的结果，在我的nvme外接硬盘上，还要备份一份").
Applies to every worker on the Mac (Local, Writer, the Mac side of Compute) and to the coordinator. Remote hosts keep their own
run directories under the signed notes; this protocol covers what lands on the Mac and the external backup.

## 1. Two classes of files

| Class | What it is | Where it lives | Lifetime |
|---|---|---|---|
| **Evidence** | (a) raw run results: sealed run/campaign outputs, `SHA256SUMS`, receipts, FREEZE/COMPLETE/STOP files; (b) ledgers: campaign and call ledgers, journals, retry/infra ledgers, spend ledgers; (c) important analysis: frozen-analysis outputs, `results.json`/`analysis.json`, author tables, chain-check receipts, review records | small, value-free items are committed to git under `docs/r1/reports/...`; anything else goes to the Mac evidence store `~/PaperB_evidence/<YYYYMMDD>/<task-id>/` with its own `SHA256SUMS` | kept; backed up (§3) |
| **Scratch** | worktrees and clones, review/inspect checkouts, pytest basetemps, build products, caches, downloaded copies, intermediate files, non-evidence logs | only `agent_paper_B-workers/<role>/.scratch/` (one dir per role) | deleted when the task branch or review is pushed, and at the latest at the end of the round |

Nothing outside these two places. No new top-level directories in `agent_paper_B-workers/`, no `.local-round/`, `.worktrees/`, `.wt-*`
or `_to_delete/` side directories. Values covered by the label/test/evaluation boundaries are never copied to the Mac unless a signed
note says so.

## 2. Worker rules

1. Create scratch only under your `.scratch/`; record each worktree you create in the round log.
2. After pushing a task or review branch, remove its worktree with `git worktree remove` and its scratch files.
3. Before ending a round: remove every clean + pushed worktree you created and all other scratch; list anything you keep and why.
4. Evidence that is not in git: write it to `~/PaperB_evidence/<YYYYMMDD>/<task-id>/` with a `SHA256SUMS`, and name the path and the
   manifest hash in the report under `Evidence:`.
5. Never delete another role's files, anything with uncommitted or unpushed work, or anything under the evidence store; report it.
6. Never use `rm -rf` on a path you did not create in this round; use `git worktree remove` for worktrees.

## 3. Backup to the external drive

- Target: the author's external NVMe SSD, `/Volumes/mac_mini_backup/paperb_evidence/` (confirmed by the author, 10 Dec 2026: "协议按草稿执行，备份到 /Volumes/mac_mini_backup/paperb_evidence/").
- The coordinator runs `rsync -a` (never `--delete`) from `~/PaperB_evidence/` to the target once a day and after each sealed run,
  then verifies every `SHA256SUMS` on the drive and records the date, file count and bytes in STATE.md.
- Git evidence is backed up by a `git bundle` of `main` and the coord branches to the same drive once a day.
- If the drive is not mounted, the coordinator records "backup pending" and retries the next round; no worker writes to the drive.

## 4. Monitoring

The coordinator reports once a day: registered worktree count, size of each role's `.scratch/`, free disk on the Mac, and the last
backup. Free disk under 50 GiB or a `.scratch/` over 20 GiB triggers a cleanup round.
