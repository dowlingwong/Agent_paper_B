# Paper C measurement (b) proposer route and run-spec binding

`local/20261130-09` · base `7bfa1c902d9a6054e45117faa1e98e24a88551ed` ·
`approved: false`. Companion to the
[unsigned authorization](../authorizations/PAPERC_MEASURE_B_AUTHORIZATION_DRAFT_20261130.md).
The [machine-readable draft](PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json) is
SHA-256 `d7bf195f1738843e69b8852ff0d5763eeac1bd826c9da47db1db1f68ac12ea60`.
Use those bytes for pre-signature review. The exact final spec SHA-256 goes in
the note after the operator binds the runtime and the author approves the design.

Use the reviewed CPU runner on **deepthought** at `d6ac990dc` and harness
`a3fedbbd`. Both Paper C CPU runner pins enforce the literal hostname
`deepthought`. The latest measurement (a) operator card names deepthought2 as an
option, but the reviewed (a) guard at `37d938a59` also enforces deepthought.
Compute should attest deepthought; a move requires a revised independently
reviewed code pin and author disposition. Launch a single measurement (b) root
at a time as proposed here while maintaining at least 10 of 40 free logical CPUs.
Coordinate the CPU window with D.3 audits and measurement (a).

**Recommended proposer route.** Use a verified spare RTX 6000 Ada at
`ucrtasl` through the approved account, under a separate lease and isolated
staging and launch IDs. Paper B keeps first call on Ada. The
[Ada P7 route](../reports/d3a_ada_20261129/ENVIRONMENT.md) established fit for the
model at about 21,700 MiB and verified the server runtime there.
It gives a placement basis. At launch, Compute must confirm that an empty eligible card
exists and bind its UUID, lease and exact endpoint identity for this job. Route the
deepthought client through a Compute-managed SSH local forward on deepthought
loopback `127.0.0.1:18095` to the dedicated Ada loopback server. Keep the endpoint
private. A fresh read-only transport check must identify the expected
`llamacpp/gemma4_31b` endpoint, server process, GGUF and CUDA UUID before the
first call and on any reconnect. Record build, argv, GPU lease, software
fingerprint, request mode, D26 seed and per-call `cache_prompt=false`.
Attest thinking-off server/template behavior and the declared
`manager_proposal/v1` path using a label-free fixture. Verify the pinned
client dependencies and packages on deepthought. The existing runner verifies
the exact endpoint string and expected worker fingerprint. Compute supplies
the reviewed external attestation and lease check for server and device identity.

If Ada is unavailable, wait while Paper B uses it. A different route, such as
TASL after G.5 or the confirmed GridKa A100 lane, needs its own reviewed
reachability and model/runtime proof. An A100 matchmaking probe alone does
not establish a usable proposer endpoint. The spec binds one selected route.

## Fill and verify before returning for signature

1. Verify the worker fingerprint from the actual environment on deepthought.
   The draft carries the published sweep-2 B.2 fingerprint as the proposed
   baseline. A drift changes the candidate spec digest and needs review.
   Confirm disk, per-root output and scratch locations, CPU reserve and
   exclusive attempt paths. Record total CPU and GPU lease time separately,
   including sidecar-free proposer occupancy while any CPU audits run.
2. Confirm exact roots, 12 start evaluations, at most 240 candidate charges
   and 960 calls. Bind the 40-index harness limit and the 2,520 seed-run audit
   maximum with budget and abort receipts. All audit seeds are fresh and joint,
   at 10,901,000–10,901,119. Machine-check the exact root pairing.
3. For the proposed registry bytes, append just the JSON object's
   `proposed_registry_extension` to the `paper_c` list in the current registry
   (SHA-256 `15ed0260952ace21c635c4c06dadbbe3bf41c8a4a557f9cce30f8842c495f0f9`).
   Render with sorted keys, two-space JSON indentation and a final LF.
   The draft binds the projected digest
   `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`.
   Author approval and publication of those exact registry bytes precede
   launch. Recheck the guard against the published digest.
4. Fill the pending device, remote port, lease and attempt fields after
   label-free attestation. Record the exact final spec hash in the
   authorization, including the literal `proposer: llamacpp/gemma4_31b`
   required by the runner's exact model comparison. Preserve all reviewed
   design fields. Apply Tier E re-check, then the author binds the exact
   note and spec and the coordinator publishes.
5. In parallel, wait for `compute/20261130-03` to return measurement (a)'s
   expected-worker/cache runtime digest and worker count. Verify both from
   the operator's captures before filling that note. Present the two
   independently bound notes together. A and B each retain their own launch
   row and sealed outputs.
