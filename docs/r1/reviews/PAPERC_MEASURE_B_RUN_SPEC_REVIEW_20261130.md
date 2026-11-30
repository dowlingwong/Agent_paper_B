# Independent Tier-E review — Paper C measurement (b) run-spec draft

Task: local/20261130-09
Base: 7bfa1c902d9a6054e45117faa1e98e24a88551ed
Draft-Commit: 7c94bc9103fef47e6615070b4fc4e8034db1eabb
Verdict: ACCEPTED

Reviewed the unsigned spec and proposer-route proposal for operator handoff and
a later author decision. The existing launch-code review remains the one the
canonical authorization binds. This review covers the draft bytes below.

| Check | Independent result |
|---|---|
| Exact bytes | Spec SHA-256 `d7bf195f1738843e69b8852ff0d5763eeac1bd826c9da47db1db1f68ac12ea60`. Verified its published C1 summary digest and all four expected worker fingerprint fields from the cited sweep-2 receipt. The fingerprint is a proposed basis pending live verification. |
| Roster and accounting | The pinned runner at `d6ac990dc449dad9262a27260a760b5a30a0b4cf` and the candidate agree on the exact node/seed roster. There are 12 separate start runs, at most 240 charged candidate runs and 960 proposer calls, and the per-root 40-index limit. The 120 paired fresh joint audit seed IDs are 10,901,000–10,901,119. The upper bound is 2,520 audit runs across at most 21 configurations per root. |
| Registry | Reproduced the current registry bytes and the candidate digest `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` after adding only the proposed half-open block `[62000,62012)`. The exact compiled runner checker found the reservation absent in the original and valid in the proposed bytes. Publication and approval of the new bytes are pending. |
| Proposer route | The pinned harness provider resolved `llamacpp/gemma4_31b` to its declared llama.cpp model alias, local `/v1` URL and false cache setting in an isolated environment. Rev 7 confirms the GGUF and binary hashes and the cited P7 route establishes fit on an RTX 6000 Ada. The draft correctly requires a fresh live identity and route check, a separate spare card and lease, and priority for Paper B. |
| Host and launch guard | The literal hostname guards for A and B both require deepthought. The alternative deepthought2 in the operator card for A needs a reviewed code change before that route could launch. The unsigned-note mock refused the exact draft in the B authorization guard before reading the registry or touching the runtime and output. |

Seven focused guarded-first tests passed from the exact reviewed code archive.
The first fixture run lacked the registry file. The complete archive with the
pinned registry passed all seven. The draft diff passed whitespace validation.
The model resolution check ran locally without a request to a live server. No
protected partitions, remote host sessions, or live compute jobs were used.

Before the final Tier-E check, attest the deepthought worker fingerprint and
client dependencies on the actual route, the exact dedicated Ada server and
forward, lease and UUID, private endpoint access on both hosts, reasoning-off
settings and request cache behavior. Set the appropriate fresh output and
scratch parents while leaving the job directories exclusively creatable. The
runner takes the directory paths from the command line and consumes the
authorization's literal proposer model string. Record the final spec SHA-256,
exact project review, author-published note and PLAN row, and the final
published registry SHA-256. Measurement (a) retains its separate runtime/cache
digest and worker count from `compute/20261130-03`.
