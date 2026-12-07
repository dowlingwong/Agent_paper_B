# Independent Tier E review — Gemma context pilot retry classification

Task `local/20261207-04`. Reviewed candidate `7b2fefb37b3af80915e8593f87239fa60fcee5b9`
against published base `f2d018fff83039b6b3decc55ffd03cb4358ad92b`. Reviewed the two-file change,
the paired development protocol, and the original STOP and retry-gate diagnosis retained by Compute
at `cf64a810ce658e2f696839f6915f3342a58b75dc`.

## Findings

- The Track G campaign invokes the wrapper's record gate on each executed run, including baseline.
  The gate observes the outcome before the campaign writes `baseline_failed` and raises its
  unchained error. The new STOP classification uses that observed outcome even when there was no
  proposer call. An invalid baseline still takes the review path. The earlier explicit transport,
  keyboard-interrupt and infrastructure exception paths remain available.
- The legacy exception is confined to the exact original stopped attempt. Retry admission still
  requires attempt 2, a matching schema, arm, start, spec and training data digest, and a STOP.
  The preserved attempt has zero proposer calls, proposal executions and audits and one baseline
  setup charge. The ledger contains exactly one baseline row and agrees with the standalone
  infrastructure-failure record. The candidate binds all three hashes below, writes the derived
  classification and evidence hashes to the successor, and leaves the original record in place.
- The change keeps the run and call caps, paired specs, reserved seeds, hardware checks, preflight
  requirements, and existing Exp 3 records and historical pin. The full suite comparison remains
  a release check for the Local delivery.

| Preserved file | SHA-256 |
| --- | --- |
| `attempt.json` | `c3b11d1281c88f780276dd0c937f25cad409a0370a7e3ff993d487aae0f47d2b` |
| `search/campaign_ledger.jsonl` | `8b438e38789a6128a00aa942c81cba135d82204512f8c565432059c3bc47ff0b` |
| `search/s000_baseline/run_record.json` | `e20f35b8d4293d86eb626677078ed7f3cfbb1305101ed2d4d1f3befdf79bd37a` |

I independently reconstructed the three files byte for byte from the Compute record and ran the
retry gate directly on the published base and the candidate. The base refused the preserved STOP
and the candidate accepted the exact predecessor. The candidate refused the wrong data digest,
wrong start, attempt 3 and a change to any of the three files. A separate direct classification check
confirmed that the baseline infrastructure outcome reaches the infrastructure path without an
exception cause and that an invalid baseline reaches the review path. The checks used development
STOP metadata and did not start a campaign or access test/evaluation data. `git diff --check` passed.

## Handoff condition

Coordinator re-admission must name the new reviewed paper commit after the suite comparison.
Compute verifies the three original files and checks recorded job IDs before launch. The preserved
`run_gemma_context_launch_20261207c.sh` capture still selects attempt 3 for the stopped shot and
has no predecessor argument. Reuse its validated delegation and working-directory setup with a
corrected command for `original/33210101` that passes `--attempt 2 --prior-attempt FILE SHA256`
and a fresh output directory. Run fresh preflight and endpoint and isolated-worker smokes, use the
same admitted hardware class, and account for both attempts under the paired protocol.

FINAL VERDICT: ACCEPTED @ 7b2fefb37b3af80915e8593f87239fa60fcee5b9
