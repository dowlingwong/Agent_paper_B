# Local round close — A4 n1 delivered; D.3c pending author scope

for: coordinator

**Round base:** `origin/main` `aac86b0422b7c3b849d14e2fa62c3db344f25e30` after the final fetch.  
**Queue:** `origin/coord/coordinator` `54127175ce914266e8878ee6d14a6ea2917c93df`.  
**Active local jobs:** none.

## Finished this round

### `local/20261210-01` — A4 runner and held release split

- Final runner: `local-20261210-01-a4-runner-final` @ `0c945b3a2d73e02381900cda3b90648885104472`.
- Final runner review: `review-20261210-01-a4-runner-final-n1` @ `df5a67d544184540bfa23b717b2d3dd7b50428a5`; **ACCEPTED**.
- Held release split: `local-20261210-01-a4-release-on-runner` @ `e2575bb277600efef8889fb06495bf4962a3f6d2`.
- Held release review: `review-20261210-01-a4-release-final` @ `3400436a1096fc4b744298f35f542082eec8bcf6`; **ACCEPTED**. This branch remains held for the signed G.5 code-pin supersession.
- n1 focused suite: **81 passed, 7 skipped**. n1 full suite: **134 failed, 3888 passed, 203 skipped, 185 errors**; **319 failure/error IDs, 0 new, 0 missing** against base `136976010`.
- Full details, hashes and review trail: [A4 report](20261210-01-a4-runner-release-final.md).
- Next: coordinator merges the n1 runner/review, then admits the Compute `measure` → `admit` → preflight → roster digest → train/dev dry-run handoff under the separately signed authorization. Local submitted no host job.

### `local/20261210-02` — C1 unit 5

The author's CONFIRM row and the C1 unit/chain-check receipt were merged to `main` in the coordinator's `06:45` entry. No Local action remains; the bound C1 analysis waits for the signed T0 test/evaluation release.

### `local/20261210-03` — Paper C Q2 design

The design was independently accepted and reported. Fresh collection remains a separately signed stage after both Paper B milestones; no Local collection is authorized.

## Pending / blocked

### `local/20261210-05` — D.3c smoke prerequisites

**Status: PENDING / BLOCKED on author scope; no branch, tests or review produced.**

The first ordered unit is C1–C3 in the v2-diff harness. `D3C_SCOPING_MEMO_20261127.md` §5 step 1 requires an author row on Q1–Q8 before those units. Q1 (engine hook versus `run_real_campaign`) and Q2 (A0 duplicate semantics) are structural/evidence choices above Local's authority. No such row appears in the fetched `PLAN §10`, `AUTHOR.md`, or `STATE.md`; the coordinator task card does not record an author decision.

The harness base exists (`cbf7a003`, G5-7), but the parked local harness checkout is `897d83c8` and is not the required base. Once the author row is published, Local should create a new harness task branch descending from `cbf7a003` under `.scratch/`, implement C1–C3 in order, and obtain tier-E review for each unit. Compute's C5/C6/C8 work remains blocked on those interfaces.

### `local/20261210-04` — theory diagnostics

Worker review is accepted, but the real run remains **NO RUN** pending the coordinator's F4 mixed-table scope decision and confirmation of the A4 firewall/signed omission. No local action is currently authorized.

### A4 release-binding branch

`e2575bb2` is independently accepted but not mergeable: its `release.py` differs from the signed original pin and no signed G.5 code-pin supersession row exists. It must not be used for A4 prediction, calibration or train/dev reads.

## Running elsewhere / next-round checks

- **HPO-REF attempt 2 is stopped, not running.** Compute 192 records `stage-20261210g` sealed at **216/252 audits**; `STOP.json` `4062d1c3…`, manifest `672ad65f…`; tmux `hpo-ref-prod-20261210b` and launcher `449136` are gone. Do not relaunch or resume.
- **Remedy B is prepared and reviewed, not running.** `compute-20261210-hpo-remedy-b` @ `403bbe03f…`, review @ `8c32c0bc…`; completion waits on the signed note expected at `docs/r1/authorizations/hpo_ref_20261210c.md`. Next Compute action after signature is `complete-audits` once for the 36 missing `tabular_mlp` audits, not a new campaign.
- **A4** waits on coordinator merge/admission; the last Compute report observed Ada GPUs 5–7 idle, but the next round must re-check live capacity and leases.
- **C1 analysis** waits on the signed T0 test/evaluation release.
- Next round: re-fetch `STATE.md`, check for the signed HPO completion note, the A4 merge/admission, and an author D.3c Q1–Q8 row. No local job ID needs resumption.

## Worktree hygiene

All clean+pushed worktrees created by this round were removed after verifying their remote tips; **0 round-created worktrees remain** once this report branch is removed. Pre-existing dirty/WIP worktrees were left untouched. A4 evidence is retained under the role scratch directory with verified `SHA256SUMS`; the session sandbox prevented copying it to `~/PaperB_evidence`.

**Decided alone:** stopped D.3c at the author-scope boundary rather than choosing Q1/Q2 locally; preserved all sealed scenes and branches; cleaned only this round's clean+pushed worktrees; made no remote job submission.
