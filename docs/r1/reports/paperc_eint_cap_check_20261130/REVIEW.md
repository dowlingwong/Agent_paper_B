# Independent review — E-INT bounded cap check (`compute/20261130-01`)

**Reviewer:** a fresh compute subagent (agent-1) that did not write the unit; read-only.
**Verdict: ACCEPTED WITH MINORS.** No material defect: the verdict, qualification, confirmation,
attempt count, GPU-hours, digests and pins stand as recorded. The reviewer recomputed from the 16
sealed `result.json` files rather than from the record's numbers and reproduced `CAP_CHECK.json`
field-for-field.

## Recomputed result

| Item | Recomputed |
|---|---|
| 2176 MiB (`2,281,701,376` B), seed 61005 | B OOM ×2 (`failed_update=2`, peak `2,260,729,856`); A+B complete ×2 (peak `2,260,729,856`) → **qualifies** |
| 2208 MiB (`2,315,255,808` B), seed 61005 | B complete ×2 (peak exactly the cap); A+B complete ×2 → **does not qualify** |
| Highest qualifying cap | **2176 MiB** |
| Confirmation 61006 | baseline/A complete, B OOM, A+B complete → split holds |
| Confirmation 61007 | baseline/A complete, B OOM, **A+B OOM** → not replicated |
| Verdict | **`cap-sensitive unreplicated`** |
| Attempts | 16 (phase1 4 + phase1b 4 + phase2 8) |
| Attempt process wall | 69.636718 s = **0.0193435 GPU-h** |
| Lease windows | 28 + 28 + 55 = 111 s = **0.0308333 GPU-h** (first acquire to last release 161 s = 0.044722 h) |
| Per-seed ordered digests | single-valued: 61005 `94fbf4a6…`/`8e39a9dc…`; 61006 `0c8d5936…`/`06784c7b…`; 61007 `136dc7cc…`/`156e1ea9…`; 61005 matches the shape record |
| Pins | paper `18cd4105…`, driver `40404fb5…`, binding `8979a730…`, sources `f244f690…`/`621fe4c3…`, GPU `GPU-f439cca8…`; initial weights 1:1 by seed |
| Seals | phase1 77/77, phase1b 77/77, phase2 145/145, 16/16 attempt seals OK |

The reviewer confirmed the driver keeps the shape driver's provenance checks, the four-row layout
check, the two-update 8,192-target budget and the `train_update` count check; non-OOM driver exit 4
becomes `MEASUREMENT_STOP`; all OOM results are genuine `status=out_of_memory`, `failed_update=2`,
with no foreign process in any sample. The phase1 launcher difference is confined to the cap list and
cap-prefixed tags (`phase1/eint_cap_check_run.sh:98,103`), so keeping the 2176 attempts and running
2208 as fresh `phase1b` attempts is legitimate.

## Minors and disposition

1. `RECORD.md:18` "no validation stream was run" was imprecise (the validation target digest is
   recomputed). **Applied:** now says no validation *evaluation* was run.
2. `RECORD.md:35` overstated digest coverage for OOM cells (no update-2 digest). **Applied:** the
   record now states that an OOM cell stops after update 1 and every recorded digest agrees.
3. `RECORD.md:91` quoted an inferred `mkdir` message. **Applied:** now cites the sealed
   `phase1/MEASUREMENT_STOP.txt` line `B-r1 rc=6`.
4. Internal tension between "configuration stops" and the deferred decision. **Applied:** the
   result now says the configuration does not proceed to a census proposal under the row.
5. "8 phase 1" labeling aggregated phase1 + phase1b. **Applied:** now `4 phase1 + 4 phase1b + 8 phase2`.
6. Latent, not triggered: the launcher recognizes OOM by rc 3 + `result.json` rather than
   `status == "out_of_memory"`; `analyze.py` classifies caps by phase directory rather than
   `allocator_cap_bytes`. None affected this dataset. Not changed; recorded here for the next unit.

The reviewer reports the worktree stayed clean and `CAP_CHECK.json` still hashes `edf63b49…`.
