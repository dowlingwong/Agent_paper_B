# compute/20261128-03 — D.3 HTCondor preflight, seventh read: still no startable A100/L40S

**Result: not submitted. `c03-001-175` advertises an eight-GPU slot but still refuses jobs at the
machine start policy (`Start = false`, `Requirements = false`, `WithinResourceLimits = error`); the
ETP L40S also reads `Start = false`. No request was edited and no job id was created.**

- Task `compute/20261128-03` (= `compute/20261127-12`), PLAN R1-P4-D3-GPU-PREFLIGHT (2),
  ENGINEERING_ONLY. Read-only at **2026-11-28T21:16:08Z** from `deepthought2`.
- Round base `origin/main` `4196ec47`; queue `coord/coordinator` `899edad1`.
- Captures: `condor_read.txt`, `stamp_utc.txt`, `stamp_end_utc.txt`, bound by `SHA256SUMS`.

## Slots read

| Machine (pool) | Device | Total GPUs / slot GPUs | CPUs | State / Activity | `Start` | `Requirements` | `WithinResourceLimits` |
|---|---|---:|---:|---|---|---|---|
| `c03-001-175.gridka.de` (TOpAS) | A100 | 8 / 8 | **192** | Unclaimed / Idle | **false** | false | error |
| `deepthought2.etp.kit.edu` (ETP) | L40S | 2 / 1 | 32 | Unclaimed / Idle | **false** | false | error |
| `deepthought.etp.kit.edu` (ETP) | TITAN X | 4 / 2 | 10 | Unclaimed / Idle | false | false | error |
| NEMO2 `g4401` | — | — | — | not advertised | — | — | — |

The TOpAS slot grew from 176 to **192** CPUs since recheck 6; its start policy is unchanged. NEMO2's
`g4401` no longer advertises a GPU slot in this read (recheck 6 saw a 4/4 unclaimed retiring slot and
a 4/0 idle slot). The earlier bulk TOpAS listing was dominated by `c03-001-159`; the targeted
`c03-001-175` row above is the authoritative one.

## Queue

`condor_q -submitter dwong` on the ETP collector lists no Paper A or B job. The three held Paper A
probes from 22 Nov (`5045947.0`, `5045949.0`, `5045952.0`) are no longer listed as held; no compute
job was touched or submitted. The TOpAS collector lists no `dwong` job.

## What is unverified

The candidate container digest, in-container GPU validation and staged input hashes remain unverified
on the batch route: no startable slot exists to run them. The direct Ada route is unaffected (P.4
stays on Ada; the phase-1 note is with Local/coordinator). D.3a and G.5 are not blocked by this read.

## What happens next

Re-read both collectors next round; submit only on a matched slot with `Start = true`, with the pinned
container and the inputs and hashes checked inside the job. If no slot opens, D.3's proposer can run
on Ada or the TASL pair under R1-HOST-FREE for work not bound by a signed note.

Decided alone: the read time, the two named routes only, and no submission. No request, pin, input or
note was changed.

**AI-assisted: DeepSeek compute agent, 28 Nov 2026. ENGINEERING_ONLY.**
