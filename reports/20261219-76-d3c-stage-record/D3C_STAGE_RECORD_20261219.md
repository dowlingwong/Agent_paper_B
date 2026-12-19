# D.3c descriptive T1 pilot · stage record for Science · 19 December 2026

**Task:** `compute/20261219-76` (P0, tier 2 preparation now; campaigns only after Science ACCEPT + PLAN).
Prepared by Compute for the Coordinator to submit to the single Science role under R1-BC-THREE-TIERS.
**This draft grants no launch, lease, read, retry or publication.** No D.3c production campaign,
GPU lease, model call or protected read has started in this allocation.

## 1. Authority and scope

- **Owner authority:** R1-BC-PARALLEL-DEC19 (19 Dec 2026), which supersedes the D.3c deferral and
  waiting for §4A for this line only, and R1-BC-THREE-TIERS (single Science stage decision, one
  result verdict, no duplicate signatures).
- **Cap:** **80 GPU-h across TASL-7 proposer and TASL-2 worker, including all checks and failed
  attempts; at most 144 production campaigns**. One hour on two cards consumes two GPU-h. No
  pooling with §4A, §4F or C; §4A remains untouched and first. Any cap increase is an author
  decision. The old D.3c STOP is preserved as recorded; prior smoke and failed attempts remain
  preserved and separate.
- **Question and design (unchanged from R8):** on the three T1 pilot nodes
  `mlab_cifar10`, `mlgym_fmnist`, `mlgym_breakout_minatar`, compare complete policies
  **A0, A2, A3, A5** on **36 starts** (12 instances per node × four arms = **144 campaigns**),
  **W = 20** worker runs (baseline `counted_in_w`), **80-call** proposer cap, memory `history`,
  **K = 10** paired terminal audits per start, `verify_seed_policy = per_call`, A5 sidecar
  beside the TASL-2 worker under Q6(a), zero foreign processes at admission and campaign end,
  mid-run foreign sighting recorded with `card_to_itself = false` (R1-D3C-FOREIGN-SHARE).
  **Descriptive only**; no confirmatory verdict; no test/evaluation read; validation-only
  search metrics and fresh paired audit seeds. Science owns one stage decision and one result
  verdict on released results. Analysis bytes: `r1/c3/d3c_outcome.py` sha256
  `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca`.
- **Prior versions:** R8 draft (15 Dec 2026) at `origin/writer-20261215-01-r8-production`
  commit `aec206c3a1dc42f8d15e98a2d4ad2f1ff9e1e808`, sha256
  `ab8aa74498b1fb30817dfb0ec776c037ef1d1f9a36cdc3c34b8b8ba8ec97225b`; this stage record
  updates it with the 19 Dec allocation, the Codex timestamp fix candidate, the Linux receipt
  status, the exact roster/pins/budget files, and the cap-vs-projection blocker in §5.

## 2. Exact pins (packet `pins.json` sha256 `96ade109c9cce44ba99b566d165d65436d11b52f1ca2c9479d9c2e14edb18215`)

- Published main at preparation: `710ca9c146d170a8530bb5146d13213ce85ac471` (base; docs/canon
  only for this line). Published baseline `97417f5e7436b289a743199613d123ae86e6408b`, tree
  `e5182c1c807bea0e1b3142599ca591a2cc70c4bd`.
- **Candidate code:** `e5f6413b98ecbc309eee34c4063bc365c4c405a9`, tree
  `a93399096c90f4fe189aa993507c67c70f280f8d` = `a9d93b127f4b3844de34dd7d3290cf9572e5abc8`
  (tree `fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa`, R18) plus the Codex test-only fix
  `r1/tests/test_t1_g5_job.py` (sha256 `bea5edc5b7475bf86e29c33b2512a86fd29bccc380fdd1b5be1a01d116a680ac`).
  Production driver files are byte-identical to R18:
  `r1/c3/d3c_production.py` `323bfd721909799bf07cc0d2d796e0e6359817387697840206f82c7d29ed01c9`,
  `r1/c3/d3c_runner.py` `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d`,
  `r1/c3/d3c_tree.py` `85581ef16391516b03242b7be5960f2b1c93af197b7eecd43cae52e29f62551d`,
  `tools/d3c_production_wrapper.py` `9177031e389538d56baeacee47f760132f8cec37bbe309ce9aa3db6a1a646522`,
  `tools/d3c_proposer_heartbeat.py` `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862`,
  `tools/d3c_proposer_release_watchdog.py` `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05`,
  tests `6c6c2654…` / `8ab70a1d…` / `80ce7de1…`. Full 37-file candidate pin map in `pins.json`;
  all paths exist at the candidate. **The candidate is not yet on `origin/main`**
  (`a9d93b127`/`e5f6413b9` are not ancestors); the Coordinator must publish/merge it and
  rebind the launch commit before any launch.
- **Harness:** `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`, tree
  `932aabe52a243091b8e284d0622c6fb8e632e849`; four harness file pins in `pins.json`.
- **Artifact pins:** A2/A3 constants `6cb2199b…`, arms-frozen `4818c70b…`, A5 deployment
  `8f507a54…` (composite digest `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`),
  smoke spec `7db7efe3…`, seed namespace record `ca8bdb13…`, sigma source `945abc0a…`,
  smoke seal `1cd1566d…`, smoke summary `c792f2d1…`, projection `f5051ff1…`, audit-inclusive
  projection `f13f1dc8…`; all values in `pins.json`.
- **Linux qualification receipt: PASS, terminal 2026-12-19T01:41:42Z, exit 0, DONE.** Job
  `d3c-prod-r18-linux-receipts-20261219c` on TASL-7 CPUs 0–3 (0 GPU-h), launched/operated by
  Codex and monitored/receipt-collected by Compute after the 02:14 release (no repeat
  submission). Base `97417f5e7` tree `e5182c1c…` vs candidate `e5f6413b9` tree `a9339909…`,
  harness `51c4a169…`, interpreter `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3`
  (Python 3.12.15, NumPy 2.4.4, pytest 9.0.3). Base suite: 67 failed, 6,515 passed, 147
  skipped; tip suite: 68 failed raw / 67 effective after the one documented race exclusion, 6,599
  passed, 147 skipped; **zero new failure IDs**,
  missing/none; one documented base/tip fork/exec race excluded (`test_c3_a4_run.py::
  test_proc_reader_reads_live_linux_process`, R1-D3C-M9-RACE-EXCLUSION). Six focused entries
  PASS (2+62+62+62+12+22, 0 skips), roster probe 36 roots/144 campaigns, watchdog probe
  RELEASED in 30.199 s. Receipt `matched-suite.json` sha256
  **`180e474cc919337eb754eb9194c02956f24013742020bb0cc50163bb40b69895`**; run.log sha
  `c91013e6…`; SHA256SUMS sha `150feec7…` (remote `sha256sum -c` 25/25 OK); DONE sha
  `6ea38828…`. Old Linux attempts a/b and the old D.3c STOP are preserved as recorded; this
  receipt resolves the Linux comparison for the candidate, subject to Coordinator technical
  acceptance. Evidence copies of the small receipt files in `evidence/linux-c/`.

## 3. Roster and seed namespaces (file `roster.json` sha256 `a0a1b50a19a662b616aa74863f79dccadb8f462e3000f56d119a2c63b4f67fda`)

- **36 starts / 144 campaigns** in production root-major order: node → instance seed → arm
  (A0, A2, A3, A5). Campaign IDs are exactly `d3c:<arm>:<node>__s<seed>`. Instance blocks:
  `mlab_cifar10` 71001–71012, `mlgym_fmnist` 71013–71024, `mlgym_breakout_minatar`
  71025–71036. Audit seeds `72001 + 10*i + k` (360 seeds, 72001–72360). Reserved verify seeds
  `73001 + 160*i + 2*(j-1) + p` (5,760 seeds, 73001–78760; j=1..80, p=0,1). Engineering smoke
  seeds (79001–79002, verify 79201–79520) are excluded. Exact per-start audit lists,
  verify ranges and all 144 campaign IDs are in `roster.json`; it contains 144 unique campaign
  IDs, 36 roots, and passes the seed-law/roster checks.

## 4. Environment / placement / admission (from sealed preflights; unchanged)

- TASL-7 RTX 4090 proposer (Gemma 4 31B-it GGUF and pinned llama-server; same proposer process
  for every instance, attestation renewal; no audits) and TASL-2 RTX 4090 worker + A5 sidecar
  beside it. Both RTX 4090 hardware class. Keep TASL-2 CPUs 8–11 excluded.
- Worker environments: `torch312` for CIFAR-10/FashionMNIST, `jax312` for Breakout; worker
  reserve **≥ 1,110 MiB** (CIFAR peak 1,110 MiB), headroom 2,048 MiB; A5 needs sidecar reserve
  9,360 MiB → minimum free 12,518 MiB for A5 and 3,158 MiB for non-A5; sidecar measured peak
  9,748 MiB total (402 idle + 9,346 incremental). Zero forecast/training overlap; zero foreign
  processes at admission/campaign end; admission checks fail closed.
- Node manifest-list hashes: CIFAR `1693274e…`, FMNIST `a53c0d8e…`, Breakout `36cd924f…`;
  dataset manifest hashes CIFAR `43fdf860…`, FMNIST `24cb3448…`; none for Breakout (gymnax).
  Full values and preflight records are in `pins.json`/R8 §8.1.
- **TASL-2 host blocker (checked 01:15–01:19Z):** TASL-2 is **unreachable** by SSH from the Mac
  and from TASL-7 (`100.120.160.70:22` timeout; `nc` timeout; Tailscale control shows active
  but no host response). Cannot verify host up, GPU, other users' jobs or disk, and cannot take
  a lease. Clearing condition: host reachable, health/GPU/CPU/disk checked; no lease or launch
  until then. Evidence `evidence/tasl2_availability_20261219.txt`.
- **TASL-7 host state (01:19:58Z):** reachable, RTX 4090 24,564 MiB with 48 MiB used / 24,025
  MiB free, no compute apps at sample; tmux has only Codex-launched CPU receipt job
  `d3c-prod-r18-linux-receipts-20261219c` (CPUs 0–3) for -76; -77 PASS released its GPU 0 and
  CPUs 4–7 (0.0179 GPU-h charged to C allocation). Before any later GPU work read the live
  locks and use disjoint resources.

## 5. Budget against the 80 GPU-h cap (file `budget.json` sha256 `919d86dda04a270ea8fd71eb2195af4141d65fa3552a012a2decc90fe6eb2e3b`)

- **New allocation spent: 0 GPU-h** (Linux attempt c is CPU-only; no GPU work started).
  Historical smoke engineering 13.564692 GPU-h is preserved separately under its own signed
  authorization; if the Coordinator rules it inside the new 80 GPU-h line, only 66.435308
  remains (flagged for ruling).
- **Measured projection (from sealed smoke preflights, unchanged):** search+staging central
  **77.68 GPU-h** (lower one staging 61.89; stress 133.74). Terminal audits add 8.466–16.932
  GPU-h on the worker card alone, or 16.932–33.864 if the TASL-7 proposer is held during serial
  audits. Audit-inclusive central = **86.15–94.61 GPU-h worker-only** and **94.61–111.54
  both-held**; lower = 70.36–78.82 / 78.82–95.75; stress = 142.21–150.67 / 150.67–167.60.
- **Binding resource finding for Science/Coordinator:** **144 campaigns do not fit within the
  new 80 GPU-h cap under the current central projection.** Even the central worker-only-audit
  lower endpoint 86.15 > 80; only the outcome-dependent lower-bound schedule with one staging
  and same-tree audit reuse reaches 70.36–78.82, which cannot be guaranteed and is not a valid
  planning basis. **Smallest corrections for decision before ACCEPT:** (a) approve a reduced
  balanced roster that fits the cap — 8 starts per node = 24 starts = 96 campaigns projects
  ≈74.37 GPU-h central both-held using per-node central rates (CIFAR 1.6579/FMNIST 2.3023/
  Breakout 5.3351 GPU-h per start), or (b) author raises the D.3c cap (resource decision), or
  (c) explicitly approve an 80 GPU-h capped stage that stops with incomplete evidence at the
  cap (not a complete 144-campaign comparison). No sample is silently changed here; the
  requested 144-campaign roster is prepared, and the budget condition is reported unmet.
- **Hard cap rule if launched:** reserve/fit each complete unit and recovery allowance before
  submission; stop admitting work on uncertainty or insufficient balance; preserve incomplete
  units; never select a smaller sample after outcomes; separate ledger per line; no borrowing
  from §4A/§4F/C. The historical 150 GPU-h reporting line is superseded by the 80 GPU-h hard
  allocation for this line.

## 6. Open blockers and required order

1. **Budget/cap conflict (§5)** — needs Coordinator/Science (and author if cap change) decision
   before ACCEPT; concrete resource condition.
2. **TASL-2 unreachable** — needs host recovery and health check before any lease/launch.
3. **Linux receipt: COMPLETE PASS** — `matched-suite.json` sha256 `180e474c…`, zero new
   failure IDs, focused/probes PASS; old STOP preserved; Coordinator technical acceptance
   still required.
4. **Candidate not published on origin/main** — Coordinator merges/publishes `e5f6413b9` (or
   an equivalent reviewed commit) and rebinds the exact launch commit/pins.
5. **After Science ACCEPT + PLAN row and coordinator launch binding:** run the live Gate A
   two-host rehearsal under engineering authority, fresh proposer/watchdog attestations, final
   fixture/identity checks, then execute the approved 144 (or decided reduced) campaigns and
   collect; one result verdict. No launch under this preparation record.

## 7. Files

`D3C_STAGE_RECORD_20261219.md`, `pins.json`, `roster.json`, `budget.json`,
`packet_hashes.json`, and `evidence/` (TASL-2/TASL-7 states; Linux attempt c receipt when
terminal). All hashed in `SHA256SUMS`.
