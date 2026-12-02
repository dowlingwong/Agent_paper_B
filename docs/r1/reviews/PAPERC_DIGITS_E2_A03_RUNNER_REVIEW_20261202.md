# Independent tier-E review of the Paper C E2 a03 runner

Task: local/20261202-07
Base: 3db387b78f97bfdfc3db8aa3dd1802dabb3a1646
Code-Commit: b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f
Verdict: ACCEPTED

The independent Local reviewer did not write either runner version.
The verdict covers the runner and tests. The exact spec, authorization
draft and Compute preflight binding have their own acceptance checks.

## Initial review

Verdict **NOT ACCEPTED** at `bfc55398e4db97a2c5b18f4475296d070d651d39`.
The real watcher emitted a synthetic production-shaped receipt containing
copied digest strings with its four GGUF and server path and identity
fields omitted. The runner admitted it. The reviewer used the actual
watcher and runner with synthetic process and GPU observations. The
focused review suite returned 70 passed and 1 skipped.

## Recheck

Verdict **ACCEPTED** at the code commit above. The reviewer confirmed
that intact pinned file identities admit, each missing canonical field
is refused, and a replaced server file is refused even before a new
watcher heartbeat. The runner checks the reported identity against the
live file and requires both identities to stay fixed across heartbeats.
The independent focused suite returned 71 passed and 1 skipped.
`git diff --check` passed. The signed launch guard, fixed roster and
remaining caps, canonical paths and hold/revoke logic remain in scope.

The existing watcher reads `gguf_path_identity` and
`server_path_identity` for local checks. The reviewer verified that the
unchanged watcher refuses a stale file when those fields carry the same
stat identities as `gguf_identity` and `server_identity`. The production
identity must publish both pairs and use the explicit a03 watcher CLI
arguments in the authorization draft. The live runner preflight must use
the fresh production receipt.
