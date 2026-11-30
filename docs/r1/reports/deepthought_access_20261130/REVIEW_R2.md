# Independent review — deepthought access record (compute/20261130-17, re-review)

**Tip reviewed:** `7fd8b2206c4c0d9e2336b1ed6b52f71d03e60753`, branch
`compute-20261130-17-deepthought-access`; `origin/compute-20261130-17-deepthought-access` is at the
same tip, and the worktree is clean.
**Base:** `origin/main` `09c327977fd91a5d67409a6c206bc9aad95fbbcf`; `git merge-base HEAD <base>` is
the base, so the base is an ancestor of the tip.

## Checks run

- `git rev-parse HEAD`, `git log --oneline -4`, `git diff --stat/--name-status 09c327977..7fd8b2206`,
  `git diff --check` for both ranges, `git merge-base --is-ancestor`, `git status --porcelain`.
- Read `RECORD.md`, `COMMANDS.md`, `REVIEW.md`, `SHA256SUMS.txt`, and all 18 files under `captures/`;
  read the task card on `origin/coord/coordinator`.
- Recomputed `shasum -a 256 -c SHA256SUMS.txt` in the worktree **and** from a clean `git archive HEAD`
  checkout: all 20 entries `OK` in both.
- Confirmed `cotenancy.log`, `watch.log` and `condcheck_run.log` are tracked (`git ls-files`), despite
  `*.log` in `.gitignore`; they are present in the archive and their hashes verify.
- Recomputed every `free_for_others` sample from the six committed JSONL records; compared the new log
  against the first record (`git show 2ffa1701a:...`) and the old values used in the first record's table.
- Read `D3_PREDECLARATION_DRAFT_20261129_R7.md` §12/§13 items 18/25, `D3A_P8_HOST_20261128.md` and its
  review/re-check, `D3_G6_AUDIT_20261127.md`, `reports/20261127-14-g1-adapter-and-g6.md`,
  `reports/20261130-19-round-g5-d3a.md`.
- Inventoried launchers: `git ls-tree`/`git grep` on `origin/main` and recent refs; read
  `r1/c3/d3/audit.py`, `r1/c3/d3/hpo_runner.py`, `r1/scripts/d3_smoke_engineering.py`,
  `r1/c3/d3/launch*.py`; listed `tasks/compute/` on the coordinator branch.
- Compared the record's run-history table to `watch.log`; checked `perms.txt` modes/sizes against the
  committed `ssh_rc`/`watch.sh`; checked the sftp capture's 995-byte `watch.log` against `head -12` of
  the committed log; read the decisive SSH trace lines, variants and sftp capture.

## Status of the first review's findings

| First-review finding | Status at this tip |
|---|---|
| **F1 (blocking)** — free_for_others used a 16-worker offset with 0 workers | **Fixed.** See below. |
| F2 (minor) — 15:21 figures uncaptured; provenance gaps | **Partially fixed.** 15:21 figures removed from the table; watch history disclosed. Residual uncaptured claims remain (F2 below). |
| F3 (minor) — four B2-GO conditions not fully captured | **Fixed.** `env.txt` now has Python 3.13.15/`version_rc=0`; `harness.txt` has an empty `git status --porcelain`; `authority.txt` explicitly declares P8 inheritance for package versions, authority files and worker-runtime probe. |
| F4 (minor) — SSH/SFTP claims stronger than the single trace | **Mostly fixed.** `ssh_variants.txt` and `sftp_check.txt` are committed; the `within ~2s` wording is gone. Residual overclaims remain (F4 below). |
| F5 (minor) — run history and hook risk not disclosed | **Mostly fixed.** All four starts/exits are disclosed; `perms.txt` added; "one-shot overall" corrected. The removal trigger remains contingent (F5 below). |
| F6 (minor) — smoke driver unnamed; narrow inventory | **Fixed.** `COMMANDS.md` names `d3_smoke_engineering.py`, explains ENGINEERING_ONLY/seed refusal, and reports the actual `git grep` output. |
| F7 (minor) — §13 item 25 cited for tier-E | **Fixed.** Record cites §13 item 18 and the paragraph after §12; item 25 is correctly identified as `last_improving_run`. "No G6 audit-launcher task card" wording is now used. |

## Findings

### F1 — FIXED (was blocking): the free-core evidence is now correct, committed, and internally consistent

`captures/condcheck.sh` no longer hard-codes 16: it reads `CPUS`/`OUR_WORKERS` (default 0) and computes
`free = cpus - max(0.0, load1 - workers)`; every cotenancy record carries `cpus`, `our_workers`,
`load1`, `free_for_others` and `ok`. Recomputed from `captures/cotenancy.log`:

| utc | load1 | free = 40 − load1 | ok |
|---|---:|---:|---|
| 16:04:14 | 26.04 | 13.96 | true |
| 16:04:19 | 25.95 | 14.05 | true |
| 16:04:24 | 25.88 | 14.12 | true |
| 16:04:29 | 25.81 | 14.19 | true |
| 16:04:34 | 25.74 | 14.26 | true |
| 16:04:39 | 25.60 | 14.40 | true |

Every value matches exactly; the minimum is 13.96, so all `ok` follow from `free >= 10`. The first
record's `29.32`/`33.89–34.77` are gone from the condition table and are correctly described as 16
cores too high (corrected values would be 13.32 and 17.89–18.77, all still ≥10); the fresh samples are
13.96–14.40. The ≥10 PASS therefore survives. `cotenancy.log`, `watch.log` and `condcheck_run.log` are
tracked and verify from a clean `git archive`; `SHA256SUMS.txt` was regenerated and all 20 entries
verify.

### F2 — MINOR: residual uncaptured provenance in §1/§2

The fix removed the old 15:21 load/memory figures, but several claims still have no committed capture:

- §1 still asserts the 15:32Z `D`-state processes (two `conda`, one `python3`), the 90 s import timeout
  at that time, and "cleared by 15:34Z". The old 15:31 capture that showed the `D` processes was
  replaced by the 16:00 capture; the current captures do not contain the 15:32/15:34 observations.
- §1 still gives stale-session details not present in `processes.txt`: `sshd: dwong@notty`, "since 29
  Nov 04:36", "34 d", `feed_loop.sh`, "fake llama server". The committed capture has only pid/state/comm
  (`sshd`, `bash`, `python3`).
- The local-cause table contains uncaptured checks/numbers: `/usr/bin/ssh`, "no `BASH_ENV`", "`bash -c`
  starts in 0.05 s", `SELINUX=disabled`, empty `/etc/security/namespace.conf`, `pids.current 103 of
  3,298,004`, "memory usage 8.2 GB with no limit". Only `MemAvailable` is in `snapshot.txt`.
- `run.sh` is not committed, so the "read-only engineering condition check" character of the four
  `run.sh` starts is asserted rather than directly auditable; only their outputs (`snapshot`,
  `processes`, `env`, `harness`, `authority`, `cotenancy`, `perms`) are committed.

These are provenance/strictness gaps, not contradictions of the core PASS.

### F3 — MINOR: the warm-import probe is mislabelled as inherited from P8

The condition table says "warm-import probe inherited from P8 (numpy 3.04 s, pandas 6.74 s, sklearn
29.14 s, scipy 1.05 s)", while §1 correctly cites `captures/import_probe.txt`. That file is this
round's measurement (`start 2026-11-30T15:27:33Z`, `done 15:28:15Z`), not P8's. The numbers are
captured, so this is stronger than inherited; the label is simply wrong. Relatedly, "the package
versions in §3 are inherited from P8" refers to versions that are listed in `COMMANDS.md`, not in the
RECORD §3 table, and the "16:03Z" cold-import time is inferred from the 180 s timeout plus the run
start rather than recorded in `env.txt`.

### F4 — MINOR: residual SSH/SFTP overclaims

`ssh_exec_verbose.txt` supports the three decisive facts (publickey authentication, `exec request
accepted on channel 0`, `channel 0: read failed ... Broken pipe`) and ends with `Killed by signal 15.`;
`ssh_variants.txt` supports six 12 s variants with `rc=124`, and `sftp_check.txt` supports `ls`/`get`
with `rc=0`. But:

- The record says the trace "was taken at 15:24–15:34Z"; the trace has no timestamps, and no committed
  capture records that interval. The 16:00–16:01 re-probe is supported by the variants/sftp captures.
- "SSH exec stalls are host-side session resets" and "The failure is in the host's sshd/session path"
  remain inferences; the record does caveat that no server log is readable, but the heading/sentence
  still state the host-side cause more strongly than the client-only evidence proves.
- "`sftp` to the same host, address and address family works" is not shown: `sftp_check.txt` records
  the commands/rc but not the address or address family.
- "`run.pid`/`watch.log` are readable over SFTP" and "no controlling terminal" are not both captured;
  only `watch.log` readability is shown.
- "`ControlMaster=no`, `ControlPath=none` in every probe" is shown in the trace's command line, but
  `ssh_variants.txt` does not show the full command lines for the six variants.

### F5 — MINOR: the `~/.ssh/rc` removal is contingent, not truly scheduled

The record says the mechanism is "temporary and its removal is scheduled, not open-ended", but the
trigger is "after the audit `GO` is consumed and `run.pid` is recorded". The audit is expressly blocked,
with no time limit, on the missing launcher, so the hook can persist indefinitely; "not open-ended"
overstates the position. The removal check (`test ! -e /home/dwong/.ssh/rc`) is a future check, not a
committed capture. Also, `perms.txt` shows `~/.ssh/rc` mtime `Nov 30 16:24` server-local (15:24Z, CET),
which postdates `watch_start` 15:20:13Z; the capture set therefore does not establish that the rc
started the first watcher (the mechanism is plausible, but the start provenance is not captured).

### F6 — MINOR: `git diff --check` for the full branch is not clean

`git diff --check 09c327977..7fd8b2206` returns `rc=2` with 324 trailing-whitespace warnings—one per
line of `captures/ssh_exec_verbose.txt`, which has CRLF line endings (`file`: "with CRLF line
terminators"). The fix commit itself (`2ffa1701a..7fd8b2206`) is clean, so this was introduced by the
first record's raw capture, not by the fix. It is a hygiene issue in a raw trace, not a data problem,
but the requested check is not clean as delivered.

### F7 — MINOR: §4 production-status counting/wording

The earlier 14:30Z report uses 1-based chunk numbering ("35/49 finalized; current chunk 36"). The
record says "38/49 chunks finalized at 15:39:28Z, with chunk 38 ... running since 15:39:28Z": if chunk
38 is running, the finalized count should be 37; if 38 are finalized, the running chunk is 39. Also,
"The remaining chunks are `openml_sonar` and `tabular_mlp`" conflates nodes with chunks—the earlier
report calls them the remaining nodes. The central projection "~22:00Z" is consistent with the earlier
report's 22:13Z.

### F8 — MINOR: uncaptured standing-work status

The §5 G.5 figure "950 / 1,040 rows at ~16:01Z" and the §7 "882 campaign `snapshots/` (≈28 KB each)"
are not in this record's captures. The 882 count is independently supported by the coordinator reports
("49 chunks = 7 arms × 7 nodes × 1 repetition; 882 campaigns"), and 950/1040 is plausible against the
earlier 14:30Z 551/1040 with ETA ~16:25Z, but neither is captured here. This is context, not
condition-table evidence.

## Conclusion

The blocking F1 defect is fully fixed: the 16-core offset is gone, the corrected script and
`cotenancy.log` are committed, the six samples recompute exactly, all `ok` flags follow from
`free >= 10`, the first record's overstated values are replaced, and the ≥10 PASS survives. The
report-directory-only scope, the tracked log captures, the clean-archive `SHA256SUMS` verification, the
run-history disclosure, the permissions, the launcher-absence claim and the correct §13 citation all
check out. The audit is expressly stated to be blocked on the missing G6 production launcher and is not
claimed to have started; no label/evaluation read is claimed or captured.

The remaining items are non-blocking provenance, wording and hygiene minors (residual uncaptured §1/§2
claims, the warm-import mislabel, residual SSH/SFTP overclaims, the contingent hook removal, CRLF
whitespace in the raw trace, the §4 counting wording, and uncaptured standing status). They do not
change the conclusion.

FINAL VERDICT: ACCEPTED WITH MINORS @ 7fd8b2206c4c0d9e2336b1ed6b52f71d03e60753
