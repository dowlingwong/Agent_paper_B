# compute/20261219-75 addendum 26 — §4F stage record revision 2: corrected guard digest, consumer isolation, enforced limits, worst-case bound and TOpAS release measurement

- **Task ID / base.** `compute/20261219-75` addendum 26 (P0 §4F preparation, tier 2 CPU only; no
  lease, campaign, model call, GPU, protected read or formal launch). Card on fetched
  `origin/coord/coordinator` `bdc646d309f3b81e84818d7a988ea40829ea5037` (addendum 26; Science
  ruling `reports/20261219-sci-packets/B4F_STAGE_SCIENCE_RULING.md` sha256 `ec7ed85a…`;
  Coordinator note revision 1 sha256 `edd0274e…`); `origin/main`
  `a4c3262c6bf3ba7b16a1f53f3361b40d58547d8a`; base `origin/coord/compute`
  `a24f031cd3f5ad374da126def02bbaf1cd419756`. **Pause/holder checked first:** local `PAUSED`
  absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the
  same holder; tmux pane `%40` live; queue RUNNING. **-63 first and untouched:** watcher line
  `2026-12-19T06:16:27Z` iteration 83: `complete_attempts=232`, `attempt_dirs=233`,
  `pair_checks_pass=77`, `pair_checks_nonpass=0`, `retried_arms=0`, `stopped_terminals=0`,
  `pair_hours_used=13.976586500803629` of `243.313125`,
  `last_verified_campaign=openml_breast_w__s11100077`, `services_alive=2`, `return_code=null`;
  Mac relay `06:23:55Z SHARED_VERIFIED files=102 list_sha256=06685b92… attempt=1`
  (campaign s11100078); live sessions unchanged. No §4A/§4F/D.3c file, pair, root, service,
  charge, lease or protected read touched.

## Result (five lines)

- **Launch binding branch updated (fast-forward, no force):**
  `compute-20261219-75-b4f-launch-binding` `04414f9f0` → **`ce20f5a167abf1800d1be3ddd37a221dd77c6414`**
  (parent `04414f9f0`; advertised SHA verified). New/changed files (sha256):
  `r1/c3/b4f_consumers.py` `e05f6553a6527d46b58df0e0dfc4cbfb85f4ec39c85bd7ce2d62e310c6768a29`;
  `r1/c3/d3c_audit_isolation.py` `0df87f3edd2705f1b7ff6fec8dc7d31748e6709ea670f062cffa9f033a725336`
  (exact canonical guard); `r1/c3/b4f_guards.py`
  `3a609b24b9387e79091628865152835127aaaa6036f112d27aa022d7f90e5096`;
  `r1/c3/b4f_runner.py` `59c27f394712095e2ceec764718dc8c80594c13dc1a329dd75f731d11ad48dc7`;
  `tools/b4f_job_wrapper.py` `9343ad3d73b300925539c24f0d0f8bdd546a89972b6072a9dda41bb5f5b47361`;
  `tools/b4f_submit_deadman.py` `1e5b923f…` unchanged;
  `r1/tests/test_b4f_launch_binding.py` `bf6ca2bc87153ca5e74e5619168f489948f91ebf8c5c49b0c2b18b7d0317d376`.
  **Affected tests: 14 passed in 0.20 s** (CPU-only, Python 3.12.8, pytest 9.2.0; log sha256
  `25009ec4ec18d70688153a6519381e855a0b1137e7f79d0bd0ce67b40bb90615`).
- **Stage packet republished as revision 2** in `reports/20261219-4f-stage-record/`:
  `B4F_STAGE_RECORD_20261219.md` `362954ee304b9fbe9cb3e7339fae1745219175f7c6caac0779d3b2e359dcf7c3`;
  `pins.json` `beab85c0349efefcd860e5b6aa37f5d085a1d1a6375d6e3e7f844bdaeb915233`;
  `budget.json` `00c19efb78b267650517ac4d40c920a226290092f930851e6e3d070212e4149c`;
  `storage_projection.json` `0a4e929d2bd49a55b1e3d382b1b4649db5cb58867e55f0a3dfdf31d84a044687`;
  `execution_plan.json` `7eb74365607076621406add7bcf699ae8762c1de02eb564290958f5b3596a11b`;
  `PATH_BINDINGS.json` and top-level `20261219-4f-path-bindings.json` both
  `a282bd07221453389e893a9f923c3482f7a914958a5bcaa6bc3c7c8f84ac577d`;
  `reports/20261219-4f-pins-extract.json` `447cc208b700f612cf2a6c461dfe5ebbc18458189d06ad8559f49e8951daa788`
  (17,256 B ≤ 40 KB); `verify_packet.py` `b138d4bb0edb6127bd8d739b9436140a8ae817755ef957fb1b1f236329f4fd6d`;
  `verification.json` `d9e2c079f7000e2c65170bd7346312bfbb5bf6abc0bee95b999f4593296c1f92`;
  `packet_hashes.json` `1e71361174ccc681491df2cc3724ffa6bacdd33d63442a266b34fea181dc2b45`;
  `SHA256SUMS` `acce83fd88fd79734ef193cd236898d46ffef8312e471717c4d62244c6b316da`.
  **`verify_packet.py` → `ok:true`, 112/112 checks; `shasum -a 256 -c SHA256SUMS` → 14/14 OK.**
- **Science items resolved.** Item 1: original 62-hex guard value preserved with a note and
  corrected to 64-hex rev-4 hash `7e6d3b8a964b91502ae27b22dcc3863d7c9e05a58d5b525fc1343a44aba8f22a`
  (+ rev-5 provenance `e7430c00…`), exact runner/guard/consumer/wrapper/data/refit/job bindings
  in `pins.json` `code_binding`. Item 3: arm outputs, caches, history/ledger, audits and refits
  isolated at actual consumers through `r1/c3/b4f_consumers.py` using canonical
  `AuditIsolationGuard`/`PathPolicy` key `[admission_unit_id, campaign_id, attempt_id]`; file:line
  citations in `PATH_BINDINGS.json` and §5; four integration receipts
  (`test_consumer_{search,cache,history,audit_refit_and_baseline}_isolation_receipt`) refuse
  foreign/prior/sealed inputs; shared baseline fits enter only through separate start/attempt
  identity at the scoring join (`b4f_consumers.py:29/:175`; Local -74 add. 5 binds the schema).
  Item 5: worst-case per-start bound **0.5701033200 GPU-h** (364 starts **207.5176085 GPU-h <
  260**) from enforced caps 80 manager calls / 20 runs / 80 forecasts per campaign and worst
  measured r4 per-call/staging/startup times; `B4FRefitGuard` enforces 2 GPU-h/one attempt each
  K/P; `B4FAuditGuard` enforces 48 CPU-h, 50 fits/start, 18,200 total, 9.213626 s/fit,
  single-use units and 0.255934 CPU-h admission reserve (tests PASS); uncapped actual
  accounting across outstanding reservations kept; evidence preservation `ON_EXIT_OR_EVICT` +
  single fresh output dir; storage checks bind actual retained outputs and their copy volume.
  Coordinator items 4/6: checkpoint = four search campaigns of order 0 with no audit fit;
  per-start seal → hash publication → single-use audit order; permitted reads during run;
  recovery only zero-exposure admission failure (≤1/start, fresh dir, charged, no recovery
  after exposure); audit retry single allowance; refits never recovered; journal reconciliation
  against HTCondor history before each admission.
- **TOpAS release latency measured (one trivial CPU-only job, no GPU).** Job **760399.0**, key
  `pbc-20261219-75-cpu-release-lat` (intent and submitted recorded in `round.json`), host
  `c03-001-110.gridka.de`, slot `slot1_15@c03-001-110.gridka.de`, 1 CPU / 0 GPUs, no GPU
  requested; `condor_rm` at `06:23:02Z` → job aborted via `condor_rm`, removed from queue and
  partitionable slot restored **Unclaimed Idle, 13 CPUs / 0 GPUs**: **`condor_rm`-to-free
  0.8037529 s**, within H = 5 s detection + 55 s release = 60 s; history `RemoteWallClockTime
  1.0 s`, no GPU charge/cap use. Evidence copied to
  `reports/20261219-75-addendum-26-revision2/evidence/` (`cpu-release-measure.json`
  `264c5fc0…`, `job.760399.0.log` `33e12328…`, `job.jdl` `2a3a086f…`, `condor_history.txt`
  `749b76c3…`); HTCondor queue for `dwong` empty after; remote work dir
  `/tmp/pbc-75-cpu-release-lat` preserved on deepthought. No STOP.

## Changed inputs, decisions, delivery and next

- **Changed inputs:** card `-75` add. 26 and `-76` add. 13 at `bdc646d30`; Science §4F stage
  ruling; Coordinator note revision 1. No new Compute card beyond addendum 26.
- **Decided alone:** implemented §4F consumer boundary in `b4f_consumers.py` and vendored the
  canonical `d3c_audit_isolation.py` at its exact stage-record digest; enforced the 80/20/80
  campaign caps and refit/audit caps in guards; measured `condor_rm`-to-free on an idle TOpAS
  CPU slot `c03-001-110.gridka.de` after the previously stated `c03-001-175` had no free CPU;
  preserved the original 62-hex digest with the corrected 64-hex value; recorded baseline
  identity as the separate start/attempt schema hook pending Local -74 add. 5. No launch,
  lease, GPU or protected read; all STOPs, pins, attempts and limits preserved.
- **Review verdict:** none requested here; Local -74 addendum 5 reviews launch binding
  `ce20f5a16` and baseline identity next; Coordinator submits revision 2 to Science; no launch
  authority.
- **Delivery / slots:** report and packet pushed from detached HEAD of reused slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  (`--check-reuse` passed; switched from code commit `ce20f5a16` back to fetched
  `origin/coord/compute` tip `a24f031cd`) to `HEAD:refs/heads/coord/compute` without force;
  advertised SHA verified. **Zero new worktrees and zero local branches created;** worktrees
  **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited); no
  prune/delete/detach of another worker. Inherited worker-home local name
  `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged
  (pre-existing staged/WIP preserved; remaining dependency live `-63` and that state;
  Coordinator collection after acceptance). Remote task branch
  `compute-20261219-75-b4f-launch-binding` @ `ce20f5a16` remains for Local/Coordinator review.
  **Job IDs:** `760399.0` (terminal, aborted `condor_rm`, evidence preserved); no other remote
  submission; `-63` existing sessions/IDs unchanged and running; HTCondor queue empty.
- **Next:** `-76` addendum 13 (D.3c revision 6, P2; after `-75` add. 26) is next; `-77` waits
  Local `-78` add. 11 matched suite and Science ACCEPT + PLAN; `-69` add. 7 delivered; `-68`
  parked; `-63` continues first. `-75` §4F Science ACCEPT + PLAN and Local review of
  `ce20f5a16` remain before any §4F launch.
- **Artifacts:** `reports/20261219-75-addendum-26-revision2/` has `verification-run.json`
  `53fdf294…`, `sha256sums-check.txt` `538ad37d…`, `packet-hashes.txt` `d1fe7fa0…`,
  `affected-tests.log` `25009ec4…` and the four evidence files above.
