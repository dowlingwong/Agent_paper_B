# D.3b attempt-05 launch record: independent review

**Reviewed.** `origin/compute-20261209-d3b-attempt05-launch` @
`0143faf39dc96db934fd1b31a520f40a1891075d`, directory
`docs/r1/reports/d3b_attempt05_launch_20261209/`. Base `8886aed1` (the accepted
attempt-05 preparation); preparation review `review-20261209-d3b-attempt05-claude`
@ `6f65b0822`. Independent tier-E review. Nothing ran on a host; only committed
bytes and captures were read. No metric, label or sealed payload was read.

**Method.** Fresh worktree at the reviewed tip; `origin/compute-…-launch` confirmed
at the same commit; `8886aed1` confirmed an ancestor with one commit between.
Commands included:

```
git rev-parse HEAD 8886aed1 origin/compute-20261209-d3b-attempt05-launch
git merge-base --is-ancestor 8886aed1 0143faf39
git diff --stat 8886aed1 0143faf39
git diff --name-status 8886aed1 0143faf39
git diff --check 8886aed1 0143faf39
cd docs/r1/reports/d3b_attempt05_launch_20261209
sha256sum -c --strict SHA256SUMS
wc -l captures/a05-driver.log
grep -c chunk_skip_sealed captures/a05-driver.log
git ls-tree -r --name-only 0143faf39 docs/r1/reports/d3b_attempt05_launch_20261209
# python3: SHA256SUMS-vs-tracked set equality; seal-by-seal vs expected_seals.json; 45-8.719179
git show 8886aed1:docs/r1/reports/d3b_attempt05_prep_20261209/{run_d3b_prod_20261208a.sh,start_supervisor.sh,expected_seals.json} | shasum -a 256
git archive 8886aed1 docs/r1/reports/d3b_attempt05_prep_20261209 | tar -x -C /tmp/prep_verify
( cd /tmp/prep_verify/docs/r1/reports/d3b_attempt05_prep_20261209 && shasum -a 256 -c SHA256SUMS )
```

## Findings

1. **Manifest integrity — PASS.** `sha256sum -c --strict SHA256SUMS` reports 10/10
   OK (README plus nine captures). The directory has 11 tracked files; `SHA256SUMS`
   lists exactly the other ten, and no tracked or untracked file is missing or
   unlisted. The accepted preparation record still verifies 60/60 at `8886aed1`, and
   `git diff 8886aed1 0143faf39 -- docs/r1/reports/d3b_attempt05_prep_20261209` is
   empty.

2. **Launch claims vs `captures/a05-driver.log` — PASS.** The capture has 20 lines.
   The preflight sequence passes (`checkout_pass`, `authority_files_pass`,
   `staged_tree_rehash_pass static=40 stage=203`, `authority_preflight_pass`,
   `verify_namespaces_pass`, `frozen_analysis_suite_pass`), with
   `checkout_pass head=ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
   main=8349f87e8cad8acfbb2b5eb644d367b313f62160`. `resume_provenance …
   prior_held=8.719179 start_tag=09` is present. There are exactly eight
   `chunk_skip_sealed` lines, tags 01–08, seven from attempt-03 and tag 08 from
   attempt-04, and every `seal=` equals the `expected_seals.json` v2 allowlist
   (`a065e22f…`). `card_admitted … mode=empty … co_tenants=0 co_tenant_mib=0`,
   `chunk_start tag=09 arm=A3 node=openml_ionosphere`, and `proposer_ready tag=09`
   follow. No `retry_ledger_install` line exists.

3. **H1 (attempt-04 end) — PASS.** `captures/a04-OPERATOR_END.json` is
   `r1_d3b_operator_end/v1`, `attempt=a04`, `held_device_hours_total=8.719179`,
   `utc=2026-12-09T13:05:44Z`, and its reason records the end between chunks with no
   chunk-09 directory. `captures/host-capture-20261209T1307Z.txt` repeats the last
   `card_wait` line, PID 1278561, `supervisor_gone`, `no_chunk09`, `session_gone`, a
   free CPU lease, attempt-04 root `SHA256SUMS` sha `07176f00…`, and chunk-08 seal
   `0a435dfa…` with `sha256sum -c --strict` rc 0. The README's attempt-04 root and
   chunk-08 hashes match those captured values, and the record states no chunk-09
   existed.

4. **H2 (arithmetic) — PASS.** `45 − 8.719179 = 36.280821`; the README states
   `36.280821 h` and explains that prep README line 109 ("37.280821 h") is left
   byte-identical at `8886aed1` so its manifest still verifies. Line 109 is exactly
   that text and the preparation directory is unchanged.

5. **H3 (co-tenant failure path) — PASS.** The README records, for every sealed
   chunk, `budget_hit` (600 s)/OOM counts against `other_processes_start`/
   `other_processes_end` (count and MiB only), classifies a coincidence with a
   co-tenant as a §3.1 infrastructure loss (sealed, excluded, `infrastructure_lost`
   ledger entry), and requires a reviewed "run only these tags" extension that skips
   every other tag against the accepted-seal allowlist. It states the re-attempt must
   never restart at that tag because that would duplicate valid later chunks, and it
   preserves the `server_lost`/`SidecarLost` STOP-90 path for proposer/server loss.
   This matches section (3) of the preparation review.

6. **H4 (host copies) — PASS.** The README's wrapper `c486f284…`, launcher
   (`start_supervisor.sh`) `384f14ca…`, and `expected_seals.json` `a065e22f…`
   hashes match the files committed in the accepted preparation record at
   `8886aed1`; the wrapper and launcher are mode 755 there. The allowlist sha is
   recorded in README §H4. `launch-env-names.txt` records `prior_roots=…a03:…a04`,
   `prior_held=8.719179`, `start_tag=09`, `wrapper_sha256=c486f284…`, and the
   generated-env sha `42dfcb82…`, which matches `a05-supervisor_env.sh`.

7. **Diff scope — PASS.** `git diff --stat 8886aed1 0143faf39` shows 11 added files,
   455 insertions, all under `docs/r1/reports/d3b_attempt05_launch_20261209/`.
   Nothing under `r1/`, no signed note, no PLAN/canon change; `git diff --check` is
   clean.

8. **Claim discipline — PASS.** No metric or label value appears; the only
   quantities are operational (held hours, MiB, seeds, card index, counts). The
   record says explicitly that no independent review is claimed for the launch
   record itself. Chunk 09 is described as running at record time, not passed; no
   chunk-09 seal or result is claimed.

## Minors (non-blocking)

- `captures/host-capture-20261209T1307Z.txt` captions the driver block "full, 22
  lines", but the block and `captures/a05-driver.log` are 20 lines and byte-identical.
  The annotation is off by two; no required launch line is missing.
- README §H4 says the allowlist sha is recorded "in this report and in
  `captures/a05-launch-env-names.txt` by file hash"; the env-names file records the
  wrapper and generated-env hashes, not the allowlist hash. The allowlist sha itself
  is correctly recorded in the report.

FINAL VERDICT: ACCEPTED @ 0143faf39dc96db934fd1b31a520f40a1891075d
