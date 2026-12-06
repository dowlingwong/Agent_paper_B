# compute/20261206-11 — P.4 phase 2: sign the spec-only commit on TASL-2 (Paper B mainline; short)

Local's hand-off (`coord/local` @ abef7bed, `local/20261206-14`): the project key (R1-P4-SIGNING-KEY) lives on TASL-2 and was used through Compute for
phase 1 (`compute/20261129-08`, `compute/20261129-16`; signed commits eda949ed, 8e721970). Using that signer **in place via Git** (never print, copy or
move private key material), create the one-file commit on parent `5951ab04013f508d453c6cc114a1b157a2f093bd` adding only
`r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json` with the exact bytes of
`623d34c7:docs/r1/proposals/trackp_p4_phase2_20261206/LAUNCH_SPEC.json` (blob 06dd480d…, sha256 184cf414…), signer identity `p4-phase1@r1.local`,
`docs/r1/keys/allowed_signers` unchanged (expected fingerprint SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8). Verify with
`git -c gpg.ssh.allowedSignersFile=docs/r1/keys/allowed_signers verify-commit <tip>`, push on `p4-phase2-project-signed-20261206`, report commit,
parent, path, spec hash and verification. If the signer is unavailable, STOP and report (the coordinator asks the author). Does not compete with Exp 3.
