# compute/20261219-76 addendum 8 — corrected D.3c 144-campaign stage record (one record; Science REVISE resolved together)

- **Task ID / base.** `compute/20261219-76` addendum 8 (tier 2 preparation; no launch, lease,
  campaign, model call or protected read). Fetched `origin/coord/coordinator`
  `7f151d028e585b69e2df25cbe52b0c80ece5196f`; `origin/main`
  `d4f06c705067cbaa4ac9065ef2af6444ad79fc75`; base `origin/coord/compute`
  `fa2e1215f1c1d2f61c9b5b280b1ee4beb7131aba`. Pause/holder checked first: local `PAUSED` absent;
  holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` pane `%40` live; queue RUNNING. **-63 first and
  untouched**; no §4A file/pair/root/service/charge touched; no D.3c GPU work; 0 GPU-h new spend.

## Result (five lines)

- **One corrected `D3C_STAGE_RECORD` republished** under
  `reports/20261219-76-d3c-stage-record/` on `coord/compute` (this commit), resolving Science
  ruling `reports/20261219-sci-packets/D3C_144_STAGE_SCIENCE_RULING.md` (request `db6ce76f…`) items
  1–4 together: scientific terms bound with `file:commit:lines` from cleared R8 @
  `aec206c3a1dc42f8d15e98a2d4ad2f1ff9e1e808` (sha `ab8aa744…`) and the **complete** cleared
  runbook *B D.3c recovery* section @ `d4f06c705` lines 135–159
  (`RUNBOOK_D3C_RECOVERY_EXCERPT_d4f06c705.md`, 3,724 B; exact R8 passages also supplied in
  `R8_CITED_SECTIONS_EXCERPT.md`); unfixed terms listed as **OPEN**, not chosen by Compute.
- **Roster/provenance reconciled:** `roster.json` included, byte-verified sha256
  `a0a1b50a19a662b616aa74863f79dccadb8f462e3000f56d119a2c63b4f67fda` (144 unique ids, 36
  instances, root-major order, 360 audit seeds, 5,760 verify seeds, smoke seeds excluded; 0 values
  changed); prior smoke (13.564692 GPU-h on its separate historical ledger, attempt 8 PASS 8/8,
  attempts 1–7/04/04b preserved) and Linux attempts a/b/c reconciled (a FAILED prep defect; b STOP
  one timestamp false positive, seal `8786548d…`; c PASS terminal 2026-12-19T01:41:42Z, matched
  receipt `180e474c…`, raw 67/68 failures, 67 effective after R1-D3C-M9-RACE-EXCLUSION, 6,599
  passed, old STOP preserved). A5 provenance, campaign-history isolation, audit→search ordering,
  failure preservation and no outcome-dependent selection bound by citations.
- **Admission/bounds completed:** four-arm unit = one task start with all four arms + paired audits
  charged on both cards whenever both held; new D.3c spend 0 GPU-h, outstanding D.3c reservations
  none; central both-held 111.5442 of 128 GPU-h leaves 16.4558 headroom (stress 167.6042 exceeds
  cap); explicit `B=128−S−Q`, admit iff `B≥U+R` updated from elapsed time only, else stop and
  preserve/report gap; ≥60 s release allowance (0.016667 GPU-h TASL-7) in `R`; CPU/memory/retry
  bounds bound, **storage bound and mechanical GPU-hour cutoff enforcement listed OPEN** (current
  cleared driver `e5f6413b9` has no GPU-hour cap field; operational rule is fixed in runbook/R8);
  stop-on-uncertainty and R1-NO-TIMEOUT (timeouts never decide outcomes) cited.
- **Missing bindings added and merge check carried:** `pins.json` (`d3c_stage_pins_v2`) retains
  37/37 candidate pins (independently rehashed by Compute, all match) and adds full deployment
  (proposer model/server/flags/decoding/schema/adapter/watchdog; sidecar manifest/composite/base
  files/code/host config; driver/wrapper/watchdog/heartbeat/runtime), interpreters (driver 3.12.15
  NumPy 2.4.4 LightGBM 4.7.0; torch312 3.12.16/torch 2.6.0+cu124/NumPy 2.5.4; jax312
  3.12.16/JAX 0.4.35/NumPy 2.5.4/XLA false), datasets/node manifests/paths, environments and
  bounds; `budget.json` (`v3`) adds the full admission/cutoff/release/reservation/recovery
  calculation. Codex merge check carried and reproduced by Compute:
  `git merge-tree d4f06c705 + e5f6413b9` = clean tree
  **`1f4593be2d9ae132cbe3fd498727fc7ef3d4b153`**; 37/37 pins agree; roster unchanged; only existing
  blank EOF line `d3c_production.py:5463` flagged, bytes preserved; one transitive import difference
  `r1/c3/d3/snapshots.py` via `r1/c3/d3/adapter.py` recorded.
- **Delivery / next:** report slot reused detached at `fa2e1215f` after
  `tools/worktree_budget.py --check-reuse` passed; pushed without force to
  `HEAD:refs/heads/coord/compute`; zero new worktrees/local branches. **Next:** Coordinator submits
  the corrected packet to Science (open items await Science/Coordinator decisions; storage bound and
  mechanical 128 GPU-h cutoff enforcement must be bound before launch; Coordinator item 4 and
  candidate merge/publication rebinding remain outstanding); TASL-2 still unreachable at 02:00–02:02Z
  (Mac/TASL-7 TCP+SSH timeout), TASL-7 reachable/idle with 297 GiB free; no campaign/lease.

## Evidence and required hashes

Packet hashes (see `packet_hashes.json` / `SHA256SUMS`, 34 entries verified `sha256sum -c` rc=0):
- corrected stage record `reports/20261219-76-d3c-stage-record/D3C_STAGE_RECORD_20261219.md`
  sha256 `3a43ecd64582eb0dd9ca4dc318a2394827c5095d720f0e13771bc9b13d658b0f`
- `pins.json` sha256 `5faf0b74aabaa42c998434e05dd2c39d107377d6658a81b82f7fc111e65a9f9b` (35,506 B)
- `budget.json` sha256 `4068df37e6e6e7b4d532b03e38043dfad8e76486c6a8b732a64ef336f26fadf3`
  (11,059 B)
- `roster.json` sha256 `a0a1b50a19a662b616aa74863f79dccadb8f462e3000f56d119a2c63b4f67fda`
  (51,936 B, unchanged)
- `RUNBOOK_D3C_RECOVERY_EXCERPT_d4f06c705.md` sha256
  `5a36d342da6555a2204fe1be42f07e328c63a37b56b282078c02fafafb13cede`; `R8_CITED_SECTIONS_EXCERPT.md`
  sha256 `26d48ecbdd981ba78cd59f224c3246de67ebcf79d02860692beae7889f21d4ff`;
  `verification.json` sha256 `28faed3ad7a1b4fcfde2ec20ae9668f4f6d950426431f1c5565a163900a61d1f`;
  `SHA256SUMS` sha256 `3b756a9064520aa5e2d553bd4789209e5602cc470772edc7b35dbe695febe5c7`
- independent verification (`verify_packet.py` -> `verification.json`): 144 unique campaign ids,
  root-major order, 36 instances, seed exclusions, 360/5,760 seeds, 37/37 candidate pin hashes,
  merge tree match, roster digest match, all cited line spans valid, source hashes match
  (R8 `ab8aa744…`, runbook `30d85b7a…`, smoke auth `519ff57e…`, PLAN/canon hashes at `d4f06c705`).

## Active jobs / branch / limits

- **`-63` preserved and untouched:** on deepthought2, watcher `pbc-20261218-63c-watch-2` latest
  iteration 57 at `2026-12-19T01:56:01Z`: `complete_attempts=163`, `attempt_dirs=164`,
  `pair_checks_pass=54`, `pair_checks_nonpass=0`, `retried_arms=0`, `stopped_terminals=0`,
  `pair_hours_used=9.636088754865858` of 243.313125, `services_alive=2`, `return_code=null`;
  continuation `pbc-20261218-63c-continuation`, services `pbc-20261218-63c-services`, anchor
  `pbc-a4c-anchor-2` alive; Mac relay `pbc-20261218-63c-relay` pid 77734 latest
  `2026-12-19T02:00:27Z PREPARED campaign=openml_breast_w__s11100055`; no audit, no outcome read.
- **`-75`:** submission right suspended (addendum 15); attempt c `760390.0` is Codex-operated
  (submitted 01:53:31Z, 3,600 s reserved) and **not touched** by Compute; attempts a `760388.0`
  (Held FAIL, ≥524 s) and b `760389.0` (terminal FAIL, 214 s) booked 0.205 GPU-h, 1.795 GPU-h
  remaining; no Compute submission.
- **`-77`:** engineering PASS by Codex (100/100 units, 0.017873252 GPU-h, remaining 2.232126748);
  pilot bounds delivered at `544ac529f`; pilot waits Science ACCEPT + PLAN/local code; no launch.
- **`-76`:** this correction; no GPU work; TASL-2 offline; Linux attempt c PASS; old STOP kept.
- **Tests:** no repository code changed by this paperwork round; no full suite needed; packet
  structural verification above passed. **Review verdict:** not applicable (tier 2 preparation
  record for Science; no code/evidence deliverable); prior Linux c receipt and candidate await
  Coordinator technical acceptance.
- **Slot / branches / inherited name:** slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused detached at `fa2e1215f1c1d2f61c9b5b280b1ee4beb7131aba`; zero new worktrees, zero new local
  branches. Inherited worker-home local name `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing staged/WIP state preserved;
  dependencies: live `-63` and that state). Leave for Coordinator collection after acceptance.
- **Decided alone:** wrote the corrected record as one packet resolving all four Science items
  together; cited cleared records with `file:commit:lines`; listed unfixed terms OPEN rather than
  choosing them; did not change any roster value, pin, STOP, budget cap or old evidence; no
  submission, lease, read or push to main.
