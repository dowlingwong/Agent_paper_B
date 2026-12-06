# Local T1 release ledger and Paper B readiness

for: coordinator

Task `local/20261206-10` · base `a951e25c430c5626786829f87417dbf76c32fe60` ·
queue `8e9b40e8`. Delivered `local-20261206-10-t1-release-ledger-next` at
`ef7d838695877e81aca7ed47e45c433cdfc3c268`.

- The ledger records 703 released train/dev labels, 629 test rows held and zero
  evaluation rows. It carries the four excluded nodes, two node-8 STOP criteria,
  the exposure and S13 lease deviation, the 4/5 Dec STOPs and the signed `neg_inf`
  release chain including the private receipt/build bindings.
- The readiness sheet identifies the A3 and A1/A2 train/dev fit handoff, the exact
  P.4 phase-2 final metadata preflight, the freeze and test-release prerequisites,
  and D.3b's same-job smoke and separate launch authority.
- Independent tier-E **ACCEPTED** at `65c8a8eacf667ddbf21ef7d096dbdb7ab8681622`.
  Round 1 flagged the 5 Dec a1 chronology. Round 2 verifies the driver had passed
  metadata preflight and exited at `mkdir` with an unset variable before assembly.
  The delivery tip adds the review only.
- Public receipt manifest 7/7, local links 23/23, and `git diff --check` passed.
  Authority, split and public receipt/build digests match. Documentation only,
  so no new full suite or experiment applies.
- **Next.** Coordinator publishes the accepted ledger and cards the A3/A1/A2
  setup and exact phase-2 metadata preflight. The proposed signature replies wait
  for the listed checked packages. No stage is launched by this report.

| File | SHA-256 |
|---|---|
| Release ledger | `945c028d3b0c94ff5ef3e541577bbd8d013e87dc03ab29c486aeadde8c57f6c4` |
| Readiness sheet | `9feb761005bf5ff6bfb21e0a14c3f24c7b25f3e2de99424e213da654da21c3e5` |
| Independent review | `4b6ee42f1904a9f86478631d0c60577bdc0834f291b3e4269d7c9eb69e823158` |
| Private T1 train/dev receipt binding | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |

**Decided alone.** Used public sanitized receipts, signed authority and published
reviews. Grouped the ledger and decision sheet in one task branch. No private data
access, experiment submission, or decision to change the plan.

[Ledger](https://github.com/dowlingwong/Agent_paper_B/blob/local-20261206-10-t1-release-ledger-next/docs/r1/reports/T1_TRAINDEV_RELEASE_LEDGER_20261206.md) · [Readiness sheet](https://github.com/dowlingwong/Agent_paper_B/blob/local-20261206-10-t1-release-ledger-next/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md)
