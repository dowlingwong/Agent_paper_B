# Independent worker review of budget pilot revision 3 policy

Task local/20261213-18. Base `e4b789278715efac10a96cf66f7ba146ca16820c`.
Candidate `4816657ff1e354bddb7e6a9f844e6500919936f0`.
Design `a357cdadb960865e754944057cf8cfeaf48b563a`, revision 3.

**CHANGES REQUIRED.** This review covers the desk predicates. Live scheduler
integration, actual admission and launch remain blocked on separate approvals.

The candidate's fixture matches lines 27–76 of the unsigned declaration byte
for byte. The validator checks the literal coordinator signer, UTC timestamp,
21 variable bindings, current row projection, reviewed payload and signed
digest. Its trust boundary requires independently authenticated bindings,
review verdict and current PLAN. The 47 focused tests passed in 2.64 seconds
under gate-prep-venv with harness9b. The full suite is separate.

## B1. Replaying a retry can bypass the unresolved first-attempt guard

Using the synthetic policy fixtures, I supplied the following intent order
to admit with two lanes and five unpaid GPU milliseconds.

| Index | Physical attempt | Current outcome |
|---|---|---|
| 0 | 0 | running |
| 1 | 0 | device_loss |
| 1 | 1 | complete |

The checker admitted root 2. The earlier first outcome is still unresolved,
so this retry could never have been valid. Require the same ordering test
when replaying prior retries and when proposing a new retry. Add a restart
regression. A prior retry that violated this rule must stop the stage.

## B2. Last-batch closure has no equivalent retry validation

The exposed check_close computes only the failure fraction and F40 flags.
Passing a device loss twice for index 55, with distinct physical attempt
numbers, returned a normal summary. A running-only input did too. A
subsequent admission cannot protect the last batch. Separate the summary
from a checked close that shares the history validation, verifies coverage,
requires terminal reconciliation and no outstanding losses, and checks
the same physical caps and STOPs. Exercise the final close directly.

## Defensive check for duplicated identities

Repeating root 0 at position 1 while retaining distinct command hashes
passed the assignment uniqueness test. The validated private manifest is
a prerequisite. Detect a repeated start independently of the command hash
to catch a bad projection from that manifest.

No host, campaign, protected file or signed artifact was touched.

## Re-review

**ACCEPTED for the desk predicates** at `be29de33f323c775aa8cb8d728b5ad245db39e97`.
The original blocking cases are closed. All 49 focused tests passed in
2.79 seconds. The diff against the original base passes the whitespace check.

I independently repeated the unresolved-first-attempt replay and duplicate
start probes. Both refused admission. With 55 complete roots the final close
refused a still running last root, a second device loss, a retry exceeding
the per-arm cap and a completion missing its audit. A reconciled retry whose
partial loss and completed work together reached the exact arm limits passed.

The shared replay checks the current authenticated snapshot. The joint
integration must preserve event-time proof of classifications and reservations
under the stage lock. A later snapshot alone cannot establish when a status
resolved. No launch, empirical result, scheduler acceptance or live authority
is implied. The matched suite and coordinator review remain separate.
