# Evidence — `compute/20261213-10` launch-04b final change set (L4-1..L4-3) and STOP

**Task.** `compute/20261213-10`, coordinator card of 14 Dec ~06:25. **Stage.** `d3c_smoke`, engineering only.
**No driver run, no worker lease, no sidecar start, no campaign and no protected read.**

## Base SHAs

| Ref | SHA |
|---|---|
| `origin/main` | `dceffdd786a99481bb62b21486ad6ad9a2a82adc` |
| `origin/coord/coordinator` | `55c83254a5a3228ee4b9c4d6b10492f528513263` |
| `origin/coord/compute` | `4b6d8fb302a7a279f3b2d6c55d04c840f7ab0830` |
| launch commit | `2bd42a462cd403fefda8a207b80099e4f7bbecdb` |
| harness | `100dd560a3819853aebe2d366eca581e0bd3014a` |

## Result

L4-1, L4-2 and L4-3 are implemented. Gate A on the final bytes is **PASS** (0 failures,
61 expected paths, 32 named paths, 0 warnings). The driver's own live preflight **PASSes** against
the fresh TASL-7 proposer at `http://100.106.74.50:8096/v1` (attestation `bcaa5abc…`, observed
`2026-12-14T05:27:38Z`). The proposer was released at `2026-12-14T05:34:07Z` after 430.8 s
(0.1197 GPU-h), because the launch is blocked; see `final/proposer-release.json`. A fresh
attestation is required after the fix.

The driver's value-free binding walk then **STOPs before creating the attempt root** at
`_validate_prior_attempts`: revision B changes `launch-04b.pins.sidecar` from `ac192057…` to
`42086633…`, while all three sealed prior STOP records carry `ac192057…` in their `pins` mapping.
`_validate_prior_attempts` compares `terminal_payload["pins"] == spec.pins` exactly. The proof file
`remote/prior-pins-proof.txt` shows the current sidecar pin STOPs and the prior sidecar pin passes
attempts `[1, 2, 3]`. This is a pre-launch binding defect, not a scientific outcome. No launch
was attempted.

## Files

| File | sha256 |
|---|---|
| `final/runtime-04b.json` | `8229824f5e078937dad7cb302deb49edc3c284edd0dd079c909b9e5f90519f9b` |
| `final/launch-04b.json` | `261c25b4cecc8421ed4c294a9f5da9629283c021ae350a58891d036b2f40a4cd` |
| `final/ADDENDUM_D3C_20261213E2.md` | `e89d2f617a7de48a74a2038cedd8acb2e58ac382a322b6d9a8fa3e6f106b0847` |
| `final/run-launch-04b.sh` | `27c48c32a8851168533955f6ce8351b239a7b886c0b104137826935e274bedf2` |
| `final/proposer-attestation.json` | `bcaa5abc8bc6a16f86d727fb27225e48dbd3a378a66194544daac64ae7dbeca6` |
| `final/proposer-identity.json` | `73fc6802a6039406326091c0b4d78fb71b44bb426bf7d8082504421b30f24bf6` |
| `remote/gate-a-launch-04b-final.json` | `e5b312b51e6c466b02a96c0616456385445497513a6fd0ce3b16b4514b39549a` |
| `remote/gate-a-launch-04b-final.txt` | `9020b8b798f511ae3ad360ce4bc8d15e0e0abd00a6fe776c98ff14e49cfad03f` |
| `remote/driver-dry-binding.txt` | failed at `_validate_prior_attempts` |
| `remote/prior-pins-proof.txt` | current-pin STOP vs prior-pin PASS |

The candidate revision-B bytes remain at
`docs/r1/reports/20261214-10-launch04-prep/evidence/candidate/` and on the host under
`launch-binding/launch04-candidate/revision-b-reviewed/`.

## Commands of record

- Gate A: `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3 gate-a-launch-04.py
  --launch …/launch-04b.json --runtime …/runtime-04b.json --prior …/prior-attempts-v4.json
  --addendum …/ADDENDUM_D3C_20261213E2.md --note …/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md`
- Live preflight: `S._validate_live_proposer(runtime, spec)` under `trackp-gpu` on TASL-2.
- Dry binding: `scripts/dry_binding.py` under `trackp-gpu` on TASL-2; it calls the driver's own
  loaders and validators up to the attempt-root creation and writes nothing.
