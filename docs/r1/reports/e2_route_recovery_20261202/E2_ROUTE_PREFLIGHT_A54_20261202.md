# E2 route label-free failure-injection preflight — fixed supervisor `a54df696d`

**Task.** `tasks/compute/20261202-05-e2-recovery-fix.md` (Paper C E2 reissue route hardening, Compute part).
**Code under test.** `compute-20261202-05-e2-recovery-fix` @
`a54df696d27338700318e869823ee171fc8cdfc8`; `paperC/src/paperc/e2_route.py` blob
`97f0a441ef760e25cdde9269dbe13a416722b99b`, sha256
`b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d`.
**Published main.** The reviewed tip is an ancestor of `main` `f3dc7fe1139f82d3e66f9416bc37a212ee666fe5`
(the R4 merge); `git diff a54df696d f3dc7fe1 -- paperC/` is empty, so the preflight covers the
merged commit byte for byte.
**Independent review.** R4 `compute-20261202-05-e2-recovery-fix-review-r4` @
`2ed2a7148225300176a969d6d28062e9e9b3e932`, **ACCEPTED WITH MINORS**. M1 asked the next
label-free preflight to confirm the real restart decision time; it is exercised below.
**Base.** `origin/main` `d15d8306c30bdb5a4b8cb0828f02db97960d19e7` (via `4e7b5c310`).
**Result.** **PASS** — brief loss recovered on the same route and identity with the reverse
hop untouched; persistent loss revoked admission at the 20-second bound as a resource stop.
No E2 job, manager call, CPU execution, charge, roster claim, label or audit row was created.

## What was exercised

The admitted route was the existing label-free Mac two-hop: Mac `-L 127.0.0.1:18095` to the
Ada-side inert fixture, and Mac `-R 127.0.0.1:18095` back to deepthought2, where the watcher
probes `http://127.0.0.1:18095/v1`. The Ada fixture is the 19-byte `gguf.bin` / 21-byte
`server.bin` pair and `endpoint.py` (pid `1611186`, `/v1/models` = `gemma4_31b`); no real
proposer, roster or sealed data is involved.

| Item | Value |
|---|---|
| Code on Mac and deepthought2 | `a54df696d` (`paper_a54df696d` on deepthought2) |
| `e2_route.py` sha256 (both hosts) | `b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d` |
| `e2_route_watch.py` sha256 (deepthought2) | `3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57` |
| Identity `brief` / `persist` sha256 | `56d9964c7207da890b72496c83d798acb9d8f8312d11f68196fe466aed3132c2` / `92c47433b34e90c361e3b1db384c4905816393c2a11d5f523b4e21166f15803c` |
| Watcher affinity | `taskset -c 0-62` (63 CPUs, below the 64-CPU ceiling) |
| Ada GPU lease | inert `lease.lock` held for the preflight; no GPU used |
| Mac supervisor | `paperC/scripts/e2_route_supervisor.py`, production defaults `restart_delay=1`, `check_interval=2`, `settle=2`, `deadline=20` |

### Attempt 1 (infrastructure, no evidence)

At 07:53Z the first retry could not admit: the supervisor's Ada identity probe
(`ssh zli538@ada_server …`) timed out after 15 s while the Mac's Tailscale path was briefly
unreachable. The supervisor published `revoked`, the watcher received the `resource`
revocation, and no injection was performed. The failed start is preserved under
`attempt1/` in the preflight directory; no job, call or charge ran. The attempt was repeated
once the host was reachable again (an infrastructure retry, same code and identity).

### Brief loss (PASS)

| UTC | Observation |
|---|---|
| 07:57:07.96 | admitted, generation 1, hops local `13107` / remote `13108` |
| 07:57:12.99 | injected: the Mac local `-L` hop was killed |
| 07:57:17.62 | watcher `hold`, generation 2, reason `route recovery in progress` |
| 07:57:24.90 | supervisor `ready` again |
| 07:57:28.45 | watcher `ready`, generation 2; no revocation |
| end | remote `-R` hop pid `13108` unchanged; next boundary re-opened once |

The supervisor restarted only the local leg; the reverse hop was not torn down. The full
outage-to-ready interval was 15.5 s, inside the 20 s window. This is the real-path check
that R4 M1 asked for.

### Persistent loss (PASS)

| UTC | Observation |
|---|---|
| 07:57:58.08 | admitted, generation 1, hops local `14221` / remote `14222` |
| 07:57:58–07:58:24 | local `-L` hop kept down past the 20 s window |
| 07:58:26.9 | watcher `revoked`, generation 2, `revocation_kind: resource`, reason `route recovery exceeded 20 s` |
| 07:58:30.7 | supervisor `revoked`, same reason; process exit `3` |

The watcher closed admission at its bound and recorded the reason; the supervisor exited 3.
The remote hop pid `14222` was not replaced.

## Acceptance against the hardening design

| Given | Required observation | Observed |
|---|---|---|
| Unbroken R1 path | identity and admission bind | admitted at generation 1 on both cases; identity `identity_ok` true |
| Brief outage between calls | work waits, both legs and identity revalidate, next boundary opens once | watcher `hold` generation 2, then `ready` generation 2; remote hop unchanged; next boundary opened once |
| Persistent loss | admission closes within the bound, reason recorded | watcher and supervisor `revoked`, `resource`, `route recovery exceeded 20 s`; supervisor rc 3 |
| No charge / no synthetic outcome | no call, CPU or audit row | no E2 job, manager call, execution, charge, roster claim, label or audit row |

## Evidence

| File | sha256 |
|---|---|
| `E2_ROUTE_PREFLIGHT_A54_20261202.json` (raw result, this branch) | `14ee4c2fcc94398346877dafa4c081051e7e56932bbf642dcf98e8470ed21d00` |
| remote `receipts/admission_a54_brief.json` | `868402d8d8e432279c8224e7c7437cb8b20c3e141330f1d1f5c8a1bba2eb0203` |
| remote `receipts/admission_a54_persist.json` | `139bec0506149e19c360a90112cdbde642d1c09e703d57a7cee74f99fd45d862` |
| remote `supervisor_a54_brief.json` | `53802b1bdb8a0179d21a3d7068db91d8c867510c7ba1d06d1bfa7bffb3c64b05` |
| remote `supervisor_a54_persist.json` | `bb56262419d9bffdf8d9b076dc73f78db0a979587252a9dc27001cdbe7a97cfa` |
| local `supervisor_brief.log` | `fee5af6fe41f1a2d6fa3a801ac5522eb55aabf4afae49ae1f129033cab42b921` |
| local `supervisor_persist.log` | `6b524e8309a64a5262e5a0d99906672cefb9fd7a4b3088a06a155b55eea4e69d` |

Remote evidence is under `/ceph/dwong/e2_preflight_20261202/`; the local preflight working
directory is `.e2-preflight-20261202-a54/` (not committed). Session names:
`e2-a54-watch-brief` / `e2-a54-watch-persist` (deepthought2); supervisor pids `13105` /
`14219` (Mac). All were stopped after the preflight; the Ada lease holder was released.

## Review residuals and next

- **M1 closed on the real path:** the brief case restarted only the local leg and kept the
  live reverse hop (pid unchanged), so the production-default grace covered the post-restart
  verification slice.
- **M2/M3 record corrections** are applied in the same branch: the reviewed tip blob is
  `97f0a441…` (the earlier commits carried `f7e01532…`), and the parent comparison is
  **10 failed, 40 passed** with the direct predicate test included.
- **M4** is a wording nit only; no code or evidence change.
- **Next:** the coordinator/local can prepare the E2 reissue note with this preflight bound;
  the route stays closed to a pilot until the author signs the reissue note. Paper B remains
  first call on the hosts.
