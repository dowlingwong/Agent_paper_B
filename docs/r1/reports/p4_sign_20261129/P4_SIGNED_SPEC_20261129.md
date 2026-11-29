# P.4 phase-1 re-pinned spec — project SSH signature (compute/20261129-08)

**Result: the reviewed re-pinned spec bytes were committed as one file on the reviewed parent
`67292ac4` and signed with the project key. The signature verifies as
`r1-p4-phase1-20261128` with ED25519 fingerprint
`SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`. The candidate bytes are unchanged
from the independently reviewed local commit: sha256
`459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`.**

- Task: `compute/20261129-08` (R1-P4-GUARD-FIX (3); R1-P4-SIGNING-KEY).
- Base / signed parent: `67292ac46a7d21a0bcd5a9434b344c5d27ea2531` (the merged reviewed guard fix).
- Signed commit: `eda949ed2dae3049458da2820a4020971ea2c189`, one file changed versus its parent.
- Branch: `p4-phase1-signed-20261129` on `origin`.
- Spec: `r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json`,
  sha256 `459f799b3d1265f1c5867d58e5eb12999f9e728ed9f25d0a17ea2985fff8d8fa`
  (blob `1dfed0740a549eece2741f6d1891664632c73bf3`).
- Reviewed candidate source: `local-20261129-08-p4-repin` @
  `ddd60759e45ad1e04d935e5a4479dcf7a53dd992`; `git diff ddd60759 eda949ed -- <spec>` is empty.
- Signing key: `~/.config/r1-signing/p4_ed25519_20261128` on TASL-2 (private key never read,
  copied or printed); public key and allowed signer as recorded in
  `docs/r1/keys/P4_SIGNING_KEY_20261128.md` and `docs/r1/keys/allowed_signers`.

## What was done

1. Cloned the published repository on TASL-2 into a fresh work directory and checked out the
   reviewed parent `67292ac4`.
2. Fetched the reviewed candidate branch `local-20261129-08-p4-repin` and checked out only the
   spec path from it, so the staged change is exactly one file.
3. Re-checked the staged spec sha256 against the review's candidate
   `459f799b…` before committing.
4. Committed with `git commit -S` using the project SSH key, identity
   `P4 phase-1 signer <p4-phase1@r1.local>`, and pushed the branch.
5. Verified the signature against the repository's `allowed_signers` and recorded the capture.

No assertion, pin, request or byte was edited: the commit only replaces the reviewed paper pin
`0b465954` with the reviewed guard-fix commit `67292ac4` as the local review specifies.

## Captures

`captures/verify_commit.txt` holds the exact `verify-commit` output, the commit identity, the
single changed path and the spec sha256. `captures/spec_sha256.txt` holds the sha256 command
output.

```
$ git -c gpg.ssh.allowedSignersFile=docs/r1/keys/allowed_signers verify-commit HEAD
Good "git" signature for r1-p4-phase1-20261128 with ED25519 key SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8
```

## What happens next

Local re-checks the signed bytes, parent and signature, fills the two commit references in the
amended note, and the coordinator publishes the signed spec and the amended note once. Only then
does phase 1 relaunch from the new pin, after the published-authority check passes.
