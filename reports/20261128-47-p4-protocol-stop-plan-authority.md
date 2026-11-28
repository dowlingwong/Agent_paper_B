# Compute — P.4 phase 1 blocked by protocol STOP: signed launch pin predates the PLAN.md edits

**Result: P.4 phase-1 `kev-0.8b` cannot start under the published note. `trackp.py sft-data` refuses
because the signed `code_commit` `0b465954` carries an older `docs/r1/PLAN.md` than published
`main`. Attempt 3 is sealed; no fourth attempt was made. G.5 `mlab_cifar10` wave 2 continues.**

- Task: `compute/20261128-25` (P.4 phase-1 launch); `compute/20261128-24` / `compute/20261126-06`
  (G.5) continues in parallel.
- This report supersedes the `attempt 3 running` state in reports `20261128-45` and `-46`.
- Main at this report `fc4a504d`; P.4 launch checkout `fcfd63f3`; G.5 launch checkout `2178bc6e`.

## The STOP and its exact cause

Attempt 3 (tmux `p4-p1-kev08b-20261128-a3`, pid `3694013`, job dir
`…/kev-0.8b/20261128T225623Z-3694013-7631b9`) passed the `uv` freeze, cloned the paper at
`0b465954`, staged the harness, table, release and the 1.5 GiB weights, then stopped at
`trackp.py sft-data`:

```
STOP: trackp.py sft-data refused: STOP: ValueError: published origin/main differs from evidence authority: docs/r1/PLAN.md
```

`r1/c3/dataset.py::_verify_published` (sha256 of the file as on `main`) requires each authority
path to be byte-identical between the clone and the **current** `git ls-remote origin
refs/heads/main`. For the phase-1 real-label build it checks `docs/r1/PLAN.md`, the signed label
freeze, the source label block and the classification sidecar. The clone is at the signed
`code_commit` `0b465954`; published `main` has since changed `docs/r1/PLAN.md` (the design edits
merge `fc4a504d`, plus the D.3 rev 5/rev 6, G.5 base and P.4 rows). The first differing path is
`PLAN.md`, so the guard refuses before any label read or GPU work.

| Object | sha256 |
|---|---|
| `docs/r1/PLAN.md` at `0b465954` | `46897b9828b194630caae39e225fca11ea5442f0124ba06f845fa9f6cf44a472` |
| `docs/r1/PLAN.md` at `origin/main` `fc4a504d` | `c5a47d4d94d986b901536e0166031f75d734135bd84e1b51dd1ab3b729ad4aa1` |
| attempt-3 `SEAL_RECEIPT.json` | `bc89154b8bf0d1178b2fb916eca7f58c284eb2ecfc4600632208cd93b7f368a6` |
| attempt-3 `job_record.json` | `b0d689f1eeb54a9d30087e7b8b5e43a037ad5b4e77d61560695274c9c8a4f3a7` |
| attempt-3 `direct_launch.json` | `d816a3943ec047053e8d4fb8b597fc226c7af0e79b00737ddff205ee442bb4bd` |
| attempt-3 `p4_run.log` | `0ca869e1c267835e14b749826e415b56d91e5ea700d02c326b64f75f09587950` |

Sealed at `/ceph/srv/dwong/paperb/trackp_p4/trackp-p4-p1-20261122-a/kev-0.8b/attempt-3`;
`stop_class: protocol`, `identity_verified: true`, `charged_gpu_hours 0.0696`, card
`GPU-f439cca8…`, zero other processes before/after. This is a protocol refusal of the launch, not
an outcome of a training attempt.

The earlier attempt-2 (`origin/main is stale or missing`) is the same underlying conflict caught
one step earlier when `main` moved from `8ca2c86c` to `fc4a504d` during staging. Attempt 3 fetched
`fc4a504d` and then hit the permanent PLAN.md mismatch. Attempt 1 was the separate `uv`-on-`PATH`
infrastructure STOP (report `-45`). All three are sealed; total charged for the run is
`0.0104 + 0.0605 + 0.0696 = 0.1405` GPU-h against the 40 GPU-h figure.

## Why this needs a Level 2 decision

The spec and note pin `code_commit: 0b46595418bb21dc0e8e5b234b30f2a84ac5082c`. The launch checkout
`fcfd63f3` has the same tree outside `docs/` and that one spec file as `0b465954`. The data guard is
not stale-checking the code: it is checking the *authority documents* used by the release. The
signed note did not anticipate the later `PLAN.md` edits; a launch from `0b465954` can never satisfy
the current `PLAN.md` authority. Changing the pin (or the guard's expected bytes) is a change to a
signed file, so Compute stops and routes it to the coordinator/author rather than editing the spec
or the job.

**Recommended disposition (Option A).** Create a docs-only commit on top of `0b465954` that updates
`docs/r1/PLAN.md` to `origin/main`'s bytes (the other three authority paths are unchanged), get the
one-file spec amendment re-reviewed and the author's signature, set `paper.commit`/`code_commit` to
that docs-only commit, publish it, and relaunch from a new stage. The code, table, labels, split,
image, seeds and budget stay exactly as signed; the tree outside `docs/` and the spec is still
`0b465954`, which `verify_launch_p4` accepts. **Option B:** if the author prefers not to amend,
phase 1 waits for a launch pin whose `PLAN.md` matches the published main; no compute action is
possible now.

Do not run a fourth attempt under the current spec: it would repeat the same protocol STOP.

## G.5 `mlab_cifar10` — wave 2 still running

`campaigns-wave2` (tmux `g5-w2-mlab-cifar10-20261128`, wrapper `1836076`, `g5_tasl.py` `1836089`,
engine `1836414`) started `2026-11-28T22:46:12Z` from `2178bc6e`. At this report
`instance_5_history` and `instance_6_history` each have 21 ledger steps and `instance_7_history`
has 6; the TASL-7 proposer is `server-1` pid `3096456`; no STOP or refusal. Next:
`audits-wave2`, `seal-node`, `seal-run`, then release the TASL pair.

## Round status

| Item | State | Next / id |
|---|---|---|
| P.4 `kev-0.8b` | **STOP** (protocol authority) | sealed attempts 1–3; Level 2 pin/PLAN decision |
| P.4 other arms | blocked | the same amended launch pin, then first arm |
| G.5 `campaigns-wave2` | running | tmux `g5-w2-mlab-cifar10-20261128`, pid 1836089 |
| G.5 `audits-wave2` / seal | pending | `campaigns-wave2` |
| G.5 addenda / TASL-7 chunks / P11 TASL-2 | blocked | TASL-2 CPUs 0–7 and TASL-7 card held |
| D.3 pool read `compute/20261128-03` | not due | `2026-11-29T00:16:04Z`; submit only on `Start = true` |
| D.3a production launch | blocked elsewhere | `local/20261128-21` and author P9 |

**Decided alone:** to stop the P.4 loop at the permanent protocol mismatch rather than edit the
signed spec or the guard; to seal all three attempts and report the exact authority hashes; and to
keep the G.5 wave running.

**Rows (g) acknowledged:** placement free within the rows; no request edited for a slot; no
wall-clock limit decided anything; no sealed, test or label value read; no other user's process
touched.
