# §4F effective stage manifest at `2abadb886` — Packet 1 (compute/20261219-75 addendum 42, tier 2)

**Task / base.** `compute/20261219-75` addendum 42, Packet 1 (tier 2 CPU-only; **no GPU, launch, lease, host write, model call, data read, protected read, retry, release or publication**). Base: `origin/coord/coordinator` `b2005dc4a94b27e802da29ed238a0799f897ab53`, `origin/coord/compute` `61410c37687aa4974fe5213361ba53fc4df05d35`, `origin/main` `4dbd604e88009f52ab5ba21ea82e0f5c6645f0a2`, `origin/coord/local` `52d0d95e737dfa0b649de608efab76ff01f22a16`. Pause/holder checked first: PAUSED absent; ENABLED and fetched COORDINATOR both `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING. All pins, STOPs, attempts, limits and remote jobs preserved.

## 1 · Effective binding and supersessions

- **Active launch binding:** `compute-20261219-75-b4f-launch-binding` @ **`2abadb8861471cbfa393018556561766e9e32e6c`** (branch base `a4c3262c6bf3ba7b16a1f53f3361b40d58547d8a`; Local code base `2e8b31cd5a1c034c1c50e07ec530dd1d59a3e670`, Local contract commit `3083cd6b96f2ee7c235a5989217c4d574f668a42`).
- **Accepted base and stage inputs:** accepted base = `d008d6b11eab155afb892293655519734c19b988`; stage inputs = `reports/20261219-74-addendum-5-baseline-contracts/stage-inputs.json` sha256 **`5e424532547c7c5cb1cec71af26bfbe651ec17c3c714d55f0251facdcf1c661d`** at commit `c10519a120d20b419c4a42f88cc40f49e8aba28a` (supersedes historical `0fe88fda…`).
- **Supersessions.** Revisions before `2abadb886` are superseded: accepted base `d008d6b11`, revision-4a `6151221de387b47ef4a20f5dcc3059d651757bda`, revision-5 `ae0e559aeecdfe9bfc5b62a8ffc037042ede7c48`, revision-6 `2e2e192594552940fe8c163a8c39ad9066d5da04`, revisions 7/7a/8/8a/8b/8c; the full 21-commit chain and each subject are in the companion JSON `supersession_chain` entries. The active branch is the 21st commit; every earlier stage-record revision remains retained unchanged.
- **Code files at `2abadb886` (sha256):**
  - `r1/c3/b4f_executor.py` `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`
  - `r1/c3/b4f_runner.py` `b5cbe9aecbc167e7bb64c0164a62cc2420b41e3c4f9ddda87aac93badeded5cc`
  - `r1/c3/b4f_guards.py` `51a31979d1a515ba42c634b0fda419dd6d12071d04ecd427cdccfb57dc77c263`
  - `r1/c3/b4f_contracts.py` `e9f81704cde98237eeb2828140a8a2fb7e4d9fcb2622f66a68a63ecdec241db5`
  - `r1/c3/b4f_consumers.py` `390d557492a93483f94e3e6b3549d2dffacfd70ad04d75896f2e005462ccdbe8`
  - `r1/c3/b4f_analysis.py` `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`
  - `r1/c3/b4f_pins.py` `c4be83785f0a434975067eec3152e0c576b2aecfbcf3e15e58a3e9784b39eaf5`
  - `r1/c3/b4f_roster.py` `f7e46017f8d90aa0e1f50af4254962813a38e8e72ad39a98979760d5db0d743c`
  - canonical `r1/c3/bc_lease_guard.py` `a1a95e24690412a807a06d33f98cefe270bfcc8e349f9a4641b176da9ac51b40`, `r1/c3/d3c_audit_isolation.py` `f7468b4fc8286d123dc3dad75c42be1fc470c82dba244673339fb9e816f50a5d`
  - `r1/c3/a4_campaign_runner.py` `df455b9937de35a901ab692b54e829a566d70971842c1328931495fcd1ae3ab2`, `tools/b4f_job_wrapper.py` `d0ae4a470d1840f3d2a5fcb5037f0728c0d526c197a240e671480c782a4f7491`, `tools/b4f_submit_deadman.py` `944ba5151ebb4ca07a89d232eaf63328be96d1a97d4f2921ab7af50c9d31e419`
  - tests: `test_b4f.py` `b1e59623c6b3b22c9cac48660d959ae8b9362f972670c8f1563568e3f76a3b46`, `test_b4f_contracts.py` `9ff84842f9dd5ad9f78896166015e2059f9b37a1382f3c73be049cc5a1622f58`, `test_b4f_executor.py` `1f52159719c71f599fc4aea87ff31eed16a190393d30da2779d3d48c70156ba7`, `test_b4f_launch_binding.py` `55c2562aff80a3be7370f2eb830e3ae114fa33532a9b58c1396450912e66ba1e`, `test_b4f_launch_binding_attack.py` `78f8717ed914b380d940deca56972d1aa387eb9f8833bbbc1754d73f947b55da`, `test_b4f_launch_binding_joint_attack.py` `6d970bc3f8dd9f21dc5579ae9513ecfb45c6e496e91def6f82fd028a6418416d`, `test_bc_lease_guard.py` `2cc617ac57069a085f2503d9c90c3bb8c98e3ec6724535ad4193599157bca1f7`
- **Pinned harness:** `9bb416805175149eb87b71f28d77530572aa4bce`, `src/autoresearch/control_plane/campaign.py` sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc` (2,529 lines).

## 2 · Remaining allowances — one effective file, withdrawn digests resolved

- **Effective file:** `reports/20261219-4f-remaining-allowances.json` sha256 **`cd9c5f7e5a458eb7a560e7d84e8a04c90b470c01f21b7eb4edf0aed9641977c4`**.
- **Withdrawn:** `2c3cfd7d0fe0959ed413b73e95bfcf771080b79620a02986b2713e8ddab77a7f` (revision-4 file, ledger_source revision 4) and `4d0cfe59ec034fc5b6c70c3fd47a151f5e6da6759c925ed7dd183f7a64898e97` (revision-4a regenerated file, ledger_source revision 4a). Both were superseded by the single regenerated file from the reconciled ledger; every reference uses `cd9c5f7e…` only.
- **Rows (S=0, Q=0, 0 attempt directories):** search 1,456 campaigns / 260 GPU-h; starts 364; per campaign 20 runs / 80 manager calls / 80 forecasts; refits K,P one attempt each / 2.0 GPU-h; audits 50 fits/start / 18,200 fits / 48 CPU-h with 1 audit admission retry unused; engineering 2.0 GPU-h, 0.84 spent, 1.16 remaining, closed for the stage; recovery R=1.0 GPU-h, H=0.0166667, max one recovery per start.

## 3 · Effective data, roster, refit, job, environment, analysis and prediction hashes

| Area | Effective binding / hash |
|---|---|
| Data | stage inputs `5e424532547c7c5cb1cec71af26bfbe651ec17c3c714d55f0251facdcf1c661d`; contracts `policy_routing_sha256` `ba1a9cf2657de5a8794b5cd7c5b4d8002016e8af2adb242eb6e45864c19dee33`, `proposer_settings_sha256` `ad175394ce654d11f899a002575becf968647e4476ebc6f692a407c6d53e9d2e`, `exposure_source_manifest_sha256` `48080cdd21f75c98393ed5a074c30e496e79e2ff0c6513dac5fa1cbb205e11af`, `registry_inventory_sha256` `930c4164699c6b705ad900f810e65fc54543b2ad86afcc7f7b0eaf0d1a414a1b`, `x_information_restrictions_sha256` `2f7cd2647f68a0bed1abb5544b9a6f0260048e8c91dd49d2645e68d26a8f6fe7`; cleared roots launch-bound; no data read |
| Roster | file `reports/20261219-4f-stage-record/roster.json` sha256 `2ab820d9bbd846a47535c7bdec3bab3d7804b4cee3056cde211023140209b2d6`; canonical roster sha256 `d42d8af1891b8557dfaea86f18699563924c446c20738d59152839f3e883029c`; 87,741 B; N=364 (52/task), 1,456 campaigns, 18,200 audit fits; blocks 11,300,001–11,300,364 / 11,400,001–11,403,640; collision scan 110 registries + 4 §4A blocks PASS, 0 collisions |
| Refit | locked K: Kev-Decision lr 1e-4, one-step utility at price 0.1; locked P: Kev-Pred lr 3e-5, mean RPS; source-only L1 development folds; 2.0 GPU-h, one attempt each, no recovery; actual contracts `e55e31b6…` / `e5b8a5eb…`; deployed weight pins are a launch-time condition |
| Job | `execution_plan.json` `e135ebef3e02e88116f431116c77c118e189935e0f8ca322c9b224b436747b7d`; `budget.json` `f8cec7de314c03e0be2d76a4f6b7b056d8c2b8a54c4c5014860eef8fef156170`; `PATH_BINDINGS.json` `6082a28bbc87c3586e7c152222703a57be2bc92eb54ed5afda8b611f20b22fec`; `storage_projection.json` `9b1be9af6e478753e483a4dc41174ec88dd4e60bb3effc835e38be01b4870d26`; job pins extract `1ef5dc625d90273a5deba223d41f86fdf8a2db6c6663c668b55cd79bf93013c7`; current limit 3,599 s hold / 3,660 s charge; max_retries 0; one recovery only for zero-exposure admission failure |
| Environment | qualified `b4f-a100-c03-001-175-r4` on `c03-001-175.gridka.de` / `slot1@c03-001-175.gridka.de` / `NVIDIA A100-PCIE-40GB`; image `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`; llama.cpp `620d2225cc436ab0b001e3200e590e3b286ef9ab`, `llama-server` `5ceec2eb60dce54a651d49361a076e5d3d051cf8fa87af8b0f4f801afb25185e`; 14 model hashes in `deployment_index.json` `c3a00ba4325c52f34717d97e05eb01d8c28f92cae4e322a5d444e9dce96f243d`; bundle v3 `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159`; fixture `0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4`; r4 receipt `fa92b2c7ab0ac830319b820bf017e78987ad9c6d9196a3cd02cef7bb488c1105` |
| Analysis | `r1/c3/b4f_analysis.py` `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`; analysis pins extract `06c6fc745ec8f3834e2a6973706a1e72aecb60b1e109562b1bf9c4dd5f57e95c`; scoring rules bound in `pins.json` |
| Prediction | `reports/20261219-4f-stage/PREDICTION_AND_ANALYSIS.md` current fetched sha256 `66df1d17f876e3caa2c60716ca5dfcf61b2d7660e066e4ab49801eefba9d5db2` (revision 2, search-run block pending); prior revision 1 `ca2d0470749b46bb7f4581e0a2835f0a80e7e43602d56408a6d3781c4ae86f73`; predicted direction K > P, descriptive only; **Coordinator must copy the quote in §6 verbatim and bind the new digest before exposure** |

## 4 · Permitted operations and seals

- This manifest is CPU-only stage preparation; **no launch, GPU lease, model call, data read, retry, release or publication** is granted.
- Before any launch: Science ACCEPT of the stage and qualification protocol; PLAN row; Coordinator technical acceptance/publication; reviewed launch binding and live authority/host/lease checks; -63/§4A priority respected.
- Fixed order: refit K then P (durable consumption before each) → pre-campaign loaded-weight gate before any order-0 campaign → order-0 four search campaigns only → blind technical checkpoint (technical fields only) → for every start search → seal → publish forecast/ledger hashes on `coord/compute` → single-use audit → publish audit seal → after all units terminal: raw evidence → Coordinator independent scoring → one Science result verdict → Writer.
- During the run only status, counts, pair checks, fallback counts/denominators, charges, digests, copy verification and STOP records may be read; no campaign outcome, audit value or contrast mean/sign/interval before all units terminal and sealed. Test/evaluation partitions stay sealed; prior/foreign roots are refused by the isolation guard.
- Recovery/retry: search recovery only after a zero-exposure admission failure, at most one per start, fresh directory, charged; no recovery after exposure. Single stage-wide audit CPU admission retry only after a proven environment refusal before any fit or label read. Refits one attempt each, never repeated. `max_retries=0`.

## 5 · Verification receipts

- Stage record revision 8d: `reports/20261219-4f-stage-record-r8d.md` sha256 `a33ede3962795550710fa16339179bc30825692ca9d6ff4f0dfcf9aad8b15916`; `.json` sha256 `3a2d6453eaa01cfc62d172b219874774fee61a9f5a24b2d83c1a19ec1f4a2383`.
- `verify_packet.py` at 2abadb886: **203/203 checks passed**; `verification.json` sha256 `d066742939c7886d503f5262ea31e6d95c5000ad10de3e9ba63ce038e5bac582`; `packet_hashes.json` `2c4535da09f3ea7b2503e77b826f3da211dd8a897fb706cb577a62f97150ae7d`; `SHA256SUMS` `a264ce1a6e0829967a1dac6a333cf927f19a6393aa6f92ec016e25b71859f0b8`.
- Code stage record/pin evidence: `reports/20261219-4f-addendum-41-executor-pin.json` sha256 `57003a7a82e750aff7d825b0e61e2a5a8263aa5f4114d2b70532842a78a23635`; executor fixes `a424e17feadb72de336867ac1735f508e62867fa5ed5df7a11636d89f7cfd205`; Local -80 addendum 13 gives **ACCEPT** for the launch-binding code as a whole at 2abadb886 (`coord/local` report sha256 `5c9aae294cfdf5387b1af8f9ac1a37d7893ba9527442e5a59a0069f281719ea6`).
- Add41 affected tests: compute-owned six files **90 passed**; combined affected suite **138 passed** (including unchanged Local add.6/8/9/10/11 and add.12 reproducers). Add42 matched final-release suite receipts are reported separately in `reports/20261219-75-addendum-42.md`.

## 6 · Search-divergence rule bound to actual code (verbatim quote for PREDICTION_AND_ANALYSIS.md)

### Search-run divergence rule, bound to the deployed code

Sources at the active launch-binding commit `2abadb8861471cbfa393018556561766e9e32e6c` (harness `9bb416805175149eb87b71f28d77530572aa4bce`; `src/autoresearch/control_plane/campaign.py` sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`).

**1 · Failed and divergent search runs.** A campaign ledger row with `decision == "failed_invalid"` or a non-finite primary metric is recorded as `final_outcome.kind = "divergent"`; every other numeric metric is `ok` with its value. The governed campaign loop appends every trial record, including `failed_invalid`, to the ledger and restores the editable state whenever the decision is not `KEPT`; divergent trials are never adopted. The executor counts divergent entries into `terminal.json:divergent_runs` and the audit record carries `divergent_runs`, but a sealed final snapshot with 50 complete audit fits still yields a COMPLETE arm endpoint; divergent trials are never replaced or retried.
**executor mapping** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 517-533:
```text
517:         decision = str(row.get("decision") or "")
518:         outcome = None
519:         if decision == "failed_invalid":
520:             outcome = {"kind": "divergent"}
521:         elif metric is not None and not _finite_metric(metric):
522:             outcome = {"kind": "divergent"}
523:         elif metric is not None:
524:             outcome = {"kind": "ok", "value": float(metric)}
525:         entry = {
526:             "campaign_id": campaign_id,
527:             "attempt_id": attempt_id,
528:             "trial_index": int(row.get("budget_index", index)),
529:             "decision": decision,
530:         }
531:         if outcome is not None:
532:             entry["final_outcome"] = outcome
533:         entries.append(entry)
```

**governed ledger append** (`src/autoresearch/control_plane/campaign.py` @ `9bb416805`; sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`):
lines 1953-1954:
```text
1953:         else:
1954:             store.append_many([record])
```

**state restore after non-KEPT** (`src/autoresearch/control_plane/campaign.py` @ `9bb416805`; sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`):
lines 1971-1972:
```text
1971:         if record.decision != TrialDecision.KEPT:
1972:             _restore_editable_state(editable_snapshot)
```

**divergent count in executor terminal record** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 815-816:
```text
815:     divergent = sum(1 for e in validated_entries
816:                     if (e.get("final_outcome") or {}).get("kind") == "divergent")
```
lines 846-846:
```text
846:         "divergent_runs": divergent,
```

**audit carries divergent_runs** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 1194-1203:
```text
1194:             arm_docs[arm] = {
1195:                 "status": "COMPLETE",
1196:                 "audit_raw_gains": gains,
1197:                 "cap_stop": cap_stop,
1198:                 "final_snapshot": str(final_path),
1199:                 "final_snapshot_sha256": _sha256_file(final_path),
1200:                 "final_config_sha256": snap.get("config_sha256"),
1201:                 "divergent_runs": int(term.get("divergent_runs", 0)),
1202:                 "search_status": term.get("status"),
1203:             }
```

**2 · Cap accounting.** Every sidecar forecast, manager call and worker run is charged before the underlying call; caps are 80 manager calls, 20 runs and 80 sidecar forecasts per campaign, and exceeding a cap raises `B4FBudgetStop`. The released campaign loop consumes one trial-budget unit after every trial (including `failed_invalid`) and charges every executed worker run and every LLM call; its loop stops when the budget is exhausted. Divergent/failed trials are therefore counted in the caps, not excluded.
**charging wrappers** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 87-89:
```text
87:     def forecast(self, *args: Any, **kwargs: Any) -> Any:
88:         self._limits.sidecar_forecast()
89:         return self._inner.forecast(*args, **kwargs)
```
lines 101-103:
```text
101:         def propose_next_trial(*args: Any, **kwargs: Any) -> Any:
102:             self._limits.manager_call()
103:             return call(*args, **kwargs)
```
lines 127-129:
```text
127:     def run_trial(self, *args: Any, **kwargs: Any) -> Any:
128:         self._limits.worker_run()
129:         return self._inner.run_trial(*args, **kwargs)
```

**campaign caps and refusal** (`r1/c3/b4f_guards.py` @ `2abadb886`; sha256 `51a31979d1a515ba42c634b0fda419dd6d12071d04ecd427cdccfb57dc77c263`):
lines 923-930:
```text
923: CAMPAIGN_MANAGER_CALL_CAP = 80
924: CAMPAIGN_RUN_CAP = 20
925: CAMPAIGN_FORECAST_CAP = 80
926: CAMPAIGN_CAPS = {
927:     "manager_calls": CAMPAIGN_MANAGER_CALL_CAP,
928:     "runs": CAMPAIGN_RUN_CAP,
929:     "forecasts": CAMPAIGN_FORECAST_CAP,
930: }
```
lines 1579-1585:
```text
1579:     def _charge(self, key: str, amount: int = 1) -> int:
1580:         cap = CAMPAIGN_CAPS[key]
1581:         new = self.counts[key] + int(amount)
1582:         if new > cap:
1583:             raise B4FBudgetStop(f"campaign {self.campaign_id} {key} cap {cap} exceeded")
1584:         self.counts[key] = new
1585:         return new
```

**guard limits used by executor** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 740-745:
```text
740:     guard_limits = cfg.get("budget_limits", {
741:         "charged_runs": 20, "manager_requests": 80,
742:         "charged_runs_first": 20, "manager_requests_first": 80,
743:         "manager_request_timeout_s": R4.MANAGER_REQUEST_TIMEOUT_S,
744:     })
745:     guard = R4.BudgetGuard(dict(guard_limits), 1, None)
```

**campaign loop and charged worker run/trial** (`src/autoresearch/control_plane/campaign.py` @ `9bb416805`; sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`):
lines 1317-1317:
```text
1317:     while not budget_state.exhausted and not compute_budget.exhausted:
```
lines 1699-1699:
```text
1699:                             compute_budget = compute_budget.consume_worker_run(time.perf_counter() - worker_run_t0)
```
lines 1988-1988:
```text
1988:         budget_state = budget_state.consume_one()
```

**3 · Incumbent adoption.** Only `KEPT` records update `current_best`, the live incumbent configuration and the incumbent stack; non-`KEPT` records restore the previous editable state. The audit reads the sealed `final.json` `incumbent_config` and audits it against the shared `start_config` over the ten shared seeds; the final snapshot carries the live post-decision incumbent (at `w=0` it is the start configuration).
**incumbent update** (`src/autoresearch/control_plane/campaign.py` @ `9bb416805`; sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`):
lines 1974-1988:
```text
1974:         if record.decision == TrialDecision.KEPT and node_spec.metric_name in record.parsed_metrics:
1975:             current_best = record.parsed_metrics[node_spec.metric_name]
1976:         if record.decision == TrialDecision.KEPT and candidate_effective is not None:
1977:             incumbent_effective = candidate_effective
1978:             incumbent_active = candidate_active
1979:         if record.decision == TrialDecision.KEPT:
1980:             incumbent_stack.append(
1981:                 _IncumbentEntry(
1982:                     snapshot=editable_snapshot,
1983:                     current_best_before=record.current_best_before,
1984:                     metric=record.parsed_metrics.get(node_spec.metric_name),
1985:                     verified=bool(control_meta.get("verify", {}).get("response") == "keep"),
1986:                 )
1987:             )
1988:         budget_state = budget_state.consume_one()
```

**audit uses final snapshot incumbent_config vs shared start_config** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 1143-1152:
```text
1143:         try:
1144:             snap = G6.load_snapshot(final_path, stage=B4F_STAGE, arm=arm, node=task,
1145:                                     repetition=0, instance_id=campaign_id)
1146:         except G6.AuditStop as exc:
1147:             arm_docs[arm] = {"status": "FAILED", "missing_reason": str(exc),
1148:                              "cap_stop": bool(term.get("cap_stop"))}
1149:             continue
1150:         snapshots[arm] = (final_path, snap, term)
1151:         if start_config is None:
1152:             start_config = dict(snap["start_config"])
```
lines 1181-1193:
```text
1181:         config = dict(snap["incumbent_config"])
1182:         try:
1183:             final_runs = {}
1184:             for seed in seeds:
1185:                 final_runs[seed] = run_fit(task, config, seed)
1186:             gains: list[float] = []
1187:             for seed in seeds:
1188:                 delta = float(final_runs[seed].metric) - float(start_runs[seed].metric)
1189:                 if not math.isfinite(delta):
1190:                     raise G6.AuditStop("non-finite audit gain")
1191:                 gains.append(delta)
1192:             if len(gains) != R.AUDIT_K:
1193:                 raise G6.AuditStop("audit gain count differs from 10")
```

**final snapshot live incumbent and w=0 start config** (`r1/c3/d3/snapshots.py` @ `2abadb886`; sha256 `5a48e1d37777af48cfe33da5502fe125858d4ad5fe5632d39de24d0b1c51d84a`):
lines 705-709:
```text
705:         contents = dict(incumbent_config) if incumbent_config is not None else read_worker_config(worker, node_spec)
706:         if int(w_final) == 0:
707:             contents = dict(contents or self.start_config or {})
708:         elif not contents:
709:             raise SnapshotStop("a kept campaign must provide its live final config contents")
```
lines 729-732:
```text
729:         payload = self._final_payload(w=int(w_final), ended_on=ended_on, incumbent_config=contents,
730:                                       last_kept_trial_index=last_kept_trial_index,
731:                                       llm_calls=llm_calls, controller_state_sha256_value=state_sha,
732:                                       trial_id=trial_id, step_index=step_index, pending=pending)
```

**4 · Retries.** Each arm invocation is one attempt: `retry_attempted` is `false` in the terminal record; only `SidecarLost` and proposer transport loss set `retry_allowed` true (`INFRASTRUCTURE_STOP`), while limit hits, budget stops, science/pin/fallback stops and other exceptions are terminal with `retry_allowed` false. Stage recovery is refused unless the prior attempt has an explicit zero-exposure admission-failure receipt; at most one recovery per start and no recovery after exposure. A `failed_invalid` trial inside a campaign does not trigger a retry; it remains in the ledger and the campaign continues within its caps.
**terminal status/retry mapping** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 762-789:
```text
762:     status, retry_allowed, stop_class, error, private_error = "COMPLETE", False, None, None, None
763:     summary = None
764:     try:
765:         summary = run_chunk(spec, chunk_dir, factory, manifest=chunk_manifest, observed=observed)
766:     except R4.WorkerLimitHit as exc:
767:         status, retry_allowed, stop_class, error = "STOP", False, "limit_hit", "WorkerLimitHit"
768:         private_error = f"{type(exc).__name__}: {exc}"
769:     except R4.BudgetStop as exc:
770:         status, retry_allowed, stop_class, error = "BUDGET_STOP", False, "budget_stop", "BudgetStop"
771:         private_error = f"BudgetStop: {exc.operation}"
772:     except R4.ScienceStop as exc:
773:         status, retry_allowed, stop_class, error = "STOP", False, exc.stop_class, type(exc).__name__
774:         private_error = f"{type(exc).__name__}: {exc.message}"
775:     except SidecarLost as exc:
776:         status, retry_allowed, stop_class, error = "INFRASTRUCTURE_STOP", True, "service_lost", "SidecarLost"
777:         private_error = f"SidecarLost: {exc}"
778:     except SidecarPinMismatch as exc:
779:         status, retry_allowed, stop_class, error = "STOP", False, "digest_or_pin_drift", "SidecarPinMismatch"
780:         private_error = f"SidecarPinMismatch: {exc}"
781:     except Exception as exc:  # noqa: BLE001 - preserve every failure as a terminal STOP
782:         transport = R4.classify_proposer_transport_loss(exc)
783:         private_text = f"{type(exc).__name__}: {exc}"
784:         if transport is not None:
785:             status, retry_allowed, stop_class = "INFRASTRUCTURE_STOP", True, "service_lost"
786:             error = f"ProposerTransportLoss({transport})"
787:         else:
788:             stop_class = R4.classify_stop_class(private_text, exc)
789:             status, retry_allowed, error = "STOP", False, type(exc).__name__
```
lines 823-824:
```text
823:         "retry_allowed": bool(retry_allowed),
824:         "retry_attempted": False,
```

**single zero-exposure recovery only** (`r1/c3/bc_lease_guard.py` @ `2abadb886`; sha256 `a1a95e24690412a807a06d33f98cefe270bfcc8e349f9a4641b176da9ac51b40`):
lines 731-765:
```text
731: def check_recovery_eligibility(
732:         unit_id: str, attempt_id: str,
733:         ledger_entries: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
734:     """Allow only the single recovery after an explicit zero-exposure admission failure."""
735:     entries = list(ledger_entries or [])
736:     attempt_number = _attempt_number(attempt_id)
737:     start_id = _start_id(unit_id)
738:     if any(str(e.get("attempt_id")) == str(attempt_id) for e in entries):
739:         return {"allow": False, "reason": "attempt_id_already_consumed"}
740:     prior = [
741:         e for e in entries
742:         if e.get("attempt_id") != attempt_id
743:         and _start_id(str(e.get("unit_id") or _start_id(str(e.get("attempt_id"))))) == start_id
744:     ]
745:     if attempt_number is None or attempt_number <= 1:
746:         if prior:
747:             return {"allow": False, "reason": "first_attempt_id_reused"}
748:         return {"allow": True, "reason": "first_attempt"}
749:     if attempt_number > 2:
750:         return {"allow": False, "reason": "single_recovery_allowance_exhausted"}
751:     if not prior:
752:         return {"allow": False, "reason": "recovery_without_prior_attempt_record"}
753:     if len(prior) > 1 or any(
754:             (_attempt_number(str(e.get("attempt_id") or "")) or 1) >= 2 for e in prior):
755:         return {"allow": False, "reason": "single_recovery_allowance_exhausted"}
756:     if any(bool(e.get("exposed")) for e in prior):
757:         return {"allow": False, "reason": "prior_attempt_had_exposure"}
758:     for entry in prior:
759:         receipt = entry.get("receipt") if isinstance(entry.get("receipt"), Mapping) else {}
760:         merged = dict(entry)
761:         merged.update(receipt)
762:         if not _zero_exposure_evidence(merged):
763:             return {"allow": False,
764:                     "reason": "prior_attempt_not_zero_exposure_admission_failure_receipt"}
765:     return {"allow": True, "reason": "zero_exposure_admission_failure_recovery"}
```

**5 · Terminal fallback.** The sidecar fallback rule counts attempted sidecar requests including non-200 and fallback calls; a fallback share above 1 %, any non-context-overflow sidecar error or any proposer error sets `action = "STOP"`, `endpoint_status = "MISSING"`, `scored = false`, `retry_allowed = false`. When that STOP fires on an otherwise COMPLETE campaign, the executor sets status `STOP` with `fallback_stop` and writes an early final; the audit marks the arm MISSING (`fallback_rule_stop`). If no sealed final snapshot exists, the audit marks the arm MISSING/FAILED. There is no code path that substitutes a start-configuration gain of 0 for a missing/invalid endpoint; when no keep occurred, the final snapshot's live incumbent is the start configuration and the audited final-minus-start difference is naturally 0.
**fallback rule contract** (`r1/c3/b4f_contracts.py` @ `2abadb886`; sha256 `e9f81704cde98237eeb2828140a8a2fb7e4d9fcb2622f66a68a63ecdec241db5`):
lines 473-500:
```text
473:         _require(fallback_calls <= sidecar_calls_attempted,
474:                  "fallback_calls cannot exceed sidecar_calls_attempted")
475:         denominator = int(sidecar_calls_attempted)
476:         share = (float(fallback_calls) / float(denominator)) if denominator else 0.0
477:         over_threshold = bool(denominator and share > cls.THRESHOLD)
478:         stop = bool(over_threshold or non_context_overflow_errors > 0 or proposer_errors > 0)
479:         reasons = []
480:         if over_threshold:
481:             reasons.append("sidecar_fallback_share_over_1pct")
482:         if non_context_overflow_errors > 0:
483:             reasons.append("non_context_overflow_sidecar_error")
484:         if proposer_errors > 0:
485:             reasons.append("proposer_non_200_or_error")
486:         return {
487:             "schema": cls.SCHEMA,
488:             "campaign_id": campaign_id,
489:             "denominator": denominator,
490:             "denominator_definition": cls.DENOMINATOR,
491:             "counting_interval": cls.COUNTING_INTERVAL,
492:             "numerator_fallback_calls": int(fallback_calls),
493:             "fallback_share": share,
494:             "threshold": cls.THRESHOLD,
495:             "over_threshold": over_threshold,
496:             "action": "STOP" if stop else "continue",
497:             "endpoint_status": "MISSING" if stop else "PRESENT",
498:             "scored": not stop,
499:             "retry_allowed": False,
500:             "reasons": reasons,
```

**executor fallback STOP and early final** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 798-803:
```text
798:     fallback_rule = _evaluate_fallback_rule(cdir / "events.jsonl", campaign_id)
799:     if fallback_rule.get("action") == "STOP" and status == "COMPLETE":
800:         status, retry_allowed, stop_class, error = "STOP", False, "fallback_stop", "B4FFallbackRule"
801:     early_final_error = None
802:     if status != "COMPLETE":
803:         early_final_error = R4._write_early_final(runtime_state, cdir, final_path)
```

**audit missing fallback/no final snapshot** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 1123-1141:
```text
1123:         fallback_rule = term.get("fallback_rule") if isinstance(term, dict) else None
1124:         if (term.get("endpoint_status") == "MISSING"
1125:                 or (isinstance(fallback_rule, Mapping)
1126:                     and fallback_rule.get("endpoint_status") == "MISSING")):
1127:             arm_docs[arm] = {
1128:                 "status": "MISSING",
1129:                 "missing_reason": "fallback_rule_stop",
1130:                 "cap_stop": bool(term.get("cap_stop")),
1131:                 "fallback_rule": dict(fallback_rule) if isinstance(fallback_rule, Mapping) else None,
1132:                 "search_status": term.get("status"),
1133:             }
1134:             continue
1135:         if not final_path.is_file():
1136:             arm_docs[arm] = {
1137:                 "status": str(term.get("status") or "MISSING"),
1138:                 "missing_reason": str(term.get("error") or "no_final_snapshot"),
1139:                 "cap_stop": bool(term.get("cap_stop")),
1140:                 "endpoint_status": term.get("endpoint_status"),
1141:             }
```

**6 · Invalid endpoints.** Non-finite audit deltas or a count other than ten raise `AuditStop`; the audit executor records the arm as FAILED with its cause. The downstream analysis accepts an endpoint only when status is `COMPLETE` with ten finite gains; otherwise it records the arm as missing with cause `invalid_or_missing_endpoint`, sets `primary_missing` when K or P is missing, sets `status = "MISSING_PRIMARY"`, and reports `no_replacement_or_retry = true`; the planned complete-pair interpretation is blocked without replacement, retry or resizing.
**audit non-finite/count failure** (`r1/c3/b4f_executor.py` @ `2abadb886`; sha256 `1ccfc6a997b82d6ea88cea05f62dffab36c9c039c74dcdebcc6de0e7b7834e2d`):
lines 1186-1193:
```text
1186:             gains: list[float] = []
1187:             for seed in seeds:
1188:                 delta = float(final_runs[seed].metric) - float(start_runs[seed].metric)
1189:                 if not math.isfinite(delta):
1190:                     raise G6.AuditStop("non-finite audit gain")
1191:                 gains.append(delta)
1192:             if len(gains) != R.AUDIT_K:
1193:                 raise G6.AuditStop("audit gain count differs from 10")
```
lines 1204-1213:
```text
1204:         except BaseException as exc:  # noqa: BLE001 - missing endpoint preserved
1205:             arm_docs[arm] = {
1206:                 "status": "FAILED",
1207:                 "missing_reason": f"{type(exc).__name__}: {exc}",
1208:                 "failure": type(exc).__name__,
1209:                 "cap_stop": cap_stop,
1210:                 "final_snapshot": str(final_path),
1211:                 "divergent_runs": int(term.get("divergent_runs", 0)),
1212:                 "search_status": term.get("status"),
1213:             }
```

**analysis validation and missingness** (`r1/c3/b4f_analysis.py` @ `2abadb886`; sha256 `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`):
lines 277-292:
```text
277:             status = arm_doc.get("status")
278:             gains = arm_doc.get("audit_raw_gains")
279:             valid = (
280:                 status == "COMPLETE"
281:                 and isinstance(gains, list)
282:                 and len(gains) == R.AUDIT_K
283:                 and all(_finite(g) for g in gains)
284:             )
285:             if not valid:
286:                 missing.append({
287:                     "campaign_id": cid, "task": task, "start_seed": int(seed),
288:                     "arm": arm, "status": status,
289:                     "cause": arm_doc.get("failure") or arm_doc.get("missing_reason")
290:                     or "invalid_or_missing_endpoint",
291:                 })
292:                 continue
```
lines 306-314:
```text
306:     missingness = {
307:         "total_missing_endpoints": len(missing),
308:         "by_arm": missing_by_arm,
309:         "by_task": missing_by_task,
310:         "records": missing,
311:         "primary_missing": bool(missing_by_arm["K"] or missing_by_arm["P"]),
312:         "cap_stops_by_arm": cap_stops_by_arm,
313:         "no_replacement_or_retry": True,
314:     }
```

**analysis status and contrast** (`r1/c3/b4f_analysis.py` @ `2abadb886`; sha256 `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`):
lines 176-190:
```text
176:     planned_complete = missing_starts == 0
177:     status = "OK"
178:     if not planned_complete:
179:         status = "MISSING_ENDPOINT"
180:     elif not inference["estimable"]:
181:         status = "DEGENERATE"
182:     estimable = bool(planned_complete and inference["estimable"])
183:     doc = {
184:         "arms": f"{arm_a}_minus_{arm_b}",
185:         "role": role,
186:         "descriptive_only": True,
187:         "equivalence_claim": False,
188:         "planned_complete_pair_interpretation": bool(planned_complete),
189:         "missing_endpoint_starts": int(missing_starts),
190:         "status": status,
```
lines 367-380:
```text
367:     primary = _contrast(roster, values, *PRIMARY, role="primary")
368:     primary["predicted_direction"] = "K > P"
369:     refusal_flags = {
370:         "primary_missing": bool(missingness["primary_missing"]),
371:         "primary_degenerate": primary["status"] == "DEGENERATE",
372:         "reference_missing": any(
373:             _contrast(roster, values, a, b, role="reference")["missing_endpoint_starts"] > 0
374:             for a, b in REFERENCE_CONTRASTS),
375:     }
376:     status = "OK"
377:     if missingness["primary_missing"]:
378:         status = "MISSING_PRIMARY"
379:     elif primary["status"] == "DEGENERATE":
380:         status = "DEGENERATE_PRIMARY"
```


## 7 · Loaded K/P weight checks and durable consumption (file:line and tests)

- **Refit consumption:** `r1/c3/b4f_guards.py` `B4FRefitGuard.admit` lines 1081–1135 writes the durable consumption record before the refit (lines 1119–1125: schema, refit_id, recipe_sha256, inputs_sha256, started_at, `consumed: true`); `settle` writes the terminal receipt at lines 1173–1177; a record without terminal receipt, restart, malformed/duplicate/ambiguous record or missing digests refuses (lines 1049–1064, 1090–1099). Runner methods `admit_refit`/`settle_refit` at `r1/c3/b4f_runner.py:1190–1203`. Tests: `test_refit_consumption_record_durable_and_ambiguous`, `test_runner_order_zero_weight_gate_blocks_before_arms_and_is_separate`.
- **Audit consumption:** `r1/c3/b4f_guards.py` `B4FAuditGuard.admit_unit` lines 1391–1468 writes the consumption record before the audit (lines 1450–1456: unit_id, start_id, seeds, started_at, `consumed: true`, `fits_charged: 0`, `label_read: false`); `charge_fit` updates `fits_charged`/`label_read` (lines 1518–1519); `settle_unit` writes the terminal receipt (lines 1525–1550); refusal on missing terminal receipt/restart/malformed/duplicate at lines 1388–1444; single stage-wide retry only for a zero-fit `environment_refusal`. Runner methods at `r1/c3/b4f_runner.py:1205–1218`. Tests: `test_audit_consumption_record_durable_restart_and_retry`, `test_runner_settles_environment_refusal_zero_fit_and_allows_single_retry`.
- **Pre-campaign loaded-weight gate (separate from the blind four-campaign checkpoint):** `r1/c3/b4f_runner.py:1013–1036` calls `pre_campaign_weight_gate()` before any order-0 campaign; `:1175–1188` reads K/P terminal refit receipts and calls `B4FLoadedWeightGate.check_order_zero`; `r1/c3/b4f_guards.py:1619–1755` checks both weight digests published, K ≠ P, each matches its own terminal refit receipt, its arm model pin and the routing table (`refit_K`/`refit_P`, `kev_sidecar`), and persists STOP before exposure. Tests: `test_pre_campaign_loaded_weight_gate_checks_and_stop`, `test_runner_order_zero_weight_gate_blocks_before_arms_and_is_separate`.

## 8 · Addendum 33 receipts (cleared) and the bound governing qualification

- `reports/20261219-4f-addendum-33-item1-executor-gap.json` sha256 `ad3e7496016aaad2790e12894fbee34e0c17f7049c6698c6d3420837d6ebec41` (historical gap; executors now implemented/pinned at 2abadb886 by addenda 34–41).
- `reports/20261219-4f-addendum-33-item2-scheduler-bound.json` sha256 `9f5d154009bfb31fd6f8cbea350b83c8c782b5b5b5693017f66d626faae146e6`: **PASS_BOUND_UPDATED** — allowed/periodic_hold 3,599 s, charge bound 3,660 s, worst case 3,599 + 60 + 0.804 = 3,659.804 s ≤ 3,660 s.
- `reports/20261219-4f-addendum-33-item3-evidence-preservation.json` sha256 `71316998c142775048471ef33edeb8ea67f6a2488e70c90bca418636645f9993`: **PASS_HASH_MATCH_RETRIEVAL_DEMONSTRATED** — job 760614.0 held, `partial_evidence.json` sha256 `451b4554…` retrieved and hash-matched before removal; job 760615.0 evicted, `partial_evidence.json` sha256 `8eb2b7fe…` retrieved and hash-matched before removal; job 760616.0 cancelled before start (START=false); 3 CPU-only jobs total.
- Affected tests log `reports/20261219-4f-addendum-33/affected-tests.log` sha256 `16cd33d3d433ba5860989148a7708d0574333b900b069e2056eb25df9fcbaea8` (87 passed); evidence `SHA256SUMS` sha256 `a2e8c834e134bd6766ea231865d559b776e737cdd98a5a248479a588e0e43591`. Reused mechanism proofs: add32 item4 `db8a52c4…` and item5 `ba6c4a21…` (STOP for strict 3,660 and missing retrieval, resolved by add33).
- **Which bound governs qualification:** the current stage record bound **3,599 s hold / 3,660 s charge** governs existing records only; it is too short for qualification, which needs **5,675 s per job (1.576389 GPU-h)**. The changed bound is **UNVERIFIED**: new CPU-only proofs are required before any qualification job for stalled callbacks and hash-verified partial retrieval through removal and eviction. Arithmetic gap to resolve: with measured 60 s periodic interval + 0.804 s removal latency, a 5,675 s charge bound allows at most 5,614.196 s productive limit; 5,615 s productive and 5,675 s charge bound cannot both be guaranteed without resolving the 0.804 s gap (approved additional margin 5,676 s/job / 7.147 GPU-h, or a verified faster termination path).

## 9 · Open conditions (all outside this CPU-only packet)

1. Science ACCEPT of this manifest (with the quote) and of Packet 2 before any run.
2. Coordinator copies the quote in §6 verbatim into `PREDICTION_AND_ANALYSIS.md` and binds its new digest before exposure.
3. Owner approval of 5,676 s / 7.147 GPU-h or verified termination path closing the 0.804 s gap; current engineering cap remains 2.0 GPU-h with 1.16 remaining.
4. Qualification seed-exclusion ruling: §4F/§4A blocks are clear, but the published-registry scan flags overlap with D3 declared instance/audit and Paper C `claim:esyn_rng_root:recorded` (0–9999); see Packet 2.
5. §4A protected storage admission on deepthought currently refuses 29,162,928,357 B peak staging (margin 511,495,372 B); staging is held until §4A is reconciled or an alternative location is admitted.

**No launch, GPU, lease, campaign, model call, data read, protected read, retry, release, host write or publication performed.** All pins, STOPs, attempts, limits and remote jobs preserved.
