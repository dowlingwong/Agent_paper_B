# Compute — `compute/20261129-12`: stage `ada-6` ready; `kev-4b` seal blocked on the output transfer

**Task:** `compute/20261129-12` (freeze extended to the end of every P.4 phase-1 arm; seal `kev-4b`, then
relaunch it). **Base:** `origin/main` `30c09003f3c918d3253f5b81ddbfed089b50d68e`.

**Result: no submission yet — the card's own seal step gates it.** Stage `ada-6` is built and its
`p4_switch.py check` passes. The `kev-4b` `attempt-1` seal is waiting on the 8.1 GB `out.tar` transfer
(detached tmux `p4xfer-kev4b`). `p4_switch.py submit` refuses a second `kev-4b` submission while
`attempt-1` is unsealed (cap check: "a submission that is not sealed yet"), so I did not submit or
launch the retry ahead of the seal.

## State

| Item | Value |
|---|---|
| Stage `ada-6` | `/work/dwong/p4_relaunch_20261129/stage/ada-6`; `STAGE_MANIFEST.json` `e2caa07731c81af94f6d6a9e2b2fe23198811f3b212d919c18a15bf69c2ce766`; `p4_spec.json` `459f799b…`; check PASS (note `06df8772…`, direct `ada_rtx6000`, projection 20.57 GPU-h) |
| `kev-4b` attempt-1 | protocol STOP at 07:10:27Z, 2.3895 GPU-h, records kept (report 18) |
| Transfer | tmux `p4xfer-kev4b`; destination `/work/dwong/p4_kev4b_20261129`; 327,254,016 / 8,123,320,320 B at 07:27Z; resumable; ends with `sha256sum -c SHA256SUMS` |
| qwen arms | both running, past `sft-data` (report 17) |
| G.5 `mlab_imdb` | running; 275 rows / 276 run dirs at 07:27Z; no `wave_checks_wave1.json` |

## Next round's exact sequence

1. When `p4xfer-kev4b` logs `VERIFIED`, run on deepthought from the `29258776` checkout:
   `p4_lib.py seal /work/dwong/p4_kev4b_20261129 r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json --arm kev-4b`;
   verify `stop_class: protocol`, `identity_verified: true`, `sums: verified`, and record the receipt sha256.
2. Record the intent (key `p4-p1-kev4b-20261129-b`), then
   `TRACKP_P4_ENABLE_REAL=1 p4_switch.py submit --stage …/ada-6 --note docs/r1/authorizations/trackp_p4_20261128.md --enable --arm kev-4b --first-record …/kev-0.8b/attempt-5/job_record.json --spec r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json`.
3. Copy `ada-6` to `/data1/zli538/paperb_p4_20261129/stage/ada-6`, launch on empty card 2 or 7 with
   `p4_direct.py launch --stage …/ada-6 --arm kev-4b --gpu <card>`, then record `submitted` with the tmux
   name, pid and job directory.
4. Report each arm's end (sealed, `stop`) so the coordinator can lift the extended freeze.

**Decided alone:** to build `ada-6` now rather than wait for the transfer; not to bypass the switch's cap
check by submitting before the seal. No request was edited; no other user's process was touched; no
`main` push; nothing deleted.
