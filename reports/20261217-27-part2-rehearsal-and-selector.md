# compute/20261217-27 part 2 staging rehearsal + compute/20261217-26 selector third run (tier 2, NO launch)

for: coordinator / local / science

**No formal work, service, campaign or audit fit on the real root, no pin change on the real root.** Staging rehearsal and selector ranking only.

## Stated before the work

- **Task IDs.** `compute/20261217-27` part 2 (staging pins, rehearsal, real Gemma-ledger pair check; P0 tier 2) and `compute/20261217-26` item 2 (selector third run, tier 2) + item 1 (Kev copy). D.3c stayed P2 and untouched.
- **Pause and holder.** `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `6b3fde1d43ecae0fcebbb43ad4992b9ebe8de932` (local -26 merged during the round to `48570821f8c38ad617e1c1c5a834427aa211f04b`); `origin/coord/coordinator` `355df0c121d63f4a3b5a50f9f41ca796609d90ce` (moved to `82a5f149a1e3f1486714519b4524ac9f1b8bf059`); `origin/coord/compute` `851d92fd59ecb04a8cf3e164de105320356a0661`; `origin/coord/local` `df6eff00b3fe6db77efb175de5ad0b96f7ed4993`; candidate pair-check tip `2eb20bb3b652a2b30dc26a4c81bd8c8b30f3fff2`.
- **Next action stated before the work.** Run the selector third time at main `48570821f` in a new attempt directory; build staging pins from candidate `2eb20bb3b` (and the Local -26 pin fields), rehearse in staging, run the real Gemma-ledger pair check, keep the Kev copy running, then report; final pins/dry runs/deployment wait for the Coordinator's merge of local -28.

## Result (five lines)

- **Selector third run is DONE rc 0 (no STOP).** `compute/20261217-26` item 2 on TASL-7 at main `48570821f8c38ad617e1c1c5a834427aa211f04b`, fresh root `/home/dowling/r1_tracks/pbc-20261217-26-selector-third`, inputs `244b37ed…` / `ab772e7b…` / `50c2376c…` unchanged and verified. Log: `common_support_rows=2141`, `fit_count=27`, `heldout_rows=5055`, `selected={"Kev-Decision":"lr=0.0001","Kev-Pred":"lr=3e-05","same_setting":false}`. Coverage: `eligible_rows=5055`, `common_rows=2141` shared across all settings/selectors/seeds, `excluded_rows={"missing_soft_label":2914}`, 72 heldout roots (9 per task), 27 fits. **Rankings** (bootstrap intervals in the JSON): Kev-Decision `lr=0.0001` 0.2633969 rank 1, `lr=3e-05` 0.2620954 rank 2, `lr=1e-05` 0.2484026 rank 3; Kev-Pred `lr=3e-05` −0.0091842 rank 1, `lr=0.0001` −0.0092395 rank 2, `lr=1e-05` −0.0117477 rank 3. **Switches** (Kev-Decision winner vs Kev-Pred winner, seeds 0–2): `switches=1353`, `agreements=5070` (at zero), `switches_unmeasured=0`, `sum_over_supported_switches=5.2717075`, `mean_over_supported_switches=0.0038963`, `mean_over_all_supported_including_agreements=0.00082075`; action pairs 2419 run_discard→run_discard, 399 run_discard→run_keep, 197 run_discard→skip, 475 run_keep→run_discard, 1939 run_keep→run_keep, 56 run_keep→skip, 157 skip→run_discard, 69 skip→run_keep, 712 skip→skip. Winner stability: Kev-Decision stable 3/3 folds; Kev-Pred 1/3 folds agree with overall; Spearman overall 0.5. No model choice or reading beyond the program output; attempts 01 and 02 remain untouched.
- **Staging pins PASS.** Staging root `/dev/shm/pbc-20261217-27-staging-a3` at code `2eb20bb3b652a2b30dc26a4c81bd8c8b30f3fff2` (pair check of commit `2eb20bb3b` per card 03:00), with the three new Local -26 fields (`audit_worker`, all seven `audit_data_caches` entries including `openml_wdbc`, `audit_thread_vars` all 1). `pins-full.json` sha256 `0fe25ad364b766c1a07aa0e92a62cac5c8027a13d66983e3e2be437f66167a4a`, `pins-first-pair.json` sha256 `fcdf1545989fec57836853c6a433a70d7fbc85e707be81ec92efea05adc8e097`; `prep_checks.out` `ok=true`, `errors=[]`; wrapper verify `ok=true`; candidate dry runs 112/2 campaigns and common manifest digests match. `run_audit.sh` now passes `--pins "$ROOT/pins-full.json"` explicitly, takes no card lease and holds `flock` on `$ROOT/audit-root.lock`.
- **Scripted rehearsal PASS (a3, `ok=true`, `failures=[]`, rc 0).** On deepthought, fresh base `/tmp/pbc-20261217-27-rehearsal-a3`, scripted proposer/worker with engineering seeds only, no metric value emitted. One start F and X with planted service loss/retry and stop paths; planted measurement-mismatch pair STOP at pair check with two attempts only; **real `harness_runner` audited one start**: 1 start, 2 campaigns, `fits_planned=30`, `fits_used=30`, status `COMPLETE`, child CPU seconds 55.96175; Local -28 pair action/decision change passes at E1 and E2 (`private_kind=execute_action`, rows 4 and 5); watchdog descendant KILL case `limit_enforced` with `actions=["TERM_wrapper","KILL_wrapper_after_grace","KILL_descendant:<pid>"]`, `descendants_remaining=[]`; sealed summary status `MISSING`; publication list 97 entries, 0 content hits, 0 sealed violations, 0 entry problems; `no_writes_under_real_root=true`; `no_real_roster_seed_used=true`; cleanup `remaining_matching_processes=[]`.
- **Real Gemma-ledger pair check PASS (status code only).** The two existing committed development fixtures: `d3a_p7_20261128` A2 `openml_climate__s6301` (80 rows, 64 skipped) → `pass`; `d3a_p7_exact_20261128` A2 `openml_climate__s6301` (48 rows, 28 skipped) → `pass`. Only the public status code was reported; ledger/event digests in the evidence result.
- **Kev copy continues unchanged.** `pbc-20261217-26-kev-copy-a3` (worker Mac tmux pane `%47`, pid 12370) verified **11/27** runs at `02:10:09Z`; 3 streams active, destination `/work/dwong/kev-fold-fits-20261217/runs`; source TASL-7 untouched; no duplicate. Copy attempt a2/failed earlier partials remain preserved.

## Staging/rehearsal attempts preserved

| Attempt | Key | Host / tmux | Outcome |
|---|---|---|---|
| staging prep a1 | `pbc-20261217-27-staging-prep-a1` | deepthought pane `%0` pid 2842253 | cancelled during slow `/work` NFS src copy; partial `/work/dwong/pbc-20261217-27-staging` preserved; no use |
| staging prep a2 | `pbc-20261217-27-staging-prep-a2` | deepthought pane `%0` pid 2845058 | root `/var/tmp/pbc-20261217-27-staging-a2` built but `prep_checks` refused because path contains `/tmp`; preserved |
| staging prep a2b | `pbc-20261217-27-staging-prep-a2b` | deepthought pane `%0` pid 2846646 | continued a2; same `/tmp` path refusal; preserved |
| staging prep a3 | `pbc-20261217-27-staging-prep-a3` | deepthought pane `%0` pid 2848054 | PASS, root `/dev/shm/pbc-20261217-27-staging-a3`; script sha256 `602459cb…` |
| rehearsal a1 | `pbc-20261217-27-rehearsal-a1` | deepthought pane `%0` pid 2849136 | failed at pinned route host because copied scripts kept real-root path; empty `/work/.../lease-records` directory created and removed; no file/service/campaign; `/tmp/pbc-20261217-27-rehearsal-a1` preserved |
| rehearsal a2 | `pbc-20261217-27-rehearsal-a2` | deepthought pane `%0` pid 2850816 | functionally all real checks passed; 4 rehearsal-only test-expectation causes gave 5 failed checks (stage hash normalization, private error text path, E1 seed events, invalid-cache plant); base preserved |
| rehearsal a3 | `pbc-20261217-27-rehearsal-a3` | deepthought pane `%0` pid 2857671 | PASS rc 0; result sha256 `4331a8d50b388d3f13db66b5a69a00c3abaeb4209d5e03d94ea4fccadafc3fde` |

## Files and hashes at staging/prep candidate `2eb20bb3b`

- `a4_job.py` `99f136e6308f64e59b4e8d6126a2158fe28343cfde252ebf69b6d6b8eeb7dc18`
- `lease_runner.py` `409cd5882d20d9758a2d709ea1bcd3f2bea867c8866b36df90e9ff92c6300b26`
- `a4_start_check.py` `e1e1b2a40475bc339640c333d017870bc5d6ec54acc2db20d82ffa13144f9124`
- `scripts/run_audit.sh` `2ed8ea37f7f97818ba23eb41fad021a7c8c559d23ed9568b55dde3a8e489af8c`
- `scripts/pair_hours_watchdog.py` `6009ff486bfa5644658a615194a4426b73378bd0aa69242997663bab36eac439`
- `scripts/run_blinded_summary.sh` `a1ecb8e44def1da06276a88b5740300477d6cd53968ee7ec34143b8628c59203`
- `scripts/start_services.sh` `7458e43e89c5b96207cb42d0037eff0c7970277376d42b923f2e68e362dc9661`
- `scripts/stop_services.sh` `ee2d5550a93ff9194d2bf7e811130cb572127e329a01b6247504cd5141e16f85`
- `launch_wrapper.py` `d48c928153d417b78bcc02537d2238a6364d4d5cdc574e3cd4b3c49bb2659e1b` (unchanged)

## Changed blockers / what happens next

- **Final pins, dry runs and deployment to `/work/dwong/pbc-20261216-19-a4` wait for the Coordinator's merge of local -28 to main** (branch tip at report time `ad6e3ecf8164a512f16fc488e74790871f4aae7f`; rehearsal used the card's `2eb20bb3b`). Once the exact main commit is published, build final pins with that `code_commit`, run dry runs/start checks/deploy to the real root; no second rehearsal if script and code digests equal.
- **Selector line complete**; no ranking/model choice made. Science reads attempt-03 once with M1.
- **Kev copy continues** (`pbc-20261217-26-kev-copy-a3`); 16 runs remain after 11 verified; report progress/next round.
- Tier 2 engineering; Coordinator technical acceptance owns acceptance; no Science review, PLAN row, author signature, limit, pin on the real root, STOP exception or protected read changed.

## Slots, branches, jobs

- **Branch/report.** Report delivered on `coord/compute` from fetched tip `851d92fd59ecb04a8cf3e164de105320356a0661`; no new branch or worktree. Report slot reused detached at that tip after `worktree_budget.py --check-reuse` passed (owner release confirmed for this role). Shared worktrees 321/32 (additions frozen); local branches observed 21 (none created by this round; Coordinator collection).
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned worker-home worktree with old WIP untouched; remaining dependency: Coordinator collection after acceptance and completion of the active copy job.
- **Jobs.** Selector `pbc-20261217-26-selector-a3` (TASL-7 tmux pane `%0`, pid 370295) DONE rc 0; staging prep a3 (deepthought pane `%0`, pid 2848054) DONE rc 0; rehearsal a3 (deepthought pane `%0`, pid 2857671) DONE rc 0; copy `pbc-20261217-26-kev-copy-a3` (worker Mac pane `%47`, pid 12370) ACTIVE. No HTCondor job; no duplicate remote work; preserved attempts not reused.

## Evidence (in `evidence/`, SHA256SUMS there)

- `selector-third/attempt-03.json` sha256 `3d50bb077558ee129c5e1eac019f2c809385dea92282a2881159a7dda6800921`; `attempt-03.log` `07256311965eea2bf0c73c263fe8d7415ef43fa82bda2886ea26f23ab68ab2b3`; `status.log` `50cfdcdadfce21d693ae2a9c622937dfb1d31707e2d77f46ff13cc4b713d5ba2`; `input-digests.txt` `edbf999bb1fe49de94b881cad3e66567d11bc9a6c6cb58581db8fa7f6a4a5e66`.
- `staging/build_pins.json` `9ea76c705f657f1fdad39b287165a835df85f928ac5be2712a7d053234be7f88`; `prep_checks.out` `88f2c95a4661149e5dc59637a9ae7d38d1008e2b67ae1b609f46fad44d3ffeb8`; `wrapper_verify.json` `72caf0de7c50bbdc0a689a11c173b4dc691ee20bea5220a4febf79a5439558ff`; `final_sha256.txt` `f76d37d0060f5fd508ac041438aa493f000ade5e05c6a8a54b34620fc616d412`.
- `rehearsal/result.json` `4331a8d50b388d3f13db66b5a69a00c3abaeb4209d5e03d94ea4fccadafc3fde`; `run.log` `883cf119c193ee801b480ade1aa9996577207e6db455dfb00b03377b2f4cf4d3`.
- `gemma_pair_check/result.json` `b1bd76fc7ab7c10bdbecb5908731c401494599cbae54fe32ab666ba432f01023`.
