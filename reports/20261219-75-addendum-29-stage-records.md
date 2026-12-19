# compute/20261219-75 addendum 29 — §4F stage record revision 3 and D.3c record rebind to `ffa8eb571` (tier 2)

for: coordinator / local / science

## Stated before the work

- **Task ID.** `compute/20261219-75` addendum 29 (covers the parallel `compute/20261219-76` D.3c record rebind), tier 2, CPU-only record preparation only: no launch, lease, GPU, campaign, model call, data read, retry or release.
- **Base SHAs.** `origin/coord/compute` `7a8746b1468daac57613ca94a06001c63ec8331a`; `origin/coord/coordinator` `18249f7eae2f880434ad704a9d3859ffca67b2c7` (card addendum 29); `origin/main` `b04561362fdcb0dee46c6f3716f7acf8e86645e1`; `origin/coord/local` `70d1931f3b17c78fcfb29e3fcaafb4c607dbeeba`; §4F branch `compute-20261219-75-b4f-launch-binding` @ `d008d6b11eab155afb892293655519734c19b988`; D.3c branch `compute-20261219-76-d3c-budget` @ `ffa8eb5715140aa73ac9ad429ca0b4e0a39eb379`.
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; tmux session `40` attached; queue RUNNING. No blocker.
- **Next action stated before the work.** Prepare the concise revision-3 §4F packet and D.3c rebind packet (each a short `.md` ≤15 KB plus one JSON under `reports/`), binding the current tips and canonical modules and mapping the Science REVISE items; verify hashes against Git blobs; deliver on `coord/compute` for Local/Coordinator and Science; no launch.

## Result (five lines)

- **§4F revision 3** in `reports/20261219-4f-stage-record-r3.md` (13,583 B) and `reports/20261219-4f-stage-record-r3.json`: binds launch binding `d008d6b11eab155afb892293655519734c19b988` (contains Local -74 add. 5 `3083cd6b96f2ee7c235a5989217c4d574f668a42`; stage inputs `5e424532547c7c5cb1cec71af26bfbe651ec17c3c714d55f0251facdcf1c661d`) and canonical `bc_lease_guard.py` `a1a95e24690412a807a06d33f98cefe270bfcc8e349f9a4641b176da9ac51b40` + `d3c_audit_isolation.py` `f7468b4fc8286d123dc3dad75c42be1fc470c82dba244673339fb9e816f50a5d`, byte-identical on both tips.
- **D.3c revision-7 rebind** in `reports/20261219-76-d3c-stage-record-r7.md` (11,146 B) and `reports/20261219-76-d3c-stage-record-r7.json`: binds `compute-20261219-76-d3c-budget` @ `ffa8eb5715140aa73ac9ad429ca0b4e0a39eb379` (parent `1279acb358d4878552c1cdc06e69e3108862070e`; contains Local -79 add. 6 `3c31aab628361fc9426675af3842548b966a6331`) with the same canonical modules and active file/test hashes; historical commits kept separate.
- **Science item maps included:** §4F six REVISE items mapped one line each, including Coordinator note revision 1 (`edd0274e34aed1b46231e609e9a1a56033d56b88564f3f2cc956f069445c9a55`) for items 4 and 6; D.3c r4 items 1–4 mapped one line each with the verbatim admission predicate and `final_outcome` exception.
- **Unchanged content preserved:** all revision-2a §4F packet artifacts and revision-6 D.3c packet terms/roster/budget/storage/path bindings are referenced by exact hashes; only active code/module/launch-binding fields are rebound. No old STOP, pin, attempt, limit or remote job touched.
- **Verification:** every active code/test hash in both companion JSONs matches the Git blob at its stated tip; all referenced unchanged packet hashes match `origin/coord/compute`; both JSONs parse; both summaries are below 15 KB; no stale active guard binding in the new revision files.

## Deliverable hashes (pushed in this report commit)

- `reports/20261219-4f-stage-record-r3.md` sha256 `fb4d1267857bb5945dee1ae10c53ecc811cab412107b5e1848bfc386c67829d7` (13,583 B)
- `reports/20261219-4f-stage-record-r3.json` sha256 `c1a44becefb276e46e28b5a1b0d3d736b7fcaa3077e67a1dc88104cb99b81dd2` (23,121 B)
- `reports/20261219-76-d3c-stage-record-r7.md` sha256 `29b15bc847572854f10080016237e84caf1933827bf4ed0c3f3c4fc5b94997dc` (11,146 B)
- `reports/20261219-76-d3c-stage-record-r7.json` sha256 `f174db8ea8cffa622195d6b4d38edc4f57bf42a3d67be3934ce7da26ca978ffa` (15,528 B)

## Tests, review and next

- **Tests:** no code changed; exact affected-test receipts at the same tips are reused from `origin/coord/compute` `7a8746b1468daac57613ca94a06001c63ec8331a`, artifact `reports/20261219-81-addendum-1-residual-blockers/`: §4F **79 passed** at `d008d6b11` (`75-affected-tests.log` sha256 `5c758bc75ede0fd01e6130e60b19ebf784ad3bcbcfc8bad1bc70f7447c7be307`); D.3c **Ran 81 tests, OK** at `ffa8eb571` (`76-affected-tests.log` sha256 `a9da2893910abc5b6cce0823e2d2cb638afb3342cb59b9ca927c841e5e9959b4`). CPU-only.
- **Review verdict:** none claimed by Compute. Local -80 addendum 3 re-checks the four residuals and module diff; on Local ACCEPT the Coordinator submits the §4F revision 3 + JSON (and D.3c rebind) to the single Science role. If Local's add. 3 changes a tip, rebind only the hashes as the card directs; local branch tip remained `70d1931f3b17c78fcfb29e3fcaafb4c607dbeeba` at delivery.
- **Blockers:** none new; §4F remains P1 pending Local ACCEPT, Science ACCEPT + PLAN and live checks; D.3c remains P2 pending Science ACCEPT + PLAN, healthy TASL-2, reviewed launch integration and final technical receipts.

## Delivery, slots, jobs and inherited name

- **Remote report:** pushed detached `HEAD:refs/heads/coord/compute` without force from the reused report slot, parent = fetched `origin/coord/compute` `7a8746b1468daac57613ca94a06001c63ec8331a`; advertised SHA verified before leaving. Publication to `main` belongs to the Coordinator.
- **Slot:** reused clean detached slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` after `python3 -B tools/worktree_budget.py --check-reuse` passed (rc 0); zero new worktrees and zero new local branches created. Worktrees **321/32** (full, inherited excess); local branches **24/20** (over-limit inherited); no prune/delete/detach of another worker. Slot released for reuse after this report commit; remaining dependencies are Local -80 add. 3, Science/Coordinator acceptance and publication.
- **Inherited temporary local name:** `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing worker-home staged/WIP preserved); remaining dependencies live `-63` and that state; Coordinator collection after acceptance.
- **Jobs:** no new remote submission, no intent or job ID added. Journal checked before work; existing records preserved (`-63` live confirmation sessions/IDs untouched; `pbc-20261219-77-pilot-01` terminal PASS; HTCondor `760399.0` terminal; all §4A/§4F/D.3c/C records preserved). No remote scheduler was queried or submitted to by this CPU-only record task.
- **Next action:** Coordinator/Local consume the two concise record packets; fetch the queue again after this report and continue with the next ready Compute card if one exists; if Local -80 add. 3 alters the tip, update only the hashes in the revision files.
