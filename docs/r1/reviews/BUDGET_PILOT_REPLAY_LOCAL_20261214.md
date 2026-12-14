# local/20261213-18 · Independent worker review of synthetic admission

## Round 1 · CHANGES REQUIRED

Reviewed 046121ddc against its first parent and the P1 integration from
4bc8c502d. The scope is synthetic desk work only. The reviewer used a
fresh worktree, gate-prep-venv Python and harness 9bb416805. All cases below
use the disposable SyntheticAdapter, test_budget_pilot_batch fixtures,
two slots and a synthetic local ledger. No pytest suite was run concurrently
with Local's suite. No campaigns, real hosts or protected inputs.

The projection zeros only the note hash and excludes stage_digest. Final
canonical bytes and independent hashes are checked separately. Neither
helper validates signature authority. The explicit pilot scope rejects
live adapters and the pilot row is disabled on the CLI. Keep these limits.

1. Retry acknowledgement recovery. After two starts, enable lose_ack and
   report a classified infrastructure_node loss on the first job. On the
   next reconciliation the monitor reads the old remote_name from unit,
   journals the submission of syn-1 twice and freezes while syn-3 is live.
   Recover by current attempt name and validate its identity before writing.
2. Job identity drift. Change the first acknowledged synthetic job ID,
   then fail that root as above. A retry is submitted even though the
   job ID differs from the acknowledgement. Replay against one immutable
   submission per unit and physical attempt before charging or admitting.
3. Terminal drift. Finish two roots with the complete_pair fixture and
   nonzero charges. Change syn-1 to 66 GPU-hours with adapter.advance.
   Finish roots 3–4. The monitor submits roots 5–6 and counts four seconds
   of GPU time. Bind each reconciled terminal and classification to the
   ledger and reject conflicting observations.
4. Crash between billing and receipt. Raise at the first record_receipt
   after a charged completion. On re-entry the monitor bills three CNY for
   two one-CNY jobs and refills. A durable per-attempt check must prevent
   duplicate charges and stop on ambiguity.

The classifier, private checker and meter are fixture interfaces. A real
meter must establish currentness and adequate in-flight coverage, including
the next reservation. A live implementation also needs authenticated inputs,
device isolation, independent metering, updated review and launch authority.

## Round 2 · ACCEPTED for inert synthetic engineering only

Rechecked 6f2c0e860bda163fb7ba72a3e896a44f34da51aa in a second clean
checkout. Independently repeated all four reproductions using standalone
Python with the same harness. The lost retry acknowledgement recovered
syn-3 at a02 with exactly three distinct submissions. The altered job ID
froze before retry. The revised terminal charge froze before any new
intent. Interrupting receipt persistence left two CNY for the two jobs
and froze without refilling. The new fresh-monitor restart regression
also passed when called directly.

Additional checks passed. A stale meter prevented the first submission.
A fresh meter omitting the first reservation prevented the second.
The canonical projection regression and generic monitor lockout passed.
The scheduler still permits only the concrete synthetic adapter and
fixture replay for this pilot. The live CLI remains disabled for its row.
Diff whitespace check passed. The owner supplies the matched full suite.

This closes the four worker findings for the synthetic delta. The trusted
fixture callbacks and synthetic journal do not demonstrate live host
accounting, private-input authentication, deployment or device isolation.
Retain the production STOP and require fresh review and pins before use.
