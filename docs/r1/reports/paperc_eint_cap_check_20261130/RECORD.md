# E-INT bounded cap check on Ada — `compute/20261130-01`

**Task:** `compute/20261130-01` under **R1-PAPERC-EINT-CAP-CHECK** (`main` `287204154`; author's
"E-INT 方案 A", 30 Nov 2026). Design source: the E-INT design-check brief
`paperC/docs/PAPERC_EINT_DESIGN_CHECK_20261129.md` (sha256
`41e6b39f6151ee4133c7155d3a5fa07b87d0f2e4e53529d8446b2b9018672925`, copy `BRIEF.md`), option A of
`docs/r1/proposals/PAPERC_EINT_NEXT_STEP_DECISION_20261129.md`.
**Base:** `origin/main` `2872041548bc27bfe69e40d4bc27eb10692fe5ff` at the queue fetch.
**Deliverable branch:** `compute-20261130-01-eint-cap-check`.

**Result: `cap-sensitive unreplicated` — no replicated split; under this row the configuration
does not proceed to a census proposal.** At context 1536 the **2176 MiB** cap is the highest qualifying cap at seed 61005 (both
B attempts OOM, both A+B attempts finish), while **2208 MiB does not qualify** (both B attempts
finish at the cap). The 2176 MiB boundary does **not** replicate: at seeds 61006 and 61007,
baseline, A and B behave as required (baseline/A finish, B OOM) but **A+B OOMs at seed 61007**,
so the four-cell split holds on one confirmation seed and not the other. Total charge **0.030833
Ada GPU-h** by lease (0.019344 GPU-h by attempt process time), within the row's 0.02–0.04 estimate.
No census and no validation evaluation was run (the validation target digest is recomputed for the staging check); development evidence only.

## Authority and bindings

| Item | Value |
|---|---|
| Signed row | R1-PAPERC-EINT-CAP-CHECK, `main` `287204154` |
| Design brief | sha256 `41e6b39f6151ee4133c7155d3a5fa07b87d0f2e4e53529d8446b2b9018672925`; copied into every attempt |
| Code checkout | `18cd410597822759d8e029eb9eec6be353d35549`, clean (`git status --porcelain` empty) |
| Driver | `eint_cap_check.py`, sha256 `40404fb5fb6a75a537d60885daefe397359dd09a6b9110902a8c2ee63c00dadb`, identical in all 16 attempts |
| Launcher | `eint_cap_check_run.sh`; phase 1 `3a6450e8…`, phase 1b/2 `ae23b313…` (tag fix below) |
| Sources | `eint_census.py` `f244f690fa1908d00ef236fb19a4fe55418639a8fc75bb0538e774d45b2dd980`; `eint_batches.py` `621fe4c3d11acb30beae3c4827b3c1b96126bdb8dc03b73e9d100861fbaa82e1`, identical in all attempts |
| Staging receipt | `stage-20261129-d/binding-receipt.json`, sha256 `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc`; byte-identical to the published `stage-20261129-a` |
| Runtime | `/data1/zli538/paperc_eint_20261129/venv/bin/python`; Python sha256 `8a652c48…`; torch `2.6.0+cu124`, CUDA `12.4`; environment freeze sha256 `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` |
| Data | manifest `ab7186d2b6fba9037283a59de9f071c317a98e4f43806368663d6d9e398faf51` (ClimbMix revision `915333b4f8b8684f39aeaafea600fea6f43fb703`) |
| Seeds / budget | `61005` (8 phase-1 attempts), `61006` and `61007` (4 cells each); two real 8,192-target updates, AdamW `3e-4`, four rows per microbatch, BF16 autocast `cache_enabled=False`, math SDPA, six blocks, 2,048-entry position table |
| Initial weights | seed 61005 `ba04806d…`; 61006 `429b4025…`; 61007 `e06914ee…`; each recomputed and refused on mismatch |
| Ordered targets | every recorded update-1/2 digest is single-valued within its seed across cells and phases (`CAP_CHECK.json`); an OOM cell stops after update 1 and therefore has no update-2 digest. Seed 61005 matches the shape record's `94fbf4a6…` / `8e39a9dc…` |
| GPU / lease | card 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, RTX 6000 Ada 48 GB, driver `545.23.08`; `gpu2.lock`; empty at every attempt start and after each phase. D.3a a02 held card 7 and was not touched |

## Phase 1 — cap qualification at seed 61005 (8 fresh processes)

Caps: 2176 MiB = `2,281,701,376` B; 2208 MiB = `2,315,255,808` B. "B" is context 1536 unpacked;
"A+B" is context 1536 packed. Both attempts of each layout are fresh processes.

| Cap | Layout | Attempts | Outcome | Qualifies |
|---:|---|---|---|---|
| 2176 | B | `B-r1`, `B-r2` | both `out_of_memory` (rc 3), peak reserved 2,260,729,856 B | — |
| 2176 | A+B | `A+B-r1`, `A+B-r2` | both `complete` (rc 0), peak 2,260,729,856 B | **yes** |
| 2208 | B | `cap2208-B-r1`, `cap2208-B-r2` | both `complete` (rc 0), peak exactly 2,315,255,808 B | — |
| 2208 | A+B | `cap2208-A+B-r1`, `cap2208-A+B-r2` | both `complete` (rc 0), peak 2,260,729,856 B | no |

The 2208 MiB cap is **not** a split: B finishes at the cap (peak = cap), so raising the cap by 32 MiB
removes the failure. The **highest qualifying cap is 2176 MiB**. The qualification is cap-sensitive:
B OOMs at 2176 and finishes at 2208.

## Phase 2 — confirmation at the highest qualifying cap 2176 MiB (8 fresh processes)

| Seed | baseline (512, unpacked) | A (512, packed) | B (1536, unpacked) | A+B (1536, packed) |
|---:|---|---|---|---|
| 61006 | `complete`, 648,019,968 B | `complete`, 624,951,296 B | `out_of_memory` | `complete`, 2,260,729,856 B |
| 61007 | `complete`, 624,951,296 B | `complete`, 624,951,296 B | `out_of_memory` | **`out_of_memory`** |

Baseline, A and B meet the boundary requirement on both seeds. **A+B fails to finish at seed
61007**, after completing its first update (peak reserved 2,260,729,856 B; the second update's
allocation exceeds the 2176 MiB cap). The replicated-boundary condition — baseline, A and A+B
finish and B OOMs on **both** seeds — therefore **does not hold**.

## Verdict

**`cap-sensitive unreplicated`.**

- A cap-dependent split exists at seed 61005: 2176 MiB qualifies, 2208 MiB does not.
- It does not replicate on the confirmation seeds: A+B is feasible at 61006 and infeasible at 61007,
  so the four-cell boundary is seed-sensitive.
- No replicated split was established. Under R1-PAPERC-EINT-CAP-CHECK, "a replicated split supports a
  proposal for a longer development census under its own stage decision; otherwise this E-INT
  configuration stops." This record therefore reports **no proposal**; whether to stop the
  configuration is the coordinator's/author's step.

## Charge and attempts

| Item | Value |
|---|---|
| Attempts | 16 (4 phase1 + 4 phase1b + 8 phase2), all sealed |
| Attempt process wall | 69.6367 s = **0.019344 GPU-h** |
| Lease windows | phase 1 `00:18:24–00:18:52Z` (28 s), phase 1b `00:19:23–00:19:51Z` (28 s), phase 2 `00:20:10–00:21:05Z` (55 s); 111 s = **0.030833 GPU-h** |
| Projection | 0.02–0.04 Ada GPU-h; within |
| Paper B priority | D.3a a02 kept card 7; this check used card 2 only, on the canonical `gpu2.lock` |

## Launcher incident (disclosed)

The first phase-1 launch used the same attempt tags for both caps, so after the 2176 MiB cases it
stopped at the next attempt's `mkdir` with `B-r1 rc=6` (`phase1/MEASUREMENT_STOP.txt`) before the 2208 MiB cases. The four 2176 MiB attempts
were valid and are kept. The launcher was corrected to include the cap in each tag
(`cap<MiB>-…`) and the 2208 MiB cases were run as a fresh attempt (`phase1b`) in a new directory; no
2176 MiB attempt was repeated. This is a launcher bookkeeping failure, not a measurement outcome; it
is recorded in `phase1/MEASUREMENT_STOP.txt` and in the phase-1b record.

## Checks and seals

- 16/16 attempts have `result.json`, `exit-code.txt`, `env-freeze.txt`, lease/GPU records and an
  attempt `SHA256SUMS`; the phase-level `SHA256SUMS` verify locally (`shasum -a 256 -c`), 77/77,
  77/77 and 145/145 lines.
- Every attempt records paper commit `18cd4105`, driver sha `40404fb5…`, binding-receipt sha
  `8979a730…`, the two source hashes, GPU UUID `GPU-f439cca8…`, and the per-seed initial-weight
  digest; no mismatch occurred.
- `CAP_CHECK.json` (sha256 `edf63b49…`) carries the machine-readable verdict, caps, confirmation
  table, traces and digests. `analyze.py` recomputes it from the attempt receipts.

## Decided alone

Host and card (Ada card 2; an empty, separately verified card, not D.3a's card 7), the phase split,
the tag fix and the fresh 2208 MiB attempt. No signed condition, cap or evidence rule was changed;
the 2208 MiB cap is the card's second named cap, not a new cap.

## Files

- `RECORD.md` (this file), `CAP_CHECK.json`, `analyze.py`
- `eint_cap_check.py`, `eint_cap_check_run.sh`, `BRIEF.md`
- `phase1/`, `phase1b/`, `phase2/` — the 16 sealed attempts and phase seals
