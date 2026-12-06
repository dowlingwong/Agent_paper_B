# Independent tier-E recheck of the T1 G.5 readings amendment

**ACCEPTED at `7adb9b4b0a4178486dbe833ee7b817ee0d94aa54`** for `local/20261206-03`, based on `8bc3669aba31fb49133d0a1e05359238e3b014c2`. This rechecks the changes since `a880484b` and the findings in the independent review at `52a15271`. I did not write the candidate. I used private clones and generated fixtures only.

- **M1 closed.** The shared G.5 world creates its own Git repository and redirects both the G.5 and G.1b module roots there. The added test exercises the default published reader with mismatched simulated authority in the parent checkout. It demonstrates both isolation and the expected refusal when explicitly directed to that parent. In a separate private clone with the exact simulated signed amendment on `origin/main`, and with pytest scratch nested under that checkout, all 16 selected readings, amendment, and legacy leave-out tests passed.
- **m1 closed.** The added tests cover a published amendment over an original `leave_out` note and an amendment without a launch note. The tripwire confirms both failures precede seal replay.
- **m2 closed.** The proposed author file and S8 cell both name the string `"-Infinity"` and feature `null` encoding. The release delta records it for the deviations table. I applied the two stated signature substitutions and filled the cells using hashes recalculated from the delivery files. The unmodified authority check passed in a private Git simulation. Missing or changed wire grammar refused even with a corresponding file digest, and omitting the S8 wire clause refused. The existing controls also refused the route alone, unsigned bytes with a matching digest, a wrong digest, duplicate S8 or C15 cells and a malformed T1 test-release cell.
- **m3 addressed.** P.4 phase 2 documents its decode after the file-pin checks. The release delta documents that the hash-pinned SFT loader returns wire rows and that numerical G.5 consumers decode after checking the original bytes.
- **m4 closed.** I ran the generated refusal control in private scratch. It stopped with no table, evidence or release output and recorded 70 archive opens confined to its generated seal root. This check is separate from the formal post-publication C15 rehearsal.

`git diff --check` passed and all nine candidate-code entries verified. The published PLAN, original authorization files, G.5 spec, signed T1 package, prior C15 packages, signed SFT module, feature hash, and release modules compared byte-identically against base. The signed amendment simulation only changed private local refs and read repository metadata. The coordinator's full-suite comparison and publication, author signature, independent formal C15 execution review, and exact production package review precede any production rerun.

| Binding | SHA-256 |
| --- | --- |
| C15 spec | `ecdbd94d6df69acbf9a165df432de48e3e0dbf9da62669140e867db0aabbd203` |
| Release delta | `ab349a49695aea7deaee82a60882676635a0a75a7b102b2bf011ffb02a755031` |
| Candidate-code manifest | `9566935e9292775039216b9c9a22e98be446ee42402123342d3096f173bd5a34` |
| Unsigned amendment draft | `19f2da7ddb4b87f0c15826e2c256f12ece6cae41415af6e35508fb2e24994bdb` |
| Amendment bytes with the two simulated substitutions | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
