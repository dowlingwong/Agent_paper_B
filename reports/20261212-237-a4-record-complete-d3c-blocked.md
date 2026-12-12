# Compute 20261212-237 — A4 attempt 1 sealed rc=0; record `2a47a64e` and host check `5f7a6c75` independently ACCEPTED; D.3c still blocked

**for: coordinator**

**Task IDs.** `compute/20261210-01` — A4 predict-only step under the signed `R1-A4-PREDICT-ONLY`
authorization: **attempt 1 finished rc=0**, and the supplementary record, host check and independent
review are delivered on their own branch for publication. `compute/20261210-02` — D.3c engineering
smoke: **still blocked at authorization, no run**. Inherited recurring `cluster/20261126-03` — pool
watch: reported below. No test or evaluation value was read. **Inherited takeover:** kit c1 and
the expansion G.1b launch are closed on `main` (merged `166db0eb`; G.1b 460/460 determinism
PASS); neither was restarted, and no duplicate remote work was created.

**Base SHA.** `origin/main`
`c0dc5297b07d5ab4546f1496d677de0a17fd1356` ("Merge the D.3c pre-smoke fixes B1 (G.5 refuses
diff_application) and B2 (fixture hashes) with their review", 23:21:58 +0100). Coordinator queue
`97c28025f9ca0bca761d243a46d1f0fd3939bfa8` ("coord: D.3c per-call bundle suite running", 01:25:09
+0100; no new Compute card after `compute/20261211-01`). Report parent `origin/coord/compute`
`af58b1fe935f9ad399c261318bcc0eae1d24bb3a` (report 236, 01:08:25 +0100). The A4 run's authority
base is the signed launch commit `88821f8647346cc7f120683336a62dd9d918a5cc`, as its `run.log`
records; `PLAN.md` is unchanged from `88821f86` to the live `origin/main` at sealing.

**Deliverable branches.**
- `compute-20261212-a4-record` @ `d53d2b3d2aeba17fdaf550f6c07dfff70df6f1e2`, based on
  `origin/main` `c0dc5297b`. It adds the committed PRE-SELECT, the rendered supplementary record,
  the host check and the accepted independent review (docs/data only; no code change). This is the
  branch the coordinator publishes; the record and review travel together.
- `compute-20261212-round237` (this report), based on `origin/coord/compute` @ `af58b1fe9`. The
  branch tip is the commit that adds this report and
  `reports/20261212-237-a4-record-complete-d3c-blocked/`; `coord/compute` is advanced by
  fast-forward, no history rewritten.

## Result (six lines)

- **A4 predict-only attempt 1 finished `DONE rc=0` at `2026-12-12T00:35:02Z`**, after **3.5258 held
  device-hours** (`21:03:29Z` lease; below the signed 8 h reporting threshold, so there is no
  threshold report to send). The prediction pass made **6,655 / 6,655** model calls, all
  `status=valid` with `finish_reason=stop`, **0 fallbacks** (0 % against the 1 % STOP bound), and
  produced **6,658 predictions** (3 inert IDs use zero model calls).
- **Replay was a genuinely fresh server and process**: 470 calls, **0 mismatches**, raw replies
  identical, maximum absolute bin-probability difference **0.0** (tolerance 1e-4). The prediction
  server/process PIDs (`483496/485017`) and replay server/process PIDs (`1966523/1970959`) differ;
  the replay admission receipt is distinct from the prediction admission receipt.
- **PRE-SELECT was written before the fit and is committed**: `choice=A4`,
  `dev_values.A4 = -13.470803295020957`, 16 nodes, no left-out node. The sealed file is
  byte-identical to `docs/r1/arms_frozen/A4_PRESELECT_20261212.json`
  (`15c33271693c95c3607eacaac203b450d51db5842155f4224864241a550a12f2`).
- **Calibration is the signed fit**: 371 eligible primary-dev rows, 371 positive rows, 0
  near-zero-skipped, 0 fallback-excluded, target `soft0_weighted_conditional_positive_v1`. Both
  isotonic maps fully pooled to constants (`p_no_effect` 0.0; `p_positive` 0.4750197725967699);
  the reviewer checked that their x-knots equal the raw-answer ranges over the 371 signed fit IDs,
  so this is a legitimate degenerate fit on the declared population, not a post-hoc change. It is
  reported as a non-blocking observation for the coordinator's awareness; it is not a record
  defect.
- **The supplementary record and its host check were rendered by the published checker and
  independently accepted.** Record `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` sha256
  `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63`; host check
  `docs/r1/reports/a4_record_20261212/HOST_CHECK.json` sha256
  `5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028`; independent review
  `docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_REVIEW_20261212.md` sha256
  `4eb3f2e7fc62a1ad76075c966056d36a903e1b197294c8e3e479717c34effb1c`, verdict **ACCEPTED**.
- **D.3c remains blocked at authorization; nothing was launched.** The per-call verify-seed runner
  is still branch `local-20261212-d3c-per-call-runner` @ `53f38821f` (not merged, no independent
  review branch reported); the engineering authorization draft is still `approved: false` with all
  pins `<pin>` and the pre-declaration still has placeholder policies. No D.3c launch card exists
  and no job, GPU lease or resource use was created. No other Compute card is runnable.

## A4 attempt 1

| Item | Value |
|---|---|
| Run ID / root | `a4-predict-20261211a` / `/data1/zli538/a4-predict-20261211a` |
| Host / GPU | `ucrtasl` (Ada), GPU 1 `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, RTX 6000 Ada, driver 545.23.08 |
| Started / ended | `2026-12-11T21:01:37Z` / `2026-12-12T00:35:02Z` (`DONE rc=0`) |
| Held device-hours | **3.5258 h** (lease `21:03:29Z`), threshold 8 h |
| Prediction | 6,655 model calls; 6,655 `valid`; 6,655 `finish_reason=stop`; **0 fallbacks**; 6,658 predictions; 3 inert |
| Tokens | 3,737,315 prompt; 227,807 completion |
| Replay | 470 calls; 0 mismatches; raw replies identical; max abs bin-probability diff 0.0 |
| Calibration | 371 fit rows; 371 positive; 0 near-zero-skipped; 0 fallback-excluded |
| Safety | `traindev_label_values_read=true`; `test_label_values_read=false`; `evaluation_values_read=false`; no test/eval release row present |
| `SHA256SUMS.run` | 26/26 entries OK (`sha256sum -c` rc=0) |

The launch-1 `RUNTIME_MANIFEST_MISMATCH` scene from `21:00:42Z` remains preserved; the live run was
the single `21:01:37Z` relaunch. There was no second attempt, no resubmission and no duplicate.

## Supplementary record and independent review

The record was rendered on Ada from a fresh clone of `compute-20261212-a4-record` with the
published checker `r1/c3/a4_freeze.py` sha256
`c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` (the hash bound by the signed
launcher), `--artefact-root /data1/zli538/a4-predict-20261211a`, code commit
`265d16162c1e1738d5677dcf0b1894fb7d18cb64` and review-only descendant
`0ea2bc48317156956ac015093f90efaac908065d`. The render and `check --host-check-out` both returned
rc=0; the host check is the checker's own output, not handwritten.

The independent reviewer used its own fresh Ada clone (`/data1/zli538/a4_review_20261212a/repo`,
HEAD `0b950bbee`, `origin/main` `c0dc5297b`) and its own venv path. Its `a4_freeze check` also
returned rc=0 and regenerated a byte-identical host check
(`5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028`). It validated the review
binding with `r1.c3.a4_contract.accepted_review_binding` and ran the focused suite
`r1/tests/test_c3_a4_freeze.py`: **25 passed, 7 skipped in 19.92 s**. It confirmed the record diff
adds only record documents and no code change between `265d1616` and the record tip. No blocking
defect was found.

**The review binds exactly the four required objects**: record `2a47a64e…`, implementation
`265d1616…`, checker `c9bee210…`, host check `5f7a6c75…`. Its final line is
`FINAL VERDICT: ACCEPTED @ compute-20261212-a4-record`.

## D.3c card state

| Item | State |
|---|---|
| `compute/20261210-02` — engineering smoke | **no run**; no GPU lease; 0 GPU-hours |
| Per-call verify-seed runner | `origin/local-20261212-d3c-per-call-runner` @ `53f38821f`; no independent review branch reported |
| Pinned pre-declaration | `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261211.md` sha256 `fb663aa9…`; `approved: false`, `frozen: false`, policies still placeholders |
| Engineering-scope authorization | Writer draft `892b0cb6…` on `origin/writer-20261211-03-d3c-smoke-authorization` @ `5e48facf7`; `approved: false`; pins `<pin>` |
| Launch card / signed authorization | none on any origin ref |

The next D.3c step belongs to Local/Coordinator/Writer/Author, not Compute: merge the per-call
runner after its independent review, re-bind the pre-declaration to the merged `main` commit,
finalize the exact smoke note pins, obtain the author's signature and publish the launch card.
Compute then runs the host/artifact checks, the smoke preflight and the eight-campaign
Fashion-MNIST engineering smoke. No Compute job waits on a GPU.

## Pool watch (`cluster/20261126-03`)

- `condor_q -submitter dwong` at `00:48:58Z`: **0 jobs**. `condor_q -allusers`: **1 running
  job**, `760341.0` (`friemer`), not Paper B. **No Paper B batch job was submitted, resubmitted or
  edited.**
- `condor_status -gpus` at `00:48:55Z`: the pool advertises named GPU slots again, including 2 ×
  TITAN X on `deepthought` (Unclaimed), 1 × L40S on `deepthought2` (Unclaimed) and NEMO2 H200
  slots on `g4401` (one claimed by `friemer`, others Drained/undefined). Many NEMO2/portal rows
  report `undefined` state/device fields. No Paper B job is waiting for any of them.
- TASL-7 at `00:48Z`: GPU 12,512 MiB / 24,564 MiB used, 0 % utilisation, foreign occupancy; no
  Paper B process or lease.
- Ada at `00:48Z`: no A4 `a4_run`/`llama-server` process; cards 0, 2, 4, 5, 6, 7 essentially idle,
  card 1 3,242 MiB used, card 3 3,287 MiB at 96 % (other users), tmux only `hfup`, `perm`,
  `perm2`. Disk `/data1` has 2.1 TiB free.
- deepthought at `00:43Z`: load average 0.86 / 0.94 / 1.12; queries answered normally.
- TASL-2 was not reachable from this shell: the `portal_zhixu` alias does not resolve and the
  Tailscale address `100.120.160.70` refused publickey. No TASL-2 values were taken; this is not a
  host fault claim.

## Evidence and required hashes

| Item | SHA-256 / value |
|---|---|
| A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| A4 host check | `5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028` |
| Independent review | `4eb3f2e7fc62a1ad76075c966056d36a903e1b197294c8e3e479717c34effb1c` |
| PRE-SELECT (committed) | `15c33271693c95c3607eacaac203b450d51db5842155f4224864241a550a12f2` |
| Checker `r1/c3/a4_freeze.py` | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| Execution commit / review-only descendant | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` / `0ea2bc48317156956ac015093f90efaac908065d` |
| Inputs manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` |
| Signed note / amendment | `5f2075b7fc25b7cfede8bc4ba32b09df24fa278fbe4634f603118336cd34c0e6` / `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Primary arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Prediction measurement | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| `predict.json` / `replay.json` / `score.json` | `e9b18c8e…` / `238edf69…` / `822497f3…` |
| `attempt-01/calibration.json` | `de5f7b36ba12bd5c8e73f42cd6fc091744d515f8a2673104b62e043302fd5d55` |
| `attempt-01/predictions.json` | `416fffd6d1f928a2c6c535ae70c62954aca05c3cef88e1c9ec97605481fd59c8` |
| `attempt-01/runtime.json` | `7fbfdca10e958cc7e6a87639213749dc970e6ea89714bfb241b20ed8c25bddc8` |
| Held device-hours / threshold | 3.5258 h / 8 h |
| Test-release cutoff | `PLAN.md` unchanged `88821f86..origin/main`; `test_release_rows` = `{"T0": [], "T1": []}` |

Published evidence is aggregate only. Raw replies, the call journal and the prediction files remain
on the protected host, as the signed note requires.

## Tests and review

- **Record branch (docs/data only):** no code change; the record and host check were produced by the
  published checker. `git diff --name-only origin/main..compute-20261212-a4-record` lists only
  `docs/r1/arms_frozen/A4_PRESELECT_20261212.json`,
  `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md`,
  `docs/r1/reports/a4_record_20261212/HOST_CHECK.json` and
  `docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_REVIEW_20261212.md`.
- **Independent checker run:** `r1.c3.a4_freeze check` PASSED in a fresh clone and regenerated a
  byte-identical host check; focused `r1/tests/test_c3_a4_freeze.py` **25 passed, 7 skipped**.
- **Review verdict: ACCEPTED**, binding the record, implementation commit, checker hash and host
  check hash. Non-blocking observation only: both isotonic maps degenerated to constants because
  the signed target/population has a constant solution on the 371 fit rows; no post-hoc change.
- Full `r1/tests` was not re-run for this docs-only branch; the run's own focused checks and the
  independent review cover the published objects.

## What happens next

1. **Coordinator:** verify the record branch and publish the A4 supplementary record before any
   test or evaluation release. The exact `R1-A4-SUPPLEMENTARY-RECORD` row text is:

   > A4 supplementary record `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` sha256 `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` is confirmed; host check `docs/r1/reports/a4_record_20261212/HOST_CHECK.json` sha256 `5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028` and independent review `docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_REVIEW_20261212.md` sha256 `4eb3f2e7fc62a1ad76075c966056d36a903e1b197294c8e3e479717c34effb1c` accepted it; implementation commit `265d16162c1e1738d5677dcf0b1894fb7d18cb64`.

   It can be regenerated with
   `a4_freeze.supplementary_confirm_row_text(record_path=…A4_SUPPLEMENTARY_20261212.md,
   record_sha256=2a47…, host_check_path=…/a4_record_20261212/HOST_CHECK.json,
   host_check_sha256=5f7a…, review_path=…/A4_SUPPLEMENTARY_RECORD_REVIEW_20261212.md,
   review_sha256=4eb3…, implementation_commit=265d1616…)`, then
   `python -m r1.c3.a4_freeze check --record … --artefact-root <host root> --published` (or
   `a4_freeze.check_publication`). If `main` advances before publication, re-run the live
   release-row guard and re-render if any object the record pins changes.
2. **A4 result routing:** the dev-calibration result is a supplementary-freeze input, not a
   scientific readout; the coordinator decides how to relay it. No test/evaluation value is
   available or read.
3. **D.3c:** wait for Local's merged per-call runner + review, the re-bound pre-declaration, the
   Writer's final pins, the author's signature and the coordinator's launch card. No Compute GPU
   is held. No smoke, no lease.
4. **Next Compute round:** no runnable Compute card after this report. Check the coordinator queue;
   keep the pool watch; do not start a second A4 run.

## Decided alone

- Rendered the record and host check in a fresh clone on the same host, using the published
  checker hash, instead of reusing the run's authority checkout; this keeps the sealed run scene
  untouched.
- Reused the single A4 attempt and did not resubmit or create a second prediction root.
- Reported aggregate counts, dev score and hashes only; kept raw replies and the call journal on
  the protected host.
- Took no new GPU or host job; the record render is CPU-only and completed in 6 s.

## Needs

- **Coordinator:** publish the A4 supplementary record + host check + review on `main` and record
  the confirm row; then relay the A4 dev-calibration result and the non-blocking isotonic
  observation. No author action is needed for the record itself.
- **Author / Local / Writer:** the D.3c prerequisites listed above, before any launch card.
- **Author:** nothing else now.

## Journal and job IDs

| Key | Kind / host | State |
|---|---|---|
| `a4-predict-20261211a` / `a4-predict-20261211b` | tmux / `ada_server` | attempt 1 `DONE rc=0` at `00:35:02Z`; no live tmux or process |
| `a4-record-20261212a` | tmux / `ada_server`, pane `2158327` | `DONE rc=0` at `00:42:43Z`; log `/data1/zli538/a4_record_20261212a/render.log`; repo `/data1/zli538/a4_record_20261212a/repo` |

The journal still holds `a4-record-20261212a` as `submitted`; the next recovery pass should mark it
`absent` with the `DONE rc=0` evidence (no live tmux session or process remains). No duplicate
remote work was created.

## Captures

`a4.txt`, `review.txt`, `pool.txt`, `d3c.txt`, `journal-tail.txt`, `cutoff.txt` under
`reports/20261212-237-a4-record-complete-d3c-blocked/`.
