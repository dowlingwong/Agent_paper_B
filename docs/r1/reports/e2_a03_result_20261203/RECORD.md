# Paper C digits E2 relevance pilot a03 — completed attempt and verified seal

**Status: COMPLETE.** The a03 attempt ran all 60 declared roots to its per-root candidate-run cap,
exited `rc=0`, sealed automatically, and the seal verifies. The declared readout is
**`disposition: relevance pass`** with complete coverage. This record reports the frozen result; it
does not decide the Paper C core comparison.

Task: `compute/20261203-03` under `R1-PAPERC-E2-A03-LAUNCH` (Paper B first). Attempt
`20261201T1430Z-a03`.

## 1. Authority and binding

| Item | Value |
|---|---|
| Signed note | `docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md` sha256 `11124e32256d11530686fba75120a36cd591ff0dd8ca3274067a05b245b43ec7` |
| Spec (outside the checkout) | `docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json` sha256 `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088` |
| Independent binding review | `docs/r1/reviews/PAPERC_DIGITS_E2_A03_BINDING_REVIEW_20261202.md` sha256 `d811a67b13c4c9188f37b9c1dcd0281c01b9e0717ab6266fda626a845f36ea9e` (ACCEPTED) |
| Accepted preflight binding | `docs/r1/reports/e2_a03_samehost_preflight_20261202/E2_A03_PREFLIGHT_BINDING_20261202.md` sha256 `683f2d9e18fad19de20036605c2bbad5086b53cd02e25ddd71931ae7ee6cb13d` (attempt 6, ACCEPTED) |
| Executable checkout | `b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f`, tracked-clean at `/ceph/dwong/paperc_a03_20261202/paper` |
| Harness | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, clean at `/work/dwong/paperb/src/autoresearch_harness` |
| Launcher | `run_a03.sh` sha256 `8b08cdd80ee908bbbe7f16b3c1f8a73d883333176fdce990ec20cd61196f6d6c` |
| Worker runtime | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`; package list `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` |
| Proposer | deepthought2 local loopback, L40S card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, `server_pid 3817477`, watcher `3817855` |

The launch-record bundle `compute-20261203-03-e2-a03-launch` @ `09ce906c` (independent review final
`ACCEPTED` at `0c030297`) carries the pre-dispatch checks, admission, identity agreement, label-free
preflight and dispatch recheck.

## 2. Execution

| Item | Value |
|---|---|
| Dispatched | `2026-12-03T13:22:55Z` (`PREFLIGHT_PASS`, `DISPATCH_RECHECK_PASS`) |
| First root result | `2026-12-03T13:27:43Z` (`s54000`) |
| Last root result | `2026-12-03T16:20:40Z` (`s54059`) |
| Runner exit | `2026-12-03T16:20:41Z`, `rc=0`; cleanup done `16:20:44Z` |
| Elapsed | 2 h 57 m 46 s |
| Roots | 60 (`s54000`–`s54059`), `root_coverage [60,60]`, `zero_eligible_roots 0` |
| Root end state | all 60 `root_end_counts: {"candidate_run_cap": 60}` |
| Manager calls | 1,200 |
| Candidate runs | 1,200 |
| Audit runs | 2,620 |
| CPU executions | 3,880 |
| Start runs | 60 |
| Caps | 4,386 manager calls / 12,515 CPU executions (neither binds) |
| STOP | none (`summary.json` present, no `STOP.json`) |

`charge_accounting.json` records `claimed == completed` for every class and
`outside_completed_roots` all zero: 1,200/1,200 manager calls, 1,200/1,200 candidate runs,
3,880/3,880 CPU executions, 2,620/2,620 audit runs, 60/60 start runs. `charges.jsonl` has 5,080
lines, which decomposes exactly as 1,200 manager calls + 3,880 CPU executions = 2,620 audit runs +
1,200 candidate runs + 60 start runs.

## 3. Declared readout

The summary is the frozen output named by the note; the values below are the fields that the
`R1-PAPERC-CORE` compilation uses.

| Field | Value |
|---|---|
| `coverage_complete` | `true` |
| `disposition` | `relevance pass` |
| `exclusions` | `{}` |
| `missing_forecasts` | `0` |
| `roots` | 60 |
| `bands.any_within_widest_band` | `true` |
| `bands.status` | 89.7 % [87.5 %, 91.5 %] of 1,200 eligible rows within 1.0 σ |
| Shares within bands (0.25 / 0.5 / 1.0 σ) | 60.17 % / 74.08 % / 89.67 % |
| `post_first_median_sigma_d` | `0.3369713026451403` |
| `frozen_c1_regret_sigma_d` | `0.137205` |
| Stakes | median `0.5475613556825564`, interval `[0.4633223102692251, 0.6107444199905097]`, 9,999 draws, 202 edges, 60 roots in frame, 0 undefined draws |

This is the pilot's declared readout at its 60-root scope. It is not a D.3 closed-loop result, does not
change the offline gate, and does not by itself authorise a different Paper C design. The Paper C core
decision memo consumes it with the other signed inputs.

## 4. Seal verification

The runner wrote the attempt to
`/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a03` and sealed it with
`SEAL_RECEIPT.json`. The receipt hashes **749** files in the sealed tree. Selected digests:

| Object | sha256 |
|---|---|
| `SEAL_RECEIPT.json` | `a791b84bbd3c4ca64e6be25ab603fc0a8a42ea7d073c5b5e8e8561578bb7c670` |
| `summary.json` | `f5f0bf86491980b72040a3fb0edce2de14f59e4e7f4691023c5f0cc9f0919045` |
| `manifest.json` (canonical roster) | `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` |
| `charges.jsonl` | `b67d1c582ca3a2a2889c1dceefc3d36e7ccf0e6f889321f94633a28240f766c9` |
| `charge_accounting.json` | `c69f4c09cbc4fa18c42bcb2bc389049d938ee3cfa81aed37ea648ae326dd122a` |
| `spec.json` | `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088` |

The receipt's `manifest.json` entry, the note's canonical roster SHA-256, and the captured
`manifest.json` all equal `c65bb4d9…9265`. The captured `spec.json` equals the signed spec digest
`4faa25a3…a088`. The receipt lists `summary.json` with the same digest as the captured summary.

## 5. Cleanup and resource release

`prod/receipts/stop_capture.txt` at `16:20:44Z`: no `llama-server`, `e2_route_watch.py` or
`e2_pilot_run` under `dwong`; port `18095` `CLOSED`; `gpu0.lock` `FREE`; card 0 `GPU-201a1f72…`
0 MiB; card 1 foreign process `847292` (13,598 MiB) untouched. This signed-runner capture at
`16:20:44Z` is the release record; the a03 run therefore released the L40S cleanly and did not touch
the other user's process.

## 6. Capture inventory

`captures/` holds byte copies of the sealed files; `captures/CAPTURES_SHA256SUMS` lists them.
`charges.jsonl` (422,746 B) and `manifest.json` (182,373 B) are included so the independent reviewer can
recompute the charge reconciliation and roster digest without a remote read.

| Capture | Source |
|---|---|
| `SEAL_RECEIPT.json` | sealed tree root |
| `summary.json` | sealed result summary |
| `manifest.json` | canonical 60-root roster |
| `charges.jsonl`, `charge_accounting.json` | charge ledger and reconciliation |
| `spec.json` | spec bytes copied outside the checkout at launch |

## 7. What happens next

- This record goes to independent review, then to the coordinator. The coordinator relays the
  readout and merges what passes.
- The result feeds `R1-PAPERC-CORE` together with the signed Paper C inputs; no further a03 attempt is
  needed or permitted under the signed note.
- No new remote submission was made to complete this record. The a03 journal entry
  (`compute/20261203-03` / `e2-a03-runner-20261203`) is closed by completion; the seal was produced by
  the signed runner, not by a second launch.
- Paper B remains first call on TASL; a03 held no TASL resource at completion.

## 8. Decided alone

Waited for the runner to exit rather than interrupting it; verified the seal and the cleanup capture;
did not rerun, resume or extend the attempt; did not read or print campaign ledger content beyond the
declared summary fields above. The a03 launch record and its review stand unchanged.
