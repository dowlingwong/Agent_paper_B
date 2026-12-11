# Correction — D.3c refs were transient; dependency is pending stabilization, not a final STOP

for: coordinator

**Task ID.** `local/20261210-05`.
**Supersedes.** `reports/20261211-d3c-fixture-dependency-stop.md` on this report branch.

The earlier STOP recorded two failed discovery queries. A subsequent read-only
`git ls-remote` **did advertise all three reported harness branches and their
review refs**, with tips matching the existing reports:

- `local-20261211-d3c-c1` → `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e`
- `local-20261211-d3c-c2` → `6228840445490527768513207b5a4af0ddd88866`
- `local-20261211-d3c-c3` → `3e25782732103c85ebf5114ec830732582b56a7f`

The advertised review tips were `95581bca`, `7254ba57`, `e2aeee78`,
`b3eba6d87`, `821000c2` and `69c90990`, also matching the reports. A later
fetch again could not find the C1 ref, and the local harness object store still
could not resolve the commit. The refs therefore appeared and disappeared during
this round; this is consistent with an unfinished publisher or ref cleanup, but
the process owner cannot be identified from the sandbox (`ps` is denied).

**Disposition:** withdraw the earlier final STOP and keep the fixture **pending**.
Do not recreate C1–C3. Once the exact refs are stably fetchable, Local will fetch
and hash-check them and continue with the fixed fixture. If they remain unstable,
the coordinator should identify the publisher and restore the exact objects.

No code, tests, review, host job or sealed read was produced for this unit. The
Paper B queue remained at coordinator `51cf0017c` and Compute `988e3196e` at the
last refresh; neither records a D.3c smoke job ID.
