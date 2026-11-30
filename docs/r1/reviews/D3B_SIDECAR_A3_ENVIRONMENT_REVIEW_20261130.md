# Independent tier-E review of the D.3b G9 check and A3 environment binding

Task `local/20261130-11`. Base `8af98215ef10558d3aef944ba84ffe71ff260fa3`.
Read-only reviewer `review_d3b` did not write the desk unit.
**Verdict: ACCEPTED** for `587c44b16588cbf45b19408da1379ec92a8b4f6f`.

The initial review identified three source-level corrections. Progress polls
end at first socket readability, a wrong string digest raises the protocol
exception before probability validation, and a matching-digest response with
12 finite but invalid probabilities can raise during `Forecast` construction
outside the fallback handler. The reviewer checked all three corrections and
the updated pending deployment checks. An independent stub reproduced the
missing serialization refusal in the real loader. The reviewer also verified
its calibration gap, same-job health limits, E1/E2 accounting and the open
author choices against the published G9 implementation and frozen rev 7.

Both assigned cards, the historical A3 runtime freeze and recorded file
digests verified. The handoff command passes Bash syntax and all 56 A3 tests
collect locally. The focused G9 run passed 27 cases with harness `9bb41680`.
A broader local run recorded 78 passed, 3 failed and 6 errors. Six cases
required the host LightGBM library and three required Kev. The label-free
deepthought A3 attestation and the real Ada sidecar route remain pending.

Acceptance applies to the desk findings and the engineering handoff. The
missing A5 view and frozen calibration bindings block the real-loader smoke.
No server or real label data was accessed for this review.
