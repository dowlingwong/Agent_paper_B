# Compute task `compute/20261205-02` follow-up — A/A launch captures complete 25/25; signed run running

**Task ID.** `compute/20261205-02` follow-up (R1-PAPERC-AA-RESTORE-LAUNCH; second card, behind `-01`).
**Base SHA.** `origin/main` `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`; queue `origin/coord/coordinator`
`871cf45b0` ("A/A launched; capture follow-up on compute/20261205-02").
**Deliverable branch.** `compute-20261205-02-paperc-aa-launch`, tip
`5417ef2bcd857b83250b0222ef1e02a9dfadbe8c` (previous tip `6ae96e554`).

**Next action stated before the work.** Finish the `-01` round-2 fix and report it, then the `-02` capture
follow-up: force-add the two preserved launch-time captures, verify the manifest from the branch tree, and leave
the launch record for independent review.

## Result

`captures/driver.log` and `captures/preflight.out` are now force-added to the launch record (the repository
`.gitignore` covers `*.log` and `*.out`). They are the **launch-time** bytes from
`/ceph/dwong/paperc_aa_20261205/run/production-c/logs/driver.log` and
`/ceph/dwong/paperc_aa_20261205/run/production-c/captures/preflight.out`, not a later copy of the growing live log.

`sha256sum -c SHA256SUMS.launch` from `captures/` verifies **25/25** (**rc 0**) from the branch tree.

## Run status (checked on the host, 5 Dec ~19:50Z)

| Item | Value |
|---|---|
| Attempt | `20261204T0000Z-aa01` |
| tmux | `aa-restore-20261204T0000Z-aa01-c` present (`has-session` rc 0) |
| Runner | `paperc.e2_aa_run --run-signed` pid 3515121; server pid 3512901; watcher pid 3514264 |
| Output root | `/ceph/dwong/paperc_digits_e2_aa/20261204T0000Z-aa01`: `reference/`, `sealed_reference/`, `continuation/`, `selection.json` (19:42Z) |
| STOP/DEFER/FIDELITY_STOP | none found under the attempt root |
| Admission | `admission_ready.json` sha256 `1c79401d…`; preflight rc 0, `dispatch: false` |

The run continues; this report does not seal it and makes no result claim. The next round checks the tmux session,
the live driver log and the canonical output root, then seals and reports the result (per-root charges and any
`STOP`/`DEFER`/`FIDELITY_STOP`).

## Checks

| Check | Result |
|---|---|
| `sha256sum -c SHA256SUMS.launch` (captures dir) | **25/25 OK** |
| `captures/driver.log` | `e1a39db5b2aad0381d3d3da3d2e0d1df64d89f356e129c2e23cbe94c328e9f6f` (matches manifest) |
| `captures/preflight.out` | `156ea5c24c589c4fc41a7d85e01abed4c1936d611f159f041dbfd5a12531e718` (matches manifest) |
| `LAUNCH_RECORD.md` | `d0af7cc4908e2c58a91e6ed59caf2162cbf116bc3394c78745eddcdc2db54d37` |

## Review verdict

**Not yet reviewed.** The launch record (both tips) awaits the independent review the card asks for; this report is
not a self-review. The signed note, its accepted preflight and the host review remain the reviewed authorities for
the launch itself.

## What happens next

1. Coordinator: route an independent review of `compute-20261205-02-paperc-aa-launch` at tip `5417ef2bc`.
2. Compute: seal the run when the driver exits; report the sealed result, per-root charges and any
   `STOP`/`DEFER`/`FIDELITY_STOP`; do not re-run to improve a verdict.
3. `compute/20261205-01` round 2 is delivered at `c538edc4d` and awaits the delta re-review (reported separately).
4. Paper B keeps priority; the T1 release remains blocked on the `-01` review, not on this run.

**Decided alone.** To copy only the launch-time snapshots (not the live log), to bind the completion note into
`LAUNCH_RECORD.md`, and to leave the running production attempt untouched. No sealed byte read, no signed file
changed, no scheduler request, nothing deleted.

**Branch.** `coord-compute-report-20261205-33`; this report is its tip.
