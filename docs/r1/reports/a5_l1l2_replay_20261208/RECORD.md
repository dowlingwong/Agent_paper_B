# A5 L1/L2 dev-logits replay — PASS (compute/20261208-01, 8 Dec 2026)

**Task.** `compute/20261208-01`, admitted section "Admitted (8 Dec 05:50): A5
discover-only → L1 → L2". Engineering diagnostic only, on released development
rows. No evidence rerun; no tolerance, pin, note or signed file changed.

**Code.** Clean checkout of exactly `00de608ae0afa959506bc2b7cb9f09c1f745b839`
(`local-20261208-01-a5-l1l2-recheck`), reviewed by
`review-20261208-a5-l1l2-claude-recheck` @ `040cee74` (ACCEPTED WITH MINORS).

**Base.** `origin/main` `18af12b7883d55715985f4beed33b15e8f8c2cef`; queue
`origin/coord/coordinator` `4281ad75b`; admitted card text at `76dc86c30`.

**Host / card.** Ada (`ucrtasl`, user `zli538`), card 0,
`GPU-9be33fd1-8eeb-497d-772a-87362d6720be`, one process at a time. The P.4 venv
interpreter was used (`/data1/zli538/paperb_p4_20261127/venv/bin/python`); harness
pin `897d83c8efa364ec2fdd37288241cc42e01d7274`.

## Result (five lines)

- **PASS: discovery resolved all six FLA kernels** (`chunk_fwd_kernel_o`,
  `chunk_gated_delta_rule_fwd_kernel_h_blockdim64`,
  `chunk_gated_delta_rule_fwd_kkt_solve_kernel`,
  `chunk_local_cumsum_scalar_kernel`, `l2norm_fwd_kernel`,
  `recompute_w_u_fwd_kernel`), exit 0.
- **PASS: L1 batch-0 sweep matched on the second trial** (`matched: true`,
  `tested_batch: 0`, `trials: 2`), writing `match.json` sha256
  `8c982ea8402477110b4eb08c25dfba0c9565cf1d2eee056d8421a438d0a22167`. The sweep
  log is `sweep.jsonl` sha256
  `08b283558743cadb7fbe79b2ad55ff17c20c55e3f6624017ce65f695feb42e84`.
- **PASS: L2 pinned replay is bit-identical on both passes.** Pass 1 and pass 2
  each give `371/371` bit-identical rows, max |Δlogit| `0.0`, max |Δp| `0.0`
  against the sealed references, and `autotune_lines: 0`.
- **The pinned logits reproduce the sealed Phase-2 artifact exactly**
  (`logits-1.npy` and `logits-2.npy` both sha256
  `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be`, the sealed
  `pred_val_logits.npy` digest). The earlier `0.004279` max |Δp| difference is
  therefore a kernel-configuration effect, not an unreproducible model state.
- **Cost.** 0.032500 device-hours for the three successful legs
  (disc 0.001633, L1 0.002904, L2 0.027963); 0.034105 including the preserved
  failed discovery in run b. No foreign process was present at any lease start or
  end; all eight Ada cards were idle after the run.

## What this establishes

The sealed Phase-2 A5 dev logits are reproducible from the frozen checkpoint,
temperature and dev projection when the six FLA kernels are pinned to the
configurations in `match.json`. The L1 sweep found that assignment on original
dev batch 0 in two trials; L2 then forced it on both full 371-row passes and got
exact agreement with:

- sealed raw logits `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be`;
- calibrated reference `114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f`.

This is the explanation the author asked for in the 8 Dec 03:10 directive. On
this evidence the "regenerate the A5 comparator" fallback is **not needed** for
the dev replay: the sealed reference can be regenerated bit for bit by pinning
the reviewed kernel assignment. That decision remains the coordinator's/author's;
this record claims only the engineering result.

**It does not** rerun A5, change the 0.001 ceiling, write new predictions, alter
the sealed comparator, or read any test proposal, table, ledger, G.5 row or
label. The probe's own `dev_scope` gate ran against published `main` and the
released development projection (`inputs_sha256
42b606768ab3ca975be4f0480760fd08db86ff669d1d70b7e32e86bc32762db8`; phase-2 note
`a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409`).

## Pinned kernel assignment

From `match.json` (six kernels; full 16-row batches and the 3-row tail):

| Kernel | full `num_warps` / `num_stages` | tail `num_warps` / `num_stages` |
|---|---|---|
| `chunk_fwd_kernel_o` | 8 / 3 | 8 / 3 |
| `chunk_gated_delta_rule_fwd_kernel_h_blockdim64` | 4 / 1 | 4 / 1 |
| `chunk_gated_delta_rule_fwd_kkt_solve_kernel` | 1 / 2 | 1 / 2 |
| `chunk_local_cumsum_scalar_kernel` | 4 / 2 | 2 / 2 |
| `l2norm_fwd_kernel` | 1 / 2 (`BT=8`) | 4 / 2 (`BT=8`) |
| `recompute_w_u_fwd_kernel` | 2 / 4 | 2 / 3 |

The remaining declared fields (`BK`, `BV`, `num_ctas`, `num_buffers_warp_spec`,
`num_consumer_groups`, `reg_dec_producer`, `reg_inc_consumer`) are in
`captures/attempts/A5-l1-sweep-c/match.json`. The full and tail assignments differ
only for `chunk_local_cumsum_scalar_kernel` and `l2norm_fwd_kernel`, consistent
with the per-batch-shape reading in L0.

## Evidence and hashes

| Item | Value |
|---|---|
| Code commit | `00de608ae0afa959506bc2b7cb9f09c1f745b839` |
| Published main checked by the probe | `18af12b7883d55715985f4beed33b15e8f8c2cef` |
| Harness / interpreter | `897d83c8…` / P.4 venv (Python 3.12.10, torch 2.6.0+cu124) |
| Dev projection | `19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc` |
| Dev prompt digest | `50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473` |
| Sealed raw logits | `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be` |
| Sealed calibrated reference | `114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f` |
| Best tree / temperature | `868413fa…` / `51dc1879…` (as in `match.json` binding) |
| `match.json` | `8c982ea8402477110b4eb08c25dfba0c9565cf1d2eee056d8421a438d0a22167` |
| `A5-disc-c/complete.json` | `270976f32c72d146b6ed9ac3f8c8686e10f14908ec96765335394e5c821ea618` |
| `A5-l1-sweep-c/complete.json` | `8ca70e87d13fc36abb9fbcf121011f3c2fa3aeb4c2339149501c51140fffc02b` |
| `A5-l2-pin-c/complete.json` | `e92864fdec5bca8fb1f956ce19e95926047f8ac00d50ddea44650aacc0545c06` |
| L2 pass 1 / pass 2 logits | `10251774…` (both; 371/371 exact) |
| Driver log | `4b01a5ba15799ec8841066b08436418f2472956f165267df171ac3db0bc2872b` |
| Wrapper | `958c46bea6991e93224b2bcc25a8dabd80977cc5ce94be030aba61a77925c78c` |
| Capture manifest | `captures/SHA256SUMS` (50 files) |

Each attempt's `lease-start.json` / `lease-receipt.json` records the device,
start/end UTC, held device-hours and `other_processes_start` /
`other_processes_end` (all `{count: 0, memory_mib: 0}`; `stop: null`).

## Failed attempts disclosed

Run a (`l1l2-20261208a`) stopped at discovery after 5 s with
`STOP: [Errno 2] No such file or directory: 'uv'`: the wrapper omitted
`/home/zli538/.local/bin` from `PATH`. No lease or attempt directory was created;
no forward ran. It is preserved under `captures/failed-a/`.

Run b (`l1l2-20261208b`) completed discovery (exit 0; `A5-disc-b` complete.json
`9f73ebb0…`, 0.001605 device-h) but the wrapper then misread the probe's stdout
as containing the `discovery` block and stopped before L1. The probe had written
the block to its `complete.json`; no L1/L2 process ran. Preserved under
`captures/failed-b/` and `captures/attempts/A5-disc-b/`.

Run c (`l1l2-20261208c`) is the successful run: PATH exported, `complete.json`
parsed from the path the probe prints. All three legs used fresh IDs and fresh
attempt-01 directories.

## Isolation

Every process was started with
`CUDA_VISIBLE_DEVICES=GPU-9be33fd1-8eeb-497d-772a-87362d6720be`; the probe's
`gpu_check` and lease checks confirmed no foreign process on the leased card at
start or end, and its `gpu_isolation` receipts name only that UUID. Card 0 had
5 MiB used and no compute apps before the run. After the run, all eight cards
showed 5 MiB / 0 % and no compute apps; only the host owner's `perm` tmux
remained. `captures/run-c/host-post.txt` records the post-run state.

## Tests and review

- **No repository code changed.** This branch adds the record and captures only,
  so no `r1/tests` suite is required for a code diff.
- **Independent review: pending.** Compute claims no verdict. The coordinator
  should route this record and `captures/SHA256SUMS` for review, then decide
  whether it closes the A5 replay-deviation item in `AUTHOR.md`.
- No label, test label, evaluation value, test proposal or sealed G.5 row was
  read. The result is a development engineering check.

## What happens next

1. Coordinator routes an independent review of this record and its captures.
2. If accepted, the A5 replay-deviation fallback ("regenerate the A5 comparator")
   can be closed without a regeneration; bind this receipt in the D.3b note as
   the explanation of the `0.004279` difference, with the 0.001 ceiling unchanged.
3. The D.3b campaign environment still waits on the author's `R1-D3B-ENV`
   decision; the official same-job smoke still waits on the arms-frozen record and
   the A5 predict-only signature. Nothing here changes those gates.
4. The next Compute round should check the new `coord/coordinator` head and
   `coord/compute` reviews; no other Compute card was runnable at the end of this
   round.
