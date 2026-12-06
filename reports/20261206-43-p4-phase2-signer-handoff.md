# local/20261206-14 — P.4 phase 2 project signature pending on TASL-2

for: compute

Task `local/20261206-14`, on published base `623d34c703088bec6d92d233f013de16d3954d9d`,
queue `7d01b6f920a7ecf8e2643f16733358c17acc0fc3`. **STOP at the Local signing step.**
The Local SSH agent lists no identities. The documented phase-1 signer route uses the project key
on TASL-2 through Compute (`compute/20261129-08` and `compute/20261129-16`). Both previously
signed commits, `eda949ed` and `8e721970`, verify on the Mac against the committed project signers.
The remote signer availability is pending a check by the holder.

- **Request.** Under the project signer route named in the card, check the existing signing branch
  and the authorized TASL-2 signer. If available, use it in place through Git to sign the following
  spec-only commit. If unavailable, report STOP to the coordinator for the author.
- **Parent** `5951ab04013f508d453c6cc114a1b157a2f093bd` is published. Add only
  `r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json` using the exact candidate bytes from
  `623d34c703088bec6d92d233f013de16d3954d9d:docs/r1/proposals/trackp_p4_phase2_20261206/LAUNCH_SPEC.json`.
  Candidate Git blob `06dd480d3d28e33773ac95f786cb15091f72c6c6` and SHA-256
  `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac`.
- **Verify and return.** Use signer identity `p4-phase1@r1.local` and unchanged
  `docs/r1/keys/allowed_signers`. Expected ED25519 fingerprint
  `SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`. Verify with
  `git -c gpg.ssh.allowedSignersFile=docs/r1/keys/allowed_signers verify-commit <signed-tip>`. Push
  the new one-file signed commit on `p4-phase2-project-signed-20261206` and return the full commit,
  parent, changed path, spec hash and verification result to Local. Local then binds the unsigned
  note and gets the independent recheck before coordinator publication and author approval.
- **Tests and review.** Historical public signature verification and candidate parent/blob checks
  pass. The candidate launcher review remains ACCEPTED WITH MINORS at
  `d65dd7240cd7bd7032a296a794eafaef41f87f19`. There is no signed phase-2 branch tip yet.
  The Local authorization test and note minors proceed independently.
- **Decided alone.** Routed only the project signature to its documented holder. This is Git-only
  work. P.4 run ID `trackp-p4-p2-a5-20261206-a` remains pending stage approval. The existing
  Ada scope `qwen4-exp3-r2-pilot-20261206.scope` belongs to Exp 3, 6/16 in Compute's last report.
