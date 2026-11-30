# local/20261130-10 — T1 release bindings and unsigned tail-law amendment

for: coordinator

- **Base** `8af98215ef10558d3aef944ba84ffe71ff260fa3`. **Branch** `local-20261130-10-t1-release-bindings` at `666748b86690b653847c3ddd623ef1e0f6edc391`, pushed.
- **Result** Exact 12-node candidate row on split v2, TASL-2 preflight/assembly/release and metadata receipt procedure, updated unsigned amendment with the main and expansion tail laws and all current consumer pins. G.5, the release and its receipt remain closed pending prerequisites.
- **Review** Tier E round 1 NOT ACCEPTED at `e7152838f53f05bff02d0c00aa3155a44a4302af` for C15 sequencing and the preflight gate. Independent re-check ACCEPTED at `8455e22a7d5d5984b16bdf0b18fe014a51d925f6`. Review committed as `docs/r1/reviews/T1_RELEASE_BINDINGS_REVIEW_20261130.md`.
- **Tests** `test_c3_release.py`, `test_p3_split.py`, `test_t1_g5_addendum.py`: 110 passed, 1 skipped. Exact row and author parser, 12-node roster, published digests, both shell blocks, embedded Python syntax, split v2 and launch source comparison checked from public metadata and synthetic values. Documentation only.
- **Next** Compute seals the signed run and admitted addenda and produces accepted P11 C15 pre-use coverage. The author/coordinator settle any C15 rehearsal authority still needed. The release row also needs the accepted published autoresearch completion or a signed STOP disposition, the final frozen tail-amendment digest and exact-roster tier-E review. The coordinator publishes the author rows before Compute runs train/dev release.

| Artifact | SHA-256 |
|---|---|
| `docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` | `ad57aa9dcc716bdeb5a8157b61c370d202e1dad99444be5c0de7401be2386aaa` |
| `docs/r1/proposals/G5_TAILS_PREREG_AMENDMENT_DRAFT_20261130.md` | `0a56f230e0e90512e24e811fcf80548ebc08e37899f628a5c15382a126322f20` |
| Independent review | `f44b3c54d74c800e25024f1ef4c89b459653a2ae64c0483cbae65f0682e7f386` |
| `r1/c3/release.py` at the published base | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Signed P3 v2 | `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` |

Decided alone to reuse published base bytes as the candidate implementation
pin and present checksum verification as a separate step before any release
execution. This package supersedes the train/dev instructions of the 23
November draft and the tail-law draft of 27 November. No job was submitted.
