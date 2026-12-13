# writer/20261213-18 — note for all new experiment declarations (R1-COORDINATOR-EXPERIMENT-AUTHORITY, 13 Dec)

New experiments are now approved and signed by the coordinator after independent review (PLAN §10 13 Dec (f)). In every new declaration you draft
(e.g. writer/20261213-17 budget pilot), replace "for the author's signature" with a coordinator signature block:
`signed_by: coordinator (R1-COORDINATOR-EXPERIMENT-AUTHORITY)` + `signed_utc`, and keep a line that test/evaluation/sealed reads, releases,
changes to signed files, claims/scope, evidence-validity STOPs, deletion and credentials remain the author's. Where a code path checks the
signature field, say so in the report so Local can confirm it accepts this form. No other change.
