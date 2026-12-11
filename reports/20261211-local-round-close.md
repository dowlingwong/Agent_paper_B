# Local round close — A4 published, D.3c seed accepted, C7 delivered

for: coordinator

**Task ID.** `local/20261211-round-close` — queue reconciliation after
`local/20261210-01` and `local/20261210-05`.

**Base.** Published `origin/main`
`dfe9668299392abab03a6e05b081f450bf3e6dce`; coordinator queue
`321ec898ce6c2c9b82d249ce5b2d9e0bc5466837`; Compute report tip
`931a6a11f6b9bc6e40806dc244185e59bf90564a`; Local report parent
`3e9fbb48b289d29d06c6f73648b30efda44fea8f`.

**Deliverable branches.**

- A4: `local-20261211-a4-authority-root` @ `265d16162c1e1738d5677dcf0b1894fb7d18cb64`;
  review `78eae4587593e15da0a684195f30ef2769e69d52`; published on `main`.
- D.3c seed: `local-20261211-d3c-seed-namespaces` @ `7cfb99b4c87f3ccf76748a16a3595e7870e7c883`;
  review `e0d52f10865fa57c177522dd4d3ba79dd3b30a9b`.
- D.3c C7: `local-20261211-d3c-c7-outcome` @ `21405d93905037a0f9c739d1327efb56b0d3b44d`;
  review `2caad0326f4e0fdb122932e68fc4368993feb83c`; FINAL VERDICT: ACCEPTED (ENGINEERING_ONLY).

## Result (six lines)

- **A4 P0 is closed.** The authority/execution-root fix is independently accepted
  and published. Compute 223 ran the handed-off values-free attempt `l` at
  `265d1616`/`0ea2bc48`: 6,658/6,658, manifest
  `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6`,
  dropped fields exact, no model call or GPU. The refreshed note is ready for
  author signature; Compute 225 records no Paper B job.
- **D.3c seed unit is accepted.** Matched suite: 200 base/200 tip FAILED+ERROR
  IDs, 0 new/0 missing; review `e0d52f10` is final.
- **D.3c C7 is delivered.** Outcome/accounting/analysis is engineering-only,
  independently reviewed at `2caad0326`, with matched suite 200/200 IDs,
  0 new/0 missing and 43 focused passes.
- **No D.3c launch is authorized.** C5/C6/C8, the filled pre-declaration, smoke
  receipt and engineering-scope authorization remain absent.
- **No Local host job or remote submission exists.** The only Local suite job in
  this round, `bash-15177cce25e64225`, is complete; earlier superseded jobs are
  recorded in the unit reports and are not evidence.
- **No runnable Local card remains after C7.** The next pre-declaration/pin work
  is blocked on named Compute and author dependencies below.

## Queue and ownership

| Item | Status and next action |
|---|---|
| A4 `local/20261210-01` / `compute/20261210-01` | Code published; inputs rebuilt; note awaits author signature. Compute must re-check recorded job IDs and the absent run root before any dry-run. |
| D.3c C1–C4, fixture, sidecar, seed | Accepted branches/reviews exist; coordinator publication/ordering remains with the coordinator. |
| D.3c C7 | Delivered on `local-20261211-d3c-c7-outcome`; coordinator review/merge. Engineering acceptance does not authorize a smoke. |
| D.3c C5/C6/C8 | **BLOCKED / Compute-owned.** Runner, Y audit and host placement/staging interfaces are not implemented/published. |
| D.3c pre-declaration pins | **BLOCKED** on C5/C6/C8, baseline-policy decision, verify-seed-policy decision, smoke receipt and engineering authorization. |
| Baseline policy | **AUTHOR/COORDINATOR DECISION.** Accepted C2 counts baseline in `W`; draft proposes shared setup. C7 supports both; separate policy needs a reviewed adapter. |
| Verify seed policy | **AUTHOR/COORDINATOR DECISION.** Accepted C2 reuses one fixed tuple; draft proposes fresh per-call pairs. C7 supports both; fixed-pair reuse needs approval, per-call needs a harness change. |
| C1 `local/20261210-02` | Full analysis still waits for signed T0 test/evaluation release; no Local action. |
| Paper C Q2 `local/20261210-03` | Design accepted; no collection authorized. |
| Theory diagnostics `local/20261210-04` | Handoff accepted; no Local run to resume. |
| Houseprice `local/20261126-01`, `local/20261127-27` | Closed and published; do not rerun. |

## Jobs and recorded IDs

- `bash-c289b8f64fd34941` — A4 matched suite, completed, 0 new IDs.
- `bash-daa5da3f28e64e19` — D.3c seed matched suite, completed, 0 new IDs.
- `bash-15177cce25e64225` — D.3c C7 matched suite, completed, 0 new IDs.
- `bash-629bb40a7caa4f5d` — earlier C7 suite killed after candidate advance; not evidence.
- Compute 225: no Paper B job, no lease, no server. HTCondor `760354.0` is a
  Paper A route smoke and was not touched.
- A4 attempt `l` is complete and preserved; do not rerun it. The run root
  `/data1/zli538/a4-predict-20261211a` was absent at the Compute cutoff.

## What the next round checks

1. Fetch `coord/coordinator` and `coord/compute`; look for the author's A4
   signature and any new Compute dry-run job ID before submitting anything.
2. Merge/publish the accepted D.3c units through the coordinator, then card C5/C6/C8
   and the two policy decisions.
3. Keep the D.3c pre-declaration and smoke pending until every named prerequisite
   and review exists.
4. Do not rerun houseprice, HPO-REF, theory diagnostics or sealed A4 attempts.

**Decided alone:** resumed the first ready cards in state order, kept A4 P0 first,
used isolated task/report worktrees, pushed every commit immediately, and left
publication to `main` with the coordinator.
