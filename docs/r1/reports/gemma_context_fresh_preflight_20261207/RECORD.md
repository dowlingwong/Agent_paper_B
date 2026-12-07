# Gemma 4 context-interface pilot — fresh preflight and smokes

**Task.** `compute/20261207-03` (Gemma 4 31B original vs corrected diff interface, paired
CIFAR-10 development pilot; runbook §2 item 3). This record covers the **fresh preflight and
smokes required before coordinator admission**. It is not the launch record and records no
campaign value.
**Base.** `origin/main` `b9a8c6120bf8465f5019e6aad10f261c56dfb925`; queue
`origin/coord/coordinator` `5c900c181510a0741798e3f4fcd961d8862951a9`.
**Date.** `2026-12-07T18:06Z`–`18:13Z`. **Host.** Ada `ucrtasl`, user `zli538`. **No campaign was
started and no label or test value was read.**

## Status

**Fresh preflight PASS (17/17), endpoint smoke PASS, isolated-worker smoke PASS on both
interfaces.** Launch is **not** started: the card requires coordinator admission of this fresh
record, and the released P.4 phase-2 grid still owns the cards its learning stage will use
(`run-learning.sh` starts one worker per GPU 0–7). The two pilot cards were released cleanly
after the smokes (GPUs 5 and 6 back to 5 MiB / 0 %); the pilot server and the support cgroup are
stopped. Launch waits for admission and for two cards that P.4 `select`/`calibrate`/`learning`
does not need.

## Fresh checkouts and pins

| Object | Value |
|---|---|
| Paper checkout | `/data1/zli538/paperb_gemma_context_20261207/fresh-20261207/repo`, `git rev-parse HEAD` `b9a8c612…`, `git status --porcelain` empty |
| Harness `original` | fresh clone at `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98` + `validation_only.patch` (`a3bbecfe…`); 5 patched files match `SPEC_ORIGINAL.patched_files` exactly |
| Harness `corrected` | same base + validation patch + `context_only.patch` (`86c9fb50…`); 6 patched files match `SPEC_CORRECTED.patched_files` exactly |
| `SPEC_ORIGINAL.json` | `b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd` |
| `SPEC_CORRECTED.json` | `5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e` |
| Derived train-only data | fresh `prepare-data` from the canonical source (`43fdf860…`); manifest `ac954e82b5bfefb4065d99fd835fffbf0b2a686c74b6e088648ea4af79c87e6f`; files `data_manifest.json`, `train_x.npy`, `train_y.npy` only |
| `check-pair` | PASS — `729 distinct seeds for eight paired starts; neither spec collides with prior assignments` |
| Gemma GGUF / llama-server | `2959c1b0…` / `4abcf320…` (the static-preflight values re-used; the binary is the pinned build) |
| Preflight record | `c0b63c260c44cac865dcb8531d499ede843a93e0f72e5287807353d53a25f4c3` |
| Worker environment | `c13ebcd984f7a66321c91c7f71c51b86112abb67bcc9e3126508ed220ef24f7c` |
| Endpoint smoke | `042c3261e93cabe4c4076b6f780dc7d6dd850dacab7f9835d95a9ccbcbb0238e` |
| Server receipt | `0e4a8c0dbec2862317953d2f3ebffbacb3f352c494215312c1a09e66936c8fa1` |
| Sandbox smoke, original | `792a71746a27cd136eec2e27b31d3717a0dc67d6a7945dad2a5575f59b9be1f8` |
| Sandbox smoke, corrected | `f55a4439cb4310b12da4a3a5e138b57cff04f04220772a53c67d82c5f8339426` |

The fresh checkouts are independent of the static-preflight staging checkouts
(`…/harness-original`, `…/harness-corrected`), which are patch-verification artefacts only.

## Preflight checks (17/17 PASS)

`spec_sha256`, `seed_namespace`, `data_only_training_arrays`, `data_manifest_sha256`,
`original_manifest_sha256`, `no_cifar_test_arrays`, `harness_head`, `harness_patch_files`,
`harness_patched_hashes`, `baseline_train_sha256`, `worker_gpu_class`, `worker_gpu_empty`,
`server_gpus_loaded`, `server_gpus_distinct`, `worker_lock_free`, `cgroup_parent`,
`cgroup_memory_limit`.

Worker GPU: index 6, `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`, empty at the check. Proposer
GPU: index 5, `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`. Worker cgroup: a `Delegate=yes` service
`gemma-context-worker-cg-20261207.service` with `memory.max` 17179869184; worker CPUs 0–3. Both
GPUs are RTX 6000 Ada 48 GB, driver 545.23.08.

## Endpoint smoke (PASS)

`llama-server` was started from the pinned binary with the recorded Exp 3 command, current
paths, GPU 5 and `127.0.0.1:18083`: context 32,768, max 4,096 tokens, temperature 0.2, thinking
off, q8_0 K/V, one sequence, no prompt cache, unchanged history. The synthetic v2-diff smoke
produced a valid proposal/diff: `pass true`, parse error `null`, 855 prompt + 467 completion
tokens, 13.245 s, diff `0f27a359…`. The server log shows model load and `listening on
http://127.0.0.1:18083`.

## Isolated-worker smokes (both PASS)

One real `sandbox_smoke` run per fresh harness checkout, through `WorkingCopyRunner` with the
read-only root, a 16 GiB cgroup limit, four CPUs and the bound 13.347 s census maximum:

| Interface | Outcome | Elapsed | Isolation | Shim | Cgroup removed |
|---|---|---|---|---|---|
| original | `ok`, value `0.531` | 16.453 s | effective, no exceptions | loaded | yes |
| corrected | `ok`, value `0.531` | 16.129 s | effective, no exceptions | loaded | yes |

Both runs used `ac954e82…` and train/split seed `33210101`; the shim loaded; no process was
left over; `returncode 0`, no timeout.

## Infrastructure note (disclosed)

The first sandbox-smoke attempt (`smoke/sandbox-original`, `smoke/sandbox-corrected`) failed in
its `preexec_fn` with `launch_error`, because the first worker cgroup was a plain
`systemd-run --scope` without `Delegate=yes`; the user session cannot migrate a child into that
subtree. It produced no run and no value. Fixed at the host level by a transient service with
`Delegate=yes` and by running the smoke driver itself inside a `systemd-run --scope` under the
same `app.slice`. Both failed attempt directories are preserved on Ada and are **not** evidence.
The successful reruns are `sandbox-original-2` / `sandbox-corrected-2`.

## Journal

| Task | Host | Kind | Key | Status |
|---|---|---|---|---|
| `compute/20261207-03` | `ada_server` | tmux | `gemma-context-preflight-20261207` | intent → submitted (pane `253161`; GPU 5, port 18083) |
| `compute/20261207-03` | `ada_server` | tmux | `gemma-context-sandbox-smoke-20261207` | intent → submitted (pane `265397`; failed attempt, disclosed) |
| `compute/20261207-03` | `ada_server` | tmux | `gemma-context-sandbox-smoke-20261207-b` | intent → submitted (pane `280329`; systemd scope `gemma-context-smoke-driver-20261207`) |

No unresolved intent. Both sessions and the support cgroup are stopped; the campaign key
`gemma-context-cifar10-20261207` is still unused.

## Teardown

`2026-12-07T18:13:08Z`: tmux `gemma-context-preflight-20261207` killed, cgroup service
`inactive`; `ps` shows no `llama-server` or Gemma process; GPUs 5 and 6 at 5 MiB / 0 %; GPU 4
still the P.4 grid. Capture: `captures/smoke-teardown.txt`.

## Cost

Preflight server held GPU 5 for 6.5 min (0.108 held GPU-h); the two successful worker smokes
held GPU 6 for about 33 s (0.009 held GPU-h); the failed attempt added about 0.2 s. Total
**≈0.12 held GPU-h**, far below the pilot's 47.5 combined planning ceiling. No campaign charges.

## What remains before launch

1. Coordinator admission of this fresh preflight/smoke record.
2. Two RTX 6000 Ada cards that P.4 `select`/`calibrate`/`learning` does not need, with a fresh
   P.4 progress check.
3. Fresh per-shot journal intents (`gemma-context-<interface>-<start>-a<attempt>`), a fresh
   server receipt for the launch window (new preflight/smoke hashes), the 16 paired attempts,
   then the paired readout and independent review before publication.

## Decided alone

Used idle Ada cards 5 and 6 for a short preflight/smokes while the P.4 grid ran only on GPU 4;
did not take cards that the imminent P.4 learning stage needs; released both cards and stopped
the server before any learning start; reran the failed sandbox smoke on a corrected delegated
cgroup in new attempt directories. No spec, seed, budget, pin, signed condition or host rule
changed; no campaign was started; no value or label was read.
