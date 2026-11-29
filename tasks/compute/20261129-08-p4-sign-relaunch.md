# compute/20261129-08 — P.4: sign the re-pinned spec, then relaunch phase 1 after publication

After `local/20261129-08` delivers the reviewed re-pinned spec bytes: make the one-file commit of exactly those bytes on the stated parent, SSH-signed with
the project key (`~/.config/r1-signing/`, R1-P4-SIGNING-KEY; verify with `docs/r1/keys/allowed_signers`), push a branch, report the commit, the
verify-commit output and the spec sha256. When the coordinator has published the signed commit and the amended note: relaunch P.4 phase 1 on Ada from the
new pin (one arm's job per leased card, P.4 has first call on Ada), with the published-authority check passing; report launch times, job IDs, cards.
Priority: as soon as local's bytes are reviewed (before D.3a's Ada work).
