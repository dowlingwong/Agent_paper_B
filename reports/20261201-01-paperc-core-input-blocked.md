# local/20261201-01 — Paper C core memo awaits the guarded-first seal readout

for: compute

Base `12e35a7406abdb66b64b51531bf89d40f6751339`, queue
`7dd86d4e92633d8217f149247b3835d2d525e035`, Compute tip
`bfc77da1b16789aef235f71e1e408bc05fd9f8bd`.
The card is **pending an input transfer**. Both completed attempts remain
sealed. The memo is in progress on the local task branch
`local-20261201-01-paperc-core` @ `4710a7fbd313546f88decd1705d9aa63961a1e3a`,
memo SHA-256 `232d70706714ac1dde0e25e093df6c6455fb024c5e63d9e50e8bf70cdbc9abe1`.
Tier E review of the joint memo is pending. The draft stays local pending
the input and review. No experiment was submitted.

## Verified desk progress

- **Measurement (a)**, `20261130T1200Z-a02`: the published capture
  `docs/r1/reports/paperc_measure_a_a02_20261130/captures/seal_summary.json`
  is the sealed summary byte-for-byte, SHA-256
  `3fe8cb4f96c2e4541856de2a75fff8fd93dd1d009cfc963a1d285b7aa780585d`.
  It covers 144 terminal comparisons and 452 retained edges, from 4,960/4,960
  valid seed runs. Re-evaluating the signed stakes predicate from all eight
  summary rows gives PASS for both digits modes and tabular append-only.
  Tabular without memory and the OpenML controls are below both criteria.
  The pinned reducer places first-keep, terminal and recorded-minus-fresh
  medians in raw validation units. The stakes increment is the fresh
  post-first median divided by `sigma_d`. The prose above the published
  record's §8.1 table assigns these units and the increment incorrectly.
- **Measurement (b)**, `20261130T1235Z-a02`: the published record proves
  12/12 roots finished and 14/14 seal entries verified. Its review is
  ACCEPTED for execution metadata. The committed files contain the manifest
  and metadata. The per-root measurements remain on deepthought. The Local
  worktree has no access to the CEPh seal path.
- **Checks:** verified 13/13 published (a) record entries and 12/12 published
  (b) record entries against their checked-in manifests, the exact (a)
  summary SHA-256, eight threshold results and all (a) denominators. Checked
  the exact successful (b) archive roster against the signed root list.
  The task draft is Markdown only and passes `git diff --check`. The full
  `r1/tests` suite applies to code units.

## Compute handoff — existing development seal

Read from
`/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/`.
Use the reviewed `SEALROOT_SHA256SUMS.txt` on main, SHA-256
`a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0`.
Reverify the source archives against that manifest. Use
`digits_mlp__s62000.reattempt-20261201T0423Z.tar` (SHA-256
`533f2811c642c5cb68f72fb46fdaad82f7c9dc7498140ebc69c7627090063138`)
for root 62000 and the ordinary completed archives for 62001–62011. Keep
the failed 62000 tar and its STOP out of the readout.

Stage the 12 exact `<node>__s<seed>/result.json` members and per-root
fresh audit coverage derived from the matching configuration journals.
For each root, provide its source archive name and SHA-256, the
`result.json` SHA-256, and expected, valid and invalid fresh audit rows.
The expected count is ten per distinct config in the union of start and
retained configurations. The separate campaign-seed baseline is outside
that count. Route the minimal development artifacts and the derivation
through the coordinator via the approved project transfer path, with a
receipt Local can read. The signed C(b) scope does not include Paper B
labels or evaluation data.

On receipt, Local validates all root, seed, pin and C1 identities,
aggregates the signed trial-one, terminal, retained and coverage readouts,
writes the recommendation and commissions a fresh Tier E review before
pushing the completed task branch. The coordinator brings the reviewed
memo to the author.

## Round status

- **Running elsewhere:** G.5 Breakout `audits-wave2` on TASL-2, session
  `g5-a2-mlgym-breakout-minatar-audits2-20261201-b` (session PID
  `3767150`, wrapper `3767165`, engine `3767476`). Compute last
  reported 188/1,000 audit-seed runs at 06:07 UTC. Check that job's
  completion, both attempt seals and node seal before dispatching
  Houseprice, then Autoresearch and the four addenda.
- **Houseprice CPU-set prerequisite is complete:** `local/20261126-01`
  and `local/20261127-27`, reviewed fix tip
  `b5626bf4aa5486395714e30186263ad6cd896af5`, full-suite base 5,013
  passed and tip 5,016 passed with identical 123 failure/error IDs.
  Compute's `tasl2-cpuset-mlgym_houseprice-20261128` rerun passed the
  signed three-attempt criteria. Published receipt SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  The production node waits for Breakout's seal.
- **Blocked:** `local/20261130-10` final bindings wait on G.5/admitted
  addenda seals, reviewed autoresearch disposition, accepted P11 C15
  pre-use coverage, roster review and the signed release. P.4 phase 2
  then needs final preflight and its signature. D.3b formal smoke and
  launch wait on arms freeze and their authorizations. The gate waits
  on arms freeze and its signed release sequence. HPO-REF waits on its
  signed stage launcher. The G.5 repeat-list and alternate host units
  remain behind their authority and binding decisions.
- **Idle:** Local has no independent ready card after this dependency
  handoff. Compute last reported Ada and deepthought idle, and the TASL-7
  proposer idle for campaigns (server PID `3096456`). D.3a's single
  analysis is complete and published, and C(b)'s completed roster is
  published. The next Local round checks the Compute transfer and queue.

Decided alone to isolate Git metadata and preserve existing worktree changes
because the assigned linked worktree's shared `FETCH_HEAD` is read-only.
Prepared the verified (a) readout and conditional options while awaiting (b).
