# Compute 20261208-01 — A5 L0: the sealed logits match the fresh state only on the final 3-row batch (ENGINEERING_ONLY)

**Task ID.** `compute/20261208-01`, step **L0** of the Kev-4B replay-deviation
diagnostics (card admitted 8 Dec 05:10 UTC; coordinator finding via
`review-20261208-a5-kev4b-replay-deviation` addendum A `fc2b1247`). Host CPU only.
**Base.** `origin/main` `18af12b7883d55715985f4beed33b15e8f8c2cef`; queue
`origin/coord/coordinator` `685a13030a0d577a6ad60b9d40ebaf1ff27b03da`.
**Host.** `ucrtasl` / `zli538`; no GPU used, no lease taken.
**Inputs.** The four probe legs' private saved logits under
`/data1/zli538/paperb_p4_phase2_20261206/trackp-p4-p2-a5-dev-diagnostics-20261208/`
and the sealed Phase-2 reference
`out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/pred_val_logits.npy`
(sha256 `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be`, checked in
the run). No labels exist in these files and none were read; no predictions file was
written.

## Result (five lines)

- **Sealed reference hash checked.** The file at the sealed path hashes to
  `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be`; the 371×12
  float32 finite check passes.
- **State A (`fresh-a`, `phase2-path`) is bit-exact on 0/371 rows; state B (`fresh-b`,
  `original-card`) is bit-exact on 3/371 rows, exactly rows 368, 369 and 370.**
  `fresh-a` pass 1 and pass 2 are bit-identical (371/371).
- **All four legs have the same per-batch maxima for the 23 full 16-row batches
  (indices 0–22), and the A/B difference is confined to the last, 3-row batch.** The
  final-batch maximum is `0.044388771057128906` for state A and `0.0` for state B; every
  full-batch maximum is identical across the four legs (largest `0.14102935791015625` in
  batch 1).
- **This confirms addendum A's reading, not the earlier contention story.** For the 23
  full batches the sealed logits differ from *both* fresh states by the same per-row
  amounts; only the final short batch picks out state B. A single kernel configuration
  that matches the 3-row batch is therefore not evidence that the same configuration
  produced the 23 full batches.
- **L1/L2 remain the right next steps, and they still wait for Local's reviewed probe
  flags.** This L0 record neither reruns A5 nor changes the 0.001 ceiling; it does not
  reproduce the sealed logits bit-for-bit.

## Evidence

| Item | Value |
|---|---|
| Script | `captures/l0_check.py`, sha256 `db07ce1d899ebad2a8bbb9646a99c1cfbef6af63d30eae2e241867162b702b3b` |
| JSON | `captures/l0.json`, sha256 `43c2daf4ac1e8db609ee08dbf24681a1ea0c049cfbfb563e44ebc1d295d40b71` |
| stderr | `captures/l0.err`, empty (sha256 `e3b0c442…`) |
| Python | `/data1/zli538/paperb_d3a_20261129/venv/bin/python`, 3.11.12, shim on `PYTHONPATH` |
| Exit | `RC=0`; stdout JSON only; stderr empty |
| Sealed logits | `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be` |
| State A logits | `dea2f18e146111fbf80ae87fa56d7a594bbdf9b2cd0ccfdf27278aa7880fe469` (`fresh-a`, `phase2-path`) |
| State B logits | `4ef19f8749c3f4c676cce568904e13fbbad5a59c26002a2a3e3dbed42320d933` (`fresh-b`, `original-card`) |

Per-leg rows against the sealed reference:

| Leg | exact rows | final-batch max |Δlogit| | full-batch max |Δlogit| |
|---|---|---|---|
| `fresh-a` | 0/371 | 0.044388771057128906 | 0.14102935791015625 |
| `fresh-b` | 3/371 (368–370) | 0.0 | 0.14102935791015625 |
| `original-card` | 3/371 (368–370) | 0.0 | 0.14102935791015625 |
| `phase2-path` | 0/371 | 0.044388771057128906 | 0.14102935791015625 |

The full 24-entry per-batch list for each leg is in `captures/l0.json`.

## Reading

The two fresh processes reproduce their own passes exactly, so the process-level
non-determinism is a runtime configuration pick, not noise inside a process. State A and
state B agree on rows 0–367 and differ only on the last three rows (368–370). The sealed
logits are a **third** state on rows 0–367 — neither fresh state matches them there — but
on the last short batch they coincide with state B. That is consistent with the sealed
artifact having been written under the 23 full batches' configuration while the probe's
state B happened to select the same short-batch configuration. The next discriminating
test is the forced-config/batch-shape sweep (Local's `--batches/--sweep/--pin`), not
another fresh rerun.

## Tests and review

- No repository code, spec, pin, note or signed file changed. No `r1/tests` suite was run
  because there is no code diff; the L0 script is a read-only aggregate over private
  probe logits.
- No label, test proposal, table, ledger, G.5 row or evaluation value was read. The
  sealed reference and probe logits are dev-only engineering artifacts.
- Independent review: **pending**; Compute claims no verdict. The coordinator routes it.

## Idle, running, blocked

- Running (ours): none.
- Idle: Ada cards 0–7, TASL-2, TASL-7, deepthought CPU (checked this round).
- Blocked: L1/L2 on Local's probe flags (`--batches`, `--sweep`, `--pin`) and their
  review; the A5 predict-only signature/arms freeze on the replay deviation; the official
  D.3b same-job smoke on the arms-frozen record and campaign environment.

## Decided alone

Ran the admitted CPU-only L0 aggregate on the login host; checked the sealed reference
hash before use; reported indices and per-batch maxima only; did not run a GPU leg, rerun
A5, change the 0.001 ceiling, or write predictions.
