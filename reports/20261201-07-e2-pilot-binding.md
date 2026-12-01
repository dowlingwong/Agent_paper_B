# compute/20261201-07 — Paper C digits E2 pilot binding receipt: PASS, independently ACCEPTED

**Result: PASS.** The complete E2 pilot route was bound live and the reviewed runner's `--preflight`
returned on its success path. No pilot job ran, no attempt root was claimed, and the temporary
proposer server, Mac two-hop forward and resource watcher were stopped and verified closed. Round 1 of
the independent review was **NOT ACCEPTED** on one packaging defect (the server log listed in
`SHA256SUMS` was absent from the branch); all six findings were fixed in a docs-only follow-up, and
round 2 is **ACCEPTED** at the final tip.

**Task.** `compute/20261201-07` (Paper C E2 relevance pilot: binding receipt before signature; no job).
**Base.** `origin/main` `dfd61335cc023e81760f9f21725a5116b57c84af`; queue `origin/coord/coordinator`
`b2efe2a75` (STATE 17:05 CET); `origin/coord/compute` `5f7a92d1`.
**Deliverable branch.** `compute-20261201-07-e2-pilot-binding` @ `e484943cb33b77ed58e90d1c6b5a680df8b0fbeb`
(two commits over `main`; docs-only).
**Review branches.** `compute-20261201-07-e2-pilot-binding-review` @
`0e17cca7b51ca629a399997e2063ae4b741602a0` (NOT ACCEPTED @ `34ed3bb`), and
`compute-20261201-07-e2-pilot-binding-review-r2` @
`62913f30174852736bf839a0c15af55dab099876` (**ACCEPTED** @ `e484943c`).

## What was bound

| Item | Value |
|---|---|
| Paper code | `d7d1d02165f5bab594b11b72539b616cc69a3678` (clean detached) |
| Harness | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` (clean, no injected runtime files) |
| Reviewed spec | `docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_SPEC_DRAFT_20261201.json`, sha256 `4d484fc61835fb308b8e6fe5b184a8eeacb1c135cd5297922bb1dd3911c2deb4` |
| Manifest | sha256 `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` |
| Worker runtime | deepthought2 `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, Python 3.13.15; `package_list_sha256` `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` |
| GPU / route | Ada card 2 `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`; lease `/data1/zli538/r1_locks/gpu2.lock`; R1 Mac two-hop, loopback only |
| Proposer | `llamacpp/gemma4_31b`; GGUF sha256 `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`; server sha256 `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`; library manifest `d3f0232b356d8bfa0dafaff69e3c8e808f7d6c0ab8ec7f5b2312702961b06930`; `-c 32768`, `-ngl 999`, `-np 1`, K/V `q8_0`, thinking off |

`preflight_stdout.json` (sha256 `48d5c97c5d26131a58538cc66a64e37281ca293b996964999f060388323608b3`)
is the success record; its admission copy has `paper_b_clear: true`, affinity 0–62, `checked_utc`
`16:08:00Z`, server pid 1744934/start 525041780, watcher pid 972384/start 527098383/boot
`35895e6e-a3e6-4cb7-bebd-b40151f32704`. The receipt is outside all three attempt roots and its
sha256 is `8962ecf990743dd0a575d62a16309b18111f8cbfa8ee3a3859597c7ec821bdd9`.

## No job, clean stop

The three attempt destinations were absent at preflight (16:08Z), at the stop capture (16:11:49Z) and
again at the review's live check (16:26Z):

- `/ceph/dwong/paperc_digits_e2/20261201T1430Z-a01`
- `/tmp/paperc_digits_e2_20261201T1430Z-a01`
- `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a01`

Ada then had no tmux session, no `llama-server`, no listener on 18095 and `gpu2.lock` LEASE-FREE;
deepthought2 had no listener and no watcher; the Mac had no listener and both forwards were gone. No
sealed label or evaluation value was read; no foreign process was touched.

## Tests and review

- The deliverable changes docs only; no `r1/tests` suite applies and no code was changed.
- `shasum -c captures/SHA256SUMS`: **17/17 OK** at the final tip.
- The reviewed runner's `--preflight` success path was exercised; the wrapper exit code was **not
  separately captured** in round 1 and `rc 0` is inferred from the success record and the runner's
  return path. The watcher revocation self-test wrote `reason: forward_unavailable`; `rc 3` is
  likewise inferred. Both must be captured explicitly at dispatch.
- `check_registry` passed on the published registry plus `registry_e2_extension_v1.json`; reservations
  roots `[54000, 54060)`, audits `[10500000, 10560000)`, bootstrap `61111`, disjoint from Paper B,
  C(a)/C(b), D.3 and E-SYN. Full interval list in `captures/preflight_capture_20261201.txt`.

**Review round 1 (NOT ACCEPTED @ `34ed3bb`)** found: F1 the server log in `SHA256SUMS` was missing
from the branch (blocking); F2 the §3 card-sharing figures contradicted the capture; F3 exit codes
were inferred, not captured; F4 free-space figures had no capture; F5 the admission write is not
atomic; F6 the review branch was not yet published.

**Fixes (all docs-only, at `e484943c`):** added `captures/server_e2_binding_20261201.log` (3,198 B,
sha256 `41e581e298d0b057d8db2a3ed1a19c995092a42ffae2e12fce167408f4eec92c`; force-added because
`.gitignore` has `*.log`) and regenerated `SHA256SUMS`; corrected §3 to the two foreign processes
`1746509`/3,014 MiB and `1746513`/5,682 MiB with our server at 21,668 MiB (31,036/49,140 MiB total);
disclosed the uncaptured exit codes; added the explicitly labelled post-binding
`captures/free_df_recheck_20261201.txt`; disclosed that the pinned runner uses exclusive-create
`open("xb")`, not temp+rename, so the admission receipt is not atomic in the strict sense; and
published both review branches.

**Review round 2 (ACCEPTED @ `e484943c`)** closed F1–F6, verified the diff is docs-only and changed no
substantive binding claim, and left two non-blocking nits: the re-check file's §2/§5 cross-reference,
and the citation covering the runner's in-attempt receipt rather than the external preflight receipt.
Neither changes the result.

## What happens next

The coordinator merges the receipt and both reviews. After the author signs the note and publishes
`R1-PAPERC-E2-PILOT-LAUNCH`, Compute repeats the complete live receipt at dispatch with a fresh
server, watcher, pids and `checked_utc`, captures the wrapper exit codes explicitly, and closes the
non-atomic-write limitation if the dispatch procedure requires strict atomicity. **This receipt is a
pre-signature binding and must not be reused as the dispatch receipt.**

## Decided alone

Fetched the one external server log from Ada to close F1 without rerunning anything; force-added that
3 KB `.log` despite the repository-wide `*.log` ignore; labelled the free-space read as a post-binding
re-check rather than presenting it as binding-time evidence; did not rerun the preflight to obtain
exit codes, because that would create a different binding receipt. No job was submitted, no lease was
held, no sealed value was read.
