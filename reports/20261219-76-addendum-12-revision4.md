# compute/20261219-76 addenda 11–12 — D.3c revision 4 resolves together Science r3 REVISE and the ≤2 s skew minor; consumer isolation integrated; 43/43 + 94 passed; no launch

- **Task ID / base.** `compute/20261219-76` addenda 11–12 (P2 preparation/tier 2; CPU/paperwork only,
  no D.3c launch, lease, GPU, campaign, model call or protected read). Fetched
  `origin/coord/coordinator` `562c4399109ab129970cfada0bc740951b1a2658` (addenda 11–12; Science
  r3 ruling `reports/20261219-sci-packets/D3C_144_STAGE_R3_SCIENCE_RULING.md`, request digest
  `eaadc5e2df45cbb9f9cea8abd4b4b159a3cf94c1f190b88ad352cfbb75b1f741`),
  `origin/main` `d0316a5dd1cbead975cd552d2329b797bb1bf91a`, `origin/coord/compute`
  `df592addcdd38d0b0840aa3e0dd97f81b5cc69a2`. **Pause/holder checked first:** local `PAUSED`
  absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the
  same holder; tmux pane `%40` live (`claude`); queue RUNNING. **-63 first and untouched:**
  watcher iteration 73 at `2026-12-19T04:36:16Z`: 205 complete attempts/206 dirs, 68 pair checks
  pass, 0 nonpass, 0 retried, 0 stopped, `pair_hours_used=12.306882528662682` of 243.313125,
  services alive 2, `return_code=null`, continuation rc absent; Mac relay `04:31:38Z
  SHARED_VERIFIED files=92 attempt=1` campaign `openml_breast_w__s11100068`. No §4A/§4F/D.3c
  file, pair, root, service, charge, lease or protected read touched.

## Result (five lines)

- **Code delivered** on branch `compute-20261219-76-d3c-budget` @
  **`85169a97a9852e04d2aa664090a1f9b15553cd92`** (merges production candidate `e5f6413b9` over
  revision-3 guard `c13afdfe0`; pushed without force).
- **Addendum 11:** `FUTURE_SKEW_TOLERANCE_S = 2.0` in `r1/c3/d3c_budget.py`; ≤2 s future skew
  clamps to `now` without STOP, beyond 2 s / negative / non-finite STOPs; two new tests (1.5 ms and
  1.9 s no STOP; 2.1 s STOP); core affected tests **32/32 pass** (30 previous incl. unchanged Local
  attack file + 2 skew tests).
- **Science r3 item 1:** `U_max = 4.655672583333333 GPU-h` explicitly bound as per-unit enforced
  interruption limit (`UNIT_DEADLINE_CARD_SECONDS = 16760.4213`) with task feasibility table
  (CIFAR 2.291506, FMNIST 2.652339, Breakout 4.351506 central unit; stress upper bound = `U_max`
  for every task); independent `DeadmanLeaseRelease` for both hosts (5 s detection + 55 s release
  after detection inside 60 s per-host; worst-case extra card-seconds 120 = H = 0.0333333 GPU-h);
  uncapped actual consumption kept in the cost ledger beside clamped charge.
- **Science r3 items 2–3:** cleared extracts top-level under `reports/` (≤40 KB each); isolation
  key `[admission_unit_id, campaign_id, attempt_id]`; `AuditIsolationGuard` integrated in the
  actual **search** (`d3c_production.py:3846-3847`, `:5067-5068`), **cache** (`d3c_audit.py:115-116`,
  `:170`, `:259-264`; `d3c_production.py:4135-4136`) and **history** (`d3c_control.py:90,93,99`)
  consumers with one integration test per consumer; storage projection v2 includes retained partial
  audits (150 MiB/campaign; 21.09375 GiB total; 47.1875 GiB per host) and `D3CStorageGuard`
  pre-attempt check (free ≥ retained + 50 MiB attempt worst-case + 5 GiB margin, recorded).
- **Tests/evidence:** 43/43 core+revision4+integration tests pass; `test_d3c_production.py` 62/62
  pass; audit/per-call 12 passed 1 skipped; runner 20 passed. Packet revision 4 verified
  (`verify_packet.py` ok true; `sha256sum -c SHA256SUMS` rc 0). No launch authority created.

## Code changes at `85169a97a` (branch merged with candidate `e5f6413b9`)

| File | SHA-256 | Change |
|---|---|---|
| `r1/c3/d3c_budget.py` | `7e6d3b8a964b91502ae27b22d3863d7c9e05a58d5b525fc1343a44aba8f22a` | skew tolerance 2.0 s; per-unit limit/task table; `DeadmanLeaseRelease`; uncapped actual ledger; `D3CStorageGuard` |
| `r1/c3/d3c_audit_isolation.py` | `0df87f3edd2705f1b7ff6fec8dc7d31748e6709ea670f062cffa9f033a725336` | admission_unit/campaign/attempt key, history/reuse binding, live-ledger `final_outcome` allowed at top level |
| `r1/c3/d3c_production.py` | `14951193872b03f6f972e16ff2facae16d547327956283b731b519ec4ccc5474` | guard factory/consumer checks for search and audit consumers |
| `r1/c3/d3c_control.py` | `045e8e6efd5affff693cbaef45d0f970b75b036c79a76d5080d86c5d4465dcb7` | history consumer guard in `_prefix` |
| `r1/c3/d3c_audit.py` | `d12ce2afa7e12d885f48e7a6fc308a60a58edef7ffc461b49c752801dc12ff54` | cache/audit consumer guard checks |
| `r1/tests/test_d3c_budget.py` | `7e3f5e141aa4e0cfd9ba22069b0a5c9618cb2603d7139a3b9321e272406b9efb` | two skew tests (32 core) |
| `r1/tests/test_d3c_revision4.py` | `fe6ab8737860f6c8073f7c35774334370c3b1448b6f201bf6f11ebc8eeef8a13` | limit/task/deadman/ledger/storage tests |
| `r1/tests/test_d3c_isolation_integration.py` | `af7288af97a4319682fbb7dc6067efe2ea9be2d4c4888a07f64da5cc0e4ef809` | one integration test per search/cache/history consumer |
| `r1/tests/test_d3c_audit_isolation.py` | `25db241b700c364862d8d57478c5cd0624cf7014488561e0dd4df11e2a3f57cc` | unchanged |
| `r1/tests/test_d3c_budget_isolation_attack.py` | `e443fc5dfc4dfe35094454b3d28ccacb7d82cf0dd324c59ab84ac0142cd8fadf` | Local -79 attack file unchanged |

Integration consumer citations are recorded in `PATH_BINDINGS.json` and stage record §10.2. The
production candidate `e5f6413b9` pins remain 37/37 verified; the three modified candidate files
(`d3c_production.py`, `d3c_control.py`, `d3c_audit.py`) are pinned at `85169a97a` in
`revision4_modified_candidate_files_sha256`/`revision4_code_files_sha256`. Clean merge trees:
`d4f06c705 + e5f6413b9 = 1f4593be…` (unchanged); `origin/main d0316a5dd + 85169a97a =
1983037ce86645e14d04efe3c947e0bd81267cef`; `d4f06c705 + 85169a97a =
4abc2343923c978e559a398734221b6bba31f881`. Coordinator must merge/publish the revision-4 branch
with the candidate and rebind the exact launch commit/pins before any launch.

## Revision 4 packet and cleared extracts (all under `reports/`)

Packet `reports/20261219-76-d3c-stage-record/`:
- `D3C_STAGE_RECORD_20261219.md` sha256
  `3b6ba3ca9fd32ee2651c307a55c3149c757d6b635d56e99fc031cc3dcc7ecb11`
- `pins.json` `96825c288eed7d969061d036e415866e5bf115635069e10467c595ddaf958b22`
- `budget.json` `cdc0e61f35bbcf87b009045ec882d76e03e1bac89413b6391a7a47b25eeae56e`
- `storage_projection.json` `31e773c4…`; `PATH_BINDINGS.json` `1d3119e9…`
- `verification.json` `eb407aa6…` (`ok: true`, candidate 37/37, revision4 code 10/10, merge trees
  true, extracts ≤40 KiB true); `packet_hashes.json` `955b2403…`; `SHA256SUMS`
  `5fb12f85…` (60 entries verify rc 0).
- `evidence/d3c_budget_isolation/` (11 entries incl. guard/consumer/test copies, `INDEX.json`
  `45a79608…`, `test_output.txt` `e66b555f…`).
- Top-level cleared extracts under `reports/` (each ≤40 KB, byte-match packet copies):
  `20261219-76-d3c-pins-extract.json` (16,983 B, `2520dcbf…`),
  `20261219-76-d3c-deployment-index.json` (3,637 B, `ec340e13…`),
  `20261219-76-d3c-deployment-pins.json` (2,888 B, `8f507a54…`),
  `20261219-76-d3c-path-bindings.json` (4,346 B, `1d3119e9…`).

## Decided alone / next

- **Decided alone:** chose the small bounded skew tolerance and implemented/collected all
  revision-4 code, tests, packet updates and extracts; recorded no launch/lease/read. No D.3c
  GPU or TASL work authorised or performed.
- **Next:** Local `local/20261219-79` addendum 3 checks revision 4 next (consumer integration,
  isolation, budget/deadman/storage, skew tolerance); Coordinator resubmits revision 4 to Science;
  no launch until ACCEPT + PLAN + TASL-2 healthy + reviewed launch binding/wrapper hash + full
  launch/technical checks. `-75` r4 PASS `760398.0` is separately reported (`df592addc`);
  `-77` waits on Local -78/Science ACCEPT/PLAN; `-68` parked; `-63` continues first (latest above).
- **Slot / branches / inherited name.** Code commit `85169a97a` pushed on existing remote branch
  `compute-20261219-76-d3c-budget`; packet/report commit on `coord/compute` from report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  (clean/detached after `worktree_budget.py --check-reuse`); zero new worktrees and zero local
  branches created. Inherited worker-home local name `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing staged/WIP preserved;
  dependencies: live `-63` and that state; Coordinator collection after acceptance). New remote
  task branch names: none beyond the existing `compute-20261219-76-d3c-budget`.
