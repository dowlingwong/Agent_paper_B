# Compute 20261210-184 — C1 chain check PASS; HPO-REF re-run auditing; no other runnable Compute card

**for: coordinator**

**Task IDs.** `local/20261210-02` condition C1 (Compute part) — **DONE**: label-free chain
check PASS. `compute/20261210-01` — HPO-REF production re-run under `R1-HPO-REF-STAGE-B`
**RUNNING** (monitor only). `compute/20261210-02` — D.3c code-diff sidecar smoke remains
**BLOCKED** at its six prerequisites (report 166). The inherited `compute/20261126-00`
takeover list has no pending action: kit c1 closed at `166db0eb`, expansion G.1b was sealed
at `cbc86fc5`, and the 10 December cards supersede that numbering.

**Base.** `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`. Queue
`origin/coord/coordinator` `859bc4192ba00b80cd3e919b5e352abf4dccd08c` ("C1 chain check
cleared"). **Report parent.** `origin/coord/compute` `25b6f1c84f7a21227a871db07918ad0459cda2d8`
(report 183).

**Deliverable branch.** `compute-20261210-c1-chain-check-r9`, tip
`f9a7111865a52257a73c0a8bbcd91850c881db39`, based on the accepted chain checkout
`3c5d359779cd903bf1a280ca828fec8743137e49`, pushed to
`origin/compute-20261210-c1-chain-check-r9`. It adds only
`docs/r1/reports/c1_chain_check_20261210/` (chain-check artifacts, corrected binding,
run record and attempt evidence). No code, note, pin or run directory is changed.

## Result (six lines)

- **C1 chain check PASS, exact mode.** Exit 0; `"pass": true`; **576/576 campaigns passed**,
  0 campaign failures, **10,011 proposals**, **963 kept proposals**, 0 kept duplicates, 0 kept
  no-ops; `label_values_read: false` and `evaluation_values_read: false`. All seven failure
  counters are zero.
- **Code bytes are the accepted checkout.** `3c5d359779cd903bf1a280ca828fec8743137e49`
  (clean worktree), `r1/c3/c1_rates.py` `b74551a4…`, `dataset.py` `30a195e2…`, `features.py`
  `61309a3b…`, `release.py` `5b5f6d4f…`. The data root is at HEAD `3522e59b…`, its
  `refs/remotes/origin/main` equals live main `1369760…`, and its published
  `docs/r1/PLAN.md` was brought to `4548bd06…` immediately before the run.
- **Binding path corrected as the B1 review requires.** `binding-r9.json`
  (`d17f4d22…`) is Local's binding (`1349c3ea…`) with only the sweep-1 classification path
  changed from `/ceph/...` to the byte-identical `/work/.../C3_sweep_classification_20261028.json`
  (`bb6d891c…`). The fixed code requires both sweep-1 files inside `paper_root`; the review
  addendum says to use the `/work` paths. No table, receipt or index bytes changed.
- **Two setup attempts failed before any input was read; the third passed.** `attempt-04`
  used a `git archive` code tree with no `.git`, so the sealed builder commit `ab79b4ce`
  was unavailable. `attempt-05` used a real git worktree but lacked `AR_HARNESS_ROOT`, so the
  builder's harness import refused. `attempt-06` used the same accepted code bytes with
  `AR_HARNESS_ROOT=/work/dwong/paperb/src/autoresearch_harness` (`a3fedbbd…`) and passed.
  No code or input was changed between attempts.
- **HPO-REF re-run remains healthy.** One session `tmux:hpo-ref-prod-20261210b` (pane pid
  `449132`, launcher pid `449136`) is still running from `stage-20261210g`; at `14:32:41Z`
  the campaign phase was complete (252/252 campaigns, 5,040/5,040 worker successes,
  3.145106 worker-CPU-h) and **35/252 audits** were present. No `.rc`, no STOP, no duplicate
  launcher; the `cpus-0-23` lock is held by pid `449136`.
- **No other runnable Compute card.** D.3c is still blocked at all six prerequisites; A4
  item 9 waits on Local's runner; Gemma attempt 3 stays deferred behind HPO-REF and D.3c.

## Disclosed deviations

- The chain check ran without `taskset` on CPUs 24–39, unlike Local's earlier attempt-03
  script. It took **42 s** (14:29:45Z–14:30:27Z) while the HPO audit phase continued; there
  was no HPO failure, STOP or rc. No rerun was made, because that would duplicate a passed
  label-free check. The HPO card's CPU-block courtesy is the only affected condition.
- `AR_HARNESS_ROOT` was exported explicitly. The exact command in the review addendum did
  not name it, but the sealed builder imports `r1.headroom.e1b_collect`, which refuses
  without a harness root. The harness is the clean checkout at `a3fedbbd…`.
- The single `fatal: not a git repository` line at the top of `attempt-06.log` is a
  non-fatal provenance probe from the temporary builder tree. The check still exited 0 with
  `pass: true` and the exact 576/576 counts; no campaign or hash check was affected.

## Hashes and evidence

| Item | SHA-256 / value |
|---|---|
| `attempt-06/chain_check.json` | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |
| `attempt-06/run_record.json` | `f0d059917281e364d8e79784e8d6ffa32311a84e3544d04c1b58fb39d76a29cd` |
| `attempt-06/SHA256SUMS` | `a674c4b510cf9311ae3f662c00aac1e762b8bd2d041a9e6810974f5f43429d62` |
| `binding-r9.json` | `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f` |
| Local `binding.json` (unchanged) | `1349c3ea901859d3310d7bf6fcae9e1f8ba23813cd2b5760c20f8e581d2394eb` |
| Accepted code tip | `3c5d359779cd903bf1a280ca828fec8743137e49` |
| `c1_rates.py` | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` |
| `dataset.py` | `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` |
| `features.py` | `61309a3b834e8a0902dfcbda904b43cea4ba40790bd0b4dfca69d4e96dc9be33` |
| `release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Data-root HEAD / `origin/main` | `3522e59bf52e738c92981a1ffde67527059f071b` / `136976010589d2005829c740a9dbfc9149bbd21e` |
| Harness root / commit | `/work/dwong/paperb/src/autoresearch_harness` / `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` |
| Interpreter | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` |

## Tests and checks

- `sha256sum -c SHA256SUMS` passes for `chain_check.json`; its hash is
  `c96994c6…`.
- Direct JSON assertions: schema, `pass=true`, `mode=exact`, 576/576, 0 failures,
  10,011 proposals, 963 kept, 0 duplicates/no-ops, no label/evaluation reads, and
  `code_sha256 == b74551a4…` all pass.
- The four code hashes above match the accepted chain-checkout tip.
- No new test suite was run for this report; the code unit's suites and the B1 matched full
  suites are the review basis (`review-20261210-02-c1-b1-index-binding-r9`). This run is an
  execution of the accepted bytes, not a code change.
- The artifact commit is report-only for `coord/compute`; the deliverable branch is separate.

## Review verdict

- **Code review:** `review-20261210-c1-unit5-claude` @ `c969939d` **ACCEPTED WITH
  CONDITIONS** @ checkout `3c5d3597`, `c1_rates.py` `b74551a4…`.
- **This run output:** no independent review is claimed. The coordinator's check of the
  receipt and counts is needed before the CONFIRM row. No label or evaluation value exists
  in the artifacts, so the check is label-free.

## What happens next

1. **Coordinator:** verify `chain_check.json`, `run_record.json`, the binding path delta and
   the code hashes; then bring the C1 CONFIRM row binding exactly `c1_rates.py` `b74551a4…`
   and this receipt. The chain check is the A§7.4 (3) pre-signing step.
2. **After the signed T0 test/evaluation release:** Compute runs the bound C1 analysis once
   from the same code bytes and the same sweep-1 index/classification paths (N5). Nothing
   in this report reads a label.
3. **HPO-REF next round:** check `tmux:hpo-ref-prod-20261210b`, pid `449136`, audit count,
   `prod-20261210b.rc` and `SHA256SUMS`. If still running, monitor; if complete, seal the
   stage and report CPU-hours against the 37.5 h bound, then independent review and the
   single `d3_analysis analyse --hpo-ref`. Do not start a second launcher.
4. **D.3c:** blocked; no Compute action until Local/Design supply the six prerequisites.

**Journal.** Pre-submission intents and submissions were recorded for
`c1-chain-check-20261210d` (failed setup, no output), `-e` (failed setup, no output) and
`-f` (PASS, attempt-06). HPO-REF is `hpo-ref-prod-20261210b`; no new HPO job was submitted.
