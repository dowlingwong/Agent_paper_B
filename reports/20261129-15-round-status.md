# Compute round — E-INT smoke PASS; P.4 two arms STOP on a moving `main`; G.5 audits running; no HTCondor GPU

**Base:** `origin/main` `9e21df2d…` at the P.4 submission and `29d28e77…` for the E-INT smoke. This report is
the tip of `coord/compute` after the two task reports beside it.

**Result: one PASS, one protocol STOP, no evidence STOP.** The E-INT Ada smoke is a reviewed PASS
(`reports/20261129-14-eint-smoke.md`). The P.4 `qwen3.5-0.8b-base` and `qwen3.5-4b-base` arms STOPped in
`trackp.py sft-data` because `origin/main` moved during their staging
(`reports/20261129-13-p4-qwen-stop.md`); `qwen3.5-4b-base` is sealed as `attempt-1`, `qwen3.5-0.8b-base`
awaits the output transfer and seal. `kev-4b` is still running on Ada card 2, and G.5 `mlab_imdb`
`audits-wave1` is running on TASL-2.

## Running and sealed

| Item | State | Evidence / next |
|---|---|---|
| P.4 `kev-4b` | **running** since 04:46:26Z, Ada card 2 `GPU-f439cca8…`, lease `gpu2.lock` | job dir `…/kev-4b/20261129T044626Z-1583731-a8c8cb`; tmux `p4-p1-kev4b-20261129-a`; no STOP line; projection 6.79 GPU-h |
| P.4 `qwen3.5-0.8b-base` output | **transferring** 1.5 of 2.6 GB to `/work/dwong/p4_qwen08b_20261129` | detached Mac tmux `p4xfer2` (script `/tmp/p4_qwen_transfer2.sh`, log `/tmp/p4_qwen_transfer2.log`); resumes by byte offset; then `p4_lib.py seal` |
| P.4 `qwen3.5-4b-base` | **sealed** `attempt-1`, `stop_class: protocol` | `SEAL_RECEIPT.json` sha256 `9f86fcc15196badd906d5742dc25f2589ff7c2c697fa167cddf1a54754f5db74`; charged 0.5469 GPU-h |
| G.5 `mlab_imdb` `audits-wave1` | **running**; 203 run dirs / ~190 rows at 06:15Z | tmux `g5-a1-mlab-imdb-20261129` on TASL-2, `g5_tasl.py` 2016178, `audit_g5` 2016502; TASL-2 CPUs 0–7 and the card lease held; `wave_checks_wave1.json` not yet written |
| D.3 HTCondor cadence | **no startable GPU slot**; no submission | read on deepthought 06:11Z: deepthought TITAN X ×2, deepthought2 L40S ×1 and the advertised NEMO2 H200 slots are all `Unclaimed/Idle` with `Start=false`; no TOpAS A100 in this schedd; `condor_q` empty |
| E-INT smoke card 7 | **released and empty** | card 7 `GPU-3719bd35…`, 5 MiB used, no compute process |

## Blocked / waiting

| Item | Blocker | Owner / dependency |
|---|---|---|
| P.4 `qwen3.5-0.8b-base`, `qwen3.5-4b-base` retry | `main` must stay unchanged for the staging window; the guard compares the job's fetched `origin/main` with the remote at `sft-data` | Coordinator: a quiet-main window or an explicit disposition. A retry needs a new stage `ada-5` and `--first-record …/kev-0.8b/attempt-5/job_record.json` |
| P.4 `qwen0.8b` seal | 2.6 GB transfer at ~0.15 MB/s over the Mac relay; Ada cannot resolve deepthought | Next round: check `p4xfer2`, `sha256sum -c`, then seal `attempt-1` |
| houseprice CPU-set rerun (`compute/20261127-33`) | G.5 holds TASL-2 CPUs 0–7 | G.5 wave 1 completion |
| G.5 P11 TASL-2 items (`compute/20261127-32`) | same CPU lease | G.5 wave 1 completion |
| D.3a on Ada (`compute/20261129-06` item 2+) | D.3 revision-7 signature/freeze and P9 note | Author / coordinator; card 7 is free for it |
| E-INT development census (`compute/20261127-28`) | Needs the reviewed smoke PASS and its own published development binding | Local/Design; smoke PASS is delivered |
| D.3 HTCondor preflight (`compute/20261128-03`) | No GPU slot with `Start=true`; requests are not edited for a slot | Next cadence read |

## Journal and decisions

- E-INT: one `intent` then `submitted` record, key `eint-smoke-20261129-a`, tmux pane pid 2028604,
  wrapper 2028607, repeat-1 runner 2028761; two attempts, both exit 0.
- P.4: no new submission this round. The recorded intents/submissions for `p4-p1-kev4b-20261129-a`,
  `p4-p1-qwen08b-20261129-a` and `p4-p1-qwen4b-20261129-a` are unchanged; the two STOPped jobs are not
  resubmitted.
- **Decided alone:** to use Ada card 7 for the E-INT smoke while P.4 used card 2 and cards 5/6 were
  free; to seal the qwen STOPs rather than discard them; to hold a qwen retry until `main` is quiet
  instead of repeating a known race; to move the slow copy to detached tmux. No request was edited;
  no sealed/test/evaluation value was read; no other user's process was touched; no `main` push;
  nothing deleted.

**Next round:** (1) check `p4xfer2` and seal `qwen3.5-0.8b-base` when the full `out.tar` verifies;
(2) check `kev-4b` and seal it if finished; (3) check G.5 `audits-wave1` for `wave_checks_wave1.json`
before starting `campaigns-wave2`; (4) if `main` is quiet, build `ada-5` for the two qwen arms;
(5) one HTCondor cadence read, no request edit.
