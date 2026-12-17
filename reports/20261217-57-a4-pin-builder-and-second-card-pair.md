# compute/20261217-57 — P0 · §4A confirmation pin builder; Ada second-pair readiness (tier 2, no launch)

**Result:** (A) **PASS** — generic pin builder on task branch `compute-20261217-57-a4-pin-builder` at
`17cda56a4adf0375cd768820c1a5bb648f9e7699`: with the pilot inputs it reproduces both published
amendment-1 pin files byte for byte (`5d05bd17…` full, `ef7447f4…` first pair; zero differing fields),
and with the N=112 three-arm confirmation roster it produces pins that the released `validate_pins`
accepts. (B) **no** for Ada as a second card pair now: `/ceph`, `/work`, the pinned worker/controller
environments, frozen artefacts and `llama-server` are absent; all 8 RTX 6000 Ada cards carry foreign
compute (no empty card); the durable `/var/tmp` filesystem has only 40 GiB free; `/data1` has 1.3 TiB
free. Ready only after named staging/deployment steps below (~31.75 GB assets, or ~52.41 GB if the
anaconda controller environment is copied verbatim).

- **Task ID.** `compute/20261217-57` (P0, tier 2, no launch), card from `origin/coord/coordinator`.
- **Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` =
  `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same
  holder; `STATE.md` RUNNING. No pause blocker.
- **Base SHAs at start.** `origin/main` `58ca78a38502da1cd1f15392a2298220d8adf502`;
  `origin/coord/coordinator` `34e24155d1d393fa01477786f2a13b932a425904`;
  `origin/coord/compute` `4b927086be907879fe75a9e8d3befdbd2195e622`;
  `origin/coord/local` `9bccd606c890232751e9882d308ce292ca501a65` (read; Local's 256ee5e95
  authority/patch inspected from the fetched refs). PLAN §10 rows read from `origin/main`:
  R1-BC-THREE-TIERS, R1-BC-STAGE-SCOPE, R1-BC-CONTINUOUS-DISPATCH, R1-BC-EXPERIMENT-TIME,
  R1-BC-ICML-FOCUS, R1-B-4A-VARIANCE-PILOT(-A1); canon `SCIENTIFIC_AUTHORITY.md`, `README.md`,
  `LOCAL_BRANCHES.md`, `WORKTREES.md`, `PAPER_B_PLAN.md`, `PAPER_C_PLAN.md`, `COMPUTE.md`,
  `agents/compute/SOUL.md`, both runbooks and `PAPER_B_ICML_EVIDENCE_HANDOFF_20261216.md` read.
- **Slots and counts.** Reused compute's released detached `rd-20261215-pbc/main` at the approved base
  `58ca78a38` after `--check-reuse` passed (task branch; clean, left at the delivered commit).
  Reused the compute report slot `wt-report-round-close-z-20261215T204536Z` at the fetched
  `coord/compute` tip after `--check-reuse` passed. Zero local branches created (including reviews,
  retries and this report); no worktree added, removed or pruned. Shared counts: worktrees **321/32**
  (full, additions frozen), local branches **24/20** (inherited; Compute created none).
- **Existing work inspected.** The `-45` continuation is still running (details below). No new remote
  job, attempt, model, reservation or copy was created by `-57`; the Ada query was one read-only SSH
  connection with no model start, no reservation and no copy.
- **Next action.** Coordinator technical acceptance/merge of the pin-builder branch; Compute continues
  `-45` monitoring and reports at ~28 pairs or 01:00 CET, whichever comes first, then at completion.

## A · Pin builder (`compute/20261217-57-a4-pin-builder` @ `17cda56a4adf0375cd768820c1a5bb648f9e7699`)

Base `58ca78a38502da1cd1f15392a2298220d8adf502`; parent `58ca78a38`. Two files:

- `r1/c3/a4_pin_builder.py` sha256 `703eb9eba6bf64effad60b5a463e3176fbc2c3a47e97cdf8d36f91fed3c676b2`
- `r1/tests/test_a4_pin_builder.py` sha256 `348501e907ac39cb9929d90a3b8c4174f948759b01f9d104a45e8f68b0d0c10e`

CLI (four JSON inputs, two output files):

```sh
python3 -B -m r1.c3.a4_pin_builder --roster roster.json --environment environment.json \
  --limits limits.json --roots roots.json --out-full pins-full.json --out-first-pair pins-first-pair.json
```

- **Roster.** Accepts both released roster schemas (`paperb_a4_seed_roster/v1` and
  `paperb_a4_confirmation_roster/v1`), verifies `roster_sha256` when present, validates arm orders
  from `{F,X,L}`, and derives `admissible_campaign_ids` in roster start/arm order and
  `first_pair_campaign_ids` from the first start's arms. For N=112 three-arm confirmation:
  336 admissible ids and 3 first-pair ids. A roster with arm `L` requires an environment
  `d3_templates.L` (released stage-a LADDER template); otherwise the build refuses.
- **Environment record** (`paperb_a4_environment_record/v1`): code commit, CPU affinity, lease scope,
  memory/runtime settings, sidecar pin, audit worker/thread vars, d3 template(s), measured storage
  rates and audit-fit accounting. Digests that can be computed from files are **computed, not typed**:
  `seed_registry` is the roster file hash and must equal the roster input; `x_model`,
  `donor_counts`, `folds`, `launch_wrapper`, `lease_runner`, the clientdeps list hash/file count, the
  d3 repo inputs (`campaign_model_source`, `constants`, `noise`, `predeclaration`, `split`) and audit
  cache tree digests (when the cache files are readable) are recomputed; a recorded digest that
  differs from the computed one refuses the build. Environment-measured facts (model/binary/
  interpreter/package-list digests not readable at build time) stay in the environment record.
  Root paths and the storage snapshot live in `roots`; `roots.inspect_root`/`inspect_repo` select the
  readable copies used for hashing and are not written into the pins. For Local's patched
  `launch_wrapper.py`, `durable_root` is always written and `durable_copy_root` (plus optional
  `allowed_durable_roots`/`durable_roots`) are written when present in `roots`.
- **Limits and storage.** The full limits input must carry `audit_fits = 20 × campaigns` (pilot 2240;
  N=112 three-arm 6720); first-pair limits keep the same numbers except `audit_fits = 20 ×
  first-pair campaigns` (pilot 40; N=112 three-arm 60). `bounded_pair_hours_per_campaign` is computed
  as `pair_hours_first / campaigns` when omitted and checked when supplied. Storage projections use
  the pilot measured rates (853,754 bytes / 127 entries per campaign; 19,221,276 bytes / 11,972
  entries per 2,240 audit fits) and the same generic accounting text (`plan …; ceiling …`).
- **Proof with the pilot inputs.** Staged copies of the pilot root's `roster.json`, `x_model.json`,
  `donor_counts_by_cell_and_fold.json`, `folds.json`, `clientdeps.sha256`, `launch_wrapper.py`
  (`4003b2dc…`), `lease_runner.py` (`ba59d6d2…`) and data-cache tree, plus the pilot environment
  record, limits and roots (`pilot_env.json`, `pilot_limits.json`, `pilot_roots.json` attached):

| Output | sha256 | vs published amendment-1 |
|---|---|---|
| `pins-full.json` | `5d05bd1710243054a57a856f8a1f3f43a4dbb68320815d0849a39a0230f64ceb` | **byte identical**, 0 differing fields |
| `pins-first-pair.json` | `ef7447f46182d4a9b000417b44135141cfb1fc96d28e03e7d7336d18d30b781a` | **byte identical**, 0 differing fields |

  The released `validate_pins` accepts both with the pilot roster (full and first pair).
- **Three-arm test.** Using `a4_confirmation_roster.build_confirmation_roster(112)` and the synthetic
  environment with the L template: 336 ids, 3 first-pair ids, `limits.audit_fits` 6720 / 60,
  `durable_root`/`durable_copy_root` present, `validate_pins` PASS on both outputs. Focused tests on
  the final commit: **4 passed in 1.05 s** (log sha256 `0846922d…`, attached; uses the compute venv
  and the local frozen harness only for the released checks). No pilot root or outcome file was read.
- **Dependencies.** Coordinator technical acceptance and merge; confirmation deployment also uses
  Local's `-56` deployed patch (branch `256ee5e95`) for `launch_wrapper.py` root fields and the
  confirmed stage pins/limits; no code from `-56` is required by the builder itself.

## B · Ada second card pair — readiness table (read-only, one connection, 2026-12-17T19:14Z)

Host `ada_server` (`ucrtasl`, user `zli538`, uid 1008; jump `dowling@tasl2`), kernel 5.15.0-151,
96 logical CPUs, 503 GiB RAM (370 GiB available), load 21.1/28.4/30.6. Eight RTX 6000 Ada 48 GB
cards, driver **545.23.08** (pilot L40S driver 570.211.01). Evidence capture:
`ada-readiness.json` sha256 `ed8026f6b936d7dac61916b3536bdfc96f42113211f82a373c6b0be863ab1cec`.

| Item | Measured / known |
|---|---|
| GPU memory vs pilot floors (23.6 / 11.4 GB) | All 8 cards above both floors at t0 and t+12 s: free MiB t0 = 34,696 / 37,169 / 31,970 / 31,722 / 31,640 / 31,628 / 26,827 / 34,696; t+12 s = 34,235 / 34,150 / 31,540 / 31,281 / 31,669 / 31,747 / 26,398 / 34,267. Card 6 is closest to the 23,608 MiB proposer floor (min 26,398). |
| Driver / llama-server build | Driver 545.23.08. No `llama-server` on `PATH` or under accessible `/data1/zli538`; the pinned build (`1d01aca7…`, 0.7.0-dev build 11669) is not there; `/data1/dowling` is mode 700 owner `dowling` and unreadable to `zli538`. |
| `/ceph` inputs and envs | `/ceph` **absent**; `/work` absent; `/home/dwong/anaconda3/bin/python3` absent; pinned worker venv `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` absent; harness `/ceph/dwong/pbc-20261216-16-a4/harness`, pydeps, and frozen sidecar artefacts `/ceph/dwong/paperb_arms_frozen_20261208/artefacts` absent. Current deployed `start_services.sh`/`launch_wrapper.py` paths are `/ceph`/`/home/dwong`-bound. |
| Free disk | `/data1` 7.0 TB total, 1.3 TB available (81% used); `/` (thus `/var/tmp` and `/tmp`) only 40 GB available (98% used). `/data1/zli538` is writable (`rwxrwxr-x`); `/data1/dowling` not accessible. |
| systemd / user scope `RuntimeMaxSec` | systemd 249 (249.11-0ubuntu3.16); `Linger=yes`; `XDG_RUNTIME_DIR=/run/user/1008`; `systemd-run --user --scope -p RuntimeMaxSec=2 -- /bin/true` rc 0; `-p RuntimeMaxSec=1 -- /bin/sleep 5` terminated with rc 143 within the 12 s timeout. |
| Other users' jobs and steadiness | All 8 cards busy (no empty card). jzhan744/openpi on cards 0 and 7 (8,230 MiB each, ~1h40m–2h47m); dijie `vla-recovery/openvla-oft` on cards 2–5 (16,166–16,320 MiB, ~31m–1h43m); vla-reasoning `dexjoco` on card 6 (3 × 7,132–7,228 MiB, ~8–9 min); card 1 has an unknown `.venv` python (4,488 MiB) plus a 0-MiB stale entry; Xiaopan `dhmr_bench` appeared transiently on all cards during the 12 s sample (424 MiB each; 456/3,375 MiB on cards 0/1). GPU utilization sampled 0–64%, changing over 12 s. |
| Token rate known there | No Gemma 4 31B measurement on Ada. Historical Ada `qwen2.5-coder:7b` pilot (Oct 2026): 90.4 mean completion tokens / 814.6 ms (~111 tok/s), 619 mean prompt tokens. Pilot L40S Gemma 4 31B Q4_K_M: ~12.2 decode tok/s and ~1,249 prompt tok/s (`reports/20261216-08-4a-lane-l40s/llama-server.log`). Ada would need a measurement after driver/build check. |
| What must be copied (GB = 10^9 bytes) | Gemma 4 31B Q4_K_M GGUF **19.60 GB**; qwen3.5-4b-base **9.34 GB**; frozen artefacts **1.42 GB**; llama.cpp build **0.24 GB**; worker venv **0.37 GB**; pydeps **0.14 GB**; harness **0.025 GB**; clientdeps **0.049 GB**; repo src **0.57 GB**; data cache ~0.0003 GB → **31.75 GB** (excluding the controller environment). Copying the pinned anaconda3 controller environment verbatim adds **20.66 GB** → **52.41 GB**. Space fits `/data1` (1.3 TB free) if the durable root is placed under `/data1/zli538`; `/var/tmp` does not fit the staging. |
| **Result** | **no** as configured. Named steps before a future Ada variant could be ready: place a new durable root under `/data1/zli538`; copy the 31.75 GB assets and worker/controller environments (or rebuild a pinned controller env); adapt the `/ceph` and `/home/dwong` hardcodes in the deployed service/launch/audit scripts in a new pinned deployment and re-check digests; install/verify a driver-545-compatible pinned `llama-server`; obtain the stage's acceptance of shared, interruptible cards (R1-CARD-SHARE; all cards have foreign long-lived jobs and no empty card). |

## §4A pilot status carried from `-45` (no separate `-45` report yet)

No STOP/wake condition. Watcher log at 19:11:45Z (iteration 14): **33/112 complete attempts,
16 verified pairs, 0 pair-check nonpass, 0 stopped terminals, return code null, service scope active,
pair-hours used 2.7366 of 27.6, proposer free 10,525 MiB, sidecar free 22,648 MiB**. The required
short report is due at about 28 pairs or 01:00 CET, whichever is first; the final report follows at
112. Active job/session IDs unchanged: local watcher `pbc-20261217-45-watch` pid 98562; local relay
`pbc-20261217-45-relay-2` pid 80537; deepthought2 anchor `pbc-a4-anchor-2` pid 1231236; services
`pbc-20261217-45-services-2` pid 1231592; continuation `pbc-20261217-45-continuation` pid 1297605;
journal keys in `$PAPERB_COMPUTE_STATE/round.json`. No new remote submission or retry.

## Slots, inherited names, dependencies

- **Task slot released:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/rd-20261215-pbc/main`,
  clean, detached at full SHA `17cda56a4adf0375cd768820c1a5bb648f9e7699`; `--check-reuse` passed after
  cleanup. Remaining dependency: Coordinator acceptance/merge of the task branch (and Local `-56`
  patch for confirmation deployment). No local branch exists for it.
- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  at the fetched `coord/compute` tip; this report and attachments are pushed from detached HEAD to
  `refs/heads/coord/compute` without force.
- **Inherited temporary local name (not released):** Compute worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` is on
  `compute-20261209-round155` at full SHA `b787b04b9bc52df53fcedafec55c928a1e639bcf`, with staged
  tracked changes and untracked work preserved untouched. Coordinator collection/detach waits for its
  existing dependencies; not used or modified this round.
- **Jobs.** `-45` jobs as above; `-57` created no job, scheduler entry, attempt or reservation. Journal
  `$PAPERB_COMPUTE_STATE/round.json` unchanged by `-57`.
- **Changed blockers.** None for `-45`. Ada second-pair readiness is **no** with the named staging/
  deployment steps; no blocker to the pin builder.
