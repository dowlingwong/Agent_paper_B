# Paper C E2 a03 production launch on deepthought2 — record

**Task.** `compute/20261203-03` (launch Paper C digits E2 a03 under
`R1-PAPERC-E2-A03-LAUNCH`; Paper B first). Standing Paper B card
`compute/20261202-01` (G.5 addendum 4 Forest Cover) stays on TASL and was not touched.

**Base.** `origin/main` `9560d26a4f6894562f87e755698c214c7a1d7ff3` at launch
(the card quoted `e62be027a32dc8a831db056be54c2dfec6821793`; main advanced by the
docs-only T1-release-preparation merge `9560d26a` — the signed note bytes and the
PLAN row are unchanged). Report branch base: `origin/main` `9560d26a`.

**Queue.** `origin/coord/coordinator` `b6f1c38cd8b99a90491a1f49499390d1f1d25add`
("coord: a03 signed + MetaMaze excluded (e62be027); compute/20261203-03,
local/20261203-02") at launch. At this record's commit the branch had advanced to
`21c10b647f84410b7cd31abb50674bd74946d8df` by the T1-release docs merge; its only change
is two `STATE.md` lines, `git diff b6f1c38..21c10b647 -- tasks/compute` is empty and the
launch card is byte-identical. No newer Compute card exists on the branch.

**Next action.** Monitor the running attempt by metadata only until it ends, verify
`job_record.json` / `diagnostics.json` / seal, seal the attempt, then write the sealed
result record for independent review. Do not relaunch a03 without a fresh signed
decision and updated stage accounting. Paper B keeps priority: release the deepthought2
window on any Paper B demand and seal the attempt under the existing protocol.

## 1. Authority and binding

| Item | Value |
|---|---|
| Signed note | `docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md` sha256 `11124e32256d11530686fba75120a36cd591ff0dd8ca3274067a05b245b43ec7` |
| Spec (outside the checkout) | `docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json` sha256 `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088` |
| Independent binding review | `docs/r1/reviews/PAPERC_DIGITS_E2_A03_BINDING_REVIEW_20261202.md` sha256 `d811a67b13c4c9188f37b9c1dcd0281c01b9e0717ab6266fda626a845f36ea9e` (ACCEPTED) |
| Accepted preflight binding | `docs/r1/reports/e2_a03_samehost_preflight_20261202/E2_A03_PREFLIGHT_BINDING_20261202.md` sha256 `683f2d9e18fad19de20036605c2bbad5086b53cd02e25ddd71931ae7ee6cb13d` (ACCEPTED, attempt 6) |
| Executable checkout | `b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f`, tracked-clean, `/ceph/dwong/paperc_a03_20261202/paper` |
| Harness | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, clean at `/work/dwong/paperb/src/autoresearch_harness`; no injected files under `src`, `nodes/digits_mlp`, `configs/nodes` |
| Worker | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, package list `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` |
| Launcher | `run_a03.sh` sha256 `8b08cdd80ee908bbbe7f16b3c1f8a73d883333176fdce990ec20cd61196f6d6c` |

The published note and PLAN row were re-read from fetched `origin/main` in the launcher:
`approved: true` and row `R1-PAPERC-E2-A03-LAUNCH` present. `git ls-remote origin
refs/heads/main` equalled the fetched `refs/remotes/origin/main` (`9560d26a`). The
runner's own `authorize()` then passed in the preflight/launch and recorded
`authorization.json` containing `11124e32…`.

## 2. Pre-dispatch checks (all pass)

| Check | Result |
|---|---|
| a01 seal | `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a01/STOP.json` `333753203bc5814c13e7d88545e0d66450206c00099021f5a493d4d801599a64`; `SEAL_RECEIPT.json` `f235a102dcb50d1602151c9bf2dbf8a296c477448452d318d480aaf096ab7c02`; `WindowClosed`, 20 complete roots |
| a02 seal | `STOP.json` `41b5f4b8a9893983bf2fce6f29ecaca8e70f22502729736189689d5b5ae60538`; `SEAL_RECEIPT.json` `4822823a440461f4990bbd7d432655e5bfdf02957fb8382024c14a410938e4f2`; `WindowClosed`, 1 partial root |
| No live prior process | no `llama-server`, `e2_route_watch.py` or `e2_pilot_run` under `dwong` before start |
| Fresh a03 paths | `/ceph/dwong/paperc_digits_e2/20261201T1430Z-a03`, `/tmp/paperc_digits_e2_20261201T1430Z-a03`, `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a03` and the dispatch admission path all absent |
| Journal | no a03 production claim before the round; intent `compute/20261203-03` / `e2-a03-runner-20261203` then submitted with the same key; no duplicate `(host, kind, key)` |
| L40S | card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, 0 MiB used before start; card 1 foreign process untoched |
| Lease | `gpu0.lock` free before start, then held by our server |
| Load | 1-minute load 6.03 before start, 7.14 at dispatch, ceiling 64 |
| GPU/GGUF/server pins | GGUF `2959c1b0…501b75` (19,598,489,952 B); server `1d01aca7…356609` (17,864 B); library manifest `88cf04cd…bff4` |
| Paper B window | the only Paper B job is Forest Cover addendum-4 on TASL-2/TASL-7 (leases held by `2027032` / `3736190`); no Paper B process or request on deepthought2 |

## 3. Admission and label-free preflight

| Item | Value |
|---|---|
| Server | pid `3817477`, start ticks `543394454`, affinity `0-62`, `CUDA_VISIBLE_DEVICES=GPU-201a1f72-…`, lease `gpu0.lock` held by the server |
| Server argv | `-m <GGUF> --host 127.0.0.1 --port 18095 -ngl 999 -c 32768 -np 1 --jinja --chat-template-kwargs {"enable_thinking":false} --cache-type-k q8_0 --cache-type-v q8_0 --alias gemma4_31b --no-webui` |
| Watcher | pid `3817855`, start ticks `543395493`, boot id `35895e6e-a3e6-4cb7-bebd-b40151f32704`, affinity `0-62`, interval 3 s |
| Admission | `/ceph/dwong/paperc_digits_e2_dispatch_20261201T1430Z-a03/admission.json`, `route_state: ready`, generation 0, `paper_b_clear: true`, `server_host: deepthought2`, no `supervisor_state_path` |
| Identity | `gguf_identity == gguf_path_identity`, `server_identity == server_path_identity`, `server_pid` and `compute_job_id` equal; `affinity` is CPUs 0–62 in order |
| Label-free preflight | PASS `2026-12-03T13:22:55Z`; `preflight.out` sha256 `a10f39b4990e62557b453e5e2832742339fc0793dd8353a38bd47a391a310cff` |
| Dispatch recheck | paths still absent, lease still held, load 7.14 ≤ 64, admission still ready, server and watcher alive |

## 4. Launch

| Item | Value |
|---|---|
| tmux session / pane | `e2-a03-runner-20261203` / pane `3815956` |
| Launcher process | `/bin/bash /ceph/dwong/paperc_a03_20261202/prod/run_a03.sh` pid `3815956` |
| Runner | `python3 -m paperc.e2_pilot_run --paper … --spec … --window …` pid `3819634` |
| Started | `2026-12-03T13:22:55Z` (preflight PASS and dispatch recheck immediately before) |
| Attempt | `20261201T1430Z-a03`; output `/ceph/dwong/paperc_digits_e2/20261201T1430Z-a03`; scratch `/tmp/paperc_digits_e2_20261201T1430Z-a03`; seal `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a03` |
| Output created | `manifest.json` `c65bb4d9…9265` (182,373 B); `spec.json` `4faa25a3…088`; `authorization.json` `25a9d9b1…4940`; `charges.jsonl` `1925a4eb…380` |
| Progress at capture | 1 root directory (`pc-digits-e2-digits_mlp__s54000`); no `STOP.json`, `job_record.json`, `diagnostics.json` or `SHA256SUMS` yet |
| Live at capture | server, watcher, launcher and runner alive; lease `gpu0.lock` held by `3817477`; card 0 21,569 MiB |

`manifest.json` equals the canonical a03 roster sha256 `c65bb4d9…9265`; the attempt
uses the signed 60 roots and the 4,386-call / 12,515-CPU caps.

## 5. One stopped precondition attempt (disclosed)

The first tmux start at `2026-12-03T13:20:06Z` stopped at its precondition because a
`pgrep -f 'e2_route_watch.py'` matched the *outer* SSH command text that started it. It
started **no** server, watcher, GPU allocation or output path; it exited rc 2 at
`13:20:08Z`. The launcher's own process checks were then written with the bracket form
(`[l]lama-server`, `[e]2_route_watch.py`), and the corrected launcher
(`8b08cdd8…`) started at `13:20:38Z`. This record covers only the second start, which is
the one submission; the first is preserved in the launcher log and is not a run.

## 6. Reporting discipline

This record is metadata only. No relevance outcome, audit value or label value was read
or reported: the captures are process ids, file sizes/hashes, timestamps, GPU memory,
lease state, admission state and root-directory count. The remote launcher log captures
the runner's own stdout (including the worker's search metrics); that log is deliberately
not copied into this branch and its metric lines are not reported. The sealed result
record, when it exists, will be handled under the pilot's release rules.

## 7. Decided alone

- Took the physically empty card 0 under our exclusive `gpu0.lock` lease (R1-CARD-SHARE
  (1)); did not touch the foreign process on card 1.
- Used the reviewed runner's own `--preflight` path and then the launch command in the
  same shell, with the exact published note/spec and the pinned harness.
- Reran the start after the precondition-only false match, with no process, GPU
  allocation or output path created by the first attempt; disclosed in §5.
- Kept Paper B first: no TASL process was touched and the Forest Cover job's leases were
  left alone.

## 8. What happens next

1. Monitor by metadata only; on normal end verify `out/job_record.json`,
   `out/diagnostics.json`, `out/SHA256SUMS` and the seal under
   `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a03`, then write the sealed
   result record and report both branches and tips.
2. Any STOP is sealed as `relevance unevaluated` with coverage, charges and close
   metadata; no relaunch without a new signed decision.
3. Paper B addendum 4 continues on TASL; its seal and receipts are the other standing
   Compute card.
