# Compute 20261208-01 — A5 Kev-4B dev-logits probe: two stable fresh-process states; phase-2 preamble is not the cause; the sealed logits are a third state (ENGINEERING_ONLY)

**Task ID.** `compute/20261208-01`, step §5.2 (A5 Kev-4B replay-deviation diagnostics;
card admitted 8 Dec 04:30 UTC). The original A5 dev replay remains a **STOP** at
`max_abs_error = 0.004279157` against the 0.001 ceiling (report 84).
**Base.** `origin/main` `18af12b7883d55715985f4beed33b15e8f8c2cef`; queue
`origin/coord/coordinator` `9e9f92be0edcbba1d291c458e66762873f743889`.
**Host.** `ucrtasl` / `zli538`; Ada cards 0 and 5, all other compute processes 0 at
start and end of every leg.
**Run root.** `/data1/zli538/paperb_d3b_dev_replay_20261208/probe-20261208a`.
**Code.** clean detached worktree `/data1/zli538/paperb_d3b_dev_replay_20261208/code-64e45a3e`
at `64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda`; the probe script is
`r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py` sha256
`ad96bd3f792bd8578058b9b51c929b115efc568f472659f5125d30dfcd2f4424`; host driver
`run_probe_20261208a.sh` sha256
`36c0ecde70f40f395392918968834ccb45e4af2b33088a4f679114225c6ad623`.
**Remote job.** journal intent + submitted `a5-replay-probe-20261208a`
(tmux session `a5-replay-probe-20261208a`, pane `%10`, pid `3517919`; ended
`EXIT=0 DONE 2026-12-08T03:17:29Z`).
**Disposition.** Engineering diagnostic only. No label, test proposal, table, ledger,
G.5 row or evaluation value was read. No evidence rerun, no tolerance change, no
predictions file written by this probe.

## Result (five lines)

- **Four legs, one at a time, all exit 0.** `fresh-a` (card 0, two passes), `fresh-b`
  (card 0), `original-card` (card 5) and `phase2-path` (card 0) reproduce their own
  in-process passes bit-for-bit; every lease had zero foreign compute processes.
- **There are exactly two fresh-process states, and card identity does not choose
  between them.** `fresh-a` and `phase2-path` are bit-identical on all **371/371** rows
  (max |Δlogit| `0.0`). `fresh-b` and `original-card` are bit-identical on **371/371**
  rows. The two states differ on only **3/371** rows, max |Δlogit| `0.044388771`.
- **`phase2-path` selects the same state as `fresh-a`; the phase-2 preamble is not the
  cause of the sealed deviation.** The preamble (selected seed, checkpointing, one
  step-0 forward on the original dev batch order, then load best) changes nothing
  relative to a plain fresh load on card 0.
- **The sealed Phase-2 logits are a third state, reproduced by no leg.** Against the
  sealed `pred_val_logits.npy` (`sha256 10251774…`) every leg has max |Δlogit|
  **`0.14102935791015625`** and max |Δp| **`0.00427915704100959`**; exact rows are
  `0/371` (fresh-a, phase2-path) and `3/371` (fresh-b, original-card). The difference is
  systematic: all 371 rows differ, median per-row max |Δlogit| ≈ `0.0343`, 75 rows
  over `0.05`; a per-row scalar fit gives scale ≈ `0.9996`. This is **not** a
  card/process-contention effect and **not** the phase-2 preamble.
- **The two fresh states correlate with one Triton autotune choice.** The differing
  kernels are `l2norm_fwd_kernel` (second call: `num_warps 16` vs `4`),
  `recompute_w_u_fwd_kernel` (`num_stages 4` vs `3`) and the first
  `chunk_local_cumsum_scalar_kernel` (`num_warps 2` vs `4`). This explains the
  `0.0444` fresh-to-fresh spread, but it does **not** explain the `0.1410` distance to
  the sealed logits: the sealed state is about 3× farther from either fresh state than
  the two fresh states are from each other.

## Evidence

| Leg | Card / UUID | Passes | Logits sha256 (first 16) | max |Δlogit| vs sealed | exact rows vs sealed | max |Δp| vs sealed | held device-h |
|---|---|---|---|---|---|---|---|
| `fresh-a` | 0 / `GPU-9be33fd1…` | 2 | `dea2f18e146111fb` | 0.14102935791015625 | 0/371 | 0.00427915704100959 | 0.026965 |
| `fresh-b` | 0 / `GPU-9be33fd1…` | 1 | `4ef19f8749c3f4c6` | 0.14102935791015625 | 3/371 | 0.00427915704100959 | 0.016114 |
| `original-card` | 5 / `GPU-5357dc5f…` | 1 | `4ef19f8749c3f4c6` | 0.14102935791015625 | 3/371 | 0.00427915704100959 | 0.015469 |
| `phase2-path` | 0 / `GPU-9be33fd1…` | 1 | `dea2f18e146111fb` | 0.14102935791015625 | 0/371 | 0.00427915704100959 | 0.027302 |

Total held device-hours **0.085851** (well below the diagnostic's ~0.07 estimate plus
the extra controls; no cap applies).

Pairwise logit comparison (private logits, aggregate only):

| Pair | max |Δlogit| | bit-identical rows |
|---|---|---|
| `fresh-a` vs `fresh-b` | 0.044388771057128906 | 368/371 |
| `fresh-a` vs `original-card` | 0.044388771057128906 | 368/371 |
| `fresh-a` vs `phase2-path` | 0.0 | 371/371 |
| `fresh-b` vs `original-card` | 0.0 | 371/371 |
| `fresh-b` vs `phase2-path` | 0.044388771057128906 | 368/371 |
| `original-card` vs `phase2-path` | 0.044388771057128906 | 368/371 |

Inputs: dev projection sha256 `19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4df`
(`fresh-a` prepare digest); staged prompt mapping sha256
`50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473`; sealed raw
logits `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be`;
calibrated comparator `114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f`.

## Autotune trace

The complete normalised `TRITON_PRINT_AUTOTUNING=1` trace is in
`captures/autotune.txt`. The state-A/state-B split is exactly aligned with:

| Kernel | State A (`dea2…`) | State B (`4ef1…`) |
|---|---|---|
| `l2norm_fwd_kernel` (second call) | `BT=8, num_warps=16, stages=2` | `BT=8, num_warps=4, stages=2` |
| `recompute_w_u_fwd_kernel` | `num_warps=2, stages=4` | `num_warps=2, stages=3` |
| `chunk_local_cumsum_scalar_kernel` (first call) | `num_warps=2, stages=2` | `num_warps=4, stages=2` |

The other kernels (`chunk_fwd_kernel_o`, `chunk_gated_delta_rule_fwd_kernel_h_blockdim64`,
`chunk_gated_delta_rule_fwd_kkt_solve_kernel`) chose the same config in both states.

## Reading

1. **The A5 replay STOP is not a shared-card or eight-way-contention artifact.** Every
   leg had an otherwise empty card; the two states appear on the same card and
   `phase2-path` is deterministic.
2. **The phase-2 preamble is not the missing piece.** Reproducing the step-0 forward
   and the selected seed still gives state A, not the sealed logits.
3. **The sealed artifact is not reproduced by loading the frozen `best/` checkpoint
   through this inference path.** The mismatch is broad and systematic, not a
   handful of rows. That is a stronger statement than "Triton picked another config":
   a third config combination remains possible, but the gap is 3× the observed
   fresh-state spread, so a blind kernel sweep is unlikely to close it without first
   proving which model state produced `pred_val_logits.npy`.
4. **The next useful test is checkpoint/in-memory-state identity**, not another A5
   rerun: compare `best/` round-trip weights/buffers against the state that wrote
   `pred_val_logits.npy`, and check whether the sealed logits were written by the
   in-memory post-training model with a state the saved checkpoint does not carry.
   A kernel-config sweep of the three differing kernels is a fallback only if that
   check leaves a residual.

## Tests and review

- No repository code, spec, pin, note or signed file changed. The probe script and its
  focused test are the reviewed `local-20261208-01-a5-replay-probe` unit
  (`review-20261208-a5-replay-probe-claude` @ `ff69458c`, ACCEPTED WITH MINORS @
  `64e45a3e`). No `r1/tests` suite was run: no code diff.
- This record is a **STOP of the hypothesis**, not an outcome. Independent review of the
  record is **pending**; the coordinator routes it. Compute claims no verdict.
- Captures: `captures/SHA256SUMS` (verify with `sha256sum -c captures/SHA256SUMS` from
  this directory). The private raw logits remain only under the isolated diagnostic
  root on Ada and are not committed.

## Idle, running, blocked

- Running (ours): none. All four legs finished; the tmux session is gone.
- Idle: Ada cards 0–7, TASL-2, TASL-7, deepthought CPU (checked this round).
- Blocked: the A5 predict-only signature/arms freeze on this deviation; the official
  D.3b same-job smoke on the campaign environment and arms-frozen record; the kernel/
  checkpoint follow-up on a coordinator decision.

## What happens next

1. Coordinator routes the independent review of this record.
2. Decide between (a) the checkpoint/in-memory-state identity check above, and (b) a
   forced kernel-config sweep of `l2norm_fwd_kernel`, `recompute_w_u_fwd_kernel` and
   `chunk_local_cumsum_scalar_kernel`. Do not rerun A5 and do not change the 0.001
   ceiling in the meantime.
3. Keep Gemma attempt 3 on the author; no relaunch by Compute.

## Decided alone

Ran the admitted four legs on idle cards 0 and 5 with the hard `CUDA_VISIBLE_DEVICES`
rule; used fresh leg IDs and preserved every attempt; did not run a kernel sweep before
reporting the sealed-state finding; did not retry A5, change the tolerance, or touch a
signed file, pin or cap.
