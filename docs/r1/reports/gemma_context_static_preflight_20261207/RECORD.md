# Gemma 4 context-interface pilot — static preflight and harness staging

**Task.** `compute/20261207-03` (Gemma 4 31B original vs corrected diff interface, paired
CIFAR-10 development pilot). This record covers the **static part only**. It is not a launch
record and not an evidence result.
**Base.** `origin/main` `19c40f6b4683b1025297370fbf7783cb3eb5621a`.
**Date.** 2026-12-07T03:35Z. **Hosts touched:** Mac checkout (read-only checks) and Ada
`ucrtasl` (`zli538`) for staging. **No GPU was reserved, no server was started, no campaign
was dispatched, and no value or label was read.**

## Status

**Static preflight PASS; launch remains blocked on two free Ada RTX 6000 Ada cards.**
The P.4 phase-2 grid owns all eight Ada cards (`p4p2-grid-retry-20261207`, pane `2772796`,
driver `2772800`, held from `select`/`calibrate`). The card's own ordering rule forbids
starting the pilot while that would delay the grid, so the two endpoint/isolated-worker
smokes and the campaigns remain for a later round.

## What was checked

| Check | Result | Capture |
|---|---|---|
| `gemma_context_pilot check-pair` on the published specs | **PASS** — 729 distinct seeds for eight paired starts; neither spec collides with prior assignments | `captures/check-pair.txt` |
| Spec bytes (original / corrected) | `b354fd34…` / `5c7b0579…` as pinned in the card | `captures/repo-pins.txt` |
| Harness patches | validation `a3bbecfe…`; context-only `86c9fb50…` | `captures/repo-pins.txt` |
| Pinned Gemma GGUF on Ada | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` | `captures/ada-assets.txt` |
| Pinned llama-server on Ada | `4abcf3205804e61c618ede7a72fd21aaf9a7c742b9a00a5cfbcaf134d45c7161` at `/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin/llama-server` | `captures/ada-assets.txt` |
| Harness base | `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98` for both staged checkouts | `captures/ada-assets.txt` |
| Two independent harness checkouts, validation patch applied to both and `context_only.patch` to the corrected one | **PASS** — every resulting file hash equals the corresponding `patched_files` entry of both specs | `captures/harness-patch.txt`, `captures/ada-assets.txt` |
| Journal / duplicate check | no `gemma-context-cifar10-20261207` key and no seed `3321010x`, `3322000x`, `33230001` in the Compute journal | this record |
| Active job check | no Gemma tmux session on Ada; the only Ada job is the P.4 grid | `captures/ada-assets.txt` |

## Where the staged files are

- Root: `/data1/zli538/paperb_gemma_context_20261207/`
- `harness-original/` — clean `cbf7a003` + validation patch
- `harness-corrected/` — clean `cbf7a003` + validation patch + `context_only.patch`
- `paper-specs/` — the two specs, `context_only.patch`, `validation_only.patch`

The staged checkouts are patch-verification artefacts, not the campaign checkouts. A launch
round must still create fresh checkouts from the pinned base (the protocol requires fresh
independent checkouts) and must rerun the endpoint and isolated-worker smokes.

## Still required before any campaign

1. Two free same-class RTX 6000 Ada cards (one proposer, one exclusive worker) without
   delaying the P.4 grid.
2. Fresh paper checkout at the published launch commit and a fresh output/delegated-cgroup
   root per attempt.
3. Fresh endpoint smoke (seed, thinking off, structured response) and fresh isolated-worker
   smoke with the read-only-root mount on each of the two fresh checkouts.
4. Fresh journal `intent`/`submitted` with the stable keys `gemma-context-cifar10-20261207`
   and `gemma-context-<interface>-<start>-a<attempt>`.
5. Eight paired starts and ten audit seeds per start, exactly per the specs; independent
   review of the readout before publication.

## Decided alone

Ran the CPU-only `check-pair` and staged two clean harness checkouts with the pinned patches
while the cards are busy; changed no spec, seed, budget, pin, signed condition or host rule;
submitted no GPU job and no journal event.
