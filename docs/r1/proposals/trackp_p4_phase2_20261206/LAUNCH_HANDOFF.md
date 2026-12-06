# P.4 phase 2 launch handoff

The coordinator simulates `authorize` against a published synthetic fixture before the author
signs the [stage note][note]. The project signer uses the launcher commit in [LAUNCH_SPEC.json][spec]
as the parent and adds those exact bytes at
`r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json` in one SSH-signed commit. The coordinator
validates that commit against the published project public signer file, merges it and the exact signed
note by the normal publication route, and assigns the run to Compute. The accepted Ada preflight binds
the checked-in `DATA_SPEC.json`. Its bytes and the data caller remain at their reviewed pins.

## Compute after publication

Reconcile existing attempts and GPU leases for `trackp-p4-p2-a5-20261206-a`. Stage the exact three
released train/dev inputs and tables through the private data route in the [preflight package][grid].
Stage the existing harness and registry models with the approved Ada runtime. Use two clean checkouts
with the Paper B publication origin. Set `LAUNCH` to the verified signed spec checkout and `CALLER`
to a separate checkout at `a951e25c430c5626786829f87417dbf76c32fe60`. Set `PREFLIGHT` to the unchanged
final preflight JSON from the accepted capture, `HARNESS` to the reviewed harness checkout, and
`ASSETS` to the staged directory with `models/<registry-key>` and the phase-1 `hf` tokenizer cache.
Set `OUT` to a new private attempt collection root on Ada.

```bash
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$LAUNCH/r1/scripts/htcondor/trackp_p4/p4_phase2_launch.py"
scope=(--caller "$CALLER" --preflight "$PREFLIGHT")
run=(--output-root "$OUT")
assets=(--harness "$HARNESS" --assets "$ASSETS")

"$PY" -IB "$ENTRY" roster
"$PY" -IB "$ENTRY" authorize "${scope[@]}"
"$PY" -IB "$ENTRY" build "${scope[@]}" "${run[@]}" "${assets[@]}" --fold full --variant pooled
"$PY" -IB "$ENTRY" fit "${scope[@]}" "${run[@]}" "${assets[@]}"   --fold full --variant pooled --arm kev-0.8b --lr 1e-5 --seed 0 --gpu "$GPU" --attempt 01
```

Build both variants for each admitted fold. Record actual manifest counts before pricing the learning
points. Run one fresh process per grid cell on an eligible Ada GPU, with the reviewed host lock and
its own attempt directory. Take an empty eligible card first. A shared card must satisfy the same
free-memory floor. The lease receipt records its start and end occupancy and held duration.
Keep a stopped attempt and retry only under its signed disposition, with a new `--attempt` value
in the same cell. The selector requires exactly one completed attempt in each grid cell.

Once all cells in a fold have sealed, run the fold's selection and calibrate each of its selected arms.

```bash
"$PY" -IB "$ENTRY" select "${scope[@]}" "${run[@]}" --fold full
"$PY" -IB "$ENTRY" calibrate "${scope[@]}" "${run[@]}" --fold full --arm kev-0.8b
```

Use the selected rate under `selection.json` for each arm and variant's learning fits. Pass
`--rows 250`, `--rows 500`, `--rows 1000` or `--rows 2000` only when strictly below that variant's
actual full training count, and use all three grid seeds. The full learning point reuses the full
grid. Keep the signed autoresearch fold STOP in the stage record.

The launcher writes fit and calibration completion receipts with checkpoint, prediction and suite
bindings. Seal the exact private artifact tree on the data host and send the reviewed aggregate
data and hashes required for the arms freeze. Convert each chosen fit's `best_tree_sha256` and
`temperature_sha256` into one reviewed `trackp_p4_arm_pin/` grid entry when preparing the freeze record. Carry the arm, base metadata,
host config and staged-weight digests into that pin and include the selected `best_manifest.sha256`
for the D.3b binding.
Report device-hours, step GPU-hours and start and end occupancy separately and include stopped-attempt
costs. Report when the aggregate reaches the signed 255 held device-hour threshold and continue under
R1-NO-TIMEOUT unless the STOP rules apply. Keep proposal-level predictions,
training rows and local diagnostics on the data host.

[note]: ../../authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261206.md
[spec]: LAUNCH_SPEC.json
[grid]: GRID_AND_PREFLIGHT.md
