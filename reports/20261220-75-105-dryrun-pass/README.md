# compute/20261219-75 add. 105 item 1 — Ada CPU-only dry run at 59629ee80: PASS 14/14

- **Task:** compute/20261219-75, addendum 105 item 1 (required by the Coordinator before any GPU proof).
- **Code:** production modules byte-identical to **59629ee80** (Local ACCEPT, -80 add. 34–36). The only new code is the
  dry-run driver and its tests: **d46890f54d41895fd44a0cdb941400248fd3987c** on `compute-20261219-75-b4f-launch-binding`
  (parent 59629ee80; `tools/b4f_cgroup_dryrun.py --suite add105`, `r1/tests/test_b4f_containment_cgroup.py`).
  `make_launch.py` re-reads each bundled file from both commits: identical for `r1/c3/b4f_containment.py`,
  `tools/b4f_containment_watchdog.py`, `tools/b4f_injob_sentinel.py`, `tools/b4f_contained_launch.py`, `r1/__init__.py`,
  `r1/c3/__init__.py`; only `tools/b4f_cgroup_dryrun.py` differs.
- **Job:** Ada (host `ucrtasl`, kernel 5.15.0-151), tmux `pbc-20261220-75-r169-dr-d46890f54`, pane 3260444, started
  2026-12-20T08:49:38Z, `status pass`, session gone at the 08:54:56Z read; no leftover `b4f-lane-*` scope and no process
  of the job left. CPU only (`CUDA_VISIBLE_DEVICES=""`), no card, no lease. Journal intent → submitted recorded.
- **Bundle:** `deploy.tgz` sha256 `bbb761ac89705f44e87ae841ef0c7c94b18b56fe4f6fd01d6f6f27b5d85a46c9` (26,453 B), transferred once,
  digest verified before unpacking into the private job directory on Ada local storage `/data1` (members checked for
  absolute paths and `..`), `manifest` verified (`sha256sum -c`) in the job before running. Storage before/after: `storage.txt`
  (/data1 459 GB free, inodes 11 % used).
- **Driver:** in its own delegated user scope (`systemd-run --user --scope -p Delegate=yes --unit=<key>`); path 2 and the
  both-path runs start through `launch_contained` in their own `b4f-lane-<digest16>` scope (the driver is outside it).
- **Span:** the priced `control_120`: R = 120 s, T = 95 s, F = t0 + 99 s.
- **summary.json** sha256 `85d20e0f070643933f741772e2b9c61fbd7fa77b3a32f392295e626dec19337c` (Ada `sha256sum`, re-verified after transfer).

## Results (same evidence format as r160: per-run checks, timelines, driver re-read of the job sub-cgroup)

| Path | Variant | What it proves | Checks | Timeline (s vs F) / key value |
|---|---|---|---|---|
| in_job (path 1 alone) | deadline | hostile tree (TERM-ignoring child + grandchild, double-fork + `setsid` daemon), host hangs to F | 16/16 | TERM +0.078, gone +3.349, release +3.376, settled +3.377, within R |
| in_job | host_kill | host SIGKILL once the tree is up | 14/14 | reason host_exit, TERM −98.74, gone −95.495 |
| in_job | fork_worker | **N18**: a forked worker holds a dup of the control fd (no EOF possible); fire from the start-identity watch; at-fork close shown on a second worker | 17/17 | fired **0.110 s** after host death; worker held dup = True; at-fork closed ctl = True |
| in_job | disarm_live_tree | **N19**: disarm with a live tree fires instead of standing down | 16/16 | reason `disarm_tree_alive`, `alive_at_disarm` recorded, no `disarmed` record |
| in_job | disarm_clean | control: disarm with no live member stands down, nothing fires | 10/10 | `disarmed.in_job.json` with ≥ 3 empty scans; no settlement, no release |
| in_job | nonleader_host | **N19**: host not its own session leader; foreign session leader outside the job cgroup | 18/18 | `session_rule` false; bystander survived, outside the job cgroup |
| in_job | dead_claimant | **N20**: `release.claim` of a dead claimant; one O_EXCL takeover; one release | 17/17 | `release.takeover` names the dead pid; release run by the taker; marker written once |
| external (path 2 alone) | deadline | as above, via `launch_contained` | 19/19 | TERM +0.066, gone +3.343, release +3.376, settled +3.377, within R |
| external | host_kill | leader SIGKILL | 17/17 | reason leader_exit |
| external | fork_worker | forked TERM-ignoring workers, leader SIGKILL | 18/18 | fired 0.307 s after leader death |
| external | leader_exit_live_tree | leader exits 0 leaving its tree | 18/18 | reason leader_exit, leader rc 0, tree gone |
| external | dead_claimant | **N20** on path 2 | 20/20 | takeover once, one release |
| both paths | sh_true | **N21**: `sh -c '…; true'` refused at arming | 17/17 | host `arm_refused … N21: …`; path 1 never armed; path 2 settled leader_exit, one release, `ok` false (F4) |
| both paths | sh_exec | **N21**: `sh -c 'exec …'` arms (host = leader path 2 spawned) | 17/17 | both paths settled (host_exit / leader_exit), exactly one release record |

Every run: `cgroup.kill` ok, job subtree empty at settlement and on the driver's fresh re-read (or the scope removed after
a settlement that recorded it empty), every recorded pid gone, exactly one release, the other path untouched (single-path
runs), and **production admission refuses the proof plan** (single-path runs).

**Linux execution of the post-r160 code** (Local: NOT VERIFIED): the start-identity host watch (fork_worker, 0.110 s) and the
cgroup scan at disarm (disarm_live_tree fires, disarm_clean stands down) now ran on Ada's kernel.

## Tests (Tier 2)
- Affected: `r1/tests/test_b4f_containment_cgroup.py` 15 pass, 2 skip (Ada-only) — `aff169.log`.
- Full b4f suite on the final code d46890f54: **595 pass, 3 skip** (Ada/Linux-only) — `b4f-all169.log`.
- Mac smoke of the whole suite (no cgroup, t27): all N18–N21 checks true; only the setsid daemon survived on the Mac (the known
  F3 Mac gap, no subreaper), which the Ada cgroup closes. Not evidence; driver check only.

## Ledger (add. 105 item 2)
`reports/b4f-engineering-ledger/b4f-engineering-ledger.json`: spent since the cap was set **3,024 GPU-s = 0.84 GPU-h** (seven A100
attempts 760388.0–760398.0 on c03-001-175), no other §4F engineering GPU job; balance against **64.012778 GPU-h** =
**227,422 GPU-s = 63.172778 GPU-h**, of which the proof increment 63,228 GPU-s is undebited (planned sum of R exactly 63,228, no
retry room) and 45.609445 GPU-h stays reserved for the pre-increment quote lines.

## Next
Proof request 1 (T = 95, path in_job alone) follows as its own commit; nothing is submitted before the matching
Coordinator receipt `reports/20261220-proof-receipts/proof-1.txt`.

wait: none (no running job; the r169 dry run ended)
