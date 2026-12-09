# D.3b production launch — attempt record (8 Dec 2026)

Task `compute/20261208-01`; run ID `d3b-prod-20261208-a`; paper commit
`ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`; signed note
`docs/r1/authorizations/d3b_20261208.md` sha256
`3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`.
Launch base `origin/main` `fec06921da345e3e9d134838a31018bba1e38655`
(the coordinator's `R1-D3B-TERMINAL-AUDIT` merge).

**Erratum 9 Dec 2026.** Chunk 01 is INVALID, not PASS: all 360 worker
runs failed (missing `PATH`; `/usr/bin/python3` 3.10 against the 3.11
campaign venv). See `ERRATUM_CHUNK01_20261209.md`. Report 118 and the
sections below are corrected in place; no sealed byte was changed.

The launcher is an engineering wrapper around the reviewed
`r1.c3.d3.campaign_chunk` entry at the signed pin. It supplies the Ada
card/CPU leases, the systemd 20 GiB scope, the pinned campaign
environment and the proposer/sidecar lifetimes. The authority,
environment, deployment, roster, frozen-record and receipt checks are
inside the reviewed entry (`read_authority`, `verify_receipts`).

## Attempt 01 — stopped before any campaign

- Launched 2026-12-08T21:31:07Z in tmux `d3b-prod-20261208-a`, card 5
  (`GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`), root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a`.
- Proposer became ready at 21:32:05Z. The first chunk stopped at
  21:32:20Z with rc 2 before any campaign directory existed:
  `STOP: D.3b job PID 905909 lacks the exact leased CUDA environment`.
- Cause: the wrapper exported `CUDA_VISIBLE_DEVICES` in the shell after
  the shell had started, so `/proc/<job_pid>/environ` did not carry the
  assignment; the reviewed job check requires the assignment at exec.
- Scene preserved: `captures/attempt-01/` (`driver.log`, `STOP.json`,
  chunk log, launch/status records, preflight, `SHA256SUMS`). No
  campaign, no proposal, no outcome value. Actual lease hold by wall
  clock 21:31:08–21:32:21Z = 0.0203 h (the wrapper recorded chunk-only
  0.004142 h at the time).
- This attempt is not part of the campaign evidence; it is an
  engineering launch STOP and is disclosed here. The coordinator's
  attempt-01 review (`f9176098`) classified it as a §3.1
  infrastructure/admission failure, not a protocol STOP, and required
  record fixes R1–R5. Those fixes are in
  `RECORD_FIXES_R1_R5_20261208.md`; the original 19-entry manifest is
  kept as `SHA256SUMS.launch-117`.

## Fix before attempt 02

- The driver is started under `CUDA_VISIBLE_DEVICES=<leased UUID>` at
  exec and pins the run to that one empty RTX 6000 Ada card.
- The preflight checks the environment UUID, the card is rechecked
  empty at every chunk admission, and the job PID passed to the
  reviewed entry is the supervisor whose `/proc/environ` carries the
  leased UUID.
- The wrapper now counts each held chunk lease from card admission
  through chunk end (including make-record/probe/proposer startup) and
  writes `usage.json` plus a `THRESHOLD_45` marker at the signed
  45 held-device-hour reporting threshold.
- Attempt 02 uses a fresh root and attempt ID `a02`; the attempt-01
  root is preserved and never reused.

## Attempt 02 — chunk 01 INVALID (see erratum), chunk 02 pre-campaign stop

- Preflight PASS 2026-12-08T21:36:51Z–21:37:07Z and again at launch on
  card 7 (`GPU-3719bd35-06de-4674-7c7a-e56136fed589`), root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-02`.
- Launched 2026-12-08T21:37:26Z in tmux `d3b-prod-20261208-a-a02`,
  pane `%33`, supervisor pid 946998. The literal shell line was not
  preserved; the reconstruction is in
  `RECORD_FIXES_R1_R5_20261208.md` (R3).
- Authority gate PASS; namespace check PASS; frozen synthetic analysis
  suite 53 passed, 18 subtests passed.
- **Chunk 01 (`A3`/`digits_mlp`) INVALID — erratum 9 Dec.** 21:37:41Z–22:11:06Z,
  wall 2004.373 s, held 0.556770 h, rc 0, sealed
  `6d0d6a16d779aa84ed0ce76d2d4b5f324ed6a258e542bc6bf34ceac8ae2e0be5`.
  The seal is real but the content is not valid evidence: **all 360
  charged worker runs failed** (`success=False`, empty metrics, 0.1–0.6 s),
  and the other 12 proposals were no-op edits. The cause is the missing
  `PATH` export in this wrapper: `python3` resolved to `/usr/bin/python3`
  (3.10), while the campaign venv is 3.11.12 with cp311 numpy.
  `ERRATUM_CHUNK01_20261209.md` reproduces the read-only diagnosis and the
  counts. No outcome value was read or published. Report 118's "PASS" is
  withdrawn.
- **Chunk 02 (`A5`/`digits_mlp`) stopped before any campaign.** Start
  22:11:10Z, end 22:13:30Z, wall 140.409 s, held 0.039002 h, rc 2,
  sealed
  `60818f549d95d2072d0e1caef5a9f6686008abc2d9c3e68309506d0758704812`.
  The A5 factory called `pool_tokenizers(local_files_only=True)` before
  `run_chunk`; the campaign process inherited Ada's
  `HF_HOME=/data1/zhixu/.cache/huggingface`, which lacks the six
  tokenizer snapshots. The six are in the P.4 assets cache. No
  campaign, proposal, manager call or worker run exists; only
  `node/{train.py,benchmark.py}` was written. The driver stopped with
  `STOP.json` code 90 at 22:14:32Z and sealed the root
  `78f79fbeed6387bd9a75fe570a77c381dfd63bd2e66aadbf38d2d2b81de6bc73`.
  Full analysis: `captures/attempt-02/CHUNK-02-STOP_20261208.md`.
- Chunk-by-chunk counts and the stop are in `CHUNK_LOG.md`; the
  once-per-chunk summary is under `captures/attempt-02/chunks/`.
- The run is stopped at 2 of 14 chunks (chunk 02 must be re-attempted).
  Total held across attempts:
  0.616072 h (attempt 01 0.0203 + attempt 02 0.595772). The signed
  45-hour threshold is reported at a total of 45.000000 h, i.e. when an
  attempt-03 total reaches 44.383928 h.

## Attempt-03 candidate (prepared, not run)

`captures/scripts/run_d3b_prod_20261208a.sh` sha256 `5a88a670…`. It
differs from attempt 02 only in host-side launch mechanics:

- `export HF_HOME=/data1/zli538/paperb_p4_phase2_20261206/assets/hf`
  (the six tokenizer snapshots; the environment record's own scripts
  use this path);
- explicit `D3B_RUN_ROOT`/`D3B_ATTEMPT` required, and a root holding
  `STOP.json`, `SHA256SUMS`, `DONE` or `PREFLIGHT_ONLY_DONE` is refused;
- the held-time total starts at the prior attempts' 0.616072 h.

Diff: `captures/attempt-02/attempt-02-vs-attempt-03.diff`. Attempt 03
must use a fresh root and attempt id, and must not start until the
coordinator accepts the chunk-02 classification and an independent
review accepts this wrapper diff.

## Bindings

| Item | SHA-256 |
|---|---|
| signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| deployment | `22e20cc9a646648827da65a1a9728c3709cee3dc6da4bfc89c538333d0c6bc10` |
| chunk roster | `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6` |
| arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| campaign-environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| same-job smoke receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| attempt-01 driver | `fb9c380fbd3a53471df5b14270bc5e966c162b68ecad852092bd85a2ea20be5e` |
| attempt-02 driver | `e48015ed97f0bc93b082bd3de27b978cad6210132ad207be4c09f3381505c86b` |
| attempt-03 candidate driver | `5a88a6705e58ec0e7e7f1dcf973707429f11de24c45274733e8624f7533dce2e` |
| `make_launch.py` | `eb0cb3b534f329eac21f64814d53fee3cdc9dd463c105b71fc3af39b2fcdd6eb` |
| `preflight_authority.py` | `4e407b08f291e550f32359dd51f41cb2db4ad036f2d39439848217333e1c83c0` |
| attempt-01 root seal | `2d1078517a8792b70f49ad02508975376630a0fee5874937d91d423a4052d552` |
| attempt-02 root seal | `78f79fbeed6387bd9a75fe570a77c381dfd63bd2e66aadbf38d2d2b81de6bc73` |
| chunk 01 seal | `6d0d6a16d779aa84ed0ce76d2d4b5f324ed6a258e542bc6bf34ceac8ae2e0be5` |
| chunk 02 seal | `60818f549d95d2072d0e1caef5a9f6686008abc2d9c3e68309506d0758704812` |
| original record manifest (`SHA256SUMS.launch-117`) | `6cd54a5445fd408b0fd79959026689b1213d0c0c611aee0a63a68153fe622108` |

## Next

- Coordinator: confirm the chunk-02 §3.1 infrastructure classification
  and route an independent review of the attempt-03 wrapper diff.
- Compute: after acceptance, launch a fresh attempt 03 (`D3B_ATTEMPT=a03`,
  new root) and continue the remaining 13 chunks, reporting after each
  chunk and at the 45 held-device-hour threshold.
- After all 14 chunks: the separate terminal-audit checkout `052aa576`
  runs on deepthought under `R1-D3B-TERMINAL-AUDIT`, then G7 and the one
  frozen paired analysis.
