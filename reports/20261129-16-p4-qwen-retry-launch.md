# Compute — P.4 qwen STOP sealed; both qwen arms relaunched from `ada-5` under the main freeze

**Task:** `compute/20261129-11` (with `compute/20261128-25`, `compute/20261129-08`, `compute/20261129-09` items 1–2)
under the published note `docs/r1/authorizations/trackp_p4_20261128.md` (sha256
`06df87721bc1470d50240fdd25f87ee443079368869805465dcef29c885e34d9`). **Base:** `origin/main`
`30c09003f3c918d3253f5b81ddbfed089b50d68e` (the coordinator's main-freeze commit);
`origin/coord/compute` parent `f40d12b460a7c8fbfb7395a5e301264c78fcb5d2`.

**Result: no evidence STOP.** The verified `qwen3.5-0.8b-base` output was sealed as `attempt-1` (protocol STOP,
`identity_verified: true`, `sums: verified`, 0.8019 GPU-h). Both qwen arms were then resubmitted through
`p4_switch.py` from a **fresh stage `ada-5`** and launched on empty Ada cards 5 and 6; both are running and past
the launch checks, with no STOP line. `kev-4b` continues on card 2. G.5 `mlab_imdb` `audits-wave1` is still
running. The HTCondor cadence read found no startable GPU slot; nothing was submitted there.

## P.4 qwen arms

| Item | Value |
|---|---|
| Seal | `/ceph/srv/dwong/paperb/trackp_p4/trackp-p4-p1-20261122-a/qwen3.5-0.8b-base/attempt-1` |
| `SEAL_RECEIPT.json` | sha256 `182c77318b85e6d5fc22e3a0e1e8a8a9e123c02e09c3c8f1899924da6b4e6898`; `stop_class: protocol`; `charged_gpu_hours: 0.8019`; card `GPU-5357dc5f…`; `other_processes_start/end` 0/0 |
| Seal inputs | `out.tar` 2,615,142,400 B sha256 `0a703d4f…`; `job_record.json` `8a614d20…`; `direct_launch.json` `00759ed0…`; `p4_run.log` `ecb42e5b…`; `SHA256SUMS` verified before the seal |
| Transfer | completed 06:31:46Z at `/work/dwong/p4_qwen08b_20261129`; `sha256sum -c SHA256SUMS` OK (`out.tar: OK`, `job_record.json: OK`) |
| Stage `ada-5` | built on deepthought from `29258776` against the pinned `sweep1_v3` table and receipted partition; `STAGE_MANIFEST.json` `e2caa07731c81af94f6d6a9e2b2fe23198811f3b212d919c18a15bf69c2ce766`; `p4_spec.json` `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa` |
| Switch check | PASS: note `06df8772…`, spec `459f799b…`, manifest `e2caa077…`, direct `ada_rtx6000`, projection 20.57 GPU-h |
| Submit markers | qwen0.8b `225136d77b6917fc0403836bce34965305cf23d4e25a73bfe1bc41c685ece0ab` (06:54:32Z); qwen4b `89137efa5dd8416e9e3354b40d1a51a25835ec7e29a70cc43c1032c057a93fe7` (06:54:48Z); `P4_SUBMISSIONS.jsonl` `6f6be7214b0e659423be46f656b0072317f337484495316d027f6b301e77bdb0` |
| First record | `kev-0.8b/attempt-5/job_record.json` sha256 `d615c702d26aa81c7309b99aca21303acaa5a9cea7eb7c852ca4fddf9e721df9` |
| Cap after submit | qwen0.8b: 16.3033 charged + 3.01 projected = 19.3133; qwen4b: 20.5683 + 7.25 = 27.8183; threshold 40 GPU-h (reporting only) |

### Launches (one arm per empty card)

| Arm | Start (UTC) | tmux / pane pid | Launcher pid | Card (start occupancy 0) | Job directory |
|---|---|---|---|---|---|
| `qwen3.5-0.8b-base` | 06:55:36 | `p4-p1-qwen08b-20261129-b` / 2316779 | 2316781 | 5 `GPU-5357dc5f…`, lease `gpu5.lock` | `…/qwen3.5-0.8b-base/20261129T065536Z-2316781-596106` |
| `qwen3.5-4b-base` | 06:55:38 | `p4-p1-qwen4b-20261129-b` / 2316835 | 2316837 | 6 `GPU-3b36edea…`, lease `gpu6.lock` | `…/qwen3.5-4b-base/20261129T065539Z-2316837-b5f976` |

Both `direct_launch.json` records read `status: running`, `other_processes_start` count 0, the per-card lease
held, and the stage copied to `/data1/zli538/paperb_p4_20261129/stage/ada-5` with manifest and both markers
verified on Ada. At 06:56Z both jobs were still in `p4_direct.py` clone/staging (the `trackp.py sft-data`
process had not started); this report does **not** claim they passed `sft-data`.

## Running / sealed elsewhere

| Item | State | Evidence / next |
|---|---|---|
| P.4 `kev-4b` | **running** since 04:46:26Z on Ada card 2 (`p4-p1-kev4b-20261129-a`) | in `sft-dev` at 06:51Z; projection 7.29 GPU-h; seal when it finishes |
| P.4 `kev-0.8b` | **sealed** `attempt-5`, STOP-free, 1.0127 GPU-h | unchanged |
| P.4 qwen STOPs | **sealed** `attempt-1` (protocol) for both | qwen0.8b 0.8019 GPU-h; qwen4b receipt `9f86fcc1…`, 0.5469 GPU-h |
| G.5 `mlab_imdb` `audits-wave1` | **running**; 245 rows / 246 run dirs / 15 state files at 06:56Z | tmux `g5-a1-mlab-imdb-20261129`, `audit_g5` pid 2016502, GPU 100 %; `chunk.json` 44 units, `stop: null`; `wave_checks_wave1.json` not yet written |
| D.3 HTCondor cadence | **no startable slot**, no submission | read on deepthought 06:56Z: deepthought 2 TITAN X, deepthought2 L40S and NEMO2 L40S/H200 idle with `Start=false`; `g4401` Drained `Start=undefined`; `condor_q` empty |

## Tests and checks

- Note, spec and stage checked by `p4_switch.py check` (PASS) and again inside `submit`; launch binding records
  `paper_commit 67292ac4…`, `head 29258776…`, `main 30c09003…`.
- The pinned table/partition inputs were re-hashed before staging: `proposals.jsonl` `d0048567…`,
  `configs.json` `b585b727…`, `build.json` `7f56619c…`, `label_block.traindev.jsonl` `6a6327a3…`,
  `RECEIPT.json` `f06e37a9…`.
- No code change; no repository test suite applies to a run. No separate review is asked for a run; the
  independent reviews of the signed spec/note and the launcher were completed in earlier rounds.
- No sealed, test or evaluation value was read.

## Journal

`intent` then `submitted` were recorded for keys `p4-p1-qwen08b-20261129-b` and
`p4-p1-qwen4b-20261129-b`, with the tmux names, pane/launcher pids, card UUIDs and job directories above.
No duplicate submission was made: the failed `-a` attempts are sealed and their tmux sessions are gone.

## What happens next

1. Watch both qwen job logs for the `sft-data` → `sft-dev` transition (expected around 07:30–07:45Z from the
   earlier 33/48-minute staging runs). **As soon as both are past `sft-data`, push a one-line
   "P.4 qwen past sft-data" report so the coordinator can lift the main freeze.**
2. Let both qwen arms train; transfer and seal each on completion (new attempt directories, never resumed).
3. `kev-4b`: keep running; seal when it finishes (projection 7.29 GPU-h).
4. G.5 `mlab_imdb`: continue `audits-wave1`; `campaigns-wave2` only after `wave_checks_wave1.json`.
5. D.3a on Ada waits for the revision-7 signature/freeze and P9 (author/coordinator); card 7 stays free.
6. E-INT census waits for its published development binding; houseprice/P11 TASL-2 wait for the TASL-2 CPU
   lease held by G.5.

**Decided alone:** to seal the completed qwen0.8b transfer as `attempt-1` before relaunching; to build a fresh
stage `ada-5` instead of reusing `ada-4` (the once-only markers are per stage); to place the retries on empty
cards 5 and 6 and leave card 7 for D.3a; to keep `kev-4b` untouched on card 2; to do the cadence read only.
No request was edited for a slot; no other user's process was touched; no `main` push; nothing deleted.
