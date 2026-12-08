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
