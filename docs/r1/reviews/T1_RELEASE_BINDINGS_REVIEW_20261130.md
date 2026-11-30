# Independent tier-E review of T1 release bindings

Task `local/20261130-10`. Base `8af98215ef10558d3aef944ba84ffe71ff260fa3`.
Reviewer `review_t1` was a fresh, read-only agent that did not author the drafts.

- **Round 1 NOT ACCEPTED** at `e7152838f53f05bff02d0c00aa3155a44a4302af`.
  The release draft omitted the signed C15 deadlines and ran straight from
  printed preflight metadata into assembly. The reviewer also identified the
  nested completion digest field and the autoresearch omission case.
- **Re-check ACCEPTED** at `8455e22a7d5d5984b16bdf0b18fe014a51d925f6`.
  The reviewer verified both C15 deadlines and the required escalation if
  rehearsal authority is insufficient. Separate command blocks put review of
  the exact row and published note/spec hashes before assembly. The receipt
  field and conditional autoresearch preflight are corrected.

The reviewer independently rehashed the frozen original preregistration, old
builder, eight replacement code pins, v2 split and amendment, five signed
note/spec pairs, and both published summary→assembly→runs copy chains. Both
author-row templates pass the pinned exact parsers with synthetic substitutions.
The release sentence round-trips through `row_text`, shell and embedded Python
syntax checks pass, the launch executable diff is empty on the stated paths,
and S9 primary and 1GC routing matches the implementation.

Scope is the unsigned desk package. Live G.5 receipts, the autoresearch
record, C15 coverage, signed amendment bytes, final row and the release receipt
remain pending. Review used published metadata, code and synthetic inputs.
