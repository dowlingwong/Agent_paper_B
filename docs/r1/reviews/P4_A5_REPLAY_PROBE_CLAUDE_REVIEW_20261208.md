# Review: A5 dev replay probe (tier E, independent)

- **Target:** branch `local-20261208-01-a5-replay-probe` @ `64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda`. The diff
  against parent `05903f06` (`local-20261208-01-a5-measurement-binding`) adds three files:
  `r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py` (180 lines),
  `r1/tests/test_trackp_p4_a5_replay_probe.py` (63 lines) and
  `docs/r1/proposals/A5_KEV4B_REPLAY_DIAGNOSTIC_20261208.md`.
- **Read against:** investigation §5.2 (`review-20261208-a5-kev4b-replay-deviation`) and the helpers the probe
  reuses in `p4_predict_only.py`, `p4_phase2_launch.py`, `sft.py`, `trainer.py`, `run.py` and `endpoint_guard.py`
  at the same commit.
- **Method:** committed bytes only, in a scratch clone. No host bytes were read, and no sealed payloads, labels or
  credentials were opened.
- **Tests run:** `test_trackp_p4_a5_replay_probe.py`: 6 passed. `test_trackp_p4_predict_only.py`: 16 passed,
  1 skipped. The local Python 3.11 has no torch, so the GPU path was not executed.
- **Extra checks:** a mock exercise of `gpu_check` (below) and two CLI refusal checks: a bad leg ID returns 2, and
  the probe also refuses unless started with `-IB`.

## 1. Inputs and outputs (check 1): pass

Everything the probe reads is hash-bound and passes `safe_path`, which refuses label, evaluation and `test`
namespaces and sealed paths:

- the committed `INPUTS.json`, the A5 pin `full/kev-4b.json` (`5b2f9da7…`, verified), the PRE-SELECT record, the
  selection and the split assignment, all through `load_arm`;
- the frozen best tree, manifest, files and temperature, through `verify_pin`, which also checks the staged
  weights;
- the reviewed feature-only dev projection (`19deafd5…`, through `load_dev_prompts`). `dev_proposal_ids` limits it
  to unique gate-source rows in the `dev` split, in sorted phase-2 order;
- the phase-2 calibrated dev predictions (`read_dev_reference`), required to cover exactly the 371 projection IDs;
- the sealed raw logits `…/kev-4b-lr0.0001-s0/attempt-02/stage_s/pred_val_logits.npy`. The committed seal manifest
  is checked against `e702c1a2…` (verified). The probe takes the member digest from the manifest and refuses
  duplicate or missing entries. I confirmed that the manifest entry is
  `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be`, and the calibrated entry is `114ed39e…`.

It reads no test features, label tables, ledgers or `rows.jsonl`.

All writes are exclusive-create, under `PHASE2_ROOT/trackp-p4-p2-a5-dev-diagnostics-20261208/A5-<leg-id>/`:

- `attempt.lock` and `gpu-admissions.jsonl`;
- `attempt-01/{lease-start.json, lease-receipt.json, logits-N.npy, complete.json}`;
- the shared P.4 GPU lock file.

That root is a sibling of the sealed `out/trackp-p4-p2-a5-20261206-a/` and of the predict-only run IDs, so it is
disjoint from every sealed, evidence or prediction path. Reusing a leg ID STOPs, because `attempt-01` already
exists.

## 2. No mutation of pins, comparator, temperature or sealed files (check 2): pass

- The only writes are the new files above. Nothing is written under `ROOT` or `out/`.
- The temperature comes from the verified file and is only applied. The comparator is called with
  `measure=True`, so it reports and never decides.
- `DEV_REPLAY_ATOL` and the other constants are untouched.
- `verify_inference_code` byte-compares the inference modules with `CALLER a951e25c`. I also confirmed that
  `trainer.py` (the source of `seed_everything`), `model.py`, `sft.py` and `trackp.py` are unchanged since
  `CALLER`.

## 3. GPU pinning and isolation (check 3): pass

- **Before Python touches CUDA:** the probe refuses unless `CUDA_VISIBLE_DEVICES` is exactly one UUID
  (`run.GPU_UUID.fullmatch`). The lease then:
  - maps that UUID to one physical index and takes the shared P.4 `gpu{index}.lock`;
  - checks the card's name, compute capability and free memory;
  - calls `_check_cuda_card` (torch must see exactly one device, with that UUID).

  The probe also refuses if any foreign compute process is on the card at the start.
- **After the forwards:** `gpu_check` runs after the phase-2 preamble and after every pass. It calls the
  all-card `nvidia-smi --query-compute-apps` (`HostProbe.compute_apps`) and requires the set of cards holding
  this PID to equal `{leased UUID}`. It then re-checks the leased card for foreign processes. I exercised it with
  mocks:

  | Mocked state | Result |
  |---|---|
  | own PID on the leased card | pass |
  | own PID on the leased card and on card 5 | STOP |
  | own PID on no card | STOP (fail-closed) |
  | a foreign PID on another card | pass (not the probe's concern) |
  | a foreign PID on the leased card | STOP |
- **Contact with other cards:** the probe only reads them through `nvidia-smi`. It creates no CUDA context outside
  the visible UUID and starts no GPU child processes.

## 4. The §5.2 legs (check 4): pass for the four legs; sweep not yet implemented

- **Fresh legs.** Each fresh leg builds the model in a new process, loads the frozen best checkpoint and scores the
  371 dev rows at batch 16 in sorted order. That is the same order as the phase-2 `val` list and as
  `pred_val_logits.npy`: `stage_dev_prompts` requires the data order to equal the sorted order.
  - With `--passes 2`, the second pass is compared with the first (`against_first_pass`).
  - Each pass reports, against the sealed raw logits: max |Δlogit|, bit-identical rows (uint32 view), and the
    per-batch maximum over the 24 batches.
  - Each pass also reports max |Δp| against `114ed39e…` through the existing softmax, `apply_calibration` and
    inert one-hot path.
  - Each pass saves `logits-N.npy` and its SHA-256.
- **Card 5.** The card-5 leg is the same fresh leg, run under `C5`.
- **Phase-2-path leg.** It mirrors `p4_phase2_launch.py:376-384`, `trainer.py:245-251` and `sft.py:144`:
  `seed_everything(seed=0)`, `_build`, `enable_gradient_checkpointing()` (4B arms only), one step-0-style forward
  over the same ordered dev prompts, `model.train()`, `load(best)`, then scoring.
  - The step-0 forward is the one that populates the Triton autotune caches for the eval shapes in phase 2, so
    this is the right replication.
  - It differs from phase 2 in three ways, none of which affects eval numerics. `model.train()` comes after the
    forward rather than before, but `predict_logits` forces `eval()` either way. The AdamW construction is
    omitted. Training steps are omitted, which is unavoidable because they need labels.
- **Autotune logging.** `TRITON_PRINT_AUTOTUNING=1` is required before Python starts. Triton 3.2.0 prints the
  chosen configs with `print()`, that is, to **stdout**. The proposal therefore captures stdout and stderr
  separately, unlike the investigation sketch, which kept only `2>`.
- **Hash comparison.** The sealed logits are bound by hash through the seal manifest, and
  `reference_logits_sha256` is recorded in `complete.json`.
- **Kernel-config sweep.** The probe has no hook to restrict an autotuner's `.configs` before the first forward
  (M2). The proposal explicitly defers the sweep to a later reviewed change. The probe supports a sweep only in
  the weaker sense that its stdout traces identify which kernels and configs to pin.

## 5. Tests and cost (check 5): adequate, with gaps

The tests cover:

- seal-member binding: the exact selected file, duplicate entries, an absent entry and a tampered byte;
- bitwise row equality, including the 0.0 / −0.0 case, and batch boundaries at 16 and 32;
- the phase-2 preamble's flag, its ordering and the batch size, for all four bases.

`gpu_check` and the `execute` environment refusals have no committed test (M4). The mock check in §3 found the
logic correct.

Each leg loads one 4B model and runs one or two 371-row forwards, the same as the dev replay measurement. Four
legs come to about 0.07 device-h, and the lease records `held_device_hours`. There is no in-script wall-clock cap
(M5).

## 6. Findings

None blocks the four legs.

- **M1 (phase-2 fidelity, run-time condition).** `p4_phase2_launch.py:577` sets
  `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` for the phase-2 process. Neither the probe nor the proposal
  command sets it, so the phase-2-path leg does not copy that piece of process state. Allocator layout rarely
  changes kernel numerics, but it is a phase-2-only difference the leg claims to cover.
  - Export it for the phase-2-path leg only, so the fresh legs keep matching the deviated replay.
  - Record the environment in the leg's private log.
  - A later revision should have the probe record the variable in `complete.json`.
- **M2.** The kernel-config sweep is not implemented. It needs a reviewed follow-up that restricts named
  autotuners (`l2norm_fwd_kernel`, `chunk_gated_delta_rule_fwd_kkt_solve_kernel` and any kernel whose stdout
  config differs between legs) to one `triton.Config` before the first forward, and records the pinned configs in
  the receipt.
- **M3.** The autotune trace exists only in the operator-captured stdout and is not digested into `complete.json`.
  Leg-to-leg comparison happens only through `logits_sha256` equality. Compute should record SHA-256 of each
  leg's stdout and stderr logs with the receipt. Cross-leg max |Δlogit| needs a small post-hoc CPU comparison of
  the private `logits-N.npy` files.
- **M4.** No unit tests cover `gpu_check`, the `CUDA_VISIBLE_DEVICES`, `TRITON_PRINT_AUTOTUNING` and offline-env
  refusals, or the `-IB` refusal.
- **M5.** There is no wall-clock cap. Wrap each leg in `timeout -s INT -k 60 1200`. With SIGINT, the
  `KeyboardInterrupt` passes through the lease's `BaseException` handler and the receipt is still written; plain
  SIGTERM would skip it.
- **Note.** The output root sits inside the phase-2 data root as a sibling of the sealed `out/`, as with the
  existing `DEV_RUN`. It is acceptable because it is disjoint from sealed and prediction paths, but it is not a
  separate diagnostic root.

## 7. Run conditions for Compute

- Use a clean checkout at exactly `64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda` (the probe refuses dirty tracked
  files), with the same venv, `ASSETS`, `AR_HARNESS_ROOT` and offline cache.
- Reconcile the D.3b rehearsal journal and the `d3b-dev-replay-20261208c` job first. Confirm with `nvidia-smi`
  that cards 0 and 5 have no compute processes. The probe refuses a busy card in any case.
- Run the legs sequentially, one process at a time, each with a new leg ID.
- Capture stdout and stderr to separate private files per leg and keep the sha256 of each.

```bash
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TRITON_PRINT_AUTOTUNING=1
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
C5=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
DEVP=19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc
common=(--arm A5 --dev-prompts-sha256 "$DEVP" --assets "$ASSETS" --harness "$AR_HARNESS_ROOT")
T=(timeout -s INT -k 60 1200)
CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" "${common[@]}" --leg fresh --leg-id fresh-a --passes 2 >fresh-a.out 2>fresh-a.err
CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" "${common[@]}" --leg fresh --leg-id fresh-b >fresh-b.out 2>fresh-b.err
CUDA_VISIBLE_DEVICES="$C5" "${T[@]}" "$PY" -IB "$ENTRY" "${common[@]}" --leg fresh --leg-id original-card >original-card.out 2>original-card.err
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES="$C0" "${T[@]}" "$PY" -IB "$ENTRY" "${common[@]}" --leg phase2-path --leg-id phase2-path >phase2-path.out 2>phase2-path.err
```

FINAL VERDICT: ACCEPTED WITH MINORS @ 64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda
