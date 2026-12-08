# D.3b production launch — attempt record (8 Dec 2026)

Task `compute/20261208-01`; run ID `d3b-prod-20261208-a`; paper commit
`ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`; signed note
`docs/r1/authorizations/d3b_20261208.md` sha256
`3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`.
Launch base `origin/main` `fec06921da345e3e9d134838a31018bba1e38655`
(the coordinator's `R1-D3B-TERMINAL-AUDIT` merge).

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
  campaign, no proposal, no outcome value. Held chunk time recorded by
  the wrapper: 0.004142 h (it did not yet include full startup).
- This attempt is not part of the campaign evidence; it is an
  engineering launch STOP and is disclosed here.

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

## Attempt 02 — production launch

- Preflight PASS 2026-12-08T21:36:51Z–21:37:07Z on card 7
  (`GPU-3719bd35-06de-4674-7c7a-e56136fed589`), root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-02`.
- Launched 2026-12-08T21:37:26Z in tmux `d3b-prod-20261208-a-a02`,
  pane `%33`, supervisor pid 946998.
- Authority gate PASS; namespace check PASS; frozen synthetic analysis
  suite 53 passed, 18 subtests passed.
- Chunk 01 (`A3`/`digits_mlp`) started at 21:37:41Z; proposer ready at
  21:38:02Z; campaign `digits_mlp__s6201` was running at the snapshot in
  `captures/attempt-02/`.
- The 14 chunks then run sequentially on the same pinned card, one
  card at a time, with per-chunk sealing. Any STOP preserves the chunk
  and stops the driver; the next attempt uses a fresh root.

## Bindings

| Item | SHA-256 |
|---|---|
| driver `run_d3b_prod_20261208a.sh` | `e48015ed97f0bc93b082bd3de27b978cad6210132ad207be4c09f3381505c86b` |
| `make_launch.py` | `eb0cb3b534f329eac21f64814d53fee3cdc9dd463c105b71fc3af39b2fcdd6eb` |
| signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| deployment | `22e20cc9a646648827da65a1a9728c3709cee3dc6da4bfc89c538333d0c6bc10` |
| roster | `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6` |
| arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| campaign-environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| same-job smoke receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |

## Next

Monitor the driver log and `status/*.json`; report after each chunk and
immediately at 45 held device-hours. After the 14 chunks, the separate
terminal-audit checkout `052aa576` runs on deepthought under
`R1-D3B-TERMINAL-AUDIT`, then G7 and the one frozen paired analysis.
