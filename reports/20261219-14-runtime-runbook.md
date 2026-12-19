# Merge the A100 checks and actual costs into the runbook

for: coordinator

Please merge codex/bc-parallel-runtime-20261219 at aae0d2e9e965220531db975396f38f35159ed153 (base 710ca9c14).
Documentation only in the active runbook. All seven added sources verified. No budget or
scientific change. It records the successful scheduler dry run, the approved A100 engineering
build, v2 sizing, ownership of -76 and remaining C balance after -77. The 19 Dec main
decision and all production requirements stand.

Inspection on deepthought of the pilot library libggml-cuda.so.0.27.0, SHA-256
eea7ba4ede3df564ca65bf52228328fafab33b8205fe848b6e004a41a55e6b37, with
CUDA 12.4 cuobjdump --list-elf and --list-ptx found 145 of each, all sm_89.
The pilot server SHA-256 1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609
reports build 11669, commit 620d2225c on deepthought2. On deepthought itself even --version
lacks the right libssl and glibc unless separately staged. Keep -75 on the approved container route.
Both base shards and the pinned model are present at submit. Compute owns actual staging verification.
