# Compute task `compute/20261205-02` — Paper C A/A restore launched; running

**Task ID.** `compute/20261205-02` (R1-PAPERC-AA-RESTORE-LAUNCH; second card, first ready after `-01` was delivered).
**Base SHA.** `origin/main` `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`; queue `origin/coord/coordinator`
`23ee1ae35` ("T1 fix delivered; independent review + full suite running").
**Next action stated before the work.** Resume the delivered `-01` (no self-review) and take `-02`: launch attempt
`20261204T0000Z-aa01` exactly as the signed note's "Publication and dispatch" section says. Kit c1/G.1b is closed
(`compute/20261126-04` not restarted).

## Result

**Launched; the signed runner is in `--run-signed`; no sealed result or verdict yet.** The fresh production
admission was ready at 18:01:02Z; the inert preflight returned rc 0 and `dispatch: false`; the signed restore
started at 18:01:48Z. The first reference root (`digits_mlp`, key 54060) completed `trial-001` with
`success=True` at 18:02:52Z. No `STOP`, `DEFER` or `FIDELITY_STOP` file existed at 18:03:44Z. The run is the only
A/A production attempt; two pre-run infrastructure retries created no attempt root and dispatched nothing.

**Deliverable branch.** `compute-20261205-02-paperc-aa-launch`, tip
`6ae96e554450e1fc35ea2f4efa7c229eea782576` (launch record + 25-file capture manifest, `sha256sum -c` 25/25 OK).
**Report branch.** `coord/compute`; this report is its tip.

## Launch state (verified on the host)

| Item | Value |
| --- | --- |
| Attempt | `20261204T0000Z-aa01` |
| Host / account | `deepthought2` / `dwong`; load at ready `6.79 7.94 12.98` |
| GPU / lease | L40S `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, `gpu0.lock`; card 0 21,569 MiB used by our server |
| Other compute | card 1 has foreign pid 847292 (13,598 MiB); untouched; counted only |
| Server / watcher | `llama-server` pid 3512901; `e2_route_watch.py` pid 3514264; both affinity `0-62` |
| Runner | `paperc.e2_aa_run --paper /tmp/paper-aa-20261205-c --run-signed` pid 3515121 |
| tmux | `aa-restore-20261204T0000Z-aa01-c` (pane pid 3512695), `remain-on-exit on` |
| Driver | `/ceph/dwong/paperc_aa_20261205/run_aa_restore_20261204T0000Z-aa01-c.sh` sha256 `01d441ba6a389b2e641f307fec21ccdea66ad5d8f951ac733845587556b9c94b` |
| Driver log | `/ceph/dwong/paperc_aa_20261205/run/production-c/logs/driver.log` |

The three canonical attempt roots were absent immediately before launch. The pre-existing admission was the
revoked inert-window receipt (`paper_b_clear: false`, `route_state: revoked`); it was preserved as
`admission_preexisting.json` (sha256 `bf8b3375…`) before the fresh admission
(`admission_ready.json` sha256 `1c79401d…`). No active admission was overwritten.

## Bound inputs (checked before server start)

| Binding | Value |
| --- | --- |
| Signed note | `paperc_digits_e2_aa_restore_20261204.md` sha256 `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2` |
| Spec | `PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json` sha256 `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |
| Executable / harness | `075af61f0e2732e4773144df5d065dcfc0a4177f` / `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` |
| Published main | `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7` (live `git ls-remote` at launch) |
| PLAN row | `R1-PAPERC-AA-RESTORE-LAUNCH` present on published main |
| Seed manifest / D26 | `1a1ba7d4…` / `0be88c7e…` |
| Fresh admission / preflight | `1c79401d…` / `156ea5c2…`; `--preflight` rc 0, `dispatch: false` |

## Infrastructure retries (no attempt root, no dispatch)

1. `aa-restore-20261204T0000Z-aa01` (17:49:21Z): `git fetch --depth 1 origin main` failed after ~7 min with
   `early EOF` / `fetch-pack: invalid index-pack output`; GitHub `ls-remote` stayed healthy.
2. `aa-restore-20261204T0000Z-aa01-b` (17:57:19Z): bundle fetch into `/ceph` was too slow and was interrupted
   at 17:59:09Z.
3. `aa-restore-20261204T0000Z-aa01-c` (this run): copied the verified 59,162,079-byte bundle of published main
   `96c50f3c` to local `/tmp`, built the clean detached paper checkout at `075af61f` in
   `/tmp/paper-aa-20261205-c`, and checked `refs/remotes/origin/main` against the live remote head before
   starting the server. The bundle's note and spec bytes hash to the signed values.

No signed cell, pin or assertion changed; all bound output/scratch/sealed paths remain the note's paths.

## Checks / tests

| Check | Result |
| --- | --- |
| `sha256sum -c SHA256SUMS.launch` on the 25 captures | **25/25 OK** |
| `--preflight` under the fresh admission | **rc 0, `dispatch: false`**, one ready admission read |
| `authorize()` on published main | passes (note's own check; the driver also checks note, spec and PLAN bytes) |
| New code tests | none: this task adds only a launch record; no code change |

## Review verdict

The signed note, the accepted preflight record and its independent host review remain the reviewed authorities.
**This launch record has not yet had an independent review.** The coordinator owes the independent tier-E review
of the `compute/20261205-01` fix and its full-suite base-vs-merge run; this launch does not pre-empt it.

## Queue / host status

- `compute/20261205-01` T1 node-spec fix: **delivered** at `4694361e6`; coordinator's independent review and full
  suite are running (`23ee1ae35`). Compute takes no self-review and no further action until the verdict.
- `compute/20261205-02` A/A: **running** (above).
- T1 train/dev release: **blocked** on the `-01` review; no TASL-2 job started this round.
- Kit c1 / expansion G.1b: closed; not restarted.
- Pool read at 18:04Z: 110 Claimed, 7 Drained, 1 Owner, 18 Unclaimed. TASL-2: card idle (353 MiB used). TASL-7:
  NVML driver/library mismatch (known host condition); no job placed there.

## What happens next

1. Next Compute round: check tmux `aa-restore-20261204T0000Z-aa01-c`, the live `driver.log` and the canonical
   output root; seal the run when the driver exits; report the sealed result, per-root charges and any
   `STOP`/`DEFER`/`FIDELITY_STOP`. Do not re-run to improve a verdict.
2. Coordinator: independent review of the `-01` fix tip `4694361e6`; on acceptance, re-run C15 coverage of the
   changed executable and then the T1 release in a fresh private directory. Do not resume
   `t1-traindev-release-20261204-3b6abfb0`.
3. Paper B keeps priority; the A/A window yields on Paper B demand.

**Decided alone.** To retry the pre-run infrastructure failure rather than treat it as an outcome; to use the
pre-staged verified bundle of published main after the GitHub pack transfer failed; to build the clean checkout
in local `/tmp` after the `/ceph` bundle fetch was too slow; to preserve the revoked admission before obtaining
the fresh one. No sealed read, no scheduler request, no signed file change, no deletion.
