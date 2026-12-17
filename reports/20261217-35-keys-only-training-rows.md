# compute/20261217-35 — keys-only training rows for the exposure map

for: coordinator / local

## Stated before the work

- **Task ID.** `compute/20261217-35` (tier 2, one CPU; keys-only T0 train/dev rows for Local's exposure map). D.3c stayed P2 and untouched.
- **Pause and holder.** Checked first: no `.work-edits/paperbc-flow/PAUSED`; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder. No pause blocker.
- **Base SHAs at start.** `origin/coord/compute` `460bf227fd3fe6cbce3e57653464137c3f534e4d`; `origin/main` `f9cc5265d69acd3b9d7db814e08f8d3068e23a6f`; report pushed as fast-forward from the fetched `coord/compute` tip.
- **Next action stated before the work.** Verify source digest, extract only `proposal_id, instance, node, prompt, split` from T0 train/dev rows, check every instance against P3 split v2, stop on any test row, state A5 counts, send the file to the Mac for Local with digests on both sides.

## Result (five lines)

- **Source checked.** `/work/dwong/paperb/kev_fold_rows_v1/attempt-04/rows.jsonl` sha256 `df74c4d3180fddfedbe4b5b34bb253728e9a7cacc6410129013c8f3881875f5f` (5,055 rows). P3 split v2 `r1/c3/splits/c3_p3_split_v2.json` sha256 `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`. Every `root_id` instance is in the v2 split; no test row exists (test count 0); output was not written on any refusal.
- **Keys-only file produced.** Fields exactly `proposal_id, instance, node, prompt, split`; `instance` = row `root_id`, `node` = row `task`; 5,055 unique proposal ids; **train 3,385 / dev 1,670**; per node: digits_mlp 684, openml_breast_w 618, openml_climate 586, openml_credit_approval 619, openml_ionosphere 596, openml_sonar 646, openml_wdbc 622, tabular_mlp 684. Output sha256 `27bd1e8b9afbf07f3cd94a4db1fb383b7c47f4b2aa194c76092043b32b740e88` (10,103,980 bytes, 5,055 lines); digests equal on deepthought and the Mac.
- **A5 data-scope counts (counts only, no mixed proposal table opened).** From `docs/r1/proposals/trackp_p4_phase2_20261206/DATA_SPEC.json` sha256 `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` and its released train/dev receipts: Sweep 1 traindev 869 label rows (train 593, dev 276); Sweep 2 traindev 1,272 label rows (train 850, dev 422); total T0 train/dev labelled rows **2,141**, all present in the 5,055 file (2,141 rows with `label_kind=audit`). The remaining 2,914 rows are T0 train/dev proposal rows without label (the source file carries label/soft fields; the copied file carries none). A5 also used G5 T1 train/dev (487+216=703 label rows, task-disjoint from §4A; not needed per card). No T0 source is missing from the 5,055 rows; no stop.
- **Delivery.** Keys-only file and its result are on the Mac at `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/card35-keys-only/keys_only_rows.jsonl` sha256 `27bd1e8b…` and `result.json` sha256 `2358a561128b86320e6da13222a125d1cc38530277a57188d6b18dfd1896ba40`; a copy exists on deepthought at `/tmp/pbc-20261217-35-keys-only/keys_only_rows.jsonl` (same digest). Not on `coord/*` and not on GitHub; path and digest only. The Compute sandbox could not write directly to Local's `.scratch`; Local may read/copy the Mac path above.
- **Checks and jobs.** Schema/count/digest validation passed on the Mac (5,055 rows, unique ids, train 3,385 / dev 1,670, all required fields only). Job key `pbc-20261217-35-keys-only-a1` (deepthought tmux session, finished rc 0, no live session); output `/tmp/pbc-20261217-35-keys-only`. No test, evaluation, gate, closed A5 forecast or label/increment field was copied or reported. No new branch/worktree; inherited local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains untouched for Coordinator collection after acceptance.

## What happens next

Local can build and freeze the exposure map from the Mac keys-only file. Next Compute work: finish the local-root pass of `compute/20261217-30` on deepthought2.
