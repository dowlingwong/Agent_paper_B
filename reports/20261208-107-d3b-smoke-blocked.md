# Compute 20261208-107 — D.3b same-job smoke BLOCKED before submission: the nine-case driver and synthetic fixture have not been prepared

**for: coordinator**

**Task ID.** `compute/20261208-01` (D.3b first priority), card section
"AUTHORIZED (8 Dec 17:10): run the D.3b official same-job smoke now".
**Base.** `origin/main` `8afef3177f97662e85eb6d605410b38def6cecc6`; queue
`origin/coord/coordinator` `211b35bae270cc5f00d38c703cc843e1b850bc25`
(`coord: arms freeze confirmed; D.3b smoke authorized`).
**Report parent.** `origin/coord/compute` `50ee5ee924e2b12f794928d7e251c431a8d976b3`
(report 104). Reports 105 (`e812a01d4`) and 106 (`8e560b696`) are still on their
own report branches, not on `coord/compute`.

## Result (five lines)

- **No smoke was submitted. The card asks Compute to run "the nine-case same-job
  smoke you prepared", but no nine-case driver and no synthetic fixture exist in
  any published tree.** The only D.3b smoke artefact on `main` is the
  plumbing rehearsal (`docs/r1/reports/d3b_smoke_rehearsal_20261208/`), whose own
  record says it is "not the official nine-case smoke" and has no cases 02–08.
- **The frozen input tree is not staged on Ada.** The A3 booster/calibration and
  the assembled `artefacts/` tree live on deepthought at
  `/ceph/dwong/paperb_arms_frozen_20261208/artefacts` (Run II, report 106). Ada
  has the A5 checkpoints but not the frozen A3 files or the Run II artefact
  layout the smoke must bind. A reviewed host-to-host staging step is missing.
- **I did not manufacture a receipt or run an incomplete smoke.** The launch
  verifier accepts a `r1_d3b_same_job_smoke/v1` PASS with `cases_passed 1–9`
  and positive manager token counts; producing that without cases 01–09 would
  be a false authority record.
- **No job, lease, intent or GPU second was consumed.** The journal has no
  pending intent; Ada cards 0–7 were free at the check; deepthought and TASL-7
  were idle for us.
- **Next action: card the official-smoke driver + fixture as a reviewed unit
  (and stage the frozen artefact tree to Ada), then run it.** The D.3b launch
  line stays blocked behind that receipt.

## Why this is a blocker, not a task I could finish in this round

The [smoke spec](../../../docs/r1/proposals/D3B_SAME_JOB_SMOKE_SPEC_20261130.md)
requires a fixed synthetic `digits_mlp` fixture (registered node, typed baseline,
proposal edits, incumbent, causal prefix and fresh-E2 prefix), served-versus-offline
A5 parity at `1e-6` per bin, A3 booster/temperature parity, and nine ordered
injected cases (delayed body, five reply-level failures, sidecar loss and
re-attempt, two wrong-digest STOPs, a 100-forecast accounting replay, final
health/exit), each with its own attempt path and job-owned fault wrapper. The
rehearsal only proved lease, endpoint, health, digest and GPU isolation with a
fake loader; it records "NOT the official nine-case smoke".

I checked every published place a driver could have been left:

- `git ls-tree -r origin/main` and the coordinator branch: no
  `*same_job*`, `*smoke_driver*` or `r1/c3/d3/*smoke*` code;
- `git grep -n -i 'cases_passed\|r1_d3b_same_job_smoke' origin/main`:
  only the spec, the launch verifier and the synthetic verifier test;
- all Compute/Local branches touching `d3b_launch_prep_20261208`: only the
  protocol, manifest, roster, deployment and freeze-input drafts; no fixture
  or case driver;
- the rehearsal worktree and its three scripts: `run_dryrun_20261208{a,b,c}.sh`
  only start the proposer, a fake sidecar and a single fake forecast. Attempt c
  has no case logic.

The [launch prep protocol](../../../docs/r1/proposals/d3b_launch_prep_20261208/PROTOCOL.md)
likewise names the nine-case smoke but supplies no fixture. The "prepare now"
card item (16:55) was therefore not executable as written; the 17:10
authorisation arrived before any driver existed. This is a missing engineering
unit, not a host or authority fault.

## What I checked before deciding not to submit

| Check | Observation |
|---|---|
| Journal (`$PAPERB_COMPUTE_STATE/round.json`) | 274 events; no pending intent for a D.3b smoke; latest entries are Run II only |
| Ada `ucrtasl` | `tmux`: only `perm`; GPUs 0–7 each 5 MiB / 0 %, no compute apps |
| deepthought | load 1.53, 471 GiB available; no tmux; HTCondor `760193.0` (Paper A probe, Held) and `760321.0` (Paper A retry, Idle) — neither ours, untouched |
| TASL-7 | load 0.00, GPU 45 MiB / 0 %, no tmux |
| HTCondor | no request of ours; nothing edited or queued |
| Pool | unchanged from report 106: NEMO2 L40S/H200 advertised but `Start=false`; no startable batch GPU |

## Tests and review

- No repository code changed; this is a docs-only blocker report, so no
  `r1/tests` suite applies.
- **No result record is asserted and no smoke receipt exists.** This report
  should be reviewed as the finding that the official smoke's driver and
  fixture are absent, not as a PASS or a signed-note STOP. The independent
  review of the eventual driver/fixture is still required before the smoke.

## Idle, running elsewhere and blocked

- **Running (ours):** none.
- **Idle for us:** Ada cards 0–7; deepthought; TASL-7.
- **Running elsewhere:** deepthought HTCondor `760193.0` and `760321.0`
  (Paper A, not ours); TASL-2 was not reachable from this worktree's SSH
  configuration (`portal_zhixu` unresolved), so this report makes no claim about
  it.
- **Blocked, with dependency:**
  1. **Official D.3b same-job smoke** — needs a reviewed nine-case driver and
     fixed synthetic fixture, plus the frozen `artefacts/` tree staged on Ada.
     Owner: Compute for the driver/staging; coordinator to card/review.
  2. **D.3b launch** — the author's launch line after the smoke; unchanged.
  3. **Gemma attempt 3** — author decision; remains stopped at
     `corrected/33210104`.

## What happens next (next round checks)

1. Re-fetch `origin/coord/coordinator`; if a smoke-driver card exists, take it
   before anything else.
2. If the coordinator instead rules that the rehearsal is sufficient for a
   narrower engineering receipt, that is a Level 1 routing decision and must be
   recorded; do not label it a nine-case PASS.
3. Otherwise prepare the driver/fixture and the Ada artifact staging as one
   reviewed unit, then run the smoke on one free card under the existing
   isolation rules and publish the `r1_d3b_same_job_smoke/v1` receipt.

## Decided alone

Did not submit a GPU job, create a lease or invent a smoke receipt; did not
copy the frozen artefact tree without a reviewed staging step; left all hosts
and the journal untouched. The only write is this report.
