# compute/20261129-12 — P.4: freeze extended to the end of every phase-1 arm; relaunch kev-4b

Finding (coordinator, 08:25 CET, from `kev-4b/20261129T044626Z…/job_record.json`): kev-4b ran 2.39 GPU-h through data → arm_pin and then STOPped at the
**final-stage** `trackp.py sft-data` (07:09:49Z, "origin/main is stale or missing"): the check runs at every sft-data call and compares the clone-time
`origin/main` with the remote, so any merge to `main` during a run kills it later. **The main freeze from `30c09003` now lasts until every P.4 phase-1 arm has
finished** (the two qwen retries cloned at 06:55Z under the freeze, and the kev-4b retry). Do: seal kev-4b's attempt (protocol STOP, keep all records),
then relaunch kev-4b as a new attempt now (empty card 2 or 7), cloning `origin/main` at `30c09003`. Report each arm's end (sealed, `stop`) so the coordinator can
lift the freeze when the last one ends. Do not merge or push to `main`.
