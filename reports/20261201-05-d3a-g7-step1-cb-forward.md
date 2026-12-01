# Compute report 20261201-05 — D.3a G7 table built and reviewed; C(b) re-attempt running with a forward watch

**Task.** `compute/20261201-03` step 1 (D.3a G7 outcome table; step 2 held for the coordinator GO), with the
`compute/20261201-02` C(b) re-attempt and the standing G.5 card.
**Base.** `origin/main` `a72b3026afb46ddd577f9156c9555edf5e13ebb8`.
**Queue read.** `origin/coord/coordinator` `40f98ad7c` (round 05:55).
**Report branch.** `coord-compute-report-20261201-03`, based on `origin/coord/compute` `7c5621323`.

**Result: the G7 table PASSES and the independent review is ACCEPTED WITH MINORS. The one-time analysis
did NOT run.** C(b) is running after one lost-forward infrastructure re-attempt, with a per-root forward
watch. G.5 `mlgym_breakout_minatar` `audits-wave2` is running; no STOP.

## D.3a G7 outcome table — step 1

| Field | Value |
|---|---|
| Unit branch | `compute-20261201-03-d3a-g7` @ **`9ec905311df96195b9dca2f7c0713358bc11a411`** |
| Review branch | `compute-20261201-03-d3a-g7-review-r2` @ **`1c50907c0`** (only the review file on top of the unit tip) |
| Review verdict | **ACCEPTED WITH MINORS** — first review `a48810c7` was NOT ACCEPTED on the packaging-only F1; F1–F4 fixed at `9ec905311`; F5 remains minor |
| Build commit | pinned `421559da246170f3dcc53a815f5151b58821d6fb` (the signed note's `paper_commit`), not `main`; `assemble.py` differs at `main` |
| Table | `docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json`, 1,199,818 bytes |
| Table sha256 | **`85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0`** |
| `SHA256SUMS` sha256 | `c6b13f6e6665791b75df253a3dc62c3333c941355e1cb044ff7ead4f4c78209f` (8/8 `OK`, exit 0) |
| `SEAL.json` sha256 | `5b4511431b3d2758897ff5d36cadadec421876e85c5e9d87e428d6029b611954` |

- Header exact: schema `r1_d3_outcome/v2`, stage `D.3a`, `predeclaration_sha256`
  `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`, `noise_source_sha256`
  `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310`, the seven arms, `a6_entered: null`,
  one repetition, seven `sigma_node` values equal to the pinned D28 noise table.
- 882 rows, exactly 7 arms × 7 nodes × 18 instance seeds (6201–6218) × repetition 0; unique keys 882;
  every `status: complete`; finite `y_raw`; `y_raw_w` present exactly for `w ≤ worker_runs` with
  `y_raw_w["20"] == y_raw` at 20. `ended_on`: 751 `worker_runs`, 126 `no_fundable_candidate`,
  5 `llm_call_cap`.
- 13 rows have `final_config_hash == start_config_hash` and `y_raw = 0` under the pre-declaration rule:
  10 `openml_breast_w`, 3 `openml_sonar`, all `ended_on = worker_runs`, consistent with the admitted
  9.29871 % charged-failure rate; `last_keep_run` is non-null on them because an earlier keep was
  demoted at the end.
- Inputs: 49 admitted G1 chunk directories / 882 campaign `summary.json`; audit `g7_rows.jsonl`
  `923e4dcd28b0f2c9374097eb170b8358f454ebc5692a8ca1790f5ce901621b39`, 7,934 lines; admission receipt
  `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a`.
- Validation actually re-run: `sha256sum -c SHA256SUMS` 8/8; the pinned `D3.validate_table(t, "D.3a")`
  and `D3.verify_sigma_against_noise_source` from a separate `421559da` checkout (`VALIDATE_OK`, output
  byte-identical to `VALIDATION.txt`); plus an independent full §8 schema checker (34 row keys,
  7×7×18×1 design, all invariants) and a reconciliation to the accepted audit seal
  (`Σ keeps = 3,656 = Y_keep`; `882 + 3,656 + 3,396 = 7,934 = g7_rows`; `Σ worker_runs = 17,368`).
- **Step 2 NOT run.** `STEP2_ANALYSIS.json` records the exact once-only command, interpreter
  (`/data1/zli538/paperb_d3a_20261129/venv/bin/python`, 3.11.12), code commit `421559da`, input table
  sha256, pre-declaration path/sha256 and output path; its status is
  `NOT RUN - waits for the coordinator GO in a later card`. No `d3_analysis_*.json` / `g7_analysis*`
  output exists in the branch, and the remote output path was not created.
- Review minors: **F5** — no committed input-digest capture for `g7_rows.jsonl`; the digest chain is
  documented and independently corroborated by the accepted audit seal and the admission receipt. The
  table, header pins and step-2-not-run status are unaffected. F1 (manifest named an uncommitted
  `build.log`), F2 (trailing space), F3 (missing explicit `code_commit`) and F4 (builder wording) are
  fixed at `9ec905311`; `build.log` is force-added with the exact 117 bytes, sha256 `17b532cd…`.

## Paper C (b) re-attempt — exact forward timestamps and per-root check

- Failed root: `digits_mlp:62000`, root start `04:04:36Z`, done `04:23:40Z`, rc 1,
  `APIConnectionError`; preserved under `_infra/20261201T0423Z/`; failed seal tar
  `a70f36f9…`, STOP `f7b2d88a…`.
- **`-R` forward restoration (observed):** deepthought `sshd` session PIDs 2942266/2942268 started
  **`2026-12-01T04:25:07Z`** (host local 05:25:07 CET); it owns the `127.0.0.1:18095` listener.
- **Re-attempt start:** `04:26:50Z` (`REATTEMPT_START`/`ROSTER_START`); root 62000 start `04:26:51Z`;
  **first successful proposer call after restoration `04:27:02Z`** (log local 05:27:02, first
  `POST /v1/chat/completions 200 OK`); root 62000 re-sealed `04:30:01Z` (`533f2811…`).
- The `REATTEMPT.json` field `forward_restored.utc = 04:27:00Z` is 10 s **after** the driver start and
  is inconsistent with the observed session start. `REATTEMPT.json` is retained unedited; a correction
  `FORWARD_TIMELINE.json` (sha256 `a74ada61eaf0353a8ea61deee0928535412299e50e879c23074dfad5019e3ae0`,
  in the same `_infra/20261201T0423Z/` directory) records the observed start and the discrepancy.
- **Per-root watch:** detached `tmux paperc-b-forward-watch-20261201` (PID 2962717), log
  `/ceph/dwong/paperc_measure_b_20261201/forward_watch.log`, checks the listener via
  `GET /v1/models` every 20 s; all samples `200` since `04:53:08Z`. It will exit with `DRIVER_GONE`
  when the driver (2943825) ends.
- Roots done (all rc 0): 62000 (04:30:01Z), 62001 (04:34:53Z), 62002 (04:39:02Z), 62003 (04:43:06Z),
  62004 (04:47:33Z), 62005 (04:50:45Z), 62006 (04:55:27Z). Root 62007 was running at 05:01Z; roots
  62008–62011 follow serially. No further forward loss and no STOP. Roster still serial and the same
  signed spec/attempt id; seals use the `.reattempt-20261201T0423Z` suffix only where the failed tar
  exists.

## G.5 standing card

- `mlgym_breakout_minatar` `campaigns-wave2`: `NODE_EXIT=0`, sealed (out.tar `d7458ef3…`); already
  reported in `reports/20261201-04`.
- `audits-wave2`: running on TASL-2 since 04:24:17Z, `g5_tasl.py` 3767165 / `audit_g5` 3767476;
  66 of 100 audit units at 05:00Z, no STOP. On completion: `wave-checks --wave 2`, `seal-attempt` the
  audit attempt, `seal-node`, then node 7 `mlgym_houseprice` (campaigns-wave1 first) under the
  operator-held `cpus-0-3.lock` + `cpus-4-7.lock` and the note's 0–7 replacement set.
- No G.5 job was started twice; the only refused submissions are the two logged preflight refusals
  (stale `origin/main`) already recorded.

## Decided alone

- Built the G7 table at the note's pin `421559da` rather than `main`, because `assemble.py` differs at
  `main`; the table, not code, is the deliverable.
- Treated F1 as a packaging fix and force-added the exact recovered `build.log` bytes after confirming
  sha256 `17b532cd…`; fixed F2–F4 in a second unit commit; left F5 as the documented minor.
- Started a read-only 20 s forward watch (recorded as a tmux intent/submitted entry) rather than changing
  the signed driver or the spec; wrote `FORWARD_TIMELINE.json` instead of editing `REATTEMPT.json`.
- Did not run `d3_analysis.py`; did not touch the sealed audit root or the G1 summaries.

## Next and what waits

1. **Waiting for the coordinator GO** for the once-only `d3_analysis.py analyse` at the recorded
   command; it will run exactly once and its output will be sealed and reported as a result. Branch
   `compute-20261201-03-d3a-g7` @ `9ec905311` and the review branch are ready to publish.
2. **G.5:** on `NODE_EXIT=0` seal wave 2 and node 6, then launch node 7 `mlgym_houseprice`.
3. **C(b):** monitor the serial roster to root 62011; keep the forward watch running; any further
   forward loss is the same preserved infrastructure re-attempt, not an outcome.

Idle: TASL-7. Running elsewhere: C(b) on deepthought (roots 62007+); G.5 audits-wave2 on TASL-2.
Blocked: G7 step 2 on the coordinator GO; G.5 nodes 7–8 and the four addenda wait on node 6 sealing;
P.4 phase 2 and D.3b wait on G.5 completion and the arms freeze. Kit c1 / expansion G.1b are already
complete (all four nodes 460/460, determinism PASS; the takeover-card conditional does not apply).

## Erratum 05:07Z — G.5 wave-2 progress unit; step-2 output directory

- The line "66 of 100 audit units at 05:00Z" mixed rows with units. `audits-wave2` is 100 units at
  K = 10 = **1,000 audit seed runs**; `rows.jsonl` had 66 runs at 05:00Z (6.6 units) and 74 at
  05:05Z. At the observed ~1.8 runs/min the wave's ETA is about 13:40Z; no STOP. Node-6 `seal-node`
  and the node-7 launch wait on the wave's completion, so they move to the next report.
- For step 2, the recorded output parent
  `/data1/zli538/paperb_d3a_20261201/g7_analysis_20261201` was created empty at 05:04Z (the pinned
  `d3_analysis.py` opens `--out` with exclusive create and does not create parents). No analysis
  output exists and `d3_analysis.py analyse` has not been invoked.
