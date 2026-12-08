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

## Compute handoff

Reconcile `d3b-dev-replay-20261208c` (driver PID `3127245`, ended) and
the D.3b environment/isolation rehearsal job journal before assigning either
card. Use the reviewed clean diagnostic checkout as `CODE`, with the same
staged `ASSETS`, `AR_HARNESS_ROOT`, and offline cache. Set a new diagnostic
leg ID and sibling receipt path for every invocation. Use the existing A5
projection. The Python process takes the P.4 lease, checks CUDA UUID visibility
and verifies that its compute PID appears only on that card after the
forward passes. Preserve each attempt and report its receipt.

```bash
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export TRITON_PRINT_AUTOTUNING=1
C0=GPU-9be33fd1-8eeb-497d-772a-87362d6720be
C5=GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d
DEVP=19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc
common=(--arm A5 --dev-prompts-sha256 "$DEVP" --assets "$ASSETS" --harness "$AR_HARNESS_ROOT")
CUDA_VISIBLE_DEVICES="$C0" "$PY" -IB "$ENTRY" "${common[@]}" --leg fresh --leg-id fresh-a --passes 2
CUDA_VISIBLE_DEVICES="$C0" "$PY" -IB "$ENTRY" "${common[@]}" --leg fresh --leg-id fresh-b
CUDA_VISIBLE_DEVICES="$C5" "$PY" -IB "$ENTRY" "${common[@]}" --leg fresh --leg-id original-card
CUDA_VISIBLE_DEVICES="$C0" "$PY" -IB "$ENTRY" "${common[@]}" --leg phase2-path --leg-id phase2-path
```

Capture the private stdout and stderr separately for each leg to preserve the
Triton autotuning trace. The receipts report bit-identical rows, per-batch and
overall maximum logit errors, maximum probability errors, isolation and cost.
The raw dev logits are saved privately under the isolated diagnostic root.
Publish aggregate discrepancies, card and process identities, runtime and
config digests, and job ID and disposition.

The phase-2-path leg sets the selected fit seed, enables checkpointing for
the same two 4B arms, warms the model on the original dev batch order, then
loads the frozen best checkpoint and scores again. The same-process repeat,
fresh-process repeat and original-card leg provide controls. These legs
distinguish candidate mechanisms before any kernel-config sweep or signed
runner change. A selected path must reproduce the bound Phase 2 logits and
be reviewed before remeasurement of all four full arms. The existing
comparator, checkpoint, temperature and 0.001 ceiling govern that decision.
