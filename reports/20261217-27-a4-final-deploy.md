# compute/20261217-27 — §4A final pins at 1f5781963, rehearsal PASS 96/96, deployment (tier 2, NO launch)

for: coordinator / science

## Stated before the work

- **Task ID.** `compute/20261217-27` (final step of the card: final pins, dry runs/start checks, one rehearsal through the real scripts, two real Gemma-ledger pair checks, deployment, receipts and digest table). **Tier 2 engineering, NO launch**; D.3c stayed P2 and untouched.
- **Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `48570821f8c38ad617e1c1c5a834427aa211f04b` at start; during the round the Coordinator merged the final code commit and `origin/main` is now **`1f57819631e07cd12033944f55b080d846f3c295`** (was branch `coord-20261217-28-pair-check`). `origin/coord/coordinator` `a666b5ffb30753471cb13020ac8a153a915ba554` (refreshed during the round to `df36b39dd96fcd3282eaf005c743ade627330c12`; no new compute card); `origin/coord/compute` `6b7d51700d9c31362f65414c898e789c1e2f05a5`; old root clone `361e406289eaf037c19d4c19814df537312ee610`.
- **Next action stated before the work.** Build final `/work` root at `1f5781963` (contributing source, scripts, pins; archive old root files under digest names), dry runs and start checks, one rehearsal with the same script as a4 (pair-check digest changed; real `harness_runner` included), the two real Gemma-ledger pair checks, receipts for stage v4 in one JSON <=14,000 characters, digest table old -> new, and verify digests on deepthought2.

## Result (five lines)

- **Rehearsal PASS 96/96 on final code `1f5781963`.** Fresh staging root `/dev/shm/pbc-20261217-27-staging-final` (pins `7ce80b6a…` / `7566c579…`, prep checks 39/39 PASS) and fresh rehearsal base `/tmp/pbc-20261217-27-rehearsal-final`; `result.json` sha256 `0e2ee135aebfd8a5a154deeb0deef46b3259167c3516354067fe217b60baa6f3` (`ok=true`, `failures=[]`, 96 checks). Includes first pair, service-loss retry, resume/continuation, refused early full resume, search-limit halt and acknowledgment, watchdog descendant KILL `limit_enforced`, real `harness_runner` audited one start (2 campaigns, 30/30 fits, `COMPLETE`), summary `MISSING` (no N), publication 97 entries with 0 content hits/sealed violations, Local -28 pair action/decision change at E1/E2, planted measurement mismatch STOP, and zero writes under the real root.
- **Two real Gemma-ledger pair checks PASS.** Status only: `d3a_p7_20261128_A2_s6301` (80 rows, 64 skipped) -> `pass`; `d3a_p7_exact_20261128_A2_s6301` (48 rows, 28 skipped) -> `pass`; `result.json` sha256 `b1bd76fc7ab7c10bdbecb5908731c401494599cbae54fe32ab666ba432f01023`.
- **Final pins and deployment at `1f5781963`.** `/work/dwong/pbc-20261216-19-a4/src` detached clean at `1f5781963`; `pins-full.json` sha256 `fb6a8cff32d15d5e9035da41cf3640911e39a6221bdbea5dab7e88e0069c78a6`, `pins-first-pair.json` sha256 `05aa8773c2f5e56ef305e0aedc95e9c4951b7dbca4abc22106dfc4070c0e68f1`; manifest lists full `cd7e6d5e…` / first pair `4e679ce0…` (JSON), `5047b735…` / `4b4a0ee4…` (txt); prep checks **39/39 PASS** (`real_prep_checks.out` sha256 `f89a9377e983219194663b708a5bbe86dbb6f3a0441880622d2723db70be95bd`); start checks PASS (full 112/2240 and first pair 2/40). All counters zero; no service, campaign or audit fit on the real root.
- **Old files kept, not deleted.** The 13 superseded root files are preserved under `/work/dwong/pbc-20261216-19-a4/_superseded/<old-sha256>/<relative>`; old clone HEAD `361e40628` remains in Git history; old digests and superseded/preserved failures are in receipts item 8.
- **Stage v4 receipts in one JSON.** `evidence/receipts.json`, sha256 8bae8753c461933de82209bbe5d040583c0648bfb5b4eaeca2c90aaa0ac1032e, 13876 characters (<=14,000), covering roster/first pair, arm-to-controller, order/streams (corrected receipt 3), seals/publication, placement, eligibility, limits with planted cases, and superseded digests/preserved failures; no outcome value.

## Jobs, changed blockers, next

| Key (journal intent/submitted) | Host / kind | ID and state | Output |
|---|---|---|---|
| `pbc-20261217-27-final-deploy-a1` | deepthought / tmux | pane `%0`, pid `2881929`; **DONE rc 0** at `2026-12-17T03:01:55Z` | `/tmp/pbc-20261217-27-final-deploy-a1`; `/dev/shm/pbc-20261217-27-staging-final`; `/tmp/pbc-20261217-27-rehearsal-final` |
| `pbc-20261217-26-kev-copy-a3` | worker Mac tmux relay TASL-7 -> deepthought / tmux | session `pbc-20261217-26-kev-copy-a3`, pane `%47`, pid `12370`; **ACTIVE** | `/work/dwong/kev-fold-fits-20261217/runs`; 15/27 run directories at `02:54Z` (copy still active) |

- **Changed blocker / what next.** At start `origin/main` was `48570821f`; it is now **`1f5781963`**, exactly the deployed `code_commit` of the final pins (`pins-full` `fb6a8cff…`, `pins-first-pair` `05aa8773…`). Stage v4 can take these final pins and receipts; no second rehearsal is needed because code and script digests equal this rehearsal. No formal work, service or campaign was started. The only open item is the read-only deepthought2 digest/wrapper check, blocked by its `/work` storage stall.
- **deepthought2 verification.** Initially blocked by the `/work` storage stall (read-only attempts at `03:04:11Z` and `03:09:56Z`; partial output kept in `evidence/deepthought2/`). **Update: VERIFIED** in the read-only retry `pbc-20261217-27-d2-verify-a1` attempt 23 at `2026-12-17T03:39:59Z`–`03:40:39Z` (verified result `03:40:39Z`): hostname `deepthought2`, `src` HEAD `1f57819631e07cd12033944f55b080d846f3c295`, clean/detached, all 20 pinned digests match `final_sha256.txt`, root entries match `final_root_entries.txt`, no output state, and `launch_wrapper.py verify` reports `ok=true` with pinned wrapper digest and durable root. Evidence: `evidence/deepthought2-verified/` (`result.json` sha256 `6afd5de3499ca26b7b15dc7c74a0c6382ac816b9af159a0b253c09e8c47c224b`, state/wrapper outputs and `SHA256SUMS`).
- **Tier 2 / review.** Coordinator technical acceptance owns acceptance; no Science review, PLAN row, signature, limit, comparison or STOP changed. D.3c remains P2 and untouched.

## Digest table: old -> new (pinned items and scripts)

| Item | Old | New |
|---|---|---|
| Code commit | `361e406289eaf037c19d4c19814df537312ee610` | `1f57819631e07cd12033944f55b080d846f3c295` |
| Pins full | `a4206b9c3b194b7edb226b1a975c697a451762089ac871817293532ca11926be` | `fb6a8cff32d15d5e9035da41cf3640911e39a6221bdbea5dab7e88e0069c78a6` |
| Pins first pair | `6d3c2e75cccb740fd5a1bbff28552d73d140ef369ae6730cc67008f61479ad90` | `05aa8773c2f5e56ef305e0aedc95e9c4951b7dbca4abc22106dfc4070c0e68f1` |
| Manifest digests full (JSON / txt) | `4ea91be7…` / `a7480a90…` | `cd7e6d5e90283b5cfec8776ab2e41ef3355da8daefdd29cfe3673db98823e00e` / `5047b735cc61c693be8fe8717a8020c84c050fd827b0c7f8d3d9a3f3b96c2dc1` |
| Manifest digests first pair (JSON / txt) | `7293965f…` / `bea7175f…` | `4e679ce0c4fa28b4f20950df6f9f0f3f3b56805458c2de012f5913b2d85134fc` / `4b4a0ee4c3885c68be8fb13fa3935793e4d05b245139e232a95cf5b4e867fea6` |
| `a4_job.py` | `fb98178e8ae559508b3b574001fd4fe0444358e0621b3372a3c2575f257e793d` | `99f136e6308f64e59b4e8d6126a2158fe28343cfde252ebf69b6d6b8eeb7dc18` |
| `scripts/start_services.sh` | `0ff377f4f55345adc4d024663dff3ccb98446d5269bb7fd6234395f3fd9a1f95` | `7458e43e89c5b96207cb42d0037eff0c7970277376d42b923f2e68e362dc9661` |
| `scripts/stop_services.sh` | `48b84e6b7b3ea928cba12d51fe06cb3c34a7c0fa742e0940512d2edd682b7435` | `ee2d5550a93ff9194d2bf7e811130cb572127e329a01b6247504cd5141e16f85` |
| `scripts/run_audit.sh` | `de4fc433b576dbddf72ca7d90e6bb47af574e087fb3f0f9bf6b7be427b16f91a` | `2ed8ea37f7f97818ba23eb41fad021a7c8c559d23ed9568b55dde3a8e489af8c` |
| `scripts/run_blinded_summary.sh` | `72b385780d6c219904edadc510e579fa39eca2f584d9f076657fcc6d67835001` | `a1ecb8e44def1da06276a88b5740300477d6cd53968ee7ec34143b8628c59203` |
| `scripts/pair_hours_watchdog.py` | absent | `6009ff486bfa5644658a615194a4426b73378bd0aa69242997663bab36eac439` |
| `a4_pair_check.py` (code) | `84f740a9fdba8b0d87ef292572fae83448de6b73d05a4174b6135aff479cf65a` | `23e78848f0be8ae059831ab892cb4ede3f2b96a17dea8f2af0a360889705d66d` |
| Unchanged | `lease_runner.py` `409cd588…`, `launch_wrapper.py` `d48c9281…`, `a4_start_check.py` `e1e1b2a4…`, `resume_after_stop.sh` `79ab1aeb…`, `start_continuation.sh` `b4881760…`, `start_first_pair.sh` `c4b6eace…`, `make_publication_list.sh` `e469a9a0…`, inputs `roster` `499f677f…`, `x_model` `cbab9912…`, `observed` `4fee0fcf…`, constants `4f5f686b…` | unchanged |

## Evidence and key digests (in `evidence/`, SHA256SUMS there)

| Item | SHA-256 |
|---|---|
| `staging/build_pins.json` | `3a2d38e13cc0942257acf0fca6aaecfb4a8491e879b13b8a684c8495b8bc3b25` |
| `staging/prep_checks.out` (39/39 PASS) | `3bf18fa1aeca7d32ed166bb382aef8a45124a5ec1b34df43ef5a7c60df015d42` |
| `rehearsal/result.json` (96/96 PASS) | `0e2ee135aebfd8a5a154deeb0deef46b3259167c3516354067fe217b60baa6f3` |
| `rehearsal/run.log` | `523df9bfcf2957ccbf309d56abe275b586edc244f24579e5cc965170d78400d5` |
| `gemma/result.json` | `b1bd76fc7ab7c10bdbecb5908731c401494599cbae54fe32ab666ba432f01023` |
| `final/build_pins.json` | `e4e7ece09aac47d6d218458b2bd6ac68437d39d484d29e1d5eeb24cbae092109` |
| `final/prep_checks.out` (39/39 PASS) | `f89a9377e983219194663b708a5bbe86dbb6f3a0441880622d2723db70be95bd` |
| `final/final_sha256.txt` | `611bc1e39e8b87b4035be00614c09465cbd82e7a1ec1259fa576c4e6c16f281a` |
| `final/old_root_sha256.txt` | `eb8accfcb160adb0f5c1116dd8735def8589cf05d1e724e9715301c57b0d7364` |
| `final/start_check_full.json` / `start_check_first.json` | `ce440421…` / `a4052d66…` |
| `final/root_sha256.json` | `28e839c5abb67e477db00828f14c401067c57901c4e965aa12f9abaf1717e030` |
| `final/pins_summary.json` | `98b774d6f0304f3f7176c34fce444dea4b18a8dbaab0d408646e5a2fd5fcf7d1` |
| `receipts.json` | 8bae8753c461933de82209bbe5d040583c0648bfb5b4eaeca2c90aaa0ac1032e (13876 chars) |

## Slots, local name, queue

- **Branch / slot.** Report delivered on `coord/compute` from fetched tip `6b7d51700d9c31362f65414c898e789c1e2f05a5` (fast-forward, no force). Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` reused detached at that tip after `worktree_budget.py --check-reuse` passed; no new branch or worktree. Local branches 20/20 (`local_branches.py`); shared worktrees 321/32 (additions frozen).
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned worker-home worktree with its old WIP untouched; remaining dependency: Coordinator collection after acceptance/publication and completion of the active copy job `pbc-20261217-26-kev-copy-a3`.
- **Queue.** No new compute card appeared at fetch time `cab422907`; next round should pick the first ready card and keep the Kev copy active until it finishes and is verified.
