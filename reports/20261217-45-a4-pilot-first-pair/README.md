# compute/20261217-45 — §4A variance pilot: first start STOP, amendment 1 deployment, second start and first pair (tier 3)

for: coordinator

## Task, base and next action

- **Task ID.** `compute/20261217-45`, P0 §4A pilot first pair, tier 3. Authority: PLAN rows `R1-B-4A-VARIANCE-PILOT` (main `451787bb1`) and `R1-B-4A-VARIANCE-PILOT-A1` (main `e9789a39d`), Science v10 ACCEPT and amendment 1 ACCEPT, card `tasks/compute/20261217-45-a4-pilot-first-pair.md` with addenda 1 and 2.
- **Pause/holder.** Checked before work: `PAUSED` absent, `ENABLED` present, local flow check OK; holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` from fetched `origin/coord/coordinator:COORDINATOR`; STATE `RUNNING`. All existing STOPs preserved (D.3c production P2, digits Q2 freeze, A5 closed forecast file, gate/C1 closed reads). No protected read.
- **Base SHAs.** Report base `origin/coord/compute` `d09fe7b947cf20a2f2760ee4ac53035e56c2733b`; `origin/coord/coordinator` `17dcddf30edca5e3dbe1427167fbe6ff00b717a5`; `origin/main` `e9789a39d36f22dd7d16db34d64360cb931d9607`; assigned worktree HEAD `b787b04b9bc52df53fcedafec55c928a1e639bcf` (`compute-20261209-round155`) with all old staged/WIP changes untouched.
- **Next action.** Coordinator reads the outcome-blind first-pair check and accepts the first pair (or names a STOP). **Continuation was not started.** Services and relay remain up only while waiting for the Coordinator's answer, at most 30 minutes from this report, then `stop_services.sh` and relay stop; that time counts as pair-hours.

## What happened, in order

### 1. First start stopped before any campaign (code 78), 16:21:40Z–16:29:55Z

- Preflight on deepthought2 and deepthought passed: report -54 `final_sha256.txt` (`e5d9855c…`), 25/25 digests, `src` clean at `61499926743081aa83d500a1870dc566721a8db9`, no output directory, both L40S above floors, CPUs 80-87 usable, storage check pass, wrapper verify ok on the deepthought copy root, link `/var/tmp/pbc-20261217-39-a4 -> /work/dwong/pbc-20261217-39-a4/campaign-copy`. No bulk copy was done.
- Anchor `pbc-a4-anchor` opened; `scripts/start_services.sh` started the real models: **4 start records** (sidecar, proposer, watchdog, backstop), both health checks ok, sidecar digest `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` matched pin. Scope unit `pbc-a4-start_services-20261217T162140Z-1157501.scope`, cutoff 99,120 s, started 16:21:40Z.
- `scripts/start_first_pair.sh pbc-20261217-45-first-pair` ended at once with **rc=78**: `STOP: free memory below pinned floors: proposer 10611<23608 sidecar 23386<11390`. `batch-output` was absent, stdout empty, no campaign, run, request, forecast or audit fit. Cause (Coordinator amendment 1): old `lease_runner.py` compared the service-start floors with free memory after our own services had loaded.
- Services stopped at 16:29:54/55Z with `stop_services.sh`: all 4 stop records written, no errors, no open start record, no process or scope of ours left. **Pair-hours used: `0.1375` h** from `a4_job._used_pair_hours()`.
- Memory accounting at refusal (memory only): our proposer 21,560 MiB on card 0, our sidecar 8,688 MiB on card 1; two other-user processes on card 0 (12,484 + 794 = 13,278 MiB) and one on card 1 (13,380 MiB) were not ours and were not touched.
- Anchor and relay `pbc-20261217-45-relay` stopped; first-start records kept unchanged: 4 start + 4 stop service records, 2 scope records, 4 service logs, `allocation-token` (later replaced by the second `start_services.sh` as its own designed first step). Old three files kept beside this report in `evidence/old/`.

### 2. Amendment 1 deployment and checks (both roots, A first)

Deployed from `reports/20261217-4a-pilot-amendment-1/files/` in both roots, A first, old files saved in `evidence/old/`:

| File | Old sha256 | New sha256 |
|---|---|---|
| `lease_runner.py` | `e0d2d82fb537584fc1d78bd1dca65afcbd4e89591b94935bfb4c083eeb6a4596` | `ba59d6d2e472040e2de64be251f616af82cf01a183562cd4f0f56266b9a56198` |
| `pins-full.json` | `41aca36bc1ae25013851ba228ce59607f81bf3cd1e8dddb74628fba99266bb05` | `5d05bd1710243054a57a856f8a1f3f43a4dbb68320815d0849a39a0230f64ceb` |
| `pins-first-pair.json` | `7c65606c638683640704c470549cc956e84a95572c92376ff4c27a3758fdb15a` | `ef7447f46182d4a9b000417b44135141cfb1fc96d28e03e7d7336d18d30b781a` |

- **25 digests** against report -54 baseline with the three replacements: A 25 OK / 0 failed, B 25 OK / 0 failed. `src` clean at `614999267…` in both; `boot_id` still `35895e6e-a3e6-4cb7-bebd-b40151f32704`; no `batch-output` in either; copy root and link verified on deepthought.
- **First-start records unchanged** (sha256 list before vs after deploy and after prep, `evidence/first-start-records-*`).
- **Wrapper checks** (`launch_wrapper.py verify`): ok true on A and B (controller and worker ok). Amendment unit test `test_a4_lease_memory.py` on Linux: **4 passed** in 1.13 s, including the `own_services_memory_mib` lease-record field.
- **Prep checks** (adapted only to name the first-start records as allowed; 43 checks): **43/43 ok on A, 43/43 ok on B**. Prep-created scope records moved beside each root (4 each, `*-45-prep-allocation-scope-records`); first-start scope records stayed in place.
- **Dry runs**: A ordered manifest digests `abadab0d523c5ddadfe695a2edd68ecc3ec1a5ac3777cd6a79e5d7645dfa65c8` (full, 112) and `aaf4e3c6b854feb2b909df036b15121885dd43e137ccbddb4bad094132c25a53` (first pair, 2), as v10. B gives `c35721d0…` / `79a103da…` as in report -54 (copy-root absolute paths).

### 3. Second and last start and first pair

- Anchor `pbc-a4-anchor-2`; `start_services.sh` second start at 16:35:49Z: 4 new start records, both health ok, sidecar digest `a27ed3f1…` matched; scope unit `pbc-a4-start_services-20261217T163549Z-1231596.scope`, cutoff 98,625 s, `used_before_hours` 0.1375.
- Relay `pbc-20261217-45-relay-2` started (interval 120 s, no finalisation).
- `scripts/start_first_pair.sh pbc-20261217-45-first-pair-2`: scope unit `pbc-a4-start_first_pair-20261217T163746Z-1236792.scope`, cutoff 98,507.466137 s, started 16:37:46Z. Lease record `lease-running-pbc-20261217-45-first-pair-2-2026-12-17T163746Z.json` has `own_services_memory_mib = {proposer_card: 21560, sidecar_card: 8688}`; 10,611 + 21,560 = 32,171 ≥ 23,608 and 23,386 + 8,688 = 32,074 ≥ 11,390; passed. Status after one minute: running.
- **First pair finished rc=0** (seen at 16:48:57Z). Relay copied and verified: `VERIFIED campaign=digits_mlp__s11000001 files=140 list_sha256=149b5cf1…` at 16:48:34Z; shared list verified at 16:48:59Z.

## Outcome-blind technical check (no outcome values opened or printed)

All checks passed on source root A and deepthought copy root B (`evidence/tech_source.json`, `tech_copy.json`, `tech_combined.json`):

- **Terminals:** both arms COMPLETE — F (attempt 1) wall **267 s**, X (attempt 1) wall **229 s**; `batch_result.json` status COMPLETE, campaigns 2/2, attempts_run 2; no retries, no acknowledged stops, no science decisions, no usage notes.
- **Pair check:** public check `digits_mlp__s11000001.json` status **pass**; matches `batch_result.pair_checks`.
- **Counts against limits and both records:** F 20 runs / 25 requests, X 20 runs / 23 requests; sum **40 charged runs, 48 manager requests**, both reconciled (`spending_reconciled` true, independent counts agree) and equal to `batch_result.usage`; retries 0; per-arm within W=20 and llm_cap=80; limits 2,240 runs and 8,960 requests. Batch `pair_hours_first` 0.32416150337964716, retry 0, limit 27.6.
- **Fallback forecasts:** pinned `r1.c3.d3_sidecar.fallback_stop` verdict: forecasts 20, fallbacks **0**, share 0.0, threshold 0.01, stop false.
- **Digests present:** terminal digest fields all present; forecast ledger digests F `cae9b176b701922c961e351d950c70c2318e03fdc07b13691459312be182007a`, X `67e9c6a225ac87182c95b493aaf888b231ebd33c134fc1fab200484286ed7915`; terminal/intent/pair-check/batch-result digests recorded in evidence.
- **Copy verified both sides:** pair receipt status verified on A and B, identical receipt sha `29b91ead67408e9504aae6f4b8c0c0f6bd14bb81d8500a99068abbc344b71d52`, list sha `149b5cf14fb9e34486ce1581ac0c071ae0a9a17a5c8700e75c7489cd39e2ecba`, inventory sha `f6cb4b5499955b29c5350c6d04f2756ac91af49c216ebe7311abf63167abfe00`, 140 files; `durable_copy.py verify-list` ok on both; relay log line matches.

## Jobs, journal keys and remote IDs

| Key | Host / kind | Remote ID / log | State |
|---|---|---|---|
| `pbc-a4-anchor` | deepthought2 / tmux | `pbc-a4-anchor 0.0 1157019` | ended |
| `pbc-20261217-45-services` | deepthought2 / tmux | pane 1157499; `/var/tmp/pbc-20261217-45-run/logs/services.*` | ended rc 0, stopped |
| `pbc-20261217-45-first-pair` | deepthought2 / tmux | pane 1168671; job id `pbc-20261217-45-first-pair` | ended rc 78 (refused before campaign) |
| `pbc-20261217-45-relay` | Mac / tmux | pid 72898; log `logs/relay.log` | ended |
| `pbc-a4-anchor-2` | deepthought2 / tmux | `pbc-a4-anchor-2 0.0 1231236` | up (waiting for answer) |
| `pbc-20261217-45-services-2` | deepthought2 / tmux | pane 1231592; `/var/tmp/pbc-20261217-45-run2/logs/services.*` | ended rc 0; services up |
| `pbc-20261217-45-first-pair-2` | deepthought2 / tmux | pane 1236790; job id `pbc-20261217-45-first-pair-2` | ended rc 0 |
| `pbc-20261217-45-relay-2` | Mac / tmux | pid 80537; log `logs/relay2.log` | up (no finalisation) |

All intents/submitted events recorded in the journal before/after submission. No HTCondor jobs.

## Failed attempts preserved and explained

- First start `pbc-20261217-45-first-pair` rc 78 at 17:23:47 CET: old `lease_runner.py` service-start memory floor compared against post-load free memory (`proposer 10611<23608`). No campaign exposure. Time counts as pair-hours (0.1375 h); records kept; amendment 1 fixed it; second start succeeded. No third start.

## Slots, branches and inherited name

- Zero new local branches; zero new worktrees. Report slot reused at `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`, detached at `d09fe7b947cf20a2f2760ee4ac53035e56c2733b`, clean, `worktree_budget.py --check-reuse` passed. Worktrees 321/32 (`full`); local branches 24/20.
- Inherited temporary local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains untouched for Coordinator collection after acceptance; remaining dependencies: card -45 acceptance; no code branch delivered.

## Verification status and what happens next

- **Review verdict:** Tier 3 stage already has Science ACCEPT (v10 + amendment 1); **Coordinator technical acceptance of the first pair is pending**. No continuation, audit or further pair was started.
- **Next:** Coordinator accepts the first pair; services/relay remain up only while waiting (max 30 min from this report) and then are stopped; continuation, forecast publications and the single audit go on their own short card after acceptance. Observation blind: no metric, increment, kept/final value, ledger row, worker log or forecast was opened or printed.
