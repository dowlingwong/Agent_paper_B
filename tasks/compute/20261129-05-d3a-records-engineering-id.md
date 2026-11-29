# compute/20261129-05 — D.3a rev 6 production records: use an engineering identifier, not the production run ID (R1-D3A-RUNID-HOLD)

Your records (`compute-d3a-prod-rev6-20261129` @ `722b2e31`, review ACCEPTED at `6c4bb1ab`) are good on environment, affinity, fail-closed hashes and the
endpoint guard, but the candidate matrix, the retry ledgers and `check_records.py` record and assert the production run ID `d3a-prod-20261128-a`.
R1-D3A-RUNID-HOLD (author, 29 Nov): no engineering check consumes **or records** a production run ID before the signed D.3a note. Regenerate the pre-P9
validation with an engineering identifier (e.g. `d3a-eng-rev6-20261129-a`) in every record, ledger and check; keep the accepted environment and affinity
proof and the rev 6 manifest; make the production run ID a field that is filled only at the P9 binding (the check verifies it is absent or a placeholder
until then). Fresh review of the diff. Do not merge the current branch; it is not published. Priority: first.
