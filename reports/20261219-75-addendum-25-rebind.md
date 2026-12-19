# compute/20261219-75 addendum 25 part 1 — §4F code rebind to Local -74 final tip (packet revision 1a; tier 2, no launch)

- **Task ID / base.** `compute/20261219-75` addendum 25 part 1 (P0 §4F preparation, tier 2 CPU only;
  no lease, campaign, GPU, model call or data read). Card on fetched `origin/coord/coordinator`
  `42f6a0d71` (addendum 25); supporting published Coordinator note
  `reports/20261219-4f-stage/COORDINATOR_NOTE.md` at `ab21497f7` (sha256 `f191e797…`);
  `origin/main` `a4c3262c6bf3ba7b16a1f53f3361b40d58547d8a`; Local stage inputs `coord/local`
  `3ea8b1fd5218919c7535ca8160012e5d63cd1491` (sha256 `0fe88fda77fa6d63f436f6d205678e2757b005853d154f98efa64bf655e02d58`);
  base `origin/coord/compute` `2be4addbc12780eedfacc427f65d18e65af7fc34`. **Pause/holder checked
  first:** local `PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `COORDINATOR` names the same holder; tmux pane `%40` live; queue RUNNING. **-63 first and
  untouched:** watcher line `2026-12-19T06:06:26Z` iteration 82: `complete_attempts=229`,
  `attempt_dirs=230`, `pair_checks_pass=76`, `pair_checks_nonpass=0`, `retried_arms=0`,
  `stopped_terminals=0`, `pair_hours_used=13.809608227213223` of `243.313125`,
  `last_verified_campaign=openml_breast_w__s11100076`, `services_alive=2`, `return_code=null`;
  Mac relay `06:03:20Z SHARED_VERIFIED files=100 list_sha256=241456b3… attempt=1`; live
  sessions unchanged (deepthought2 continuation/watcher/anchor, Mac relay). No §4A file, pair,
  root, service, charge, lease or protected read touched.

## Result (five lines)

- **Rebound `reports/20261219-4f-stage-record/` as packet revision 1a.** `pins.json`
  `code_binding` now binds branch `local-20261219-74-paperb-4f-implementation` @
  **`2e8b31cd5a1c034c1c50e07ec530dd1d59a3e670`** (`final_tip` = `current_commit`,
  `status=FINAL_LOCAL_74_ADDENDUM_4`, `record_revision=1a`) with the four code hashes:
  `r1/c3/b4f_roster.py` `f7e46017f8d90aa0e1f50af4254962813a38e8e72ad39a98979760d5db0d743c`;
  `r1/c3/b4f_pins.py` `c4be83785f0a434975067eec3152e0c576b2aecfbcf3e15e58a3e9784b39eaf5`;
  `r1/c3/b4f_analysis.py` `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`;
  `r1/tests/test_b4f.py` `b1e59623c6b3b22c9cac48660d959ae8b9362f972670c8f1563568e3f76a3b46`.
  It also records `stage_inputs` (`3ea8b1fd5` / `0fe88fda…`), `main_publication` `a4c3262c6`
  and `coordinator_note` `ab21497f7` / `f191e797…`; `rebound_utc=2026-12-19T06:08:38Z`.
- **`verify_packet.py` now enforces the final binding instead of the placeholder.** It refuses any
  mismatch of the final commit, the four hashes, stage-inputs digest/commit, main publication,
  Coordinator note, record revision or extract equality; `guard_reuse` remains
  `85169a97a` (`d3c_budget.py` `7e6d3b8a…`, `d3c_audit_isolation.py` `0df87f3e…`) unchanged, and
  `PATH_BINDINGS.json` `consumer_guard_calls` remains `PENDING_FINAL_LOCAL_74_TIP` (reviewed
  launch binding still a launch condition). **Re-run result: `ok:true`, 104/104 checks passed,
  14/14 `shasum -a 256 -c SHA256SUMS` OK.**
- **Published packet hashes (revision 1a).** `pins.json`
  `019086827d6b85acf784defe4c128a256ea0a64d13f6ef37d32266f69960fa11`;
  `reports/20261219-4f-pins-extract.json` (8,506 B ≤ 40 KB)
  `b3ebb6fcda7779705b86de5aa98dbf35bd0be943dc723aaa6f2c46f47a97987f`;
  `verify_packet.py` `b533617ca1b522bfe10d8ee76d92647e30cfa6f37908b3fabd281aeb1d65cc7b`;
  `verification.json` `fd01227ea981662774e5144db2753b657896aa0eb036f90a5ceff238fde0a09e`;
  `packet_hashes.json` `dd1b292b43ff9f645186c1005938d68f15e6543554d23312148c271adaebd792`;
  `SHA256SUMS` `94f36368418011a7c24abe3ab439e3e58502df7a2e280ef6947fe2083b232122`.
  Code hashes were recomputed from `2e8b31cd5` and match Local stage-inputs 4/4; commit
  `2e8b31cd5` is an ancestor of `origin/main` `a4c3262c6`.
- **No formal operation.** No launch, lease, GPU, campaign, refit, audit, submission or protected
  read occurred; all STOPs, pins, attempts, limits and remote jobs preserved. `-75` engineering
  remainder 1.16 GPU-h unspent; `-63` untouched; D.3c remains blocked on Science ACCEPT + PLAN,
  reviewed launch binding and healthy TASL-2.
- **Next:** addendum 25 part 2 — draft the reviewed launch binding on a branch (wire
  `D3CBudgetGuard`, `DeadmanLeaseRelease`, `D3CStorageGuard`/§4F equivalents from `fb31ff281`
  into the actual §4F runner and job wrapper; file:line call sites; integration tests for
  admission refused, stall → dead-man release, undercount → STOP, storage refusal), then Local
  review. This comes before `-77` if both are ready.

## Verification and artifacts

All artifacts under `reports/20261219-75-addendum-25-rebind/`:
`verify-run.json` `04cc5cac…` (verifier stdout), `code-hashes.txt` `ec2e75d6…` (hashes read from
`2e8b31cd5`), `sha256sums-check.txt` `538ad37d…` (14/14 OK), `rebind-hashes.txt` `db1df283…`.
`verify_packet.py` wrote `verification.json` with `checks_passed=104`, `ok=true`, including the
`code_binding` block; `packet_hashes.json` and `SHA256SUMS` were regenerated by the script.
Changed only `pins.json`, the pins extract, `verify_packet.py`, and the three generated
verification files; roster, budget, storage, execution, path bindings, deployment index and the
draft stage-record markdown are byte-unchanged. No repository code changed by this part, so no
test suite applies here (tier 2 packet verification; the Local -74 matched full suite at
`2e8b31cd5` is already published under `coord/local` `3ea8b1fd5`).

## Changed inputs, decisions, delivery and next

- **Changed inputs:** addendum 25 at `42f6a0d71`; Coordinator note `ab21497f7`; main
  `a4c3262c6`; Local stage inputs `3ea8b1fd5`; Local -79 addendum 4 `de1942665` (D.3c rev 5
  re-check ACCEPT; runner wiring remains a launch condition). No new Compute card beyond
  addendum 25.
- **Decided alone:** marked the rebind `record_revision=1a`; made the extract strictly equal the
  pins `code_binding` fields; left `guard_reuse` at `85169a97a` and the path-binding consumer
  placeholder unchanged as instructed by the note; did not edit the draft stage-record markdown
  or any Science term. No new authority.
- **Review verdict:** technical acceptance of Local -74 code and rebinding note are the
  Coordinator's; no review requested here. Local reviews the part-2 launch binding next.
- **Delivery / slots:** report and packet pushed from detached HEAD of reused slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  (`worktree_budget.py --check-reuse` passed; clean/detached at `2be4addbc`, switched only if the
  fetched `origin/coord/compute` tip advanced) to `HEAD:refs/heads/coord/compute` without force;
  advertised SHA verified. **Zero new worktrees and zero local branches created;** worktrees
  **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited); no
  prune/delete/detach of another worker. Inherited worker-home local name
  `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged
  (pre-existing staged/WIP preserved; remaining dependencies: live `-63` and that state;
  Coordinator collection after acceptance). No new remote job or billing ID; `-63` existing
  sessions/IDs unchanged and running; HTCondor `condor_q` for `dwong` empty.
- **`-63` handoff:** `reports/20261218-63-a4-confirmation-handoff.md` updated in this commit with
  the `06:06:26Z` watcher line, `06:03:20Z` relay line and live-session check.
