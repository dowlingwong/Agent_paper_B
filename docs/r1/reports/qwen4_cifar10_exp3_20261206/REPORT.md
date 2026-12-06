# Exp 3 CIFAR-10 proposer pilot — STOP before the first baseline run (pinned worker sandbox)

Task `compute/20261206-05`. Development only. Spec
`docs/r1/proposals/qwen4_cifar10_pilot_20261206/SPEC.json` sha256
`af183c8caf9d0a207d7c86f8fa5e24b4f22ac1ee69e99f65ab2169a37d5ec87f`; base of this branch
`6631a0b3808ebc65b7f5fceadb99e031232fe122`.

## Result (five lines)

- **STOP, before any candidate call or run.** Both proposer servers loaded and both synthetic endpoint
  smokes passed; the 17-check isolation preflight passed. The first campaign attempt then failed in
  the pinned worker sandbox at its final read-only-root remount, with **0 proposer calls, 0 candidate
  runs, 0 audits and 0 baseline runs**.
- **Exact stop.** `RunnerError: this host refuses the worker sandbox (AR_ERROR isolation: worker
  sandbox setup failed at pivot_root: OSError(14, 'read-only root: Bad address'))`; the attempt
  record classifies it as `stop_kind: review`.
- **Cause is in the pinned harness, not the Ada resources.** The failing call in
  `src/autoresearch/trackg/node_lib/ar_isolated.py` at harness `cbf7a003` passes **four** arguments to
  the five-argument C `mount(2)` (`source, target, fstype, flags` with no `data`); every earlier mount
  in the same function passes five. On Ada the unset fifth argument is not zero, so the kernel reads a
  bad pointer and returns `EFAULT` at the read-only remount. The helper is protected by the signed
  harness pin; Compute did not edit it, add a waiver, or start a second attempt.
- **No evidence was produced.** Attempt `qwen4_35b_a3b-33110101-a1` contains only the STOP record and
  an empty campaign ledger. The scene is preserved (attempt, preflight, receipts, logs, cgroup); the
  two servers were stopped after the stop to free Ada GPUs 5/6.
- **Route:** a reviewed harness fix (add the missing `None` data argument) with a re-pinned
  `harness_base` / `validation_kit_frozen_sha256`, then a fresh preflight, smoke and campaign. A
  `no_worker_sandbox` waiver would remove an isolation property the spec requires and is not
  recommended.

## What passed before the stop

Host Ada (`ucrtasl`), RTX 6000 Ada. Both servers were built at the Exp 1 llama.cpp commit
`527b67126edabbaec810786ef4ffa98046f6e7b0` with CUDA 12.3 for sm_89; the binary is
`4abcf3205804e61c618ede7a72fd21aaf9a7c742b9a00a5cfbcaf134d45c7161`.

| Check | Result |
|---|---|
| Qwen4-35B-A3B Q4_K_M on GPU 5, port 18081 | `/health` ok; `/v1/models` reports `n_ctx=32768`; synthetic smoke **PASS** (1,548 completion tokens, 11.9 s) |
| Gemma 4 31B Q4_K_M on GPU 6, port 18082 | `/health` ok; `/v1/models` reports `n_ctx=32768`; synthetic smoke **PASS** (467 completion tokens, 13.3 s) |
| Isolation preflight `fa33cabe…` | **17/17 PASS** — spec/seed namespace/data-only arrays/original manifest, exact harness patch, worker GPU empty and class, both server GPUs loaded and distinct, worker lock free, delegated cgroup with `memory.max=16 GiB` |
| Model bytes | Qwen4 `3541f3a4…` / `5adee87d…` / `70d8ede7…`; Gemma `2959c1b0…` — all match the spec |

Server settings were the spec settings: context 32,768, max 4,096 generated tokens, temperature 0.2,
thinking off, q8_0 K/V, one sequence, no prompt cache. Exact commands and hashes are in the two
`server-receipt.json` files and `servers/*/server-command.txt`.

## The failing step

`pilot.log` records the failure **2.4 s** after the attempt started:

```
ar_isolated.py, in setup
  _check(libc.mount(None, b"/", None,
                    ctypes.c_ulong(_bind_remount_flags(_source_mount_flags("/"), True))),
         "read-only root")
OSError: [Errno 14] read-only root: Bad address
```

`ar_isolated.py` sha256 `37d99ab092c73d885b95daa443d0b145148f0b02a6ff464e055704c39e48b610`
at harness `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98`. The full snippet is in
`SANDBOX_EVIDENCE.txt`; the analysis is in `SANDBOX_DEFECT.md`.

The attempt's `occupancy` shows worker GPU 7 exclusively held at start and end with 0 other
processes, so this is not a card-sharing or resource failure.

## Cost

| Item | Value |
|---|---|
| Campaign proposer calls / candidate runs / audits / baseline runs | 0 / 0 / 0 / 0 |
| Campaign GPU-hours | **0** |
| Server cards held | 2 cards, `16:13:03Z`–`16:22:52Z` ≈ **0.33 GPU-hour held** (active smoke ≈ 0.007) |
| Preflight/smoke wall time | ~1 min preflight, ~25 s total smoke |

## Files

- `attempt.json` — STOP record (`stop_kind: review`, `search.calls=0`).
- `pilot.log` — driver log and traceback.
- `PREFLIGHT.json`, `WORKER_ENVIRONMENT.json` — 17/17 PASS, cgroup and GPU details.
- `servers/qwen4/`, `servers/gemma/` — receipts, exact launch commands, smokes, server logs.
- `SANDBOX_EVIDENCE.txt`, `SANDBOX_DEFECT.md` — the failing call and the one-line defect analysis.
- `MANIFEST.sha256` — verifies every committed file in place.

## Tests and review

No repository code, spec, harness, model or receipt was changed. The preflight and both smokes are
the tests that ran; the campaign never reached its own tests. This STOP needs independent review
before any fix is merged or any retry is dispatched. Publication belongs to the coordinator.

## Decided alone

Provisioned and smoked both servers; ran the preflight with a delegated 16 GiB cgroup; used a fresh
attempt directory; stopped the servers after the STOP to free the cards. I fixed only the local
read-only helper `preflight.py` to parse this driver's `used_memory` value (`"21246 MiB"`), which
does not touch the spec, harness or evidence. I did not add the `no_worker_sandbox` waiver, did not
patch the pinned harness, and did not launch a second attempt.
