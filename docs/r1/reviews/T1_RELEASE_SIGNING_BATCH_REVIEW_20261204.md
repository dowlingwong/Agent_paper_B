# Independent tier-E review of the T1 train/dev signing package

**Verdict: ACCEPTED at `6100e60dac6264e0a4739d12932cc99865654c6d`.** Reviewed the unsigned Local candidate against published base `055d2601e0945ed3bc337d32212c4d6821045825`, the prior accepted roster package at `1269db177f3be776d3523c5fee3506881a44e077`, and the separately accepted C15 coverage at `09574f9e3205d7a8982626407ca78c50e6b51817` with independent review `c2ac2d4c75e8a40a021039e6d88cdc523a0220fb`.

## Independent checks

- Reconstructed the four publication substitutions in memory from the committed unsigned amendment. Each matched exactly one line. The final fence has the resolver's exact key set, binds the original preregistration and builder, and all eight consumer files match implementation `8af98215ef10558d3aef944ba84ffe71ff260fa3`, an ancestor of the base and candidate. D8 verification passed.
- Re-rendered the single train/dev decision cell using the normal release formatter and verified that it matches both proposal copies, is rejected by the T1 test-release grammar, and parses with the other two exact cells in an inert PLAN §10 author table. The published base lacks all three permissions.
- Independently checked the two G.1b summary→assembly→runs hash chains and all five published authorization/spec pairs. P3 v2 preserves every pre-existing v1 mapping. The eight nodes are the seven admitted main nodes plus Titanic, with split slots 32 train, 16 dev and 48 test and no descriptive sibling. `mlab_ogbn_arxiv` and `mlgym_breakout_minatar` use Student-t with five degrees of freedom. The C15 trace and the package agree on all four STOPs, twelve node receipt hashes and five run receipt hashes. Node-8 exposure and the S13 admission of 28 attempts remain disclosed.
- Recomputed the final C15 record digests, including every entry of both artifact and result manifests, the two trace digests, and the independent final-tip review's digest. The roster lane recorded 20 allowed metadata opens and denied the protected canary before an open. In both synthetic cases train plus dev accounts for all 816 released rows, evaluation output is zero, and test assembly and release refuse.
- Traced mixed-chunk access through `g5_seal.SealedTree` and `reduce_rows`, assembly through `g5_assemble.assemble`, integrity through `g5_integrity`, and writing through `release.release`. The proposed sealed-reader cell explicitly covers the protected validation, the test-instance label intermediate and aggregate counts in the private receipt. It permits only a sanitized public metadata record and train/dev output. Logs and raw STOP diagnostics are private. The exact receipt is separately supplied under its bound hash for authorized consumers.
- At `11a48607d476b3292237995e8995be09d8dbc7de`, the procedure lacked a check of the C15 candidate-code manifest and all seven reviewed executable files. The corrected tip verifies the manifest's fixed SHA-256 and all seven hashes before entering the production block. Inert checks of the actual preflight guard accepted the exact author decision and refused missing, duplicate and altered decisions. Both Bash blocks pass syntax checks. The final correction keeps the unsigned amendment and all three decision cells byte-identical.
- The candidate changes proposals and review documentation only. `git diff --check` passed. This review used repository metadata and synthetic records. It did not open protected inputs, create a signature, publish a decision, or execute the production commands.

## Independently reproduced SHA-256 values

| Item | SHA-256 |
|---|---|
| Unsigned amendment | `f200d23c2607cc6a372796a4286d694745fe4da320c5feb5c37ee2b5fd892f3f` |
| Proposed amendment publication bytes | `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` |
| Tails amendment decision cell | `d26b444f816680105bb973138a568fa930c35ab9cce50b4be3191c1eb4a39110` |
| Sealed-reader decision cell | `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e` |
| T1 train/dev decision cell | `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18` |
| C15 candidate-code manifest | `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6` |
| Release bindings and procedure | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| Release checklist | `7145a0e7e186b69f55e2d7b4739268cecbd002d97868d47a59afa2e14ce6b3d7` |

Acceptance is for the exact unsigned signing package. Production requires coordinator publication of the accepted C15 record and review, the author's three decisions and the exact published amendment, and a passing host preflight. The test release has its own post-freeze authorization.
