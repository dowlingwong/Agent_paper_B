# Compute 20261211-203 — HPO-REF final record assembled for main (W1–W4); all hashes and the reproduction verified; independent review ACCEPTED

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF record assembly, the card section
"HPO-REF result ACCEPTED (`review-20261211-hpo-result-claude` @ `c19c68aa`) — assemble the record for main".
**Base.** `origin/main` `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c`.
**Queue.** `origin/coord/coordinator` `e18b02a990fbb57d062ea5461462da757f1b2998` ("HPO record needs the cotenancy log"),
read after the first push; it independently repeats the review's B1 finding, which `99b8938e` already fixes.
**Report parent.** `origin/coord/compute` `065b7435471fb972389218f4c96f04b0aaa6bdfb` (report 202).

**Deliverable branch.** `compute-20261211-round203` @ `99b8938ed9473b45abf53f9bc82a10eb9301b84a`
(from `origin/main`; adds only `docs/r1/reports/hpo_ref_final_20261211/`).
**Review branch.** `review-20261211-hpo-ref-record` @ `18ea58173c60af63dc0d4005ce3bc1009afa09b1`;
review file sha256 `703d58e0b65ef6a33776cb73265374b84071335abeb831fd0a632dd79a8c9359`, **ACCEPTED**.
Publication to `main` remains the coordinator's.

## Result (six lines)

- **The record is assembled and complete.** `docs/r1/reports/hpo_ref_final_20261211/` holds 14 tracked files:
  the accepted analysis output `report.json`, `reproduction.json`, the 252-row `outcome_table.json`, the
  completion receipts `stage.json` / `completion.json` / `SHA256SUMS.completion` / `completion-cotenancy.log`,
  the sealed `run/STOP.json` / `run/SHA256SUMS` / `run/campaigns.json`, the preserved attempt-1 pair, a
  `RECORD.md` applying W1–W4, and its own `SHA256SUMS`.
- **Every copied file matches its source.** All 11 deepthought originals re-hash over read-only ssh to the
  values the accepted reports bind; `reproduction.json` is byte-equal to
  `origin/coord/compute:reports/20261211-202-reproduction.json` (`619294f3…`). A clean checkout of the record
  tip runs `sha256sum -c SHA256SUMS` with **13/13 entries OK, exit 0**; the manifest sha256 is
  `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb`.
- **The sealed scene re-verifies read-only on deepthought.** The detached session
  `tmux:hpo-final-verify-20261211a` ran `sha256sum -c --quiet` on `run/SHA256SUMS` (**29,937 entries**,
  rc 0) and `run/SHA256SUMS.completion` (**32,280 entries**, rc 0). No file in the stage tree was written.
- **The accepted result is unchanged.** `report.json` (`6547c280…`) still reproduces `families["D.3a"]`,
  `families["D.3b"]`, both `usage`, both `secondary`, `readings` and `design` exactly against the published
  D.3a/D.3b analyses; the four descriptive rows and all per-node means are unchanged. No code, note, pin,
  table or sealed file was modified.
- **The independent review accepted it after one packaging fix.** The first review (tip `ea434425`) was
  **NOT ACCEPTED** on B1 (`completion-cotenancy.log` matched `.gitignore:3:*.log` and was missing from the
  commit) and M1 (co-tenancy units stated from MiB values). The coordinator's 03:45 card `e18b02a9` independently
  found the same B1. Both are closed in `99b8938e`: the exact 17,316-byte log is force-added and committed,
  `RECORD.md` now states 898–940 processes and 17,916.6–24,114.2 MiB (17.50–23.55 GiB), and `SHA256SUMS` was
  regenerated. Re-review at `18ea58173`: **ACCEPTED**, no new findings.
- **No STOP and no evidence read.** The record was assembled from accepted artifacts only; no label, test or
  evaluation partition was read, and no run was made.

## Job record

| Field | Value |
|---|---|
| Stable remote name | `tmux:hpo-final-verify-20261211a` |
| Host / account | `deepthought` (`deepthought.etp.kit.edu`, `dwong`) |
| Kind | detached `tmux`, pane PID `1180946` |
| Started / ended | `2026-12-11T02:20:23Z` / `02:20:48Z` (25 s) |
| Script | `/work/dwong/hpo_final_verify_20261211a.sh` |
| Type | read-only `sha256sum -c --quiet` of the two sealed manifests |
| Outputs | `/work/dwong/hpo_final_verify_20261211a/verify-sealed.txt`, `…/verify-completion.txt`, `…/done` |
| RC | sealed rc 0; completion rc 0 |
| After | no `tmux` server; no `dwong` compute Condor job |

The journal `intent` and `submitted` records use the same task/host/kind/key; `remote_id` carries pane
`1180946`, the script and both output paths. The one `dwong` Condor job observed at 03:17 CET
(`760349.0`) is a Paper A route smoke under `/home/dwong/paper-a-route-smokes/`, not this task, and was not
touched.

## Verification

| Check | Observed |
|---|---|
| Clean checkout of `99b8938e` | 14 tracked files in the new directory |
| `shasum -a 256 -c SHA256SUMS` there | **13/13 OK**, exit 0 |
| `SHA256SUMS` sha256 | `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` (13 entries) |
| `run/SHA256SUMS` | `672ad65f…`, 29,937 entries, rc 0 |
| `run/SHA256SUMS.completion` | `60296005…`, 32,280 entries, rc 0 |
| Diff vs `origin/main` | adds only `docs/r1/reports/hpo_ref_final_20261211/`; no modification outside |
| Evidence hashes | all 11 deepthought originals and `reproduction.json` match their accepted values |
| Reproduction | `families["D.3a"]`, `families["D.3b"]`, `usage`, `secondary`, `readings`, `design` exact; only the declared additive keys differ |
| W1–W4 | all present: canonical `(arm, node, seed, repetition)` order / not "plan order"; additive `usage["HPO-REF"]` and `secondary.runs_to_match` `RS`/`SMAC3` listed; **no GPU** for `["None"]`; descriptive/unadjusted/no-p/no-verdict sentence beside both tables, per-node means beside the pooled row |

No repository code or test file changed, so no `r1/tests` suite comparison applies. The record's own
`SHA256SUMS` check is the acceptance test for this packaging unit; the independent reviewer re-ran it from a
clean checkout and re-derived the numbers from the committed JSON.

## Files and hashes

| File in the record | SHA-256 |
|---|---|
| `report.json` | `6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a` |
| `reproduction.json` | `619294f35ca57705533f22df2890677525c5b610997ad5a20720becd0243f1b4` |
| `outcome_table.json` | `cdd4f29fa3920dc66a1f603e42284b1ca934eb433504031db99f72def0d6e4bc` |
| `stage.json` | `5b033fcae58e53e35a72f68af09139554c9a62eaa359bd87d317722c05df3cf6` |
| `completion.json` | `3ab2684460074436db63f5b23ff8e329f140afb9e37f49c4da24c494e958c0ed` |
| `SHA256SUMS.completion` | `6029600500002d6a75f656988b572d23b030af16df65fdcd49bbe35cc697bc31` |
| `completion-cotenancy.log` | `720ac8e27a4737256784a1ce615126a7d7c8e2a4d79d6fce1010e5fc0ec2753c` |
| `run/STOP.json` | `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| `run/SHA256SUMS` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` |
| `run/campaigns.json` | `277036900b09e8ab98b60c4416edeeeb6cc768b2c0e69f29ade47b00720e78cc` |
| `completion-attempt-20261210a/COMPLETION-STOP.json` | `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf` |
| `completion-attempt-20261210a/SHA256SUMS.completion` | `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` |
| `RECORD.md` | listed in `SHA256SUMS`; the manifest is `f95c3b4f…` |

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` base | `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c` |
| Queue `coord/coordinator` | `e18b02a990fbb57d062ea5461462da757f1b2998` |
| Report parent `coord/compute` | `065b7435471fb972389218f4c96f04b0aaa6bdfb` |
| Record branch | `99b8938ed9473b45abf53f9bc82a10eb9301b84a` |
| Review branch / file | `18ea58173c60af63dc0d4005ce3bc1009afa09b1` / `703d58e0b65ef6a33776cb73265374b84071335abeb831fd0a632dd79a8c9359` |
| Record `SHA256SUMS` | `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` |
| HPO outcome table | `cdd4f29fa3920dc66a1f603e42284b1ca934eb433504031db99f72def0d6e4bc` |
| Analysis output | `6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a` |
| Signed attempt-2 note | `13e3e8ab159087cb1418a6fa11d2fef69c42a7642a077de3a755aa6c27cbc77e` |
| Run code / analysis | `39914c8f54992549d3c06a017c118c7c2a8e6782` / `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| D.3a / D.3b tables | `85c28272…` / `81be8b5a…` |
| Frozen rev 7 / D.3b note | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` / `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |

## What happens next

1. **Coordinator.** The 03:45 card `e18b02a9` is already satisfied: `compute-20261211-round203` @ `99b8938e`
   force-adds the exact log and the clean-checkout `sha256sum -c SHA256SUMS` is 13/13 OK. Verify that tip and
   merge it to `main` as a merge commit (no squash), with the accepted review branch. Publication to `main` is
   the coordinator's. The four descriptive rows then become available to the writer with their denominators
   and unadjusted intervals; no p-value and no verdict.
2. **Compute queue after this task.** The only newer item on `origin/coord/coordinator` is the `e18b02a9`
   cotenancy-log card, already satisfied above. The next Compute item is the A4 Ada preflight, which is
   **blocked** on Local's Sweep 1 NaN + `openml_wdbc` reader fix and a new reviewed `code_commit`;
   `compute/20261211-01` theory diagnostics is
   carded **after** the A4 Ada steps. D.3c remains blocked; C1 waits on the T0 test/evaluation release;
   Gemma attempt 3 stays deferred.
3. **No new remote work.** The HPO-REF chain (stage, completion, analysis, record) is closed. The next round
   should fetch the queue again and check whether Local's A4 fix has produced a reviewed `code_commit`.

## Idle, running elsewhere, blocked

| Item | State |
|---|---|
| HPO-REF record assembly | **DONE** — record `99b8938e`, independent review ACCEPTED @ `18ea58173` |
| HPO-REF stage/completion/analysis | **DONE/PASS** — no live session, no compute Condor job |
| A4 Ada preflight | **blocked** — Local's Sweep 1 NaN + `openml_wdbc` reader fix, then a new reviewed `code_commit` |
| `compute/20261211-01` theory diagnostics | **blocked** — card places it after HPO completion and the A4 Ada steps |
| D.3c smoke | **blocked** — Local/Design units and signed engineering scope |
| C1 full analysis | **waits** on the T0 test/evaluation release |
| Gemma attempt 3 | **deferred** |
| deepthought | idle after the verification; no `tmux`, no `dwong` compute Condor job |
| TASL-2 / TASL-7 / Ada | not used this round; idle |

## Decided alone

Chose the record layout (completion receipts at the top level, the sealed manifest/STOP/campaigns under
`run/`, the preserved attempt-1 pair under `completion-attempt-20261210a/`); ran the sealed-manifest check in a
detached read-only session; force-added the exact `completion-cotenancy.log` after the review found it was
ignored; corrected the co-tenancy units and regenerated the record `SHA256SUMS`. Did not read a label, test or
evaluation partition; did not change code, a note, a pin, a table or a sealed file; did not touch another user's
process; did not push `main`.

## Worktree inspection

The assigned worktree stays on `compute-20261209-round155` (`b787b04b9`) with its earlier scratch; it holds
no un-pushed deliverable. This task was built in `.wt-r203` (record branch) and `.wt-report-203` (this report),
both from the stated bases; the record branch and the review branch are pushed.
