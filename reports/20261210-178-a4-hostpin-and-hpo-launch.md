# Compute 20261210-178 — A4 host check PASS (reviewed) and HPO-REF production launched

**for: coordinator**

**Task IDs.** `compute/20261210-01` — A4 support item 10 (finished) and the
signed HPO-REF production launch (running); `compute/20261210-02` — D.3c
code-diff sidecar engineering smoke (still blocked at its prerequisite check,
report 166). The inherited `compute/20261126-00` takeover list has no pending
action: kit c1 closed at `166db0eb`, expansion G.1b sealed at `cbc86fc5`, and
the REL-T1-G1B copy, resource survey, D.3 G1/G6 code and host-config torch
tests are merged.

**Base.** A4 deliverable on `origin/main`
`346562a0ab2d632ec1134f906b848732b2ada9e6`; HPO-REF launch on `origin/main`
`f09d73f19b1470de4467d15b4cf90609a0993201` (signed note) over paper commit
`e97890db73c04c33b69ede4de7da2dd7dde647ca`. **Queue.**
`origin/coord/coordinator`
`3e2133b1f9274914cce46b98957b291e1dee2a84` ("HPO-REF signed and launched; A4
decisions recorded"). **Report parent.** `origin/coord/compute`
`353b4eba64733e994f87265cfe444153c04b7aae` (report 177).

**Deliverable branch (A4).** `compute-20261210-a4-host-check` @
`c52e5c609f20ec61d981054cbc6907613200a28a`, pushed to
`origin/compute-20261210-a4-host-check`. It adds only
`docs/r1/reports/a4_host_check_20261210/{RECORD.md,captures/*}`.

## Result (five lines)

- **A4 item 10 PASS.** On Ada `ucrtasl` (`zli538`), the A4 GGUF, the rev 7
  `llama-server`, its embedded chat template and all six feature/train-dev
  table digests of the confirmed arms-frozen record `4818c70b…` match their
  published pins byte-for-byte. No label row was parsed, selected or printed;
  no test or evaluation value was read.
- **Runtime pins:** GGUF `2959c1b0…`, server binary `1d01aca7…`, version
  `0.7.0-dev (build 11669, commit 620d2225c)`, embedded template
  `ae53464b…` (18,683 bytes, read from GGUF key/value metadata only).
- **Table pins:** sweep2 `379b17ca…` / `7487b627…`; g5 `e00dcaaa…` /
  `08db6e05…`; sweep1 `d0048567…` / `6a6327a3…` (proposals / train-dev
  partition). Receipts: sweep2 `de95b218…`, g5 `aa65bceb…`, sweep1
  `f06e37a9…`.
- **HPO-REF production launched once** under the signed note
  `b2c4fa1f…`: tmux `hpo-ref-prod-20261210a`, pane pid `122481`, launcher pid
  `122485`, stage `stage-20261210f`, log
  `/work/dwong/hpo_ref_stage_20261210/prod-20261210a.log`; started
  `2026-12-10T09:15:30Z`. At `09:20Z` it had 24 campaigns ended / 32 started
  with 8 workers, the `cpus-0-23` lock held, no STOP and no `rc` file.
- **No STOP, no GPU use, no second submission.** D.3c is unchanged and
  blocked. HTCondor shows only a Paper A job (`760342.0`), untouched.

## A4 host check — required hashes

| Item | SHA-256 |
|---|---|
| GGUF `google_gemma-4-31B-it-Q4_K_M.gguf` | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| `llama-server` | `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609` |
| Embedded `tokenizer.chat_template` | `ae53464bf3be25802b3a5b37def7fd89667067d7577049b3b2d74c4d8de4c6d4` |
| Sweep 2 feature table / train-dev partition | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` / `7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82` |
| G.5 feature table / train-dev partition | `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` / `08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2` |
| Sweep 1 feature table / train-dev partition | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` / `6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a` |
| Receipts sweep 2 / G.5 / sweep 1 | `de95b218…` / `aa65bceb…` / `f06e37a9…` |
| `captures/pins.txt` | `4000cfcd14e9099675265b5cc61d499eb1e54aac2a8c9cdd42f0827f50c95c76` |
| `captures/receipts.txt` | `f4dfee291746160905720390e2a5fb89eacaf46fcab82f83b3daf65f9927839e` |
| `captures/gguf_metadata.json` | `4c82c4abcb57c001f19fd259671d12ad5d3073f26c9624953358f0efc57bf5aa` |
| `captures/gguf_meta.py` | `ac85032716f462f16c491f9f5e7372a774fb5417e93e53409e4d871e36c0a264` |
| `captures/COMMANDS.txt` | `87765488cef95fc3c832968689bf0751fccde7fd7af6165be45ae4d8d2bf7d49` |

## A4 review

The independent tier-E review branch is `review-20261210-a4-host-check-final`
@ `7ceb4ce100541cb3c0eb0b75ac6e2c6e5bcf5f1b`. Its first verdict was
**ACCEPTED WITH MINORS @ `b298f7ea8`**; the four minors (M1 executable command
transcript, M2 A4-draft citation, M3 registry field, M4 residual host-state
claim) and three nits were fixed at the new tip `c52e5c609`, and the recheck
**ACCEPTED @ `c52e5c609`** with no remaining blockers.

- **Reviewer.** `a4review2`, independent; no SSH, no host access, no job.
- **Prior verdict.** ACCEPTED WITH MINORS @
  `b298f7ea8faec50893fe335e5ce4c38cd48beabb`.
- **Fix commit.** `c52e5c609f20ec61d981054cbc6907613200a28a` (M1–M4 + nits).
- **Final verdict.** `FINAL VERDICT: ACCEPTED @
  c52e5c609f20ec61d981054cbc6907613200a28a`.
- **Review tip.** `7ceb4ce100541cb3c0eb0b75ac6e2c6e5bcf5f1b`. The review
  commit changes only `REVIEW.md`; `RECORD.md` and the captures are unchanged.

## Tests and checks

- `shasum -a 256` over the five captures equals `RECORD.md`'s table; the
  record's `COMMANDS.txt` hash was updated after the transcript fix.
- The receipt section of `captures/COMMANDS.txt` was run read-only on Ada and
  reproduced the committed `captures/receipts.txt` byte-for-byte (`diff` empty);
  the remote script passes `bash -n`.
- `captures/gguf_meta.py` reads only the GGUF header and key/value metadata;
  it seeks past tensor data, hashes only `tokenizer.chat_template`, and does
  not render a prompt, write, or spawn a process.
- No code changed, so no `r1/tests` claim is made for this record.

## HPO-REF production launch

| Item | Value |
|---|---|
| Signed note | `docs/r1/authorizations/hpo_ref_20261210.md`, sha256 `b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e` |
| Paper commit | `e97890db73c04c33b69ede4de7da2dd7dde647ca` |
| Launch checkout | `f09d73f19b1470de4467d15b4cf90609a0993201` (13 `docs/` paths over the paper commit; no code change) |
| Launcher | `r1/c3/d3/hpo_stage.py`, sha256 `efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d` |
| Preflight receipt | `stage-20261210f/preflight.json`, sha256 `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e` |
| Plan | canonical `a40e4f1a71de7be66a6c02d44be48a3d7927b68d6c5202cd6a14c75dc609c3f9`; file sha256 `b1694cd60ff157adbf4b0ee5a68d24a26dfc375f3debf36896590eaadfbe6269` |
| Job (stable name) | `tmux:hpo-ref-prod-20261210a`, pane pid `122481`; launcher pid `122485` |
| Stage / log | `/work/dwong/hpo_ref_stage_20261210/stage-20261210f`; log `…/prod-20261210a.log` |
| Start | `2026-12-10T09:15:30Z` |
| Workers / block | 8 campaign jobs, CPUs 0–23; `cpus-0-23.lock` held; CPUs 24–39 free; no GPU |
| Snapshot `09:20Z` | 24 campaigns ended / 32 started; 8 workers; no STOP; no `rc` file |

The launcher copied the signed note into the run inputs
(`run/inputs/note.md` sha256 `b2c4fa1f…`), with the preflight and plan bytes
unchanged. `run/inputs` has no other file. Log lines show successful worker
runs and SMAC initial design; the run is still in its campaign phase.

**Next for HPO-REF.** Monitor per batch (campaigns done, per-campaign worker
successes/failure classes, audit completion, pooled failure rate vs 18.53 %,
held CPU-h vs the 37.5 h bound, co-tenancy). On completion: seal, independent
review, then the single `d3_analysis analyse --hpo-ref` run per the note
(D.3a/D.3b reproduce exactly). Any STOP: report and do not relaunch without the
coordinator.

## Idle, running elsewhere, blocked

- **Running:** HPO-REF production on deepthought (job above). HTCondor job
  `760342.0` is Paper A (`pa-19-ft-20261207-r34`), running on TOpAS
  `c03-001-107`; not Paper B and untouched.
- **Idle:** TASL-2 and TASL-7 have no tmux server and no Paper B process;
  deepthought2 has only the old `mem_sample_*` sessions; Ada has only the
  pre-existing `perm`/`perm2` sessions. No Paper B job besides HPO-REF.
- **Blocked:** D.3c at its six prerequisites (report 166); A4 item 9 waits for
  Local's runner and coordinator admission; HPO-REF analysis waits for the
  sealed table.
- **Next round should check:** `tmux has-session -t =hpo-ref-prod-20261210a`,
  the `prod-20261210a.rc` file and log, then the stage's `stage.json` /
  `SHA256SUMS` when the session ends.

No STOP, no lease beyond the declared HPO-REF CPU block (`cpus-0-23`) and no
other submission this round. The A4 record does not authorize a run; the
HPO-REF launch is under the author's signed note. Publication to `main`
remains the coordinator's.
