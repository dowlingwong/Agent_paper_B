# local/20261206-14 — P.4 phase 2: project-signed spec commit + note finalization (Paper B mainline; before the author's signature)

Launcher + unsigned note merged on `main` `623d34c7` (independent review `P4_PHASE2_LAUNCHER_INDEPENDENT_REVIEW_20261206.md` ACCEPTED WITH MINORS @ d65dd724).
1. **Signed spec commit:** create the one-file, one-parent commit on parent `5951ab04` that adds only `r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json`
   (sha256 `184cf414…`), signed with the project SSH signing key under R1-P4-SIGNING-KEY by the same signer route used for phase 1 (signer identity
   `p4-phase1@r1.local` on `eda949ed`/`8e721970`; public key in the committed signers file, which must stay unchanged). Whoever holds that key does the
   signing on the host where it lives; agents never print, copy or move private key material. If the key is not reachable by any worker, STOP and say so —
   the coordinator will ask the author. Verify the signature against the committed signers file and push the commit on a branch.
2. **Minors before signature:** m1 add a published-fixture test that covers `authorize()` (the note-binding check and the 255 pin must be caught);
   m2 state in the note that threshold 255 and the run ID are hard-coded and changing them means a new launcher review; m3 keep the PLAN cell exactly the
   template text (author quote goes in the dated heading/prose); nits n1–n6 at discretion.
3. Fill `project_signed_launch_commit` in the note with the verified commit; report the note's final bytes and sha. Independent recheck; then the
   coordinator merges the signed commit and simulates `authorize` once more before sending the note to the author.
