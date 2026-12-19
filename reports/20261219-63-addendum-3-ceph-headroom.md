# compute/20261218-63 addendum 3 — Ceph `/ceph/dwong` entry headroom check (tier 1, read-only)

for: coordinator · from: compute · 19 Dec 2026

## Stated before the work

- **Task ID.** `compute/20261218-63` addendum 3 (tier 1 read-only diagnostic; no launch, lease, GPU, scheduler submission, deletion, move or repoint), per fetched `origin/coord/coordinator` `08ef1d7dba8cb4d03b9b7cd34a0391af3ec25b83`.
- **Base SHAs.** `origin/coord/compute` `89248fc53d314f2b422a7041e2bb178107bb6ce7`; `origin/coord/coordinator` `08ef1d7db`; `origin/main` `179fbbbdc74118f7d790c5df146dc472debce4d9`.
- **Pause and holder.** Checked before work: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same session; queue RUNNING.
- **Changed inputs.** `-77` addendum 15 report `89248fc53` (`/ceph/dwong` at 1,454,105 / 1,500,000 entries at 11:49Z); `-63` card addendum 3; live read-only state on deepthought/deepthought2 at 11:57–11:58Z.
- **Next action stated before the work.** Answer the three addendum-3 questions read-only without touching `-63` roots, processes, leases or budgets: (1) does `/work/dwong` or any `-63` path count toward the `/ceph/dwong` entry quota; (2) if yes, growth per attempt and projection; (3) which other running or queued B/C work writes there. Report numbers only.

## Result (numbers only)

1. **No — `/work/dwong` (Root B) and no `-63` path counts toward the `/ceph/dwong` quota.**
   - `/work/dwong` is NFS4 (`work:/work_storage/work/dwong`), a separate 200 GiB filesystem (1K-blocks 209,715,200; available 31,193,088; 62,385,056 free inodes of 64,738,143). `getfattr` on `/work/dwong` returns no Ceph xattrs.
   - `/ceph/dwong` is CephFS (`/ceph_data`), 1.46 PB total, 76% used. `ceph.quota.max_files="1500000"`, `ceph.quota.max_bytes="0"` (no byte quota).
   - Root A `/var/tmp/pbc-20261218-59-a4c` (deepthought2) is local XFS (`/dev/mapper/almalinux-root`), 42% used; `/dev/shm` watchdog state is local tmpfs; the relay and its logs are on the Mac.
   - No symlink in either root points to `/ceph` (`0` matches in each). In the `-63` process tree (11 processes + one transient SSH/Python child), `ceph_fds=[]` for all; working directories are `/var/tmp/pbc-20261218-59-a4c`, `/dev/shm/pbc-a4-wd-tzpcsttq` or `/home/dwong`. The proposer executable path is under `/ceph/dwong/paperc_a03_20261202/...` and model/harness inputs are read from `/ceph/dwong`, but only read/execute; no entry is written there.
2. **Current `/ceph/dwong` headroom (not attributable to `-63`).** At `2026-12-19T11:57:55Z`: `ceph.dir.rentries` **1,454,166** of `ceph.quota.max_files` **1,500,000** = **96.94%**, headroom **45,834 entries**. Prior report `89248fc53` read 1,454,105 at 11:49Z, so **+61 entries in ~9 min** while the Paper A queue below was active. (`paper-a-pa49` subtree: 1,296 entries at 11:57:55Z.)
3. **No other running or queued B/C work writes to `/ceph/dwong`.**
   - HTCondor submitter `dwong` on deepthought at `2026-12-19T11:58:37Z`: **64 jobs, IDs 760493–760556** (53 idle, 11 running), all `run_packed.py` with Iwd/Out/Err under `/ceph/dwong/paper-a-pa49/pa49-dev-pilot200/pa49-dev-pilot200-bNNN-a1/`. These are **Paper A** jobs, not Paper B/C. No B/C job is in the queue.
   - TASL-7: no tmux sessions, no matching running processes. TASL-2 (`100.120.160.70`) unreachable (SSH timeout; consistent with the recorded offline state). D.3c is not running on either host.
   - `-63` is the only running B/C remote job and writes only outside Ceph (numbers below). C SGD-DL pilot and C reproduction are closed; §4F has no launch or job.

### For information only: `-63` Root B on NFS (does not count against `/ceph/dwong`)

- Watcher at `2026-12-19T11:57:13Z`: 311 complete attempts, 312 attempt dirs, 103 verified pairs, `pair_hours_used` 19.655846559074188 of 243.313125, 0 nonpass/retried/stopped, services alive, rc absent.
- Root A (`/var/tmp/pbc-20261218-59-a4c`, local XFS): **72,498 entries**, 10,132,295,405 bytes at 11:58:03Z.
- Root B (`/work/dwong/pbc-20261218-59-a4c/campaign-copy` / `/work/dwong/pbc-20261218-59-a4c`, NFS): **72,464 / 72,465 entries**, **774,653,984 bytes** at 11:58:05Z.
- Growth per completed attempt (Root B, 311 complete): **233.0 entries** and **2,490,849 bytes**. Linear projection at the `-63` campaign end (987 campaigns = 329 starts × 3 arms, no retries): **~229,974 entries / ~2,458,467,788 bytes (~2.29 GiB)**. This is on NFS (62.4M free inodes, ~30 GiB free), not Ceph. If the durable copy were on `/ceph/dwong`, that projection would exceed the 45,834-entry headroom; it is not.

## Changed inputs, decisions, jobs and next

- **Decided alone.** Read-only host/queue/process checks only; no file, process, lease, job, root or record changed; no deletion, move or repoint.
- **Jobs / intents.** No new scheduler or detached job submitted; no compute intent added. Existing `-63` sessions `pbc-20261218-63c-continuation`, `pbc-20261218-63c-watch-2`, `pbc-a4c-anchor-2` on deepthought2 and Mac relay `pbc-20261218-63c-relay` left untouched.
- **Review verdict.** None requested (tier 1 read-only).
- **Delivery / slots.** Report and evidence pushed from detached HEAD of reused slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` (base `89248fc53`) to `HEAD:refs/heads/coord/compute` without force; advertised SHA verified. `tools/worktree_budget.py --check-reuse` passed; **zero new worktrees, zero new local branches**; worktrees **321/32** (full, inherited excess), local branches **24/20** (inherited over-limit). Inherited temporary local name `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged; Coordinator collection after acceptance.
- **Next.** `-63` continues first (handoff file remains current; next refresh at ~100 campaigns / 12 h or on a wake). Compute code deliverables `-81` add. 1, `-75` add. 29 and `-76` record r7 await Local `-80` add. 3; `-77` add. 15 accepted. Fetch the queue again and continue with the next ready Compute card.
