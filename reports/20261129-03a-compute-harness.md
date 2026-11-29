# Local DeepSeek Harness documentation

for: coordinator

`local/20261129-03` Unit A is **ACCEPTED** for publication review. The docs-only branch
`local-20261129-03a-compute-harness` is at `0fe3d9f0ff8fc9097092aeea332d9468705b05c7`
on base `137105071d8c8419cdd03f9ed78406a838d7ac8f`. It reconciles the five named
docs from the author backup `9e8bce12`. PLAN adds the unchanged author row under
28 November (i). Its SHA-256 is
`1ee1f92e2e0fa2f1a9c1bcfb8a5c1ec444dd06e75e8bd3e50defeb4a21a26f01`.
The independent tier-S review SHA-256 is
`2fc62f91c070e3703407929a3b65795449e98709be654bbc3b39113419b90eda`.

The reviewer validated the heading, links, six additions with zero PLAN removals,
and the README and runbook claims against the Mac-local launcher and installed
package metadata. `git diff --check` passed. No program code changed and no runtime
test, provider call, credentials read or host job was needed.

The coordinator checks the author content under R1-CODEX-RECORDED-SIGNATURES
and publishes after the PLAN and D8 checks. Decided alone to mark the optional
zsh helper as Mac-local, consistent with the published launcher guidance. This
unit is independent of the D.3 analysis pins.
