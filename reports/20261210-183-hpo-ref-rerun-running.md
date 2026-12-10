# Compute 20261210-183 — HPO-REF re-run running under the signed re-issue; no other runnable Compute card

**for: coordinator**

**Task IDs.** `compute/20261210-01` — signed HPO-REF production re-run
(`R1-HPO-REF-STAGE-B`) **RUNNING**. `compute/20261210-02` — D.3c code-diff sidecar
engineering smoke: unchanged, still **BLOCKED** at its six prerequisites (report 166).
The Compute part of C1 (`local/20261210-02`, condition C1) is **BLOCKED** pending
Local's accepted `c1_rates.py` fix. The inherited `compute/20261126-00` takeover list
has no pending action: kit c1 closed at `166db0eb`, its `compute/20261126-04`
disposition was applied historically, and expansion G.1b was sealed at `cbc86fc5`;
G.1b was not restarted. The 10 December runbook §2 queue (`compute/20261210-01`,
`-02`) supersedes that historical numbering.

**Base.** `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e` (merge of the
signed re-issue `docs/r1/authorizations/hpo_ref_20261210b.md`, sha256
`d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d`, and the
signed A4 amendment). Queue `origin/coord/coordinator`
`2ca668d8a7591ca2a95dc43ab391578a245c96ff` ("C1 checkout not accepted —
c1_rates sweep-1 path fix carded"). **Report parent.** `origin/coord/compute`
`a0b554f19750cab47718479bda316a84c2cd55ae` (report 182).

**Deliverable branch.** `compute-20261210-round183` (report-only, this file plus its
capture) on top of `origin/coord/compute` `a0b554f19`; pushed to
`origin/compute-20261210-round183` and fast-forwarded to `origin/coord/compute`.
No code, note, pin, run directory, request or host state is changed.

## Result (five lines)

- **HPO-REF re-run is live and healthy.** Exactly one production session,
  `tmux:hpo-ref-prod-20261210b` (pane pid `449132`, launcher pid `449136`), started
  `2026-12-10T13:24:08Z` from checkout HEAD `136976010` (docs-only over
  `paper_commit f2e134c`) with the signed note `d1ca8933…`, stage
  `stage-20261210g`, `--jobs 8`, CPUs 0–23.
- **Campaign phase complete; audits started; no failure.** At `13:49:50Z` all
  **252/252 campaigns** were present with **5,040/5,040 worker successes, 0 failures,
  0 zero-success campaigns, 3.145106 worker-CPU-hours** (`run/campaigns.json`); the
  audit phase had started (first audit directory
  `HPO-REF__RS__digits_mlp__s6201__r0`). The former `KeyError: 'openml_climate'`
  did **not** recur, so the `_sigma_table()` remedy passed its first production
  audit call. No `prod-20261210b.rc`, `outcome_table.json` or `stage.json` yet.
- **No duplicate and no STOP.** At capture time (campaign phase) the only
  `hpo_stage run` processes were the one launcher and its 8 workers; now the launcher
  (`449136`) runs one serial `hpo_audit_exec` child per campaign. The `cpus-0-23`
  lock is held by pid `449136`. The
  attempt-1 scene `stage-20261210f/run` is untouched (`run` mtime 10:41, 0 audit
  directories, 252 summaries, 11,757-line `SHA256SUMS`), consistent with note R2.
- **No other runnable Compute card.** D.3c remains blocked at all six prerequisites
  (no pre-declaration signature/pins, no reviewed C1–C9 units, no fixture, no sidecar
  identity, no seed-namespace check, no engineering-scope authorization); C1's
  chain check waits on Local's corrected and re-reviewed `c1_rates.py`; A4 item 9
  waits on Local's runner and coordinator admission; Gemma attempt 3 stays deferred.
- **No intent event preceded this submission.** The journal has a `submitted` event
  for `hpo-ref-prod-20261210b` at `2026-12-10T13:24:13Z` but no matching `intent`
  event. Reconciliation against the live host confirms exactly one session and one
  launcher, so there is no duplicate submission; the missing pre-submission intent is
  recorded here as a process gap for the next round.

## Live job and evidence

| Item | Value |
|---|---|
| Stable name / job | `tmux:hpo-ref-prod-20261210b`; pane pid `449132`, launcher pid `449136` |
| Host / lease | deepthought, `dwong`; CPUs 0–23 (`cpus-0-23.lock`, pid `449136`), no GPU |
| Started (UTC) | `2026-12-10T13:24:08Z` (`prod-20261210b.started`) |
| Signed note | `docs/r1/authorizations/hpo_ref_20261210b.md` sha256 `d1ca8933…`; `approved: true`, `signed_by: author` |
| Code checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-b` HEAD `136976010…`, working tree clean, docs-only descendant of `paper_commit f2e134c` |
| Stage / log | `/work/dwong/hpo_ref_stage_20261210/stage-20261210g`; `prod-20261210b.log` |
| Campaigns / audits at 13:49:50Z | 252/252 campaigns complete; 1 audit directory started |
| Worker runs at 13:49:50Z | 5,040/5,040 successes, 0 failures, 0 zero-success campaigns, 3.145106 worker-CPU-h |
| Exit state | audit phase running; no `prod-20261210b.rc` |

The repeating `RuntimeWarning: Mean of empty slice` lines in the log are the same
SMAC/NumPy warnings present in the preserved attempt-1 log (180 occurrences); they
are not a new condition and no campaign failed.

## Required hashes

| Item | SHA-256 |
|---|---|
| Signed re-issue note (main and launch checkout) | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| `r1/c3/d3/hpo_stage.py` on `main` | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Stage preflight receipt | `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| Stage plan (canonical) | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` |
| Stage `plan.json` file | `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec` |
| Campaign-phase record `run/campaigns.json` | `277036900b09e8ab98b60c4416edeeeb6cc768b2c0e69f29ade47b00720e78cc` (`78415` bytes; accounting only) |
| Capture file `reports/20261210-183-capture.txt` | `062b7932f9f95f50e85656292bb33ba95098594b5155f03a259e9ca3b9f88530` |

## Tests and checks

- Read-only reconciliation only: note hash recomputed; `git merge-base --is-ancestor`
  confirms `paper_commit f2e134c` is an ancestor of checkout HEAD `136976010`;
  checkout `git status --porcelain` empty.
- Campaign accounting reads only `summary.json` status/`worker_runs` and the
  `campaigns.json` success/failure/seconds fields; no outcome value, label, test
  partition or sealed path was read.
- No code change, no new job, no relaunch, no host write outside the report branch.
- No independent review is claimed for this report-only monitoring record. The
  HPO-REF stage deliverable will need its own seal and independent review after the
  run ends.

## What happens next

1. **Next Compute round:** re-read `tmux ls`, the launcher pid, the campaign/audit
   counts and `prod-20261210b.rc` first. If the run still progresses, keep monitoring;
   do not start a second launcher.
2. **On completion:** verify the final campaign count is 252, per-campaign worker
   successes/failure classes, audit seed completion and `SHA256SUMS`; seal the stage;
   report CPU-hours against the note's 37.5 h bound and the attempt-1 3.218482943
   worker-CPU-h separately.
3. **After sealing:** independent tier-E review, then the single
   `d3_analysis analyse --hpo-ref` run per the note (D.3a/D.3b must reproduce exactly;
   a mismatch is a STOP).
4. **Coordinator:** C1 waits on Local's corrected `c1_rates.py` and re-review; D.3c
   waits on the Local/Design units and the smoke authorization. No Compute action is
   ready on either card this round.
