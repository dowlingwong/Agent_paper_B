# compute/20261219-76 addenda 11–12 revision 5 — Local -79 add. 3 findings 1–2 cleared (tier 2; no launch)

- **Task ID / base.** `compute/20261219-76` addenda 11–12 revision 5 (P2 D.3c preparation, tier 2;
  CPU/code/tests only; no D.3c launch, lease, GPU, campaign, model call or protected read).
  Fetched `origin/coord/coordinator` `8cc6111edbb44c5cc2163f7eed7f70b97c491367` (STATE 06:00),
  `origin/main` `8c6c59df7ed983916496dae59f8211684d9b443f`, `origin/coord/compute`
  `854283ae16ee178f0defffa6a85c3f4a6ddfdf0a`, `origin/coord/local`
  `e8acd97a718f8bfa8baa504cd61f3110f8fc03f2`. **Pause/holder checked first:** local `PAUSED`
  absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the
  same holder; tmux pane `%40` live (`claude`); queue RUNNING. **-63 first and untouched:**
  watcher iteration 76 at `2026-12-19T05:06:19Z`: 213 complete attempts / 214 dirs, 71 pair
  checks pass, 0 nonpass, 0 retried arms, 0 stopped terminals,
  `pair_hours_used=12.807757281131215` of 243.313125, services alive 2, `return_code=null`,
  continuation rc absent; Mac relay `05:05:58Z SHARED_VERIFIED files=95
  list_sha256=52001d21… attempt=1` campaign `openml_breast_w__s11100071`; live sessions
  unchanged. No §4A/§4F/D.3c file, pair, root, service, charge, lease or protected read touched.

## Result (five lines)

- **Blocking finding 1 fixed in `r1/c3/d3c_budget.py`:** `counted_card_seconds` now floors counted
  card-seconds by held-card wall time `cards × max(0, now − started_at)`. Telemetry whose
  cumulative `observed_card_seconds` is below `cards × max(0, telemetry_time − started_at)` is
  flagged `telemetry_undercount` / `telemetry_invalid` / `uncertain`; the watchdog persists a
  STOP and calls the release hook before `U_max`, and `settle()` withholds any scientific
  outcome. Local's two failing reproductions now pass; a new below-deadline undercount test
  also verifies STOP + withheld outcome.
- **Finding 2 fixed in `D3CBudgetGuard`:** `admit()` now calls `DeadmanLeaseRelease.start()` after
  arming, with its clock origin aligned to the caller's `now` domain (optional `clock` /
  `deadman_poll_interval_s` for deterministic checks), and `settle()`/`stop()` stops the poller.
  Local's independent-timer test passes and a new guard test proves the timer is alive after
  admit and releases through primary→fallback at the 5 s detection latency.
- **Code delivered on existing remote branch `compute-20261219-76-d3c-budget` @
  `fb31ff2817234bec94d2e37ed98da278712548fc`** (parent `0c551a7c0` contains Local -79 add. 3 attack
  tests unchanged; pushed without force, advertised SHA verified). Code hashes:
  `r1/c3/d3c_budget.py` `e7430c00d12dc700db5522d80180b8972771384ca5f79c4c412c0471828d0a5d`;
  `r1/tests/test_d3c_revision4.py`
  `75ff69493e27e5276d6421fbf809e9af1b4ab7121a965eb8683849cb5a39e8ec`;
  `r1/tests/test_d3c_revision4_attack.py`
  `17740ce797a3250feca9837fae8507ba6374e6e487fc427dea490469afe3be09`; all other revision-4
  files unchanged.
- **Affected tests:** `AR_HARNESS_ROOT=/Users/wongdowling/Documents/autoresearch_harness
  PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 TMPDIR=<fresh>
  /Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python -B -m unittest -v
  r1.tests.test_d3c_budget r1.tests.test_d3c_audit_isolation
  r1.tests.test_d3c_budget_isolation_attack r1.tests.test_d3c_revision4
  r1.tests.test_d3c_isolation_integration r1.tests.test_d3c_revision4_attack`
  → **50 passed in 0.304 s**; no full suite on this intermediate change (Tier 2; production
  consumers unchanged from revision 4, 62/62 already recorded).
- **Stage packet revision 5 republished under `reports/20261219-76-d3c-stage-record/`** with
  updated `pins.json`, `budget.json`, `storage_projection.json`, `PATH_BINDINGS.json`,
  `verification.json`, `packet_hashes.json`, `SHA256SUMS`, guard/test evidence copies
  (including Local attack test), and top-level extracts; independent `verify_packet.py` →
  `ok: true`, `sha256sum -c SHA256SUMS` 61/61 OK. No D.3c launch, lease, campaign, GPU or read
  occurred; Science ACCEPT + PLAN remain required.

## Revision-5 packet and checks

- **Code branch and merge trees.** `compute-20261219-76-d3c-budget` @
  `fb31ff2817234bec94d2e37ed98da278712548fc`: `origin/main 8c6c59df7 + fb31ff281 =
  1dc017f49c20d754688ecb4bf6edd68379efd07c`; `d4f06c705 + fb31ff281 =
  5f35745ed3293a29c3d1c828f9d3f5d2425bf02d`; `origin/main d0316a5dd + fb31ff281 =
  10bfc535c76b2402738fe65436bcd44610f507cd`. Candidate pins remain 37/37 verified;
  `revision5_code_files_sha256` has 11/11 matches; modified candidate files unchanged from
  revision 4.
- **Packet hashes.** `D3C_STAGE_RECORD_20261219.md`
  `b5e0feae772ac1263d6803b4ace0aaf0fadec1ed104f1b70e3b767efd5ecaa86`; `pins.json`
  `9dbfe053d22689f4568901fb1921a9ef1e073e01f0075730d20ddb534081e82a`; `budget.json`
  `27a1244d725930b7044af4e5f39a8bf8211ea3c77e9cb561021103aeb2376820`; `verification.json`
  `9900fcd2702886299e1ece58ef58d5112b511c814359faca528d66809730413a`; `packet_hashes.json`
  `4a9af451ad99dc2e0ce53d94afc4217eb76bae3d97b1f4252a3855df9ed58c21`; `SHA256SUMS`
  `c5bb76557777e98f62e421a86a1e02c192c1b49d5a02dbe6077a1aafac01574b`; evidence `INDEX.json`
  `f70a437265e15a2bc08598b62547c2f13f836761375935529614192f9b9d7424`; `test_output.txt`
  `e98a51260e74a7bcf07e7299b63e492780123abb62b2689d01ab2e4a3e8f6b9c`.
- **Cleared extracts (≤ 40 KB each):** `reports/20261219-76-d3c-pins-extract.json`
  `54f264cf2cf29cc2bd99ed4e2320d069845be4d00b48f137622f8b85cbbb5b9a` (20,354 B);
  `20261219-76-d3c-deployment-index.json` `ec340e13…`; `20261219-76-d3c-deployment-pins.json`
  `8f507a54…`; `20261219-76-d3c-path-bindings.json`
  `9ffb67cfe8283d8bdf18ff295316b9f108bded34e8899903f052235afc4ba201`. Packet byte-match
  verified; `PATH_BINDINGS.json` task label moved to revision 5.
- **Review verdict:** Local -79 addendum 3 (`0fafe1800`) returned NOT ACCEPT on revision 4 with
  findings 1–2; both are fixed here and Local recheck is next. No blocking finding remains in
  Compute's revision-5 code; Local -79 addendum 1 prior recheck `ACCEPT WITH MINORS` remains
  recorded. No STOP created.

## Changed inputs / decisions

- **Changed inputs during the round:** Local -79 addendum 3 report arrived at 06:01 CET
  (`0fafe1800`, findings 1–2 above); Local -78 addendum 10 arrived at 06:03 CET
  (`e8acd97a7`, review of Compute -77 verifier/wrapper `84054a395`: **ACCEPT WITH MINORS**, no
  blocking finding; three non-blocking hardening minors, no Compute action required now).
  `-74` addendum 4 matched full suite was still running on Local. Coordinator STATE unchanged at
  `8cc6111ed` (06:00).
- **Decided alone:** treated fresh/stale telemetry below the held-card wall floor as untrusted
  undercount with held-wall-time floor and no scientific outcome; auto-started the independent
  dead-man poller inside `admit()` with caller-`now` clock alignment; republished packet
  revision 5 without changing any Science term, pin, budget, storage or isolation binding.
- **No new authority:** no D.3c launch/lease/GPU/campaign/read; -63 untouched; -75 engineering
  remainder 1.16 GPU-h unspent; all STOPs/pins/attempts/limits preserved.

## Delivery, slots, jobs and next

- **Report slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  reused after `tools/worktree_budget.py --check-reuse` passed (rc 0), clean/detached; this
  report and packet are pushed from its detached HEAD to `HEAD:refs/heads/coord/compute`
  without force (advertised SHA verified). **Zero new worktrees and zero local branches
  created;** worktrees **321/32** (full, inherited excess), local branches **24/20**
  (over-limit inherited); no prune/delete/detach of another worker. Inherited worker-home local
  name `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged
  (pre-existing staged/WIP preserved; remaining dependencies: live `-63` and that state;
  Coordinator collection after acceptance).
- **Job IDs:** no new scheduler/tmux submission or attempt; HTCondor `condor_q` for `dwong` had
  no jobs at check; `-76` GPU work remains 0 new GPU-h; r4 job `760398.0` terminal; `-63`
  continuation/watcher/relay IDs untouched and running as recorded in the handoff.
- **Next:** Local -79 brief recheck of revision 5 (findings 1–2) → Coordinator resubmits the
  revision-5 stage record to the single Science agent; `-75` stage record waits Local -74
  addendum 4 final code binding; `-77` verifier/wrapper accepted with minors, waits Science
  ACCEPT + PLAN and launch binding before any 64-root pilot; `-68` parked; `-63` continues
  first.
