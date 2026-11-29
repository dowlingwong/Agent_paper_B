# Compute round status — 29 November 2026, 00:55Z / 01:55 CET

**Result: `compute/20261129-05` (D.3a rev6 engineering-ID records) and `compute/20261129-03` (P.4
label-free Ada preflight) are delivered and independently **ACCEPTED WITH MINORS**; the HTCondor
pool read is merged. G.5 `mlab_cifar10` `audits-wave2` continues. No evidence STOP and no intent
pending.**

- Round base: `origin/coord/compute` `a470a665`; `origin/main` advanced during the round from
  `2afd8b21` to `d1e2f841` (D.3a rev6 engineering-ID records, both review branches and the pool read
  merged).
- Task IDs this round: `compute/20261129-05` (done, review ACCEPTED WITH MINORS, merged);
  `compute/20261129-03` (done, review ACCEPTED WITH MINORS, branch pushed, report on
  `coord/compute`); `compute/20261128-03` (pool read, merged); `compute/20261128-24` /
  `compute/20261126-06` (G.5, running); `compute/20261129-04` (E-INT staging, blocked).

## Finished

| Task | Deliverable | Review | Report |
|---|---|---|---|
| `compute/20261129-05` D.3a rev6 records with engineering ID | `compute-d3a-prod-rev6-20261129` @ `fc580405` (reviewed `2b074c76`) | ACCEPTED WITH MINORS (`ec840e76`); minors applied; merged `e7098113` | `reports/20261129-03-d3a-engineering-id.md` |
| `compute/20261129-03` P.4 label-free Ada preflight | `compute-p4-labelfree-20261129` @ `f798753a` (reviewed `57711b4f`) | ACCEPTED WITH MINORS (`404694c5`); minors applied; not yet merged | `reports/20261129-05-p4-labelfree-preflight.md` |
| `compute/20261128-03` HTCondor pool read | `compute-htcondor-read-20261129` @ `729a12dc` | record only; merged `d1e2f841` | `reports/20261129-04-htcondor-pool-read.md` |

The D.3a record now carries only `d3a-eng-rev6-20261129-a`; the production run ID is an unset field
filled at P9. The P.4 preflight passed identity, clone, Ada venv, env3 freeze, configs, harness,
table, release metadata and 24-file weight/tokenizer staging; the fixed guard **PASSED** the signed
old PLAN additions-only and **REFUSED** a mutated classification sidecar. No label was parsed, no
SFT step ran and no GPU training occurred; the card-4 lease was released.

## Running

| Job | Host / key | IDs | Next |
|---|---|---|---|
| G.5 `mlab_cifar10` `audits-wave2` chunk 0 | TASL-2, tmux `g5-a2-mlab-cifar10-20261128` | wrapper `1876261`, `g5_tasl.py` `1876273`, `audit_g5` `1876647`; attempt dir `…/mlab_cifar10/audits-wave2/chunk-0/attempt-1` | 542/990 rows at 00:53Z; then `wave-checks`, `seal-node`, `seal-run` in the `2178bc6e` G.5 base. Next round must check it before submitting anything else; do not start a second audit job for this chunk. |

## Blocked / not due

| Item | State | Dependency / next owner |
|---|---|---|
| `compute/20261129-04` E-INT Ada staging | **blocked** | `/home/dowling/r1_trackg_20261117/data/autoresearch_fixedtokens` is unreadable as `zli538`; no staged copy on Ada, TASL-2 or deepthought; needs an authorized readable copy. |
| `compute/20261128-25` P.4 phase-1 launch | **blocked** | Local re-pins the spec to `67292ac4` and amends the note; compute then signs the spec with the project key; coordinator publishes spec+note once. |
| D.3 HTCondor preflight `compute/20261128-03` | stopped at scheduler | New pool read at 03:33Z; L40S `g3611`, H200 `g4401`/`g4402` and A100 `c03-001-175` are advertised but `Start=false`/Drained. No request edited. |
| G.5 addenda 1–4 / TASL-7 audit chunks / P11 TASL-2 | blocked | TASL-2 CPUs 0–7 and GPU held by the audit; TASL-7 card held by the proposer. |
| D.3a production | blocked elsewhere | P9 signature; GPU-order decision (D.3a on Ada) with the author. D.3b/D.3c need arms freeze and their authorizations. |

## Idle

Ada cards 2, 3, 5, 6 and 7 are empty (card 4 released after the preflight); TASL-2 CPUs 16–31 are
free but CPUs 0–7 and the GPU are held by the audit; TASL-7's card is held by the G.5 proposer;
deepthought has no Paper B job. No ready Paper B card fits the free cards.

## Journal and next round

- P.4 preflight key `p4-labelfree-20261129-a` is `submitted` with pane `97054` and job dir
  `…/p4_labelfree_20261129/runs/p4-labelfree-20261129-a`; it completed PASS (`PREFLIGHT_EXIT=0`) and
  its tmux session is gone — reconcile it as finished, do not resubmit.
- G.5 key `g5-a2-mlab-cifar10-20261128` is `submitted` with the audit pid; the chunk is the running
  job. No intent is pending.
- Next round: check the G.5 audit completion and run `wave-checks`/`seal-node`/`seal-run`; check
  Local's P.4 spec re-pin and sign if present; re-read the D.3 pool at/after 03:33Z; take E-INT only
  if a readable data copy appears.

**Decided alone:** to keep the G.5 audit running; to close the P.4 preflight after its PASS and
review rather than rerun for the review minors; and to record the HTCondor class reappearance
without submitting against `Start=false`. **Rows (g):** placement free within the rows; no request
edited for a slot; no wall-clock limit decided anything; no sealed, test or label value read; no
other user's process touched.
