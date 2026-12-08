# A5 dev replay diagnostic

Task `local/20261208-01`, following the investigation at `caa9b74f` and
the diagnostic card on `coord/coordinator` at `0afe5da9`. This is the label-free
GPU probe in investigation §5.2. Run only after the coordinator's independent
review of the exact implementation and the card's §5.1 trigger.
The original measurement remains a STOP at 0.004279157 against 0.001.

The probe reuses the selected grid cell and receipt checks. It loads the existing
digest-bound feature-only development projection and the exact dev-logits member
of the Phase 2 grid seal `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3`.
It verifies the calibrated comparator and original temperature. For A5 specifically,
the raw logits SHA-256 is `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be`
and the calibrated reference SHA-256 is
`114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f`.
No production scoring path is invoked.

## Engineering follow-up for independent review

The four legs already dispatched on `64e45a3e` retain their original
instructions and job IDs. This follow-up adds the allocator pin, private
autotune trace and an optional config sweep hook. Wait for those four legs
to finish and for the coordinator to review and admit any follow-up.

For the phase-2-path leg, use
`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`. The fresh leg requires
that variable to be unset. Each new leg records its allocator environment
and SHA-256 of `autotune.stdout` in `complete.json`. Python stdout during
model build and scoring goes to that private attempt file. Capture the
process stdout and stderr separately as well. Report the chosen configs,
the hashes, aggregate discrepancies, card and process identities, runtime,
and the job ID and disposition. Preserve raw logits privately. Before
comparing across legs, require the same projection, ordered prompt and
reference digests. The same-process repeat, fresh-process repeat and
original-card leg provide controls.

The sweep accepts a JSON map from fully qualified FLA kernel names to their
complete Triton `Config.all_kwargs()` objects, supplied via
`--kernel-pins FILE --kernel-pins-sha256 SHA256`. Pin
`fla.modules.l2norm.l2norm_fwd_kernel`, the K·Kᵀ autotuner and any other
kernel shown by the measured traces to differ across legs. A pin must match
exactly one declared config. All requested configs are resolved before any
are applied. Each selected autotuner gets one config before the first
forward and the receipt lists the map and its digest. Unpinned legs use
the existing autotuning path.

The phase-2-path leg sets the selected fit seed, enables checkpointing for
the same two 4B arms, passes through the original dev batch order, then
loads the frozen best checkpoint and scores again. The comparator, checkpoint,
temperature and 0.001 ceiling govern any later replay. A selected path must
reproduce the bound Phase 2 outputs and be reviewed before remeasurement of
all four full arms.

## L1 and L2 after the CPU check

Use these dev-only legs after the independent recheck of this checkout
and the coordinator's admission. L0 must first confirm the three
bit-exact rows are the tail batch 368–370. Compute checks the Ada lease
and journals before submitting each fresh leg.

```bash
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export TRITON_PRINT_AUTOTUNING=1
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
DEVP=19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc
REF=10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be
common=(--arm A5 --leg fresh --dev-prompts-sha256 "$DEVP" --reference-logits-sha256 "$REF" --assets "$ASSETS" --harness "$AR_HARNESS_ROOT")
CUDA_VISIBLE_DEVICES="$C0" "$PY" -IB "$ENTRY" "${common[@]}" --leg-id "$DISCOVERY_LEG_ID" --discover-only >"$DISCOVERY_LEG_ID.out" 2>"$DISCOVERY_LEG_ID.err"
CUDA_VISIBLE_DEVICES="$C0" "$PY" -IB "$ENTRY" "${common[@]}" --leg-id "$L1_LEG_ID" --batches 0 --sweep one-at-a-time,pairs >"$L1_LEG_ID.out" 2>"$L1_LEG_ID.err"
# Set SWEEP_MATCH to the exact match.json in the L1 attempt receipt directory.
CUDA_VISIBLE_DEVICES="$C0" "$PY" -IB "$ENTRY" "${common[@]}" --leg-id "$L2_LEG_ID" --pin "$SWEEP_MATCH" --passes 2 >"$L2_LEG_ID.out" 2>"$L2_LEG_ID.err"
```

Set fresh distinct discovery, L1 and L2 IDs. The discovery leg builds
the model under the lease, resolves the six fully qualified kernel
attributes through their Triton heuristics wrappers and reports the
candidate counts and both assignments. It runs no forward. Start L1
after the discovery receipt passes. L1
uses the observed fresh-a settings for the 16-row batch as its control.
It varies one of the six kernels in the observed trace at a time, then
pairs changes that individually affect bits. The reviewed config
catalog gives at most 49 single changes and fewer than 1,000 pairs. Configs rejected by Triton
for resource or compile-time assertion limits are recorded. The attempt
writes `sweep.jsonl` with both control assignments, aggregate
discrepancies and tuning keys and
`match.json` with the first bit-exact assignment, if any. Report both
digests. The tail assignment is the observed fresh-b control from the
trace. The L1 result matches batch 0 only. [Triton 3.2 autotuner]

L2 loads the exact frozen tree and dev projection in a fresh process.
It validates the sweep receipt's reference, projection, ordered prompt,
checkpoint and temperature digests, then applies the full and tail
configs before their respective forwards. Each pass records the
Triton tuning keys per batch and counts autotune trace lines.
An autotune outside the six resolved kernels is a STOP. Both passes must match 371/371
sealed rows and have zero calibrated probability difference. A mismatch
keeps the existing replay STOP open. Publish aggregate results and the
receipt hashes. The 0.001 production ceiling and original comparator
remain in force. Any production pinning is a later reviewed change.

[Triton 3.2 autotuner]: https://github.com/triton-lang/triton/blob/v3.2.0/python/triton/runtime/autotuner.py
