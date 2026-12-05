# Paper C digits E2 A/A restore — production launch record

**Task.** `compute/20261205-02` (R1-PAPERC-AA-RESTORE-LAUNCH).
**Base.** `origin/main` `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`.
**Deliverable branch.** `compute-20261205-02-paperc-aa-launch`.
**Recorded.** 2026-12-05T18:03Z.

**Result (added 2026-12-05T19:20Z).** **COMPLETE — fidelity `PASS`, runner `rc=0`, final seal verified.**
See [`SEALED_RESULT.md`](SEALED_RESULT.md) for the sealed result, 12/12 parity, charge reconciliation
and hashes. The launch-time section below is unchanged.

## Result at record time

**Launched; the signed runner is in `--run-signed`; no sealed result or verdict yet.** The first reference
root (`digits_mlp`, key 54060) completed `trial-001` with `success=True` at 19:02:52 local
(18:02:52Z). No `STOP`, `DEFER` or `FIDELITY_STOP` file existed at capture time. The run is the only
A/A production attempt; the two failed pre-run attempts below created no attempt root and dispatched
nothing.

## Bound inputs checked before the server started

| Binding | Value |
| --- | --- |
| Signed note | `docs/r1/authorizations/paperc_digits_e2_aa_restore_20261204.md` sha256 `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2` |
| Spec | `docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json` sha256 `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |
| Executable | `075af61f0e2732e4773144df5d065dcfc0a4177f` |
| Harness | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` |
| Published main | `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7` (`git ls-remote` at launch) |
| PLAN row | `R1-PAPERC-AA-RESTORE-LAUNCH` present on published main |
| Attempt | `20261204T0000Z-aa01` |
| Seed manifest | `1a1ba7d4002fbbd78a1c34b5a099c1b620e1167b61350e219a2a7278a883ba69` |
| D26 keys | `0be88c7e86075fba47efba84edc1f6a6e9f4de4d50970e65d5f9d9db77759026` |

The three canonical attempt roots were absent immediately before launch:
`/ceph/dwong/paperc_digits_e2_aa/20261204T0000Z-aa01`,
`/tmp/paperc_digits_e2_aa_20261204T0000Z-aa01`, and
`/ceph/srv/dwong/paperb/paperc_digits_e2_aa/20261204T0000Z-aa01`.

The pre-existing admission was the revoked inert-window receipt
(`paper_b_clear: false`, `route_state: revoked`, `revocation_kind: resource`); it was preserved as
`captures/admission_preexisting.json` (sha256
`bf8b3375b28ef8162b67f96343300156fdea10150c94c118b7454f8f9a205fbb`) before the fresh admission was
obtained. No active admission was overwritten.

## Runtime

| Item | Value |
| --- | --- |
| Host / account | `deepthought2` / `dwong` |
| GPU | L40S `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa` (card 0, 46,068 MiB) |
| Lease | `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock` |
| CPU | affinity `0-62`, load ceiling 64, one worker, one thread per capped library |
| Server | `llama-server` pid 3512901, context 32768, q8_0 K/V, thinking off, cache prompt off |
| Watcher | `e2_route_watch.py` pid 3514264 |
| Runner | `paperc.e2_aa_run --paper /tmp/paper-aa-20261205-c --run-signed ...` pid 3515121 |
| tmux | `aa-restore-20261204T0000Z-aa01-c` (pane pid 3512695) |
| Driver | `/ceph/dwong/paperc_aa_20261205/run_aa_restore_20261204T0000Z-aa01-c.sh` sha256 `01d441ba6a389b2e641f307fec21ccdea66ad5d8f951ac733845587556b9c94b` |
| Driver log | `/ceph/dwong/paperc_aa_20261205/run/production-c/logs/driver.log` |
| Load at ready | `6.79 7.94 12.98` |
| Card 0 at ready | 21,569 MiB used by our server; no other compute process |
| Card 1 | foreign process 847292 holds 13,598 MiB; untouched |
| Ready admission sha256 | `1c79401dee6f7357f983c6c6cc298e53469bd6730fd113bd769fe1bfb24784cb` |
| `--preflight` result | rc 0, `dispatch: false`, one ready admission read; sha256 `156ea5c24c589c4fc41a7d85e01abed4c1936d611f159f041dbfd5a12531e718` |

The server and watcher were both on affinity `0-62`; the server was under the exclusive `gpu0.lock`
lease; the runner started only after the fresh admission read `route_state: ready` and
`paper_b_clear: true`.

## Pre-run infrastructure retries

These are recorded so the next round can reconcile the session names and journals. Neither attempt
created a canonical attempt root, started a server, or dispatched a manager call or worker execution.

1. `aa-restore-20261204T0000Z-aa01` (17:49:21Z): `git fetch --depth 1 origin main` in the preflight
   paper checkout failed after ~7 minutes with `early EOF` / `fetch-pack: invalid index-pack output`
   (driver rc 128). GitHub `ls-remote` remained healthy; this was a pack-transfer failure.
2. `aa-restore-20261204T0000Z-aa01-b` (17:57:19Z): the same fetch was replaced by a bundle fetch into
   `/ceph`; the `/ceph` write/fetch path was too slow to finish and was interrupted at 17:59:09Z.
3. `aa-restore-20261204T0000Z-aa01-c` (this run, 17:59:38Z): the verified 59,162,079-byte bundle of
   published main `96c50f3c` was copied to local `/tmp`, used to build a clean detached paper checkout
   at `075af61f` in `/tmp/paper-aa-20261205-c`, and the checkout's
   `refs/remotes/origin/main` was checked against the live `ls-remote` head before the server started.
   The bundle's note and spec bytes hash to the signed values above.

The production paper checkout is therefore in `/tmp`, not `/ceph`; it is clean, detached at the signed
executable, and read-only for this run (`PYTHONDONTWRITEBYTECODE=1`). All bound output, scratch and
sealed paths remain the note's `/ceph` and `/tmp` paths. No signed cell, pin or assertion changed.

## Captures

The `captures/` directory holds the launch evidence; `SHA256SUMS.launch` is the manifest of the files
as captured at 18:03Z. `driver.log` in the manifest is the launch-time snapshot; the live log continues
to grow at the path above. The `identity.json` capture is the server/watcher identity written by the
driver; it is not a result file.

**Capture completion (5 Dec, follow-up).** `captures/driver.log` and `captures/preflight.out` are
force-added launch-time copies (the repository `.gitignore` covers `*.log` and `*.out`). Their bytes are
the manifest's launch-time bytes: `driver.log` `e1a39db5…`, `preflight.out` `156ea5c2…`. `sha256sum -c
SHA256SUMS.launch` from `captures/` now verifies **25/25** from the branch tree. The live driver log on
the host is not copied again.

## What happens next

1. **Done:** the next Compute round checked tmux `aa-restore-20261204T0000Z-aa01-c`, the live
   `driver.log`, and the canonical output root; the driver exited `rc=0` at `19:04:02Z` and the signed
   runner sealed the attempt. No `STOP`/`DEFER`/`FIDELITY_STOP` occurred. The sealed result is in
   `SEALED_RESULT.md`.
2. The result record and this launch record go to independent review at the final branch tip, then to
   `coord/compute` and the coordinator. The task is finished when the run and the record are reviewed.
3. Paper B keeps priority. The T1 train/dev release waits for the independent review of the
   `compute/20261205-01` fix, not for this run.

## Decided alone

To retry the pre-run infrastructure failure rather than treat it as an outcome; to use the pre-staged
verified bundle of published main after the GitHub pack transfer failed; to build the clean checkout
in local `/tmp` after the `/ceph` bundle fetch proved too slow; and to preserve the revoked admission
before obtaining the fresh one. No attempt root was created or resumed, no sealed byte was read, no
scheduler request was made, and no signed file changed.
