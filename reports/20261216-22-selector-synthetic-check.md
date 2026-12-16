# local/20261216-22 — §4F selector: end-to-end check on synthetic folds (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261216-22` (P0; first ready Local card in fetched `origin/coord/coordinator:STATE.md`). Tier 2 engineering check; D.3c remains P2 and untouched.
- **Pause and holder.** Checked first: no `.work-edits/paperbc-flow/PAUSED`; `ENABLED` names session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` records the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `c573f4e620b51e8a623c1319566a4afe30174f9e`; `origin/coord/coordinator` `5907036e0701424ff5d0c9f128949ec4e9822821`; `origin/coord/local` `30fd58d30afe55f403de2db318acb69f3d21cb61`.
- **Next action stated before the work.** Build 27 synthetic fits in the exact handover layout (three folds, real candidate names, increments sidecar, manifests), run the local -16 command-4 flags unchanged, check all planted cases against an independent short program, and report; no code change under `r1/` and therefore no full suite.

## Result (five lines)

- **Delivered only this report on `coord/local`.** No `r1/` code changed (`git diff origin/main -- r1 sweep2 tests docs canon` empty), so no remote task branch and no full suite were needed (card: “No full suite if no code under r1/ changes”). No real rows, fitting, model/service call, protected read or remote job.
- **Exact handover layout built synthetically.** Three folds, 8 T0 tasks × 3 held-out roots per fold (72 roots, 72 held-out rows), real candidate settings `lr=1e-05, lr=3e-05, lr=0.0001` × seeds 0/1/2 = 27 fit directories named `pbc-20261216-12-kev-fit-f{fold}-{lr}-s{seed}-attempt01`, each with `fit_report.json` + `heldout_predictions.jsonl`; fold `manifest.json`/`heldout.jsonl`/`baselines.json`/role files; `fold_inputs_manifest.json`; `increments.jsonl` + `increments_manifest.json` with pinned `folds_sha256`, `split_file_sha256`, label receipts and the actual fold-bundle digest. The exact local -16 command 4 (`python -B -m r1.c3.kev_fold_selector --fold-inputs … 27×--fit-dir … --expected-fold-inputs-sha256 … --increments-dir … --expected-increments-sha256 … --expected-increments-manifest-sha256 … --out …`, default bootstrap 2000) was run unchanged for each fixture.
- **Expected answers computed independently.** A separate short program (no import of `selector_ranking`, `arms` or `rules`) read the generated layout, applied the §4F common-support/action/utility/RPS/tie rules itself, and compared loader metadata, common support, scores, wider RPS, rankings, winners, ties and switch summaries. **All 9 fixtures (8 specified cases, case 8 split into 8a/8b) passed 249 checks; no code differs from §4F, no crash and no fix needed.**
- **Planted cases pass as required** (table below): selectors agree and differ; exact tie uses deterministic key order; identical action choices show zero switches; one missing audited increment is excluded from common support with coverage reported (71/72 rows, `missing_audited_increment: 1`); missing fit, lost fit row and an extra candidate-only prediction row all fail closed with `STOP` rc 2 and no output; a candidate better only on 63 rows outside common support wins neither common ranking (common rows 9/72) even though its wider RPS is better (`0.06875` vs `0.15`).
- **Tier 2 engineering.** Coordinator technical acceptance owns acceptance; no Science review, signature or formal review loop. No frozen/pinned/PLAN file, STOP, attempt, limit, branch or worktree changed.

## Planted cases (expected = independent program; reported = selector CLI)

| Case | Expected answer | Reported | Verdict |
|---|---|---|---|
| 01 both selectors agree (Δ=1, soft bin10) | Pred `lr=0.0001` 0.0; Dec `lr=0.0001` 0.9 (tie with 3e-05); 72 common rows | same; `same_setting=true`; 216 agreements / 0 switches | PASS |
| 02 selectors differ (Δ=0.05, soft bin10) | Pred `lr=0.0001` 0.0; Dec `lr=1e-05` 0.0 vs −0.05; 216 `run_keep→skip` switches, mean +0.05 | same; `same_setting=false` | PASS |
| 03 exact tie (two settings both bin10) | Pred and Dec scores exactly tie (0.0 / 0.9); keys ascending, `tied_with_winner` both; winner `lr=0.0001` | same; tie within 1e-12; deterministic order | PASS |
| 04 identical choices (bin10 / bin9 / bin7) | Pred `lr=3e-05` (0.0); Dec all 0.9 tied → `lr=0.0001`; 216 agreements, 0 switches | same; all rows `run_keep→run_keep` | PASS |
| 05 one audited increment missing | 71/72 common rows, `missing_audited_increment=1`; raw audit 72, audited increments 71; scores on 71 | same; no silent rank; coverage reported | PASS |
| 06 one fit missing | rc 2 `STOP: … fit_report.json and heldout_predictions.jsonl required`; no output | same; output absent | PASS |
| 07 one fit with rows lost | rc 2 `STOP: … prediction IDs differ from fold held-out rows (missing …)`; no output | same; output absent | PASS |
| 08a candidate-only extra prediction row | rc 2 `STOP: … prediction IDs differ from fold held-out rows (… extra …)`; no output | same; output absent | PASS |
| 08b better loss only on 63 excluded rows | common 9/72 (`missing_audited_increment=63`); both selectors `lr=0.0001` (Pred −0.15, Dec 0.9); `lr=3e-05` wider RPS 0.06875 beats 0.15 but does not win common rank | same; wider RPS reported separately, rank unchanged | PASS |

## Artifacts, state, slots, jobs, next

- **Check driver / results (local scratch, not committed):** `.scratch/card22-selector-e2e-20261216/run_card22.py` sha256 `b9bb4692a45a9ef6355e4d100c70b8ab5187f523332e9b562705ba5f14d3e4ed`; `results.json` sha256 `042bcfd7ef9d0edafa5d3622a4d71736d7bd0d3ef081d9c2811b5ed1704345c4`; 9 fixture directories under `fixtures/`. Working `r1/` files are byte-identical to `origin/main` (selector `c78783fe…`, ranking `2654d81d…`, increments `8ccd2aca…`, fold inputs `832c2bda…`).
- **No active Local job** (`job_list` empty after the run); no remote job, submission or billing ID created or changed by Local. The active Compute Kev fit job `pbc-20261216-12-kev-fits-rest26` and all other remote jobs are untouched.
- **Slots (reuse-only; additions frozen).** Task slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` is clean/detached at `c573f4e620b51e8a623c1319566a4afe30174f9e`; reused after owner release of accepted `local/20261216-21` (`ef6677edf` on main) and `--check-reuse` pass at that SHA; dependency: Coordinator technical acceptance and publication of this report. Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` (clean/detached at fetched `origin/coord/local` `30fd58d30…`) carries this report. No worktree added/removed/pruned; local branches **20/20**, worktrees **321/32**.
- **Inherited temporary local name.** The assigned worktree `/Users/wongdowling/Documents/agent_paper_B-workers/local` remains on `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` with its old dirty/untracked WIP preserved and untouched; remaining dependency: old screening work in that worktree for Coordinator collection after acceptance. No other inherited local name.
- **Next / changed blockers.** Coordinator accepts this report; Compute runs the real 27-fit selector when all fits are checked; no further ready Local card at the fetched queue (`STATE.md` lists only `local/20261216-22`), so a quiet round ends without an idle report or push. Publication to `main` belongs to the Coordinator.
