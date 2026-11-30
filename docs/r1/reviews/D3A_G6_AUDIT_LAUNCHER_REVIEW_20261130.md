# D.3a terminal G6 launcher independent tier-E review

Code-Commit: c577cd8fa2dde81354b6bc439d00d5f47b3e5a31
Verdict: ACCEPTED

Independent reviewer: Codex agent `g6_review` (30 November 2026). The reviewer wrote no
launcher or test code. Scope is Local task `local/20261130-21`, reviewed against
`09c327977fd91a5d67409a6c206bc9aad95fbbcf`. The code review accepts the exact object above.
The full-suite comparison, author signature, published binding, live named-host checks,
and review of the completed a02 admission are separate delivery and dispatch prerequisites.

## Findings and re-checks

1. At `1ac33a1f`, the a02 shell receipt could pass the stage guard without §10
   campaign admission. The existing shell records 49 exits but does not itself apply
   the pooled 18.53% worker-failure gate. At `6e679c46`, the launcher requires an
   independently reviewed admission digest, verifies all 49 original chunk-seal digests
   and charged-run counts against the snapshots, and applies the exact integer
   inequality for 18.53%. The frozen §10 PASS receipt and original a02 driver
   completion together gate dispatch. Closed.
2. At `1ac33a1f`, a live co-tenancy breach would have been labeled a capacity wait.
   At `6e679c46`, a check before dispatch defers while a breach during the audit
   stops dispatch and seals the attempt as STOP. The sampler records zero audit
   workers before dispatch and measured active workers during the run. Closed.
3. At `6e679c46`, re-sealing a staged transfer with an extra keep could introduce
   an unadmitted G6 input. At `c4973291`, both the transfer seal's keys and the
   staged file names must equal the roster derived from the independently admitted
   original chunk seals and the expected receipts. The extra-keep regression
   reaches refusal without handing the extra path to G6. Closed.
4. At `c4973291`, parsing and normalizing staged chunk exits could hide unsealed
   trailing bytes. At `c577cd8f`, the verified copy must match the canonical raw
   projection byte for byte. A regression preserves the original transfer seal
   and proves added bytes refuse. Closed.

## Verified behavior

- The G6 core is byte-identical to the signed campaign checkout at `421559da`.
  The launcher uses the existing terminal, reached-checkpoint and kept-incumbent
  paths, signed seed blocks and G7 projection. One stage/arm/repetition group
  runs at a time. Inside a group no two jobs share a node/instance seed block.
  The parent serializes cache additions and joins per-campaign aggregates in
  fixed order. The synthetic parallel fixture matched sequential G6 byte for
  byte for all four JSONL aggregates, the cache and point records.
- The actual G1 adapter's canonical manifest projection matched the launcher's
  expected chunk manifest digest
  `678e4e60c1cea950937351436cf8edd4a5fd51d875ae4d6971e5b495a62cf996`.
  The published a02 shell uses the verified launch-status fields, sequential
  chunk exit tags and separate driver exit file. All seven pinned harness run
  commands begin with `python3`. The harness lock digest matches the e1 pin
  `dd42d0187d16305913de75031a6fb69dcee00a08476f2f41278a8c307883d090`.
- The authority check requires the published PLAN §10 row, signed addendum
  bytes, exact reviewed checkout and review digest, and both original P11
  digests. I exercised it with synthetic authority and mocked Git provenance.
  The valid bindings passed, and replacing the audit code SHA in the PLAN
  row refused. No actual authority file was changed.
- The focused launcher and existing G6 suite passed **22 tests** at the exact
  source tip. The cited P10 check covered 160 verify seeds, and the P11 check
  passed 53 tests and 18 subtests on the frozen files, unchanged by subsequent
  launcher revisions. The source diff passed `git diff --check`.

The launcher SHA-256 is
`a01e3483bb7cc0314d94d295f7b77ea2d9c24d44e77a0cac8902469d8f9d9504`.
The launcher-test SHA-256 is
`58eaea9f84d96a1ee840200ec6c6c903a12a3cfad4e23f272e8983542222bc79`.
No live worker, audit, or evidence read took place in this review.
