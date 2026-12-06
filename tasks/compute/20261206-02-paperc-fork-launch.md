# compute/20261206-02 — Paper C paired-fork feasibility launch (Paper B first)

R1-PAPERC-E2-FORK-LAUNCH (`main` `8bc3669a`; author signed 6 Dec). Signed note `docs/r1/authorizations/paperc_digits_e2_fork_20261205.md`
sha256 `93142c61…86af`; coordinator check: unmodified `e2_fork_run.authorize()` on published main returns that digest.
Launch attempt `20261205T0000Z-fork01` exactly as the note says (clean detached checkout at the bound executable d5892031, spec by path, harness
a3fedbbd, fresh production admission on deepthought2). Hard ceiling 9,600 calls / 4,344 CPU; ~55 h on one L40S; yield to any Paper B demand (the T1
neg_inf rerun on TASL-2 does not share this host). Commit every capture the manifests list (`git add -f` for ignored names). Report launch,
progress and the sealed result; STOP and report on any refusal or protocol STOP.
