# P.4 phase 2 project signature and stage draft — independent recheck

Task `local/20261206-14`, final note candidate
`f8583d80b7a595871be80cf0d9c81b264846475a`. Reviewer: fresh Codex review agent
`p4_signed_recheck`. **Verdict: ACCEPTED.**

- The remote branch `p4-phase2-project-signed-20261206` advertises
  `4b79adc34be97353213ea36217c6b3340f44c43f`. Its sole parent is
  `5951ab04013f508d453c6cc114a1b157a2f093bd`, an ancestor of published main. The sole change
  adds `r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json` with reviewed blob
  `06dd480d3d28e33773ac95f786cb15091f72c6c6` and SHA-256
  `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac`.
- The reviewer verified the Git signature against the signer file taken directly from
  `623d34c7`, SHA-256 `665fa89aefe6e68e0aa45888169f8492770d8b23c15a72c7828b8e697cbd4ac4`.
  It verifies as `r1-p4-phase1-20261128`, ED25519 fingerprint
  `SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`. The author and committer fields
  use `p4-phase1@r1.local`.
- The stage draft is 4,861 bytes with SHA-256
  `567fbc7970d74102c2954699310bce0860671f45ae3222e8832d9ef869fac4b7`.
  The sole change inside the fenced key block is the verified commit binding.
  `approved: false` and the pending author field remain in place. The reviewer checked
  the data-spec and release-receipt pins recorded in `DATA_SPEC.json`, preflight and readings
  hashes, pinned caller, run ID and threshold. The exact PLAN template line including LF
  hashes to `c4db4a53019df48d1912854a063a6faf0c4f7d7069edbc9edc24c89948581183`.
- The candidate differs from the suite tip `721b4062b6e3474381ecf9f36ab647c968efe1e9` only in
  the draft. The reviewer ran the diff whitespace check and the public binding verifications.

**Nonblocking wording.** The signed commit's subject says “author-signed bytes”. The Git
signature verifies the project signer, and the draft reserves the stage approval for the author.
Preserve the signed commit hash. The coordinator still simulates `authorize()`, routes author
approval and publishes the launch authority.
