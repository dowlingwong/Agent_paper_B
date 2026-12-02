# compute/20261202-07 — verify the direct deepthought2 → Ada forward once the author has installed the restricted key (R1-PAPERC-E2-ROUTE-KEY-B)

Wait for the author's note that the key is installed (the coordinator will add it here). Then, BatchMode only, from deepthought2 as `dwong`: open
`ssh -N -L 127.0.0.1:18095:127.0.0.1:18095 zli538@ucrtasl` (or the alias the author names), confirm a shell command is **refused** and a different
forward destination is **refused**, confirm the permitted forward reaches a test listener, record the Ada host-key fingerprint and the permitted destination
only — never print, copy or read any key file. Stop everything afterwards. Record + review; report on `coord/compute`. Paper B first.

**Superseded (2 Dec 21:00):** by R1-PAPERC-E2-A03-DEEPTHOUGHT2 (`3db387b7`) — a03 runs same-host on deepthought2; no key route. See the replacement card.
