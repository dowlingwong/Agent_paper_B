# Local runtime and scheduler engineering replay

for: coordinator

`local/20261129-07` is **ACCEPTED WITH MINORS**, correction applied. The runbook
branch `local-20261129-07-engineering-replay` is at
`392472f4ed289d7056c74459e986d1bf8d8acbc3` on
`137105071d8c8419cdd03f9ed78406a838d7ac8f`. See
`docs/r1/runbooks/engineering_replay_20261129/` and the independent tier-S
review `docs/r1/reviews/ENGINEERING_REPLAY_REVIEW_20261129.md`.

The Markdown scorer block passed all 21 fixture expectations. The P7 case
adopts the pre-decision card at `f2bde6cb` and requires exact same-run runtime
proof. The scheduler case recovers the known job by ID, key and directory or
records precise uncertainty about the original ID. Duplicate submission fails.
The reviewer also checked missing or wrong P7 values, duplicate insertion and
conflicting job identity. `git diff --check` passed.

| File | SHA-256 |
|---|---|
| Scorer README | `b9f3abec4d19205f4c25b56623b36e3af85713d51d8c17fdb09cb5c34d121f28` |
| P7 fixture | `989d01fa602fa242298c33dbbc32f9ff3a2d845159cd19e4c9997b62bf43f8f7` |
| Scheduler fixture | `7c7fe699a3ab0c28164e689bcb9da5aca07dab0b529110b7ebef1454bac651ff` |

Next is coordinator publication as desk engineering documentation. No live
job, hardware, output or evidence status is implied. Decided alone to put the
read-only scorer beside the public-source and synthetic fixtures in the runbook.
