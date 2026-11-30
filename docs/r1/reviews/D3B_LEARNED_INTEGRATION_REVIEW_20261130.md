# Independent tier-E review of the D.3b learned integration

Task `local/20261130-12`. Base `4facbb96aaeaec7d0b07ec8c4e0c9cd43e38fac4`.

Code-Commit: d667fc34598b9949ffed24a41dd53974d5a44677
Verdict: ACCEPTED

The independent reviewer first returned NOT ACCEPTED on
`c018a715fabda89d832eeabb6fbed93794cbcc25`. It found that G1
had no working binding entry, accepted arbitrary A3 priors and A5 tokenizer
objects, and that a fallback decision without its companion event could escape
the threshold. The re-check accepted the engineering G1/G7 integration at the
code commit above after examining the exact correction diff.

- Checked the pinned harness E2 construction and the SFT serializer. The
  causal incumbent and prefix predate the provisional record. The serializer
  does not access it. Fresh E1 and E2 forecasts use the Track P prompt and
  token pool. E2 can reuse the E1 forecast for the same proposal.
- Checked the A3 non-inert temperature and the A5 base, tokenizer, adapter,
  heads, manifest and calibration evidence. Independently compared the
  offline and served calibration on asymmetric 12-bin logits at five
  temperatures. The maximum absolute probability difference was
  `7.80e-8` with the same mode bin in every case.
- Checked progress through a partial reply and one-request waiting. Invalid
  probability vectors go through the fallback handler. A mismatched digest
  remains a protocol STOP. Checked fallback decision-event parity by campaign,
  trial and epoch, duplicate campaign refusal, A6 admission, and the same
  threshold code at cumulative checks and G7 assembly.
- The independent namespace check passed 160 seeds from 20010 through
  20801. The frozen revision 7 SHA-256 is
  `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`.
  The namespace checker SHA-256 is
  `62a13172b028b315c92719da5fed184f0bbaa23739d44971259fcc07d9f9f6d2`.
  `git diff --check` passed.

The review covers the callable G1 integration, the engineering CLI and G7
checks with synthetic artifacts. The engineering CLI validates the manifest's
declared pre-declaration hash. The signed production unit must require the
canonical revision 7 digest, the same-job endpoint/lease smoke, and operator
admission of the retained attempt. The §6 transport disposition and §13 item 16
remain with the author. The full-suite comparison is reported separately.
