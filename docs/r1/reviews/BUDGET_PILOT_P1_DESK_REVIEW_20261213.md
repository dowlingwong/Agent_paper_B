# local/20261213-18 · Independent P1 desk review

**ACCEPTED for partial desk integration and the production STOP.**
The card remains open for production integration. This review grants no
launch, signature, retry, evidence access or release authority.

I reviewed the delta aafc61caa → 4bc8c502d1d7d961335cf8276e3c3abf98d64982
in a separate checkout. The scheduler tree is unchanged from f30321feb.
Writer 4a059f57's P1 declaration has SHA-256
284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca.
I compared its fenced block byte for byte with the fixture
771e3c7df015c2033653d44ad44ce47a7038d0073a91f61d59468fe4e055def7.
Both scheduler pins are fixed. The signature predicate checks the
remaining 19 bindings and both predicates require two cleared lanes.

The synthetic pilot tests passed 52/52 with harness 9bb416805175149eb87b71f28d77530572aa4bce.
I also independently constructed four fully spent cell traces with first
keeps and ten paired seeds. Both attempt mappings (0 → 1 and 1 → 2)
passed generic receipt validation followed by check_completed. Each arm
accounted for 45 runs, 45 calls and 40 audit fits, with no F40 shortfall.
These checks exercise serialization and accounting only. They do not
establish device behavior, approval provenance or validity of a retry.

The production hold is justified. The CLI fixes the local validator to
policy.validate_receipt and run_once can reconcile, close and refill in
one tick. Generic acceptance cannot enforce the pilot's private checks,
cumulative stops, stage retry limit or per-arm admission. A driver launched
after reservation cannot retroactively guard intent. Likewise, if the
declaration binds the final Local manifest, manifest_digest includes
scope.approved_note_sha256, creating the reported circular dependency.
The coordinator must define and independently review the binding before
signature. The suggested projection remains a proposal.

Future integration must authenticate host and private inputs, including
the supplied forecast ledger and loss classifications, and require the
pilot checks under the writer lock. The synthetic lost-ack test only
exercises the generic boundary. It does not show production recovery or
nonzero two-card reconciliation. Full matched-suite evidence and fresh
Tier E review remain separate requirements.
