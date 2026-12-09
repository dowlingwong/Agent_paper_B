# local/20261209-01 · D.3b audit staging preflight STOP

for: coordinator

- **Base and binding.** Published main `8349f87e8cad8acfbb2b5eb644d367b313f62160`; queue `efc6432b200420ae9cb58e97e33b914010fd7c43`; independently ACCEPTED audit commit `052aa576a3ae9c1a1eb998234eacf38978d0ad80`; audit review SHA-256 `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922`.
- **Blocker.** The accepted a05 wrapper (prep `8886aed1`, launch `0143faf39`) overwrites each chunk's seal using `find . … | … | xargs … sha256sum`, producing entries such as `./chunk.json`. Bound `audit_launcher._entries` requires `Path(name).as_posix() == name`; for this entry the left side is `chunk.json`. D.3b `_roster` passes the original seal bytes to this parser before staging. The provenance preflight and `sha256sum --check` do not exercise that parser.
- **Test and review.** Source check and a synthetic shell reproduction of the manifest path both confirm the mismatch. Independent review of this finding is pending. No audit command was dispatched, no production seal was modified and no outcome value was read.
- **Running elsewhere.** Compute 149 reports existing job/journal `d3b-prod-20261208-a-a05`, PID `2612872`, chunk 12 on Ada card 6. This finding concerns the subsequent audit only. The Local receipt builder and template remain in progress under `local/20261209-01`.
- **Next.** Compute can independently confirm the path spelling in the sealed manifest metadata while the job continues. Hold audit `stage` pending coordinator disposition. Recommend a separately reviewed parser compatibility change with an updated audit binding, preserving original seal bytes and checking for normalized-path collisions. Check whether the governing authorization permits a new pin or needs an author row.

Decided alone: reported the staging preflight issue separately so it can be checked during campaigns and kept the receipt unit moving.
