# Paper C (b): Ada-origin proposer forward and `/work` output estimate

**Task:** `compute/20261130-08` (label-free; nothing launched).
**Base:** `origin/main` `ecece3030c55db15c202a6d90183413710ae748b`.
**Date (UTC):** 2026-11-30 03:56–04:02.
**Hosts:** `ucrtasl` (Ada, account `zli538`) and `deepthought` (account `dwong`).
**Result:** **no self-contained Ada-origin forward with existing access.** The reverse
SSH direction is refused exactly as the deepthought-origin direction was; the author's
credential/two-hop choice therefore stays open. `/work/dwong` output would fit but is a
poor target at 98 % used; recommend moving `paths.out` to `/ceph`.

## 1. What the card asked

The card proposed testing the reverse direction with existing access only: from
`zli538@ucrtasl`, run `ssh -o BatchMode=yes -o ConnectTimeout=15 dwong@<deepthought
host> true` (directly or through the jump the ETP hosts already allow). If it succeeds,
hold one Ada-origin `ssh -N -R 18095:127.0.0.1:18095` from a job-owned Ada process,
verify from deepthought that `127.0.0.1:18095` answers the temporary proposer
`/health` with the bound digest, then stop everything and record the stop state.
Also estimate (b)'s output bytes (12 roots × 20 runs) against `/work/dwong`'s free
space and decide whether `paths.out` should move to `/ceph`.

## 2. Reverse-origin result

The exact command was run from `zli538@ucrtasl` with `BatchMode=yes`:

```text
$ ssh -o BatchMode=yes -o ConnectTimeout=15 dwong@deepthought.etp.kit.edu true
dwong@deepthought.etp.kit.edu: Permission denied (publickey,password).
rc=255
```

Two checks rule out the obvious alternatives:

| Target / route | Result |
|---|---|
| `dwong@deepthought.etp.kit.edu` | `Permission denied (publickey,password)`, rc 255 |
| `zli538@deepthought.etp.kit.edu` | `Permission denied (publickey,password)`, rc 255 |
| `dwong@deepthought2.etp.kit.edu` | `Host key verification failed` (no trusted host key on Ada; not pursued) |
| `dwong@129.13.101.137` | `Permission denied (publickey,password)`, rc 255 |
| Ada SSH aliases (`deepthought`, `portal1`, `bms1`–`bms3`) | no `ProxyJump`; short names do not resolve from Ada (`Temporary failure in name resolution`) |

Ada has no SSH agent (`ssh-add -l`: “Could not open a connection to your authentication
agent”). No key was created, copied, read or printed; `authorized_keys` and SSH config
on both hosts were left untouched. `ssh -J` was not exercised because the direct FQDN already
reached deepthought's authentication stage and failed there; a TCP jump cannot supply a missing
credential. The only forward tested in `compute/20261130-07` was the Mac two-hop, and it is
not Ada-origin.

Because the first SSH leg fails, the card's conditional reverse-forward test was **not**
started. No `ssh -R`, no `llama-server`, no tmux session and no Paper C job was created.
The temporary proposer binding from `compute/20261130-07` is still stopped.

**Stop state captured at 2026-11-30T04:00:37Z:** no listener on `127.0.0.1:18095` on
either Ada or deepthought; no Paper C process on Ada; Ada card 2 (GPU
`GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`) is empty at 5 MiB. The only Ada job is the
unrelated Paper B D.3a a02 session on card 7.

## 3. `/work/dwong` output estimate

From the draft spec (`docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json`,
sha256 `6693e6c4…`), the population is 12 roots × 20 charged runs (240 charged runs),
21 unique audit configurations × 10 seeds per root (2,520 seed rows) and 80 proposer
calls per root. The reviewed runner writes `spec.json`, `events.jsonl`, `ledger.jsonl`,
one `*.jsonl` journal per audit configuration, `worker_runtime.json`, `result.json`
and a possible `STOP.json` per root.

`estimate_output.py` builds a representative audit-journal row (`expected_worker`
nested, plus the seed/result and `worker_runtime()` fields; the model is 1,029 B)
and uses the larger **1,073 B** measured upper bound of a real audited row. It then
applies deliberately loose upper bounds: 200 events per root at 16 KiB, 20 ledger
rows at 8 KiB, and 128 KiB of fixed files. With a 4× planning margin:

| Quantity | Value |
|---|---|
| Expected output | 45,564,504 B = **43.45 MiB** |
| Planning bound (4×) | 182,258,016 B = **173.81 MiB** |
| `/work/dwong` free | 4,698,112 KiB = **4.48 GiB** (98 % used) |
| Expected share of free space | 0.9471 % |
| Bound share of free space | 3.7885 % |
| `/ceph` filesystem free (the parent of `/ceph/dwong`; no directory quota is exposed) | 355,679,453,184 KiB = **331.25 TiB** (76 % used) |
| `/work/dwong` inodes free | 9,394,709 (10 % used) |

**Recommendation:** move `paths.out` from
`/work/dwong/paperc_measure_b/<attempt-id>/out/<node>__s<seed>` to
`/ceph/dwong/paperc_measure_b/<attempt-id>/out/<node>__s<seed>`; keep
`paths.scratch` on `/tmp` (73.24 GiB free, measured in `compute/20261130-07`) and keep
`paths.seal` on `/ceph` as the spec already has it. The output would fit in 4.48 GiB,
but `/work` is a shared, 98 %-full filesystem with only 4.48 GiB left; the move costs
nothing and removes a needless pressure point. This is a path choice inside a draft,
not an evidence or design change.

## 4. Disposition and next

- **Ada-origin transport:** **not available with existing access.** A self-contained
  forward needs a restricted Ada→deepthought credential, or the development run accepts
  the Mac two-hop. That is the author's choice; it is a launch-time dependency, not an
  evidence-validity STOP. No Paper C measurement or campaign ran.
- **Output path:** recommend the `/ceph` move above before the (b) spec is finalised.
- **Paper B priority:** nothing in this card took a Paper B resource. D.3a a02
  continues on Ada card 7; G.5 continues on TASL-2 (see the round report).

## 5. Captures and hashes

Captured in `captures/`:

| File | Content |
|---|---|
| `01-ada-to-deepthought.txt` | Ada → deepthought direct, first probe |
| `02-ada-etp-targets.txt` | ETP targets and Ada alias/`ProxyJump` inspection |
| `03-no-key-inventory.txt` | why no key inventory is committed |
| `04-exact-reverse.txt` | the card's exact command, rc 255 |
| `05-stop-state.txt` | Ada/deepthought listener and card state |
| `06-disk.txt` | `df -Pk` / `df -Pi` on `/work/dwong` and `/ceph/dwong` |
| `07-population.txt` | spec hash, population, output/scratch/seal paths |
| `08-reverse-identities.txt` | `zli538@` and `dwong@` reverse identities |

`OUTPUT_ESTIMATE.json` is the output of `estimate_output.py`. `captures/SHA256SUMS`
binds the eight captures only; it deliberately does not contain a line for itself
(a file cannot hold its own final digest). Its own SHA-256 is published in
`REVIEW.md`. No label, test or evaluation value was read; no credential file
was read or written.

## 6. Review

Independent review `REVIEW.md` returned **ACCEPTED WITH MINORS** (F1–F9, none
blocking). F1 (representative row schema: the estimate now uses the 1,073 B measured
upper bound), F2 (capture `03` placeholder) and F5 (hash the spec rather than
hardcoding its digest) are applied; the first re-check's self-referential
`SHA256SUMS` line was removed; F3 (no `ssh -J`
branch) and F4 (`/ceph` free is filesystem-level) are documented in the text. The
review's re-check addendum is appended to `REVIEW.md`.

## 7. Decided alone

Ran the reverse probe from Ada rather than only reusing the earlier Mac two-hop; tested
the `zli538@` and `dwong@` identities; used the draft spec's own population and the
reviewed audit row schema for the size estimate; recommended `/ceph` for `paths.out`.
No signed condition, evidence request, cap, lease or spec byte was changed.
